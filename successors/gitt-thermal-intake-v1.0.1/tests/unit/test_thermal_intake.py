"""Invented T2 wire attacks and exact analytical clock controls."""
from fractions import Fraction as F
import math
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import record
import data_only_thermal as thermal
import kernel
import audit

OLD = record.OWNER/'successors/gitt-step-v1'
sys.path.append(str(OLD))
fixtures = record.module('_gti_fixture_builder', OLD/'tests/unit/test_preparation.py')
fixture, Raw, encode = fixtures.fixture, fixtures.Raw, fixtures.encode
ROWS = [{'time': 0., 'sensor_top': -0.002, 'sensor_bottom': 0.003},
        {'time': 1., 'sensor_top': -0., 'sensor_bottom': 0.004}]


class BinaryControls(unittest.TestCase):
    def test_declared_thermal_channels_preserve_signs(self):
        rows = thermal.decode(fixture(ROWS))
        self.assertEqual(rows, [(0., -.002, .003), (1., -0., .004)])
        self.assertEqual(rows[1][1].hex(), '-0x0.0p+0')

    def test_electrical_schema_refuses(self):
        with self.assertRaises(thermal.Refused):
            thermal.decode(fixture(fixtures.ROWS))

    def test_missing_extra_and_nonnumeric_refuse(self):
        for changed in [{'time': 0., 'sensor_top': .1}, dict(ROWS[0], temperature=20.),
                        dict(ROWS[0], time=True), dict(ROWS[0], sensor_top='1'),
                        dict(ROWS[0], sensor_top=math.nan), dict(ROWS[0], sensor_bottom=math.inf)]:
            with self.subTest(changed=changed), self.assertRaises(thermal.Refused):
                thermal.decode(fixture([changed]))

    def test_duplicate_channel_refuses(self):
        row = Raw(b'}('+encode('time')+encode(0.)+encode('time')+encode(1.)+b'u')
        with self.assertRaisesRegex(thermal.Refused, 'duplicate'):
            thermal.decode(fixture([row]))

    def test_numpy_scalar_is_data(self):
        value = Raw(b'cnumpy.core.multiarray\nscalar\n('+fixtures.dtype('f8', '>')+encode(struct.pack('>d', -.125))+b'tR')
        self.assertEqual(thermal.decode(fixture([dict(ROWS[0], sensor_top=value)]))[0][1], -.125)

    def test_no_arbitrary_global_or_constructor(self):
        for body in [b'\x80\x03cos\nsystem\n.', b'\x80\x03N)R.', b'\x80\x03\x81.', b'\x80\x03\x93.', b'\x80\x03Pname\n.']:
            with self.subTest(body=body), self.assertRaises(thermal.Refused):
                thermal.decode(fixture(ROWS, body=body))

    def test_wrong_protocol_truncation_shape_and_trailing_refuse(self):
        for raw in [fixture(ROWS, body=b'\x80\x04.'), fixture(ROWS)[:-1], fixture(ROWS, shape=3), fixture(ROWS, tail=b'.')]:
            with self.subTest(raw=raw[-10:]), self.assertRaises(thermal.Refused):
                thermal.decode(raw)

    def test_operation_limit_refuses(self):
        with patch.object(thermal, 'MAX_OPS', 2), self.assertRaises(thermal.Refused):
            thermal.decode(fixture(ROWS))

    def test_row_and_byte_limits_refuse(self):
        for name, limit in [('MAX_ROWS', 1), ('MAX_BYTES', 20)]:
            with self.subTest(name=name), patch.object(thermal, name, limit), self.assertRaises(thermal.Refused):
                thermal.decode(fixture(ROWS))

    def test_nesting_and_memo_limits_refuse(self):
        for body in [b'\x80\x03'+b'('*65, b'\x80\x03Nr'+struct.pack('<I', thermal.MAX_MEMO)+b'.']:
            with self.assertRaises(thermal.Refused):
                thermal.decode(fixture(ROWS, body=body))

    def test_header_metadata_refuses(self):
        raw = fixture(ROWS)
        for changed in [raw.replace(b'|O', b'<f'), raw.replace(b'False', b'True '), b'invalid'+raw[7:]]:
            with self.assertRaises(thermal.Refused):
                thermal.decode(changed)

    def test_only_declared_channel_successor_diff(self):
        expected = (OLD/'data_only_npy.py').read_text().replace('Actual full source compatibility is pending.', 'Thermal channel successor; the electrical decoder remains immutable.').replace("'time', 'current', 'voltage'", "'time', 'sensor_top', 'sensor_bottom'")
        expected = expected.replace('MAX_MEMO = 1000000', 'MAX_MEMO = 2000000')
        self.assertEqual((HERE/'data_only_thermal.py').read_text(), expected)


