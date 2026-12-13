# Copyright VyOS maintainers and contributors <maintainers@vyos.io>
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; either
# version 2.1 of the License, or (at your option) any later version.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this library.  If not, see <http://www.gnu.org/licenses/>.

import importlib.machinery
import importlib.util
from unittest import TestCase

from vyos.configtree import ConfigTree

scripts = {
    'src/migration-scripts/pppoe-server/13-to-14': ['service', 'pppoe-server'],
    'src/migration-scripts/ipoe-server/4-to-5': ['service', 'ipoe-server'],
    'src/migration-scripts/l2tp/10-to-11': ['vpn', 'l2tp', 'remote-access'],
    'src/migration-scripts/pptp/6-to-7': ['vpn', 'pptp', 'remote-access'],
    'src/migration-scripts/sstp/7-to-8': ['vpn', 'sstp'],
}


def load_migrate(path):
    loader = importlib.machinery.SourceFileLoader(path.replace('/', '_'), path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module.migrate


class TestDaePortMigration(TestCase):
    def setUp(self):
        self.config = ConfigTree('system {\n    host-name vyos\n}\n')

    def test_scripts(self):
        for script, base in scripts.items():
            with self.subTest(script=script):
                migrate = load_migrate(script)
                dae = base + ['authentication', 'radius', 'dynamic-author']
                port = dae + ['port']

                # nothing configured: nothing added
                migrate(self.config)
                self.assertFalse(self.config.exists(dae))

                # DAE without a port keeps the old default
                self.config.set(dae + ['server'], value='192.0.2.1')
                migrate(self.config)
                self.assertEqual(self.config.return_value(port), '1700')

                # an explicit port is left alone
                self.config.set(port, value='3799')
                migrate(self.config)
                self.assertEqual(self.config.return_value(port), '3799')
