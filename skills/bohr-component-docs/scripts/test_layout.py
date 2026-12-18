import unittest
from check_layout import verify


class Layout(unittest.TestCase):
    def setUp(self):
        b = dict(height=50, next_top=66, text_height=24, clearance=2)
        a = dict(b, height=98, next_top=114, text_height=72)
        self.row = dict(id='i', control_top=2.8, control_height=18.4, first_top=0, line_height=24)
        self.t = dict(id='p', before=b, after=a, restored=b.copy())
        self.data = dict(expected=['i'], rows=[self.row], probes=['p'], tests=[self.t])

    def test_aligned(self):
        self.assertEqual(verify(self.data), [])

    def test_group_only(self):
        self.data['expected'].append('matrix')
        self.assertTrue(verify(self.data))

    def test_top_aligned(self):
        self.row['control_top'] = 0
        self.assertTrue(verify(self.data))

    def test_fixed_height(self):
        self.t['after'].update(height=50, next_top=66)
        self.assertTrue(verify(self.data))

    def test_clipped(self):
        self.t['after']['clearance'] = -4
        self.assertTrue(verify(self.data))

    def test_stale_restore(self):
        self.t['restored']['height'] = 98
        self.assertTrue(verify(self.data))

    def test_missing_theme(self):
        self.data['probes'].append('dark')
        self.assertTrue(verify(self.data))
