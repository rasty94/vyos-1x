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

nat = prepare_module(
    os.path.join(os.path.dirname(__file__), '../op_mode/nat.py'), 'nat'
)


def _match(field, right, protocol='ip', op='=='):
    return {
        'match': {
            'op': op,
            'left': {'payload': {'protocol': protocol, 'field': field}},
            'right': right,
        }
    }


def _rule(number, *matches, action=None):
    expr = list(matches) + [{'counter': {'packets': 0, 'bytes': 0}}]
    expr.append(action or {'return': None})
    return {'rule': {'comment': f'SRC-NAT-{number}', 'expr': expr}}


def _rows(rules):
    output = nat._get_formatted_output_rules(rules, 'source', 'inet')
    return {
        line.split()[0]: line for line in output.splitlines()[2:] if line[:1].isdigit()
    }


class TestNatRulesOutput(unittest.TestCase):
    def test_rule_without_ports_does_not_inherit_previous_rule(self):
        rules = [
            _rule(
                20,
                _match('saddr', {'prefix': {'addr': '10.0.0.0', 'len': 24}}),
                _match('daddr', '192.0.2.100'),
                _match('dport', {'set': [80, 443]}, protocol='tcp'),
                action={'snat': {'addr': '10.0.0.254'}},
            ),
            _rule(
                90,
                _match('saddr', {'prefix': {'addr': '10.0.0.0', 'len': 24}}),
                _match('daddr', {'prefix': {'addr': '172.16.0.0', 'len': 25}}),
            ),
        ]
        output = nat._get_formatted_output_rules(rules, 'source', 'inet')
        rule_90 = output.split('\n90')[1]
        self.assertIn('dport any', rule_90)
        self.assertNotIn('TCP', rule_90)
        self.assertNotIn('80,443', rule_90)
        self.assertIn('TCP', _rows(rules)['20'])

    def test_interface_and_l4proto_matches_keep_the_rule_criteria(self):
        rules = [
            _rule(
                10,
                {
                    'match': {
                        'op': '==',
                        'left': {'meta': {'key': 'oifname'}},
                        'right': 'eth0',
                    }
                },
                {
                    'match': {
                        'op': '==',
                        'left': {'meta': {'key': 'l4proto'}},
                        'right': {'set': ['tcp', 'udp']},
                    }
                },
                _match('dport', 53, protocol='th'),
                action={'masquerade': None},
            )
        ]
        row = _rows(rules)['10']
        self.assertIn('TCP, UDP', row)
        self.assertIn('eth0', row)
        self.assertIn('masquerade', row)
        self.assertIn(
            'dport 53', nat._get_formatted_output_rules(rules, 'source', 'inet')
        )

    def test_address_set_and_range(self):
        rules = [
            _rule(
                30,
                _match(
                    'saddr',
                    {'set': ['10.0.0.1', {'prefix': {'addr': '10.0.1.0', 'len': 24}}]},
                ),
                _match('daddr', {'range': ['192.0.2.10', '192.0.2.20']}, op='!='),
            )
        ]
        output = nat._get_formatted_output_rules(rules, 'source', 'inet')
        self.assertIn('10.0.0.1,10.0.1.0/24', output)
        self.assertIn('!192.0.2.10-192.0.2.20', output)


if __name__ == '__main__':
    unittest.main()
