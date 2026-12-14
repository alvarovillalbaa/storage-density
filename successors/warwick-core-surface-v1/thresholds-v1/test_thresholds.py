import unittest

from analyze import open_union


class ThresholdTests(unittest.TestCase):
    def test_two_touching_open_intervals_keep_uncovered_join(self):
        self.assertEqual(open_union([(1,2),(2,4)]),[(1,2),(2,4)])

    def test_overlapping_intervals_merge(self):
        self.assertEqual(open_union([(3,6),(1,4),(2,5),(8,8)]),[(1,6)])


if __name__=="__main__":
    unittest.main()
