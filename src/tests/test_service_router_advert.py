# Copyright VyOS maintainers and contributors <maintainers@vyos.io>
#
# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License version 2 or later as
# published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.


import os
import unittest

from helper import prepare_module

router_advert = prepare_module(
    os.path.join(os.path.dirname(__file__), '../conf_mode/service_router-advert.py'),
    'service_router_advert',
)


class FakeConfig:
    def get_config_dict(self, path, **kwargs):
        self.kwargs = kwargs
        return {}


class TestRouterAdvertConfig(unittest.TestCase):
    def test_interface_names_are_not_mangled(self):
        # pod-network02 must reach radvd.conf as is, not as pod_network02
        conf = FakeConfig()
        router_advert.get_config(conf)
        self.assertEqual(conf.kwargs.get('key_mangling'), ('-', '_'))
        self.assertTrue(conf.kwargs.get('no_tag_node_value_mangle'))


if __name__ == '__main__':
    unittest.main()
