import importlib.util
from pathlib import Path
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import record
import wire
response = record.parents()['response']


class RecoveryControls(unittest.TestCase):
    def test_first_rest_without_active_retained(self):
        r = response.analyze([(0., 0., 4.), (10., 0., 4.)])
        self.assertEqual(len(r['windows']), 4)
        self.assertTrue(all(w['status'] == 'NO_PRECEDING_ACTIVE' for w in r['windows']))

    def test_reversal_refuses_record(self):
        r = response.analyze([(1., 1., 3.8), (0., 0., 3.9)])
        self.assertEqual(r['status'], 'REFUSED_CLOCK_REVERSAL')

    def test_equal_timestamps_remain(self):
        self.assertEqual(response.analyze([(0., 1., 3.8), (0., 0., 3.9)])['equal_time_steps'], 1)

    def test_offset_not_borrowed_beyond_run(self):
        w = response.analyze([(0., 1., 3.8), (1., 0., 3.9), (2., 1., 3.8)])['windows']
        self.assertEqual([x['status'] for x in w], ['SUPPORTED_RECORDED_PAIR']+['UNSUPPORTED_OFFSET']*3)

    def test_band_not_relabelled(self):
        w = response.analyze([(0., 1., 3.8), (1., .2, 3.85), (2., 0., 3.9)])['windows'][0]
        self.assertEqual(w['intermediate_band_samples'], 1)

    def test_prior_rest_prevents_active_reuse(self):
        w = response.analyze([(0., 1., 3.8), (1., 0., 3.9), (2., .2, 3.9), (3., 0., 3.9)])['windows']
        self.assertEqual(w[4]['status'], 'NO_PRECEDING_ACTIVE')

    def test_last_active_selected(self):
        self.assertEqual(response.analyze([(0., 1., 3.8), (1., 1., 3.8), (2., 0., 3.9)])['windows'][0]['before_index'], 1)

    def test_signed_negative_current_preserved(self):
        w = response.analyze([(0., -1., 3.8), (1., 0., 3.9)])['windows'][0]
        self.assertGreater(w['signed_delta_V_over_delta_I_ohm'], 0)

    def test_signed_positive_current_preserved(self):
        w = response.analyze([(0., 1., 3.8), (1., 0., 3.9)])['windows'][0]
        self.assertLess(w['signed_delta_V_over_delta_I_ohm'], 0)

    def test_negative_ratio_not_clipped(self):
        w = response.analyze([(0., 1., 4.), (1., 0., 3.9)])['windows'][0]
        self.assertLess(w['apparent_recovery_ratio_ohm'], 0)

    def test_deflate_crc_and_end(self):
        data = b'owned-fixture'
        z = zlib.compressobj(wbits=-15)
        raw = z.compress(data)+z.flush()
        self.assertEqual(wire.inflate(raw, len(data), f'{zlib.crc32(data):08x}'), data)
        with self.assertRaises(AssertionError):
            wire.inflate(raw, len(data), '00000000')

    def test_deflate_trailing_bytes_refused(self):
        data = b'owned-fixture'
        z = zlib.compressobj(wbits=-15)
        raw = z.compress(data)+z.flush()
        with self.assertRaises(AssertionError):
            wire.inflate(raw+b'trailing', len(data), f'{zlib.crc32(data):08x}')


if __name__ == '__main__':
    unittest.main()
