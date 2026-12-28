"""T1 analytic pairs and T2 invented binary/adversarial fixtures; no measurements."""
import math
from pathlib import Path
import struct
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import admission
import data_only_npy as npy
import response


class Raw(bytes):
    pass


def encode(value):
    if type(value) is Raw:
        return bytes(value)
    if value is None:
        return b'N'
    if type(value) is bool:
        return b'\x88' if value else b'\x89'
    if type(value) is int:
        return b'J' + struct.pack('<i', value)
    if type(value) is float:
        return b'G' + struct.pack('>d', value)
    if type(value) is str:
        raw = value.encode()
        return b'X' + struct.pack('<I', len(raw)) + raw
    if type(value) is bytes:
        return b'B' + struct.pack('<I', len(value)) + value
    if type(value) is tuple:
        return b'(' + b''.join(map(encode, value)) + b't'
    if type(value) is list:
        return b'](' + b''.join(map(encode, value)) + b'e'
    if type(value) is dict:
        return b'}(' + b''.join(encode(k) + encode(v) for k, v in value.items()) + b'u'
    raise TypeError(value)


def dtype(code='O8', order='|'):
    return b'cnumpy\ndtype\n' + encode((code, False, True)) + b'R' + encode((3, order, None, None, None, -1, -1, 63 if code.startswith('O') else 0)) + b'b'


def fixture(rows, shape=None, tail=b'', body=None):
    shape = len(rows) if shape is None else shape
    raw_header = repr({'descr': '|O', 'fortran_order': False, 'shape': (shape,)}).encode() + b'\n'
    prefix = b'\x93NUMPY\x01\x00' + struct.pack('<H', len(raw_header)) + raw_header
    # Reconstruction requires ndarray as the first argument in the same tuple.
    rebuild = b'cnumpy.core.multiarray\n_reconstruct\n(cnumpy\nndarray\n' + encode((0,)) + encode(b'b') + b'tR'
    state = b'(' + encode(1) + encode((len(rows),)) + dtype() + encode(False) + encode(rows) + b'tb.'
    return prefix + (b'\x80\x03' + rebuild + state if body is None else body) + tail


ROWS = [{'time': 0.0, 'current': 1.0, 'voltage': 3.8}, {'time': 1.0, 'current': 0.0, 'voltage': 3.9}]


class BinaryControls(unittest.TestCase):
    def test_literal_object_rows(self):
        self.assertEqual(npy.decode(fixture(ROWS)), [(0., 1., 3.8), (1., 0., 3.9)])

    def test_numpy_scalar_data(self):
        scalar = Raw(b'cnumpy.core.multiarray\nscalar\n(' + dtype('f8', '<') + encode(struct.pack('<d', 3.75)) + b'tR')
        self.assertEqual(npy.decode(fixture([dict(ROWS[0], voltage=scalar)]))[0][2], 3.75)

    def test_memo_wire_forms(self):
        for put, get in ((b'q\x00', b'h\x00'), (b'r\x00\x00\x00\x00', b'j\x00\x00\x00\x00')):
            row = {'time': Raw(encode(0.) + put), 'current': Raw(get), 'voltage': 3.8}
            self.assertEqual(npy.decode(fixture([row]))[0], (0., 0., 3.8))

    def test_duplicate_dictionary_and_memo_refuse(self):
        repeated = Raw(b'}(' + encode('time') + encode(0.) + encode('time') + encode(1.) + b'u')
        with self.assertRaisesRegex(npy.Refused, 'duplicate'):
            npy.decode(fixture([repeated]))
        row = {'time': Raw(encode(0.) + b'q\x00'), 'current': Raw(encode(0.) + b'q\x00'), 'voltage': 3.8}
        with self.assertRaisesRegex(npy.Refused, 'duplicate'):
            npy.decode(fixture([row]))

    def test_missing_protocol_refuses(self):
        with self.assertRaises(npy.Refused):
            npy.decode(fixture(ROWS, body=b'N.'))

    def test_unknown_global_refuses_without_execution(self):
        with self.assertRaisesRegex(npy.Refused, 'unsupported global'):
            npy.decode(fixture(ROWS, body=b'\x80\x03cos\nsystem\nX\x04\x00\x00\x00true\x85R.'))

    def test_constructor_and_opcode_refusals(self):
        for body in (b'\x80\x03Pbad\n.', b'\x80\x03\x82\x01.', b'\x80\x03\x81.',
                     b'\x80\x03\x93.', b'\x80\x04.', b'\x80\x03N)R.', b'\x80\x03N) b.'):
            with self.subTest(body=body), self.assertRaises(npy.Refused):
                npy.decode(fixture(ROWS, body=body))

    def test_shape_trailing_and_truncation(self):
        for raw in (fixture(ROWS, shape=3), fixture(ROWS, tail=b'.'), fixture(ROWS)[:-1]):
            with self.subTest(raw=raw[-20:]), self.assertRaises(npy.Refused):
                npy.decode(raw)

    def test_channels_and_numeric_domains(self):
        for row in ({'time': 0., 'current': 0.}, dict(ROWS[0], extra=2),
                    dict(ROWS[0], time=True), dict(ROWS[0], current=math.nan), dict(ROWS[0], voltage=math.inf)):
            with self.subTest(row=row), self.assertRaises(npy.Refused):
                npy.decode(fixture([row]))

    def test_nesting_and_memo_limits(self):
        for body in (b'\x80\x03' + b'(' * 65, b'\x80\x03Nr' + struct.pack('<I', npy.MAX_MEMO) + b'.'):
            with self.subTest(body=body[:20]), self.assertRaises(npy.Refused):
                npy.decode(fixture(ROWS, body=body))

    def test_decompression_integrity_and_bomb(self):
        source = b'abc' * 100
        compressor = zlib.compressobj(wbits=-15)
        raw = compressor.compress(source) + compressor.flush()
        crc = f'{zlib.crc32(source):08x}'
        self.assertEqual(admission.inflate(raw, len(source), crc), source)
        for compressed, size, checksum in ((raw + b'tail', 300, crc), (raw[:-1], 300, crc),
                                           (raw, 299, crc), (raw, 300, '00000000')):
            with self.subTest(size=size, checksum=checksum), self.assertRaises(ValueError):
                admission.inflate(compressed, size, checksum)

    def test_range_object_identity(self):
        r = {'start': 1, 'end': 3}
        h = 'HTTP/1.1 206 Partial Content\ncontent-range: bytes 1-3/16213529\netag: "abc"\n'
        admission.transport(h, r, '"abc"')
        for changed in (h.replace('206', '200'), h.replace('1-3', '0-3'), h.replace('abc', 'def')):
            with self.subTest(h=changed), self.assertRaises(ValueError):
                admission.transport(changed, r, '"abc"')


