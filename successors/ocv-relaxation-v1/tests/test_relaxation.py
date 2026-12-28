"""T2 authored descriptor/domain fixtures;no physical accuracy claims."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import model;import record


def fixture():
    spec={'id':'toy','battery':'BATT_001','conditioning':'charge','SOC_nominal_percent':[50]}
    inputs={'expected_rows_each':1441,'nominal_clock_residual_tolerance_h_exact':'1/100000000',
        'anchor_nominal_minutes':[0,60,1440],'finite_endpoint_tolerances_V_exact':['1/1000'],'last_window_nominal_minutes':60}
    lines=['Timestamp [h],BATT_001_OCV_V_50-SOC']+[f'{i/60:.12g},3.2' for i in range(1441)]
    return spec,inputs,lines


class Controls(unittest.TestCase):
    def test_nonmonotone_suffix(self):self.assertEqual(model.suffix_max_error(list(map(Q,['3','2.999','3','3.002','3']))),[Q('0.002')]*4+[0])

    def test_later_excursion_blocks_early_closeness(self):
        values=list(map(Q,['3','2.999','3','3.002','3']));j,before,prior=model.settle(values,Q('0.001'))
        self.assertEqual(j,4);self.assertEqual(before,0);self.assertGreater(prior,Q('0.001'))

    def test_threshold_equality_is_inside(self):self.assertEqual(model.settle(list(map(Q,['3','3.001','3'])),Q('0.001'))[0],0)
    def test_constant_trace_qualifies_from_start(self):self.assertEqual(model.settle([Q(3)]*6,Q('0.001')),(0,0,None))
    def test_zero_tolerance(self):self.assertEqual(model.settle([Q(2),Q(3)],Q(0))[0],1)

    def test_negative_tolerance_refused(self):
        with self.assertRaises(ValueError):model.settle([Q(3)],Q(-1))

    def test_empty_trace_refused(self):
        with self.assertRaises(ValueError):model.suffix_max_error([])

    def test_voltage_offset_preserves_reference_error(self):
        v=[Q(3),Q('3.1'),Q('3.05')];self.assertEqual(model.suffix_max_error(v),model.suffix_max_error([x+7 for x in v]))

    def test_complete_fixture_clock(self):
        spec,inputs,lines=fixture();p=model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)
        self.assertEqual(len(p['times']),1441);self.assertEqual(p['times'][-1],24)

    def test_missing_source_row_refused(self):
        spec,inputs,lines=fixture();lines.pop(200)
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_clock_outlier_refused(self):
        spec,inputs,lines=fixture();lines[101]='1.6667,3.2'
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_repeated_clock_refused(self):
        spec,inputs,lines=fixture();lines[2]=lines[1]
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_wrong_battery_header_refused(self):
        spec,inputs,lines=fixture();lines[0]=lines[0].replace('BATT_001','BATT_002')
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_wrong_soc_header_refused(self):
        spec,inputs,lines=fixture();lines[0]=lines[0].replace('50-SOC','60-SOC')
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_wrong_time_unit_refused(self):
        spec,inputs,lines=fixture();lines[0]=lines[0].replace('[h]','[s]')
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_nonfinite_voltage_refused(self):
        spec,inputs,lines=fixture();lines[1]='0,NaN'
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_missing_voltage_refused(self):
        spec,inputs,lines=fixture();lines[1]='0,'
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_nonpositive_voltage_refused(self):
        spec,inputs,lines=fixture();lines[1]='0,-1'
        with self.assertRaises(ValueError):model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)

    def test_seconds_and_final_window(self):
        spec,inputs,lines=fixture();p=model.parse(('\n'.join(lines)+'\n').encode(),spec,inputs)
        t=model.trace(spec,p['header'][1],50,p['times'],p['columns'][0],inputs)
        self.assertEqual(t['anchors'][-1]['source_time_s_exact'],86400);self.assertEqual(t['last_window']['samples'],61)
        self.assertEqual(t['anchors'][-1]['delta_to_24h_V_exact'],0)

    def test_selected_git_tree_chain(self):self.assertEqual(len(record.tree_chain()),3)


if __name__=='__main__':unittest.main()
