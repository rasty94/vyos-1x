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


import unittest
from unittest.mock import MagicMock

from vyos.ifconfig.tunnel import TunnelIf


def _create_command(config):
    tunnel = TunnelIf.__new__(TunnelIf)
    tunnel.ifname = 'tun0'
    tunnel.config = {'source_address': '2001:db8::1', 'remote': '2001:db8::2', **config}
    tunnel._cmdl = MagicMock()
    tunnel.set_admin_state = MagicMock()
    tunnel._create()
    return tunnel._cmdl.call_args.args[0]


class TestTunnelIPv6Parameters(unittest.TestCase):
    def test_ipv6_parameters_reach_ip6gretap_and_ip6erspan(self):
        parameters = {
            'ipv6': {'encaplimit': 'none', 'hoplimit': '32', 'tclass': '0x10'}
        }
        for encapsulation in ['ip6gre', 'ip6gretap', 'ip6erspan']:
            with self.subTest(encapsulation=encapsulation):
                cmd = _create_command(
                    {'encapsulation': encapsulation, 'parameters': parameters}
                )
                self.assertIn('encaplimit', cmd)
                self.assertEqual(cmd[cmd.index('hoplimit') + 1], '32')
                self.assertEqual(cmd[cmd.index('tclass') + 1], '0x10')

    def test_ipv4_only_options_are_not_passed_to_ip6gretap(self):
        cmd = _create_command(
            {
                'encapsulation': 'ip6gretap',
                'parameters': {'ip': {'no_pmtu_discovery': {}}},
            }
        )
        self.assertNotIn('nopmtudisc', cmd)

    def test_ip6erspan_keeps_erspan_parameters(self):
        cmd = _create_command(
            {
                'encapsulation': 'ip6erspan',
                'parameters': {'erspan': {'index': '10', 'version': '1'}},
            }
        )
        self.assertEqual(cmd[cmd.index('erspan') + 1], '10')
        self.assertEqual(cmd[cmd.index('erspan_ver') + 1], '1')

    def test_ipv4_gretap_is_unchanged(self):
        cmd = _create_command(
            {
                'encapsulation': 'gretap',
                'source_address': '192.0.2.1',
                'remote': '192.0.2.2',
                'parameters': {'ip': {'no_pmtu_discovery': {}, 'ttl': '64'}},
            }
        )
        self.assertIn('nopmtudisc', cmd)
        self.assertNotIn('hoplimit', cmd)


if __name__ == '__main__':
    unittest.main()
