import unittest

from document_review import review, compare_asset


class DocumentReviewTests(unittest.TestCase):
    def setUp(self):
        self.page = dict(file_key='f', page='p', read_date='2026-12-22',
                         roots={k:dict(id=k, x=i*100, width=90, visible=True,
                                       status='located') for i,k in enumerate(
                             ['rules', 'examples', 'components', 'source'])},
                         sections=[dict(id='s1', y=1, topics=['selection','combinations']),
                                   dict(id='s2', y=3, topics=['properties','dimensions']),
                                   dict(id='s3', y=5, topics=['constraints','cases'])])
        self.asset = dict(schema_version=1, source=dict(file_key='f',page='p',
            component_set='m', key='key',name='M',kind='COMPONENT_SET'),
            dimensions=[dict(id='v',axes={'Type':'a'},row_px=[10,20])],
            properties={'Type':dict(type='VARIANT',variantOptions=['a'],defaultValue='a')},
            coverage=dict(expected=1,actual=1,missing=[]))
        self.live = dict(file_key='f',sourcePage='p',id='m',key='key',name='M',
                         props=[['Type','VARIANT','a',['a']]],rows=[['v',{'Type':'a'},10,20]])

    def test_combined_sections_not_six_required_frames(self):
        r=review([self.page])[0]
        self.assertEqual(r['layout'],'ordered')
        self.assertEqual(r['unlocated_topics'],[])
        self.assertNotIn('accepted',r)

    def test_ambiguous_matrix_and_hidden_example_are_not_complete(self):
        self.page['roots']['components']['status']='candidate'
        self.page['roots']['examples']['visible']=False
        r=review([self.page])[0]
        self.assertEqual(r['layout'],'unverified')
        self.assertEqual(set(r['unresolved']),{'components','examples'})

    def test_same_root_and_repeated_page(self):
        self.page['roots']['components']['id']='examples'
        self.assertEqual(review([self.page])[0]['layout'],'shared-root')
        with self.assertRaises(ValueError): review([self.page,self.page])

    def test_order_and_topic_gap(self):
        self.page['roots']['rules']['x']=12
        self.page['sections'][0]['y']=8
        self.page['sections'].pop()
        r=review([self.page])[0]
        self.assertEqual(r['layout'],'order-or-overlap')
        self.assertTrue(r['review_order'])
        self.assertEqual(r['unlocated_topics'],['constraints','cases'])

    def test_missing_source_and_no_sections(self):
        self.page['roots'].pop('source')
        self.page['sections']=[]
        self.assertEqual(review([self.page])[0]['layout'],'unverified')
        self.assertEqual(len(review([self.page])[0]['unlocated_topics']),6)

    def test_actual_not_cartesian(self):
        self.assertEqual(compare_asset(self.asset,self.live),[])
        self.live['rows'][0][1]={'Type':'b'}
        self.live['rows'][0][2]=12
        self.live['props'][0][2]='b'
        self.assertEqual(set(compare_asset(self.asset,self.live)),{'axes:v','size:v','property:Type'})

    def test_wrong_identity_and_incomplete_data(self):
        for k in ('file_key','sourcePage','key','id'):
            with self.assertRaises(ValueError):compare_asset(self.asset,dict(self.live,**{k:'other'}))
        with self.assertRaises(ValueError): compare_asset(self.asset,dict(self.live,rows=[]))
        with self.assertRaises(ValueError): compare_asset(self.asset,dict(self.live,rows=self.live['rows']*2))
        self.asset['coverage']['missing']=['v']
        with self.assertRaises(ValueError): compare_asset(self.asset,self.live)

    def test_same_count_replaced_id(self):
        self.live['rows'][0][0]='z'
        self.assertEqual(set(compare_asset(self.asset,self.live)),{'removed:v','added:z'})

    def test_declared_but_absent_state_is_not_missing_evidence(self):
        self.asset['coverage'].update(expected=2, missing=[{'Type':'b'}])
        self.asset['properties']['Type']['variantOptions'].append('b')
        self.live['props'][0][-1].append('b')
        self.assertEqual(compare_asset(self.asset,self.live),[])
        self.live['rows'].append(['new',{'Type':'b'},10,20])
        self.assertEqual(compare_asset(self.asset,self.live),['added:new'])

    def test_no_section_credit_from_unlocated_rules(self):
        self.page['roots']['rules']['visible']=False
        self.assertEqual(len(review([self.page])[0]['unlocated_topics']),6)

    def test_missing_live_default_and_repeated_axis_combination(self):
        with self.assertRaises(ValueError):
            compare_asset(self.asset,dict(self.live, props=[['Type','VARIANT']]))
        with self.assertRaises(ValueError):
            compare_asset(self.asset,dict(self.live, rows=self.live['rows']+[['v2',{'Type':'a'},1,1]]))

    def test_single_component(self):
        self.asset['source']['kind']='COMPONENT'
        self.asset['dimensions']=[dict(id='m',axes={},row_px=[10,20])]
        self.asset['properties']={}
        self.live.update(rows=[['m',None,10,20]],props=[])
        self.assertEqual(compare_asset(self.asset,self.live),[])
