"""Narrow record models for derived geometry; never authenticate renderer or evidence truth."""
import math


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def metric(value, auto=False):
    if number(value):
        return not auto or value > 0
    if not isinstance(value, dict):
        return False
    if auto and value.get('unit') == 'AUTO':
        return True
    return value.get('unit') in ('PIXELS', 'PERCENT') and number(value.get('value')) and (not auto or value['value'] > 0)


def evaluate(contract, report, maps, load):
    """Return proven (node, field) pairs and errors. Every other field stays strict."""
    policies = contract.get('derived_layout', [])
    if not isinstance(policies, list):
        return set(), ['派生布局策略必须为列表']
    checks = {x['id']: x for x in contract['checks']}
    results = {x['id']: x for x in report['checks']}
    evidence = report.get('assurance', {}).get('derived_evidence', [])
    if not isinstance(evidence, list):
        return set(), ['派生测量证据必须为列表']
    evidence_by_id = {}
    errors, accepted, seen = [], set(), set()
    for e in evidence:
        if not isinstance(e, dict) or not isinstance(e.get('id'), str) or e['id'] in evidence_by_id:
            errors.append('无效或重复派生测量证据'); continue
        evidence_by_id[e['id']] = e
    for policy in policies:
        ident = policy.get('id') if isinstance(policy, dict) else None
        label = ident if isinstance(ident, str) else '?'
        try:
            if not isinstance(ident, str) or ident in seen:
                raise ValueError('无效或重复策略')
            seen.add(ident)
            if any(ident not in m for m in maps):
                raise ValueError('目标不在完整保护快照中')
            fields = policy.get('fields')
            model = policy.get('model')
            allowed = {'hidden-centered-x': {'x'}, 'intrinsic-text-size': {'width', 'height'}}
            if model not in allowed or not isinstance(fields, list) or not fields or any(not isinstance(f,str) for f in fields) or len(set(fields)) != len(fields) or not set(fields) <= allowed[model]:
                raise ValueError('未知模型或越界字段')
            # No explicit allowlist, tolerance, ignored field or caller-supplied range.
            if set(policy) != {'id', 'model', 'fields', 'layout_check'}:
                raise ValueError('策略含未支持参数')
            declared = next((x.get('fields', []) for x in contract.get('protection_scope', []) if isinstance(x,dict) and x.get('id')==ident), [])
            a,b = (m[ident] for m in maps)
            if not set(fields) <= set(declared) or any(f not in a or f not in b for f in fields):
                raise ValueError('派生字段未锁定或未读全')
            if a.get('type') != 'TEXT' or b.get('type') != 'TEXT':
                raise ValueError('仅支持真实文字节点')
            if {k:v for k,v in a.items() if k not in fields} != {k:v for k,v in b.items() if k not in fields}:
                raise ValueError('文字、样式、引用、环境或其他字段变化')
            required = {'characters','fontName','fontSize','fills','boundVariables','parent','visible','x','y','width','height'}
            if any(not required <= set(n) or not isinstance(n['characters'],str) or type(n['visible']) is not bool or not all(number(n[k]) for k in ('x','y','width','height')) or n['width']<=0 or n['height']<=0 for n in (a,b)):
                raise ValueError('缺文字/字体/绑定/可见性或几何输入')
            for n in (a,b):
                font=n.get('fontName')
                if not isinstance(font,dict) or any(not isinstance(font.get(k),str) or not font[k].strip() for k in ('family','style')) or not number(n['fontSize']) or n['fontSize']<=0 or not isinstance(n['fills'],list) or not isinstance(n['boundVariables'],dict):
                    raise ValueError('字体、字号、Paint或绑定未完整读取')
            key=policy['layout_check'];c=checks.get(key,{});r=results.get(key,{})
            if c.get('group')!='E' or c.get('applicable') is not True or r.get('status')!='已通过' or r.get('checked_revision')!=report.get('revision') or ident not in r.get('derived_targets',[]):
                raise ValueError('缺当前版本对应目标的E布局复验')
            if model == 'hidden-centered-x':
                for m,n in zip(maps,(a,b)):
                    parent=m.get(n['parent'])
                    if not parent or parent!=maps[0].get(a['parent']) or n.get('layoutPositioning')!='AUTO':
                        raise ValueError('父容器缺失/变化或不是自动布局位置')
                    if parent.get('layoutMode')!='HORIZONTAL' or parent.get('primaryAxisAlignItems')!='CENTER' or ident not in parent.get('children',[]):
                        raise ValueError('父链或居中模式缺证据')
                    if not all(number(parent.get(k)) for k in ('width','paddingLeft','paddingRight')) or parent['width']<n['width'] or parent['paddingLeft']!=parent['paddingRight'] or parent['paddingLeft']<0:
                        raise ValueError('无效或非对称父几何')
                    children=parent.get('children', [])
                    if not isinstance(children,list) or len(children)!=len(set(children)):
                        raise ValueError('父容器子项记录无效')
                    active=[]
                    for child in children:
                        sibling=m.get(child)
                        if not sibling or sibling.get('parent')!=n['parent'] or type(sibling.get('visible')) is not bool:
                            raise ValueError('子项可见性或父链未读全')
                        if sibling['visible']:
                            if sibling.get('layoutPositioning') not in ('AUTO','ABSOLUTE'):
                                raise ValueError('子项布局参与状态未读全')
                            if sibling['layoutPositioning']=='AUTO':active.append(child)
                    if active!=[ident]:raise ValueError('居中公式仅适用于唯一可见布局子项')
                    hidden=False;current=ident;visited=set()
                    while current in m:
                        if current in visited:raise ValueError('父链循环')
                        visited.add(current);node=m[current]
                        if current!=ident and node!=maps[0].get(current):raise ValueError('祖先字段发生变化')
                        if node.get('type')=='PAGE':current=None;break
                        if type(node.get('visible')) is not bool:raise ValueError('可见性未读全')
                        hidden=hidden or node['visible'] is False
                        current=node.get('parent')
                    if current is not None:raise ValueError('祖先链未完整读取至根或PAGE')
                    if not hidden:raise ValueError('没有受保护的隐藏状态证据')
                    center=(parent['width']-n['width'])/2
                    if center<parent['paddingLeft'] or n['x'] not in (parent['paddingLeft'],center):
                        raise ValueError('坐标不符合源内边距或居中公式')
            else:
                for n in (a,b):
                    if not metric(n.get('lineHeight'),auto=True) or not metric(n.get('letterSpacing')):
                        raise ValueError('行高或字距未完整读取')
                    ctx=n.get('measurementContext')
                    if n.get('textAutoResize')!='WIDTH_AND_HEIGHT' or not isinstance(ctx,dict) or ctx.get('fontsReady') is not True or not ctx.get('renderer') or not isinstance(ctx.get('resolvedFonts'),list) or not ctx['resolvedFonts'] or any(not isinstance(f,str) or not f.strip() for f in ctx['resolvedFonts']) or not isinstance(ctx.get('renderer'),str) or not ctx['renderer'].strip() or not isinstance(n.get('explicitVariableModes'),dict) or 'explicitVariableModes' not in n or 'lineHeight' not in n or 'letterSpacing' not in n:
                        raise ValueError('缺自动尺寸、已就绪字体、模式或测量环境')
                for m,n in zip(maps,(a,b)):
                    parent=m.get(n['parent'])
                    if not parent or parent!=maps[0].get(a['parent']) or ident not in parent.get('children',[]):raise ValueError('自动尺寸父容器缺失、变化或父链不一致')
                    for dimension,position in (('width','x'),('height','y')):
                        if dimension in fields and (not number(parent.get(dimension)) or n[position]<0 or n[position]+n[dimension]>parent[dimension]):
                            raise ValueError('自动尺寸越过父容器边界')
                measure=load(evidence_by_id.get(ident,{}).get('measurement'))
                if not isinstance(measure,dict) or measure.get('target')!=ident or measure.get('revision')!=report.get('revision'):
                    raise ValueError('缺当前目标版本的独立测量')
                samples=measure.get('samples');probes=set()
                if not isinstance(samples,list):raise ValueError('测量样本无效')
                for phase,n in (('before',a),('after',b)):
                    rows=[s for s in samples if isinstance(s,dict) and s.get('phase')==phase]
                    if len(rows)!=2:raise ValueError('每阶段须有两个独立副本测量')
                    for s in rows:
                        probe=s.get('probe')
                        if not isinstance(probe,str) or not probe.strip() or probe in probes or probe in maps[0] or probe in maps[1]:
                            raise ValueError('测量必须为不同的非保护副本')
                        probes.add(probe)
                        probe_inputs={k:v for k,v in n.items() if k not in ('width','height','parent','x','y','visible','layoutPositioning')}
                        if s.get('probe_inputs')!=probe_inputs:raise ValueError('实际测量副本的文字/字体/绑定输入不匹配')
                        if s.get('inputs')!={k:v for k,v in n.items() if k not in ('width','height')} or not all(number(s.get(f)) and s[f]==n[f] for f in ('width','height')):
                            raise ValueError('独立测量与完整输入或实际尺寸不同')
                if len(samples)!=4:raise ValueError('有未知测量阶段或多余样本')
            accepted.update((ident,f) for f in fields)
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(label+': '+str(exc))
    if set(evidence_by_id)-seen:errors.append('测量引用未登记的派生目标')
    return accepted,errors
