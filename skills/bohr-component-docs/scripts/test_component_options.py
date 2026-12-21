import unittest
from component_options import select


class OptionsTest(unittest.TestCase):
    def setUp(self):
        self.data = dict(schema_version=1, source={'component_set':'s'},
                         properties={k:dict(type='VARIANT', variantOptions=v) for k,v in
                                     [('Variant',['Default','Line']),('Orientation',['Default','Vertical'])]},
                         coverage=dict(actual=3, expected=4,
                                       missing=[dict(Variant='Line',Orientation='Vertical')]),
                         dimensions=[dict(id=str(i),axes=dict(Variant=v,Orientation=o))
                                     for i,(v,o) in enumerate([('Default','Default'),('Line','Default'),
                                                               ('Default','Vertical')])])

    def test_not_a_cartesian_product(self):
        result = select(self.data, dict(Variant='Line',Orientation='Vertical'))
        self.assertEqual(result['result'], 'absent')
        self.assertEqual(result['matches'], [])
        self.assertEqual(result['alternatives']['Orientation'], ['Default'])

    def test_partial_keeps_options(self):
        self.assertEqual(len(select(self.data, dict(Variant='Default'))['matches']), 2)
        self.assertEqual(select(self.data, dict(Variant='Line'))['result'], 'partial')
        self.assertEqual(select(self.data, dict(Variant='Line', Orientation='Default'))['matches'][0]['id'], '1')

    def test_unknown_field_or_value(self):
        for bad in [dict(State='Hover'),dict(Variant='line')]:
            self.assertRaises(ValueError,select,self.data,bad)

    def test_incomplete_snapshot(self):
        self.data['dimensions'].pop()
        self.assertRaises(ValueError,select,self.data,{})

    def test_conflicting_coverage(self):
        self.data['coverage']['missing'][0]['Variant']='Default'
        self.assertRaises(ValueError,select,self.data,{})

    def test_standalone(self):
        d=dict(schema_version=1, source=dict(kind='COMPONENT',component_set='a'),
               properties={'Items':{'type':'SLOT'}},dimensions=[dict(id='a',axes={})],
               coverage=dict(expected=1,actual=1,missing=[]))
        self.assertEqual(select(d,{})['result'],'exact')
        self.assertRaises(ValueError,select,d,dict(Items='a'))