class ClockControls(unittest.TestCase):
    def pair(self, t, e):
        rows = lambda seq: [(float(x), 0., 0.) for x in seq]
        first = kernel.literal_pair(rows(t), rows(e))
        second = audit.pairing(list(map(F, t)), list(map(F, e)))
        self.assertEqual(first, second)
        return first

    def test_analytic_overlap_brackets_and_multiplicities(self):
        got = self.pair([0, 0, 2, 5], [-1, 0, 0, 1, 5, 6])
        self.assertEqual({k: got[k] for k in ['electrical_rows_inside_closed_thermal_span', 'electrical_rows_at_thermal_timestamp', 'unique_shared_timestamps', 'equal_timestamp_row_pairs', 'bracketed_electrical_rows', 'maximum_bracket_width_s']},
                         dict(zip(['electrical_rows_inside_closed_thermal_span', 'electrical_rows_at_thermal_timestamp', 'unique_shared_timestamps', 'equal_timestamp_row_pairs', 'bracketed_electrical_rows', 'maximum_bracket_width_s'], [4, 3, 2, 5, 1, '2'])))

    def test_disjoint_ranges(self):
        got = self.pair([10, 12], [0, 1])
        self.assertEqual(got['electrical_rows_inside_closed_thermal_span'], 0)
        self.assertIsNone(got['maximum_bracket_width_s'])

    def test_any_reversal_refuses_pairing_without_sort(self):
        for t, e in [([1, 0], [0, 1]), ([0, 1], [1, 0])]:
            self.assertEqual(self.pair(t, e), {'status': 'REFUSED_CLOCK_REVERSAL', 'common_physical_clock_established': False})

    def test_constant_clock_multiplicity(self):
        got = self.pair([2, 2], [2, 2, 2])
        self.assertEqual(got['equal_timestamp_row_pairs'], 6)
        self.assertEqual(got['bracketed_electrical_rows'], 0)

    def test_literal_offset_not_estimated(self):
        got = self.pair([0, 2, 4], [1, 3])
        self.assertEqual(got['unique_shared_timestamps'], 0)
        self.assertEqual(got['bracketed_electrical_rows'], 2)
        self.assertIs(got['common_physical_clock_established'], False)

    def test_analytic_statistics_include_zero_and_reversal(self):
        rows = [(0., -.5, .25), (0., .5, .25), (2., 0., .5), (1., 0., 0.)]
        names = ['t', 'a', 'b']
        first = kernel.summarize(rows, names)
        second, _ = audit.statistics([tuple(F(x) for x in row) for row in rows], names)
        self.assertEqual(first, second)
        self.assertEqual([first[k] for k in ['zero_time_steps', 'reverse_time_steps', 'positive_time_steps']], [1, 1, 1])
        self.assertEqual(first['positive_cadence_range_s'], ['2', '2'])
        self.assertEqual(first['channels']['a']['range'], ['-1/2', '1/2'])

    def test_singleton_and_nonpositive_cadences(self):
        for times in [[0.], [1., 1., 0.]]:
            rows = [(x, 0., 0.) for x in times]
            got = kernel.summarize(rows, ['t', 'a', 'b'])
            self.assertIsNone(got['positive_cadence_range_s'])

    def test_lexical_binary64_extremes_without_float_parser(self):
        for value in [0., -0., .1, -1.5, float.fromhex('0x0.0000000000001p-1022'), float.fromhex('0x1.fffffffffffffp+1023')]:
            self.assertEqual(audit.hexadecimal(value.hex()), F(*value.as_integer_ratio()))

    def test_nonhex_and_unbounded_exponents_refuse(self):
        for value in ['nan', 'inf', '0.1', '0x1p+1', '0x1.0000000000000p+9999', '0x1.0p+1']:
            with self.subTest(value=value), self.assertRaises(AssertionError):
                audit.hexadecimal(value)

    def test_duplicate_json_keys_and_nonfinite_refuse(self):
        for raw in ['{"a":1,"a":2}', '{"x":NaN}']:
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/'x.json'
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    record.load(path)


if __name__ == '__main__':
    unittest.main()
