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

    def test_whole_line(self):
        v = self.raw['variants'][0]
        del v['control']
        v.update(measurement='whole', outer=[224, 0])
        self.assertRaises(ValueError, build, self.raw, self.notes)
        v['line'] = dict(id='child', type='LINE', visible=True, stroke_px=1, render_px=[224, 1])
        row = build(self.raw, self.notes)['dimensions'][0]
        self.assertEqual(row['row_px'], [224, 0])
        self.assertEqual(row['line']['stroke_px'], 1)
        v['outer'] = [1e-15, 20]
        v['line']['render_px'] = [1, 20]
        self.assertEqual(build(self.raw, self.notes)['dimensions'][0]['row_px'], [0, 20])
        for invalid in ({'visible': False}, {'stroke_px': 0}, {'type': 'FRAME'},
                        {'render_px': [0, 20]}, {'id': 'v'}):
            valid = v['line']
            v['line'] = dict(valid, **invalid)
            self.assertRaises(ValueError, build, self.raw, self.notes)
            v['line'] = valid
        for pair in ([0, 0], [-1, 20], [12, 20]):
            v['outer'] = pair
            self.assertRaises(ValueError, build, self.raw, self.notes)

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

    def ref_batch(self):
        self.raw['key'] = 'published'
        self.raw['variants'][0]['key'] = 'off'
        root = self.raw['refs'].pop()
        root.update(scanned=1, unresolved=[])
        root['matches'][0].update(main='remote-v', mainKey='off', setId='remote-s',
                                  setKey='published', remote=True)
        return dict(fileKey='f', page='elsewhere', setId='s', refs=[root])

    def test_preserve_remote_reference(self):
        batch = self.ref_batch()
        self.notes['cases'] = [dict(platform='Desktop', node='i', root='g', source='r',
                                    date='2026-12-18', status='pending')]
        data = build(self.raw, self.notes, [batch])
        m = data['cases'][0]['instances'][0]
        self.assertEqual((m['main'], m['local_variant']), ('remote-v', 'v'))
        self.assertEqual(data['cases'][0]['status'], 'pending')
        self.assertEqual(data['combinations'][0]['instances'][0]['mainKey'], 'off')

    def test_wrong_key_or_local_copy(self):
        batch = self.ref_batch()
        m = batch['refs'][0]['matches'][0]
        for name, value in [('mainKey','other'), ('setKey','other'), ('remote',False),
                            ('main','v')]:
            with self.subTest(field=name):
                old = m[name]
                m[name] = value
                self.assertRaises(ValueError, build, self.raw, self.notes, [batch])
                m[name] = old

    def test_reject_repeated_roots_or_unresolved(self):
        batch = self.ref_batch()
        self.assertRaises(ValueError, build, self.raw, self.notes, [batch, batch])
        batch['refs'][0]['unresolved'] = ['broken']
        self.assertRaises(ValueError, build, self.raw, self.notes, [batch])

    def test_reject_wrong_batch(self):
        batch = self.ref_batch()
        for field in ['fileKey', 'setId']:
            self.assertRaises(ValueError, build, self.raw, self.notes, [dict(batch, **{field:'wrong'})])

    def test_chain_must_start_with_instance(self):
        self.raw['refs'][0]['matches'][0]['chain'][0][2] = 'FRAME'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_duplicate_variant_key(self):
        self.raw['def']['A']['variantOptions'].append('On')
        self.raw['variants'][0]['key'] = 'copy'
        self.raw['variants'].append(dict(self.raw['variants'][0], id='v2', axes={'A':'On'}))
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_changes_report(self):
        from component_snapshot import compare
        before = build(self.raw, self.notes)
        self.notes['read_date'] = '2026-12-19'
        self.assertEqual(compare(before, build(self.raw, self.notes)), [])
        self.raw['variants'][0]['outer'][0] += 4
        changes = compare(before, build(self.raw, self.notes))
        self.assertEqual([c['field'] for c in changes], ['dimensions/v/row_px'])
        self.assertEqual(changes[0]['before'], [100, 24])

    def test_do_not_compare_unrelated_components(self):
        from component_snapshot import compare
        before = build(self.raw, self.notes)
        other = dict(before, source=dict(before['source'], file_key='other'))
        self.assertRaises(ValueError, compare, before, other)

    def test_facts_without_rules_need_a_reason(self):
        self.notes['selection'] = []
        self.assertRaises(ValueError, build, self.raw, self.notes)
        self.notes['gaps'] = {'selection': 'No sourced selection rule.'}
        result = build(self.raw, self.notes)
        self.assertEqual(result['selection'], [])
        self.assertIn('selection', result['gaps'])

    def test_confirmation_needs_provenance(self):
        rule = self.notes['selection'][0]
        rule['status'] = 'confirmed'
        self.assertRaises(ValueError, build, self.raw, self.notes)
        rule['confirmation'] = dict(actor='designer', date='2026-12-18',
                                    scope='single rule', locator='review entry 1')
        self.assertEqual(build(self.raw, self.notes)['selection'][0]['status'], 'confirmed')
        rule['status'] = 'pending'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_hidden_is_not_visible_evidence(self):
        self.raw['refs'][0]['matches'][0]['hidden'] = ['i']
        self.notes['cases'] = [dict(platform='Desktop', node='i', root='g', source='r',
                                    date='2026-12-18', status='observed')]
        self.assertRaises(ValueError, build, self.raw, self.notes)
        self.notes['cases'][0]['status'] = 'pending'
        self.assertEqual(build(self.raw, self.notes)['cases'][0]['instances'][0]['hidden'], ['i'])

    def test_legacy_rule_without_status_is_not_confirmed(self):
        self.assertEqual(build(self.raw, self.notes)['selection'][0]['status'], 'pending')

    def test_observed_case_requires_action(self):
        self.raw['refs'][0]['matches'][0]['hidden'] = []
        case = dict(platform='Desktop', node='i', root='g', source='r',
                    date='2026-12-18', status='observed')
        self.notes['cases'] = [case]
        self.assertRaises(ValueError, build, self.raw, self.notes)
        case.update(entry='dialog', action='click', outcome='checked')
        self.assertEqual(build(self.raw, self.notes)['cases'][0]['status'], 'observed')

    def test_incomplete_batch(self):
        for key in ['scanned', 'unresolved']:
            self.setUp()
            batch = self.ref_batch()
            del batch['refs'][0][key]
            self.assertRaises(ValueError, build, self.raw, self.notes, [batch])

    def test_slot_keeps_undeclared_default(self):
        self.raw['def']['Items'] = {'type':'SLOT', 'preferredValues':[]}
        result = build(self.raw, self.notes)
        self.assertNotIn('defaultValue', result['properties']['Items'])
        self.raw['def']['Items']['preferredValues'] = 'anything'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_standalone_has_no_fictitious_variant_axis(self):
        self.raw.update(kind='COMPONENT', variants=[dict(id='s', axes={}, outer=[50,30],
                                                        measurement='whole')], refs=[])
        self.raw['def'] = {}
        self.notes['combinations'] = []
        row = build(self.raw, self.notes)['dimensions'][0]
        self.assertIsNone(row['control_px'])
        self.assertEqual(row['row_px'], [50,30])
        self.raw['variants'][0]['id'] = 'not-s'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_whole_cannot_hide_an_existing_control(self):
        self.raw['variants'][0]['measurement'] = 'whole'
        self.assertRaises(ValueError, build, self.raw, self.notes)

    def test_reference_needs_match_before_case_root(self):
        self.notes['cases'] = [dict(platform='Desktop', node='g', root='g', source='r',
                                    date='2026-12-18', status='pending')]
        self.raw['refs'][0]['matches'][0]['chain'][0][0]='wrong'
        self.assertRaises(ValueError, build, self.raw, self.notes)
