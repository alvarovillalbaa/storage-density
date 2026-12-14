from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from projection import intervals, project
from projection_audit import feasible
from projection_source import HERE, parent, reader


class SlopeRangeTests(unittest.TestCase):
    def test_two_row_outer_support_and_finite_uncapped_rate(self):
        prior = [('-3',None),('-1',None)]
        rows = ([('combined',1,1,Q(7,2),Q(0)),('history_floor',0,-1,Q(-1),Q(0))],
                [('rate',1,0,Q(1),Q(1))])
        capped = project(prior,['0','2'],rows,rows,Q(1,2))
        free = project(prior,['0','2'],rows,rows,None)
        self.assertEqual(intervals(capped),([Q(1),Q(3,2)],[Q(1),Q(3,2)]))
        self.assertEqual(intervals(free),([Q(1),Q(5,2)],[Q(1),Q(5,2)]))
        self.assertEqual(free['endpoints'][1]['witness_peak_rate_V_per_s'],Q(3,2))
        self.assertEqual(dict(free['endpoints'][1]['support']),{'combined':Q(1),'history_floor':Q(1)})

    def test_reachability_at_and_below_required_rate(self):
        samples = [(i,Q(i),Q(v)) for i,v in enumerate((2,1,0))]
        columns = [((0,0),(0,0))]*3
        self.assertTrue(feasible(samples,columns,Q(0),(Q(1),Q(0)),Q(1)))
        self.assertFalse(feasible(samples,columns,Q(0),(Q(1),Q(0)),Q(9,10)))
        self.assertFalse(feasible(samples,columns,Q(0),(Q(1),Q(0))))

    def test_frozen_parent_rate_matrix(self):
        protocol = reader.load(HERE/'protocol.json')
        source,study = parent(protocol)
        self.assertEqual(source['history_multiplier_intervals'],[['0','0'],['1','1'],['0','2']])
        self.assertEqual(len(study['rows']),73)
        self.assertEqual(sum(len(r['fits']) for r in study['rows']),219)

    def test_changed_parent_is_refused(self):
        protocol = reader.load(HERE/'protocol.json')
        pins = protocol['source_files_sha256']
        pins[next(iter(pins))] = '0'*64
        with self.assertRaisesRegex(ValueError,'accepted measured source'):
            parent(protocol)
