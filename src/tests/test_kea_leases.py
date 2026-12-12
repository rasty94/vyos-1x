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


import time
import unittest
from unittest.mock import patch

from vyos import kea


def _lease6(state):
    return {
        'ip-address': '2001:db8::10',
        'state': state,
        'cltt': int(time.time()),
        'valid-lft': 3600,
        'subnet-id': 1,
        'duid': '00:01:02:03',
        'type': 'IA_NA',
    }


class TestKeaServerLeases(unittest.TestCase):
    def test_all_kea_lease_states_are_shown(self):
        # Kea lease states: 0 default, 1 declined, 2 expired-reclaimed,
        # 3 released, 4 registered (DHCPv6)
        expected = {0: 'active', 3: 'released', 4: 'registered', 99: '99'}
        for state, label in expected.items():
            with self.subTest(state=state):
                with patch.object(kea, 'kea_get_leases', return_value=[_lease6(state)]):
                    leases = kea.kea_get_server_leases(None, '6', None, pools=['-'])
                self.assertEqual([lease['state'] for lease in leases], [label])


if __name__ == '__main__':
    unittest.main()
