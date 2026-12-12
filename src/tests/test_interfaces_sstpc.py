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

from vyos import ConfigError

from helper import prepare_module

sstpc = prepare_module(
    os.path.join(os.path.dirname(__file__), '../conf_mode/interfaces_sstpc.py'),
    'interfaces_sstpc',
)


def _config(pki):
    return {
        'ifname': 'sstpc0',
        'server': 'vpn.example.com',
        'authentication': {'username': 'user', 'password': 'secret'},
        'ssl': {'ca_certificate': 'CA1'},
        'pki': pki,
    }


class TestSstpcVerify(unittest.TestCase):
    def test_missing_ca_certificate(self):
        for pki in [{}, {'ca': {'OTHER': {'certificate': 'x'}}}, {'ca': {'CA1': {}}}]:
            with self.subTest(pki=pki), self.assertRaises(ConfigError):
                sstpc.verify(_config(pki))

    def test_existing_ca_certificate(self):
        sstpc.verify(_config({'ca': {'CA1': {'certificate': 'x'}}}))


if __name__ == '__main__':
    unittest.main()
