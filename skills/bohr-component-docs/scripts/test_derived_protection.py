"""Synthetic behavior cases: calculated layout is not a blanket geometry exemption."""
import copy
import unittest
import test_task_assurance as fixtures


class DerivedProtectionTests(unittest.TestCase):
    run_check = fixtures.AssuranceTests.run_check
    ref = fixtures.AssuranceTests.ref
    save_assurance = fixtures.AssuranceTests.save_assurance
    errors = fixtures.AssuranceTests.errors

    def setUp(self):
        fixtures.AssuranceTests.setUp(self)
        parent = {'type': 'FRAME', 'parent': None, 'children': ['glyph'], 'visible': False,
                  'width': 20, 'height': 20, 'paddingLeft': 4, 'paddingRight': 4,
                  'layoutMode': 'HORIZONTAL', 'primaryAxisAlignItems': 'CENTER'}
        glyph = {'type': 'TEXT', 'parent': 'kbd', 'visible': True, 'characters': '⌥',
                 'fontName': {'family': 'Synthetic', 'style': 'Regular'}, 'fontSize': 12,
                 'fills': [], 'boundVariables': {}, 'layoutPositioning': 'AUTO',
                 'x': 4, 'y': 0, 'width': 11, 'height': 20}
        self.before = {'nodes': [{'id': 'kbd', 'fields': parent}, {'id': 'glyph', 'fields': glyph}]}
        self.after = copy.deepcopy(self.before);self.after['nodes'][1]['fields']['x'] = 4.5
        self.contract['protection_scope'] = [{'id': x['id'], 'fields': list(x['fields'])} for x in self.before['nodes']]
        self.contract['derived_layout'] = [{'id': 'glyph', 'model': 'hidden-centered-x', 'fields': ['x'], 'layout_check': 'E'}]
        next(x for x in self.report['checks'] if x['id']=='E')['derived_targets'] = ['glyph']

    def test_proven_hidden_center_recalculation_passes(self):
        self.assertEqual([], self.errors())

    def test_visible_coordinate_drift_is_rejected(self):
        self.before['nodes'][0]['fields']['visible'] = self.after['nodes'][0]['fields']['visible'] = True
        self.assertTrue(self.errors())

    def test_arbitrary_hidden_x_is_rejected(self):
        self.after['nodes'][1]['fields']['x'] = 999
        self.assertTrue(self.errors())

    def test_changed_text_cannot_hide_behind_geometry_policy(self):
        self.after['nodes'][1]['fields']['characters'] = 'wrong'
        self.assertTrue(self.errors())

    def test_changed_style_is_rejected(self):
        self.after['nodes'][1]['fields']['fills'] = ['wrong']
        self.assertTrue(self.errors())

    def test_changed_reference_is_rejected(self):
        self.after['nodes'][1]['fields']['boundVariables'] = {'fontSize': 'wrong'}
        self.assertTrue(self.errors())

    def test_absolute_position_does_not_qualify(self):
        for snapshot in (self.before,self.after):snapshot['nodes'][1]['fields']['layoutPositioning']='ABSOLUTE'
        self.assertTrue(self.errors())

    def test_missing_parent_alignment_cannot_pass(self):
        for snapshot in (self.before,self.after):del snapshot['nodes'][0]['fields']['primaryAxisAlignItems']
        self.assertTrue(self.errors())

    def test_changed_parent_geometry_is_rejected(self):
        self.after['nodes'][0]['fields']['width']=40
        self.assertTrue(self.errors())

    def test_layout_check_cannot_be_removed(self):
        next(x for x in self.report['checks'] if x['id']=='E')['status']='未验证'
        self.assertTrue(self.errors())

    def test_unknown_model_is_rejected(self):
        self.contract['derived_layout'][0]['model']='ignore-all'
        self.assertTrue(self.errors())

    def test_duplicate_policy_is_rejected(self):
        self.contract['derived_layout'].append(copy.deepcopy(self.contract['derived_layout'][0]))
        self.assertTrue(self.errors())

    def test_reparenting_is_rejected(self):
        self.after['nodes'][1]['fields']['parent']='elsewhere'
        self.assertTrue(self.errors())

    def text_case(self):
        text={'type':'TEXT','parent':'kbd','visible':True,'characters':'组件','fontName':{'family':'Synthetic','style':'Regular'},
              'fontSize':12,'lineHeight':16,'letterSpacing':5,'fills':[],'boundVariables':{},'explicitVariableModes':{},
              'textAutoResize':'WIDTH_AND_HEIGHT','x':4,'y':0,'width':19,'height':16,
              'measurementContext':{'fontsReady':True,'renderer':'synthetic','resolvedFonts':['Synthetic/Regular']}}
        self.before['nodes'][1]['fields']=copy.deepcopy(text);self.after['nodes'][1]['fields']=copy.deepcopy(text)
        self.after['nodes'][1]['fields']['width']=25
        for snap in (self.before,self.after):snap['nodes'][0]['fields']['width']=200
        self.contract['protection_scope']=[{'id':x['id'],'fields':list(x['fields'])} for x in self.before['nodes']]
        self.contract['derived_layout']=[{'id':'glyph','model':'intrinsic-text-size','fields':['width'],'layout_check':'E'}]
        measurements={'target':'glyph','revision':'r1','samples':[]}
        for phase,snap in [('before',self.before),('after',self.after)]:
            source=snap['nodes'][1]['fields']
            for i in range(2):
                measurements['samples'].append({'phase':phase,'probe':'test-file/'+phase+str(i),
                    'inputs':{k:copy.deepcopy(v) for k,v in source.items() if k not in ('width','height')},
                    'probe_inputs':{k:copy.deepcopy(v) for k,v in source.items() if k not in ('width','height','parent','x','y','visible','layoutPositioning')},
                    'width':source['width'],'height':source['height']})
        self.assurance['derived_evidence']=[{'id':'glyph','measurement':self.ref('measurements.json',measurements)}]
        return measurements

    def test_independently_measured_auto_text_size_passes(self):
        self.text_case();self.assertEqual([],self.errors())

    def test_auto_size_without_measurements_is_rejected(self):
        self.text_case();self.assurance.pop('derived_evidence');self.assertTrue(self.errors())

    def test_wrong_measured_size_is_rejected(self):
        m=self.text_case();m['samples'][-1]['width']=100
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_stale_measurement_is_rejected(self):
        m=self.text_case();m['revision']='old';self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_fixed_text_width_cannot_use_intrinsic_model(self):
        self.text_case()
        for snap in (self.before,self.after):snap['nodes'][1]['fields']['textAutoResize']='NONE'
        self.assertTrue(self.errors())

    def test_changed_font_context_is_rejected(self):
        self.text_case();self.after['nodes'][1]['fields']['measurementContext']['resolvedFonts']=['other']
        self.assertTrue(self.errors())

    def test_reusing_one_probe_four_times_is_rejected(self):
        m=self.text_case()
        for s in m['samples']:s['probe']='same'
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_second_visible_layout_child_invalidates_center_formula(self):
        for snap in (self.before,self.after):
            snap['nodes'][0]['fields']['children'].append('icon')
            snap['nodes'].append({'id':'icon','fields':{'type':'INSTANCE','visible':True,'layoutPositioning':'AUTO','parent':'kbd'}})
        self.contract['protection_scope']=[{'id':x['id'],'fields':list(x['fields'])} for x in self.before['nodes']]
        self.assertTrue(self.errors())

    def test_unknown_ancestor_cannot_prove_hidden_state(self):
        for snap in (self.before,self.after):snap['nodes'][0]['fields']['parent']='unread-ancestor'
        self.assertTrue(self.errors())

    def test_visible_auto_text_overflow_cannot_be_excused_by_measurement(self):
        self.text_case()
        for snap in (self.before,self.after):snap['nodes'][0]['fields']['width']=20
        self.assertTrue(self.errors())

    def test_visibility_change_is_rejected(self):
        self.after['nodes'][0]['fields']['visible']=True
        self.assertTrue(self.errors())

    def test_cycles_are_rejected(self):
        for snap in (self.before,self.after):snap['nodes'][0]['fields']['parent']='glyph'
        self.assertTrue(self.errors())

    def test_non_finite_or_boolean_coordinates_are_rejected(self):
        for value in [float('nan'),float('inf'),True]:
            with self.subTest(value=value):
                self.after['nodes'][1]['fields']['x']=value
                self.assertTrue(self.errors())

    def test_policy_cannot_add_arbitrary_allowed_values(self):
        self.contract['derived_layout'][0]['allowed_values']=[4,4.5,999]
        self.assertTrue(self.errors())

    def test_measurement_input_mismatch_is_rejected(self):
        m=self.text_case();m['samples'][0]['inputs']['characters']='wrong'
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_accepted_geometry_difference_remains_in_output(self):
        self.save_assurance();result=self.run_check()
        self.assertEqual([{'id':'glyph','field':'x','before':4,'after':4.5}],result.get('protection_analysis',{}).get('derived_changes'))

    def test_measured_copy_font_mismatch_cannot_use_matching_source_description(self):
        m=self.text_case();m['samples'][0]['probe_inputs']['fontName']={'family':'Wrong','style':'Regular'}
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_intrinsic_target_must_belong_to_its_recorded_parent(self):
        self.text_case()
        for snap in (self.before,self.after):snap['nodes'][0]['fields']['children']=[]
        self.assertTrue(self.errors())

    def test_derived_policy_cannot_disable_protection_check(self):
        next(x for x in self.contract['checks'] if x['id']=='P').update(applicable=False,reason='synthetic exemption')
        next(x for x in self.report['checks'] if x['id']=='P')['status']='不适用'
        self.assertTrue(any('派生布局策略要求P适用' in x for x in self.errors()))

    def test_missing_font_name_is_not_complete_measurement_input(self):
        for snap in (self.before,self.after):snap['nodes'][1]['fields']['fontName']=None
        self.assertTrue(self.errors())

    def test_null_resolved_fonts_do_not_prove_ready_environment(self):
        m=self.text_case()
        for snap in (self.before,self.after):snap['nodes'][1]['fields']['measurementContext']['resolvedFonts']=[None]
        for sample in m['samples']:
            sample['inputs']['measurementContext']['resolvedFonts']=[None]
            sample['probe_inputs']['measurementContext']['resolvedFonts']=[None]
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())

    def test_null_metrics_cannot_count_as_read_measurement_inputs(self):
        m=self.text_case()
        for snap in (self.before,self.after):snap['nodes'][1]['fields']['lineHeight']=None
        for sample in m['samples']:
            sample['inputs']['lineHeight']=None;sample['probe_inputs']['lineHeight']=None
        self.assurance['derived_evidence'][0]['measurement']=self.ref('measurements.json',m)
        self.assertTrue(self.errors())