class SamplingControls(unittest.TestCase):
    def test_exact_analytic_linear_pairs_and_units(self):
        rows = [(-1., 2., 3.)] + [(float(t), 0., 3.1 + .001 * t) for t in (0, 1, 10, 60)]
        result = response.analyze(rows)
        for window, offset in zip(result['windows'], response.OFFSETS_S, strict=True):
            self.assertEqual(window['actual_after_first_rest_s'], offset)
            self.assertAlmostEqual(window['apparent_recovery_ratio_ohm'], (.1 + .001 * offset) / 2)
            self.assertAlmostEqual(window['signed_delta_V_over_delta_I_ohm'], -(.1 + .001 * offset) / 2)

    def test_preserves_polarity_and_voltage_sign(self):
        result = response.analyze([(-1., -1., 4.), (0., 0., 3.9)])['windows'][0]
        self.assertAlmostEqual(result['apparent_recovery_ratio_ohm'], -.1)
        self.assertAlmostEqual(result['signed_delta_V_over_delta_I_ohm'], -.1)

    def test_no_interpolation_and_no_cross_pulse_borrow(self):
        result = response.analyze([(-1., 1., 3.), (0., 0., 3.1), (2., 0., 3.2), (5., 1., 3.), (70., 0., 3.1)])
        self.assertEqual(result['windows'][1]['actual_after_first_rest_s'], 2)
        self.assertEqual(result['windows'][2]['status'], 'UNSUPPORTED_OFFSET')
        self.assertEqual(len(result['windows']), 8)

    def test_band_and_initial_rest_retained(self):
        result = response.analyze([(0., 0., 4.), (1., 1., 3.8), (2., .1, 3.85), (3., 0., 3.9)])
        self.assertEqual([w['status'] for w in result['windows'][:4]], ['NO_PRECEDING_ACTIVE'] * 4)
        self.assertEqual(result['windows'][4]['intermediate_band_samples'], 1)
        self.assertEqual(result['windows'][4]['switch_bracket_width_s'], 2)
        self.assertEqual(sum(result['sample_classes'].values()), 4)

    def test_rest_band_rest_does_not_reuse_active(self):
        result = response.analyze([(0., 1., 3.8), (1., 0., 3.9), (2., .1, 3.85), (3., 0., 3.9)])
        self.assertEqual(result['windows'][4]['status'], 'NO_PRECEDING_ACTIVE')

    def test_clock_reversal_refuses_without_sorting(self):
        result = response.analyze([(2., 1., 3.8), (1., 0., 3.9)])
        self.assertEqual(result['status'], 'REFUSED_CLOCK_REVERSAL')
        self.assertEqual(result['source_samples'], 2)
        self.assertEqual(result['windows'], [])

    def test_equal_times_and_threshold_boundaries(self):
        result = response.analyze([(0., .5, 3.8), (0., .01, 3.9)])
        self.assertEqual(result['equal_time_steps'], 1)
        self.assertEqual(result['windows'][0]['status'], 'SUPPORTED_RECORDED_PAIR')

    def test_incomplete_cohort_blocks_analysis(self):
        for count in range(5):
            with self.subTest(count=count), self.assertRaises(ValueError):
                response.require_complete_sources({'status': 'REFUSED_INCOMPLETE_ELECTRICAL_COHORT', 'complete_members': count})

    def test_one_rc_switch_time_nonidentifiability(self):
        curves = []
        for delay in (1., 10.):
            rp = .1 * math.exp(delay / 100.)
            r0 = .2 - rp
            self.assertGreater(r0, 0.)
            rows = [(-20., 1., 4. - (r0 + rp))] + [(t, 0., 4. - rp * math.exp(-(t + delay) / 100.)) for t in (0., 1., 10., 60.)]
            curves.append(rows)
        for row0, row1 in zip(*curves, strict=True):
            self.assertAlmostEqual(row0[2], row1[2], places=14)
        q = response.analyze(curves[0])['windows'][0]['apparent_recovery_ratio_ohm']
        self.assertAlmostEqual(q, .1, places=14)
        self.assertNotAlmostEqual(.2 - .1 * math.exp(.01), .2 - .1 * math.exp(.1), places=4)


if __name__ == '__main__':
    unittest.main()
