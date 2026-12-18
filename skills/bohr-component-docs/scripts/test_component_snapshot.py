import unittest
from component_snapshot import build


class Snapshot(unittest.TestCase):
    def setUp(self):
        self.raw = dict(fileKey='f', page='p', name='Toggle', id='s',
                        variants=[dict(id='v', axes={'A': 'Off'}, outer=[100, 24],
                                       control=dict(id='b', name='Track', size=[32, 18.4]))],
                        refs=[dict(id='g', matches=[dict(id='i', main='v',
                            chain=[['i','Toggle','INSTANCE'],['g','Group','FRAME']])])])
        self.raw['def'] = {'A': dict(type='VARIANT', defaultValue='Off', variantOptions=['Off'])}
        self.notes = dict(component_set='s', file_key='f', read_date='2026-12-18',
                          selection=[dict(text='select', source='r')],
                          constraints=[dict(text='rule', source='r')],
                          combinations=[dict(text='group', node='g')], cases=[])

    def test_complete(self):
        self.assertEqual(build(self.raw, self.notes)['dimensions'][0]['control_px'], [32, 18.4])

    def test_gap(self):
        self.raw['def']['A']['variantOptions'].append('On')
        self.assertRaises(ValueError, build, self.raw, self.notes)
        self.notes['gap_reason'] = 'Not designed'
        self.assertEqual(build(self.raw, self.notes)['coverage']['missing'], [{'A': 'On'}])

    def test_duplicate(self):
        self.raw['variants'].append(self.raw['variants'][0])
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_bad_default(self):
        self.raw['def']['A']['defaultValue'] = 'On'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_wrong_reference(self):
        self.raw['refs'][0]['matches'][0]['main'] = 'other'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_nonfinite(self):
        self.raw['variants'][0]['outer'][0] = float('nan')
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_unlocated_case(self):
        self.notes['cases'] = [dict(platform='Web', node='other', root='g', source='r',
                                    date='2026-12-18', status='pending')]
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_case_links(self):
        self.notes['cases'] = [dict(platform='Web', node='i', root='g', source='r',
                                    date='2026-12-18', status='pending')]
        self.assertEqual(build(self.raw, self.notes)['cases'][0]['instances'],
                         [dict(instance='i', main='v')])
        self.notes['combinations'] = []
        m = self.raw['refs'][0]['matches'][0]
        m['main'] = 'foreign'
        self.assertRaises(ValueError, build, self.raw, self.notes)
        m['main'] = 'v'
        m['chain'].pop()
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_instance_swap(self):
        self.raw['def']['Icon'] = dict(type='INSTANCE_SWAP', defaultValue='src')
        self.assertRaises(ValueError, build, self.raw, self.notes)
        self.raw['targets'] = dict(Icon=dict(id='src', type='COMPONENT', name='Source',
                                              remote=False, key='k'))
        self.assertEqual(build(self.raw, self.notes)['swap_targets']['Icon']['key'], 'k')

    def test_wrong_swap_source(self):
        self.raw['def']['Icon'] = dict(type='INSTANCE_SWAP', defaultValue='src')
        for nid, kind in [('src', 'FRAME'), ('other', 'COMPONENT')]:
            self.raw['targets'] = dict(Icon=dict(id=nid, type=kind, name='Source',
                                                  remote=False, key='k'))
            self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_mismatched_swap_binding(self):
        self.raw['def']['Icon'] = dict(type='INSTANCE_SWAP', defaultValue='src')
        self.raw['targets'] = dict(Icon=dict(id='src', type='COMPONENT', name='Source',
                                              remote=False, key='k'))
        self.raw['variants'][0]['binding'] = dict(mainComponent='Icon')
        self.raw['variants'][0]['control']['main'] = 'wrong'
        self.assertRaises(ValueError, build, self.raw, self.notes)
