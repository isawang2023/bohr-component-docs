"""Validate saved field evidence and issue dispositions, never authenticate Figma truth."""
import hashlib
import json


def validate_assurance(contract, report, report_path, analysis=None):
    errors = []
    def fail(message):
        errors.append('assurance: ' + message)
    def load(ref):
        if not isinstance(ref, dict) or not all(ref.get(k) for k in ('path', 'sha256', 'locator')):
            fail('缺证据路径/摘要/定位'); return None
        path = report_path.parent / ref['path']
        try:
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != ref['sha256']:
                fail('证据摘要不匹配: ' + ref['path']); return None
            return json.loads(raw)
        except (OSError, ValueError, TypeError):
            fail('证据不可读取: ' + str(ref.get('path'))); return None
    a = report.get('assurance')
    if not isinstance(a, dict):
        return ['assurance: 缺当前任务安全记录']
    if a.get('checked_revision') != report.get('revision'):
        fail('安全记录版本过期')
    checks = {x['id']: x for x in contract['checks']}
    results = {x['id']: x for x in report['checks']}
    protection = any(x.get('group') == 'P' and x.get('applicable') is True for x in checks.values())
    if not protection and contract.get("derived_layout"):
        fail("派生布局策略要求P适用，不能用不适用隐藏保护检查")
    if protection:
        scope = contract.get('protection_scope')
        if not isinstance(scope, list) or not scope:
            fail('缺保护对象及字段覆盖清单'); scope = []
        before, after = load(a.get('before')), load(a.get('after'))
        maps = []
        for snapshot in (before, after):
            nodes = snapshot.get('nodes') if isinstance(snapshot, dict) else None
            if not isinstance(nodes, list) or not nodes:
                fail('保护证据须保存逐字段值，不接受仅摘要'); maps.append({}); continue
            by_id = {}
            for n in nodes:
                if not isinstance(n, dict) or not n.get('id') or not isinstance(n.get('fields'), dict):
                    fail('无效逐字段节点'); continue
                if n['id'] in by_id: fail('重复保护节点: ' + n['id'])
                by_id[n['id']] = n['fields']
            maps.append(by_id)
        from derived_layout import evaluate
        derived, derived_errors = evaluate(contract, report, maps, load)
        for error in derived_errors: fail("派生布局: " + error)
        if analysis is not None:
            analysis['derived_changes'] = [
                {'id': ident, 'field': field, 'before': maps[0][ident][field], 'after': maps[1][ident][field]}
                for ident, field in sorted(derived)
                if maps[0][ident][field] != maps[1][ident][field]]
            analysis['note'] = '受证派生变化仍保留原始前后值；不代表完全无变化或自动通过模板/视觉验收'
        declared = set()
        for item in scope:
            if not isinstance(item, dict) or not item.get('id') or not isinstance(item.get('fields'), list) or not item['fields']:
                fail('无效保护字段覆盖'); continue
            ident = item['id']
            if ident in declared: fail('重复保护范围: ' + ident)
            declared.add(ident)
            for field in item['fields']:
                if not isinstance(field, str) or not field:
                    fail('无效保护字段名'); continue
                if any(field not in m.get(ident, {}) for m in maps):
                    fail('保护字段覆盖不全: ' + ident + '.' + field)
                elif maps[0][ident][field] != maps[1][ident][field] and (ident,field) not in derived:
                    fail('保护差异未通过: ' + ident + '.' + field)
        if any(set(m) != declared for m in maps):
            fail('保护节点覆盖与锁定清单不同')
        for ident in declared:
            if ident in maps[0] and ident in maps[1] and any(maps[0][ident].get(k) != maps[1][ident].get(k) or (k in maps[0][ident]) != (k in maps[1][ident]) for k in (maps[0][ident].keys() | maps[1][ident].keys()) if (ident,k) not in derived):
                # Extra saved fields also count: a caller cannot hide a change by omitting its field name.
                fail('保护节点实际字段有差异: ' + ident)
    ledger = load(a.get('ledger'))
    source = load(a.get('ledger_source'))
    if source is not None and ledger is not None and source != ledger:
        fail('台账快照与当前台账不同，需合并新反馈后复查')
    issues = ledger.get('issues') if isinstance(ledger, dict) else None
    if not isinstance(issues, list):
        fail('缺统一问题台账 issues 列表'); return errors
    dispositions = a.get('dispositions')
    if not isinstance(dispositions, list):
        fail('缺历史问题处置清单'); return errors
    ds = {}
    for d in dispositions:
        if not isinstance(d, dict) or not d.get('id') or d['id'] in ds:
            fail('无效或重复问题处置'); continue
        ds[d['id']] = d
    seen = set()
    for issue in issues:
        if not isinstance(issue, dict) or not issue.get('id') or issue['id'] in seen:
            fail('无效或重复问题ID'); continue
        ident = issue['id']; seen.add(ident)
        if issue.get('source') not in ('mechanism', 'human') or not issue.get('summary') or not issue.get('prevention'):
            fail(ident + ': 缺问题来源、说明或防复发动作')
        events = issue.get('events')
        if not isinstance(events, list) or not events:
            fail(ident + ': 缺问题历史'); events = []
        for event in events:
            if not isinstance(event, dict): fail(ident + ': 无效历史事件'); continue
            if event.get('type') not in ('reported', 'fixed', 'verified', 'reopened') or not all(event.get(k) for k in ('actor', 'role', 'date', 'revision')):
                fail(ident + ': 缺事件类型/审核人/日期/版本')
            load(event.get('evidence'))
        d = ds.get(ident)
        if not d:
            fail(ident + ': 未登记本次历史问题处置'); continue
        if d.get('action') == 'outside-scope':
            if not d.get('reason'): fail(ident + ': 范围外缺依据')
            continue  # Preserve historical issue; this never closes it.
        if d.get('action') != 'regression' or d.get('checked_revision') != report.get('revision'):
            fail(ident + ': 未完成当前版本复查'); continue
        ids = d.get('checks')
        if not isinstance(ids, list) or not ids:
            fail(ident + ': 缺复查检查ID'); continue
        for key in ids:
            c, r = checks.get(key, {}), results.get(key, {})
            if not c.get('applicable') or r.get('status') != '已通过' or r.get('checked_revision') != report.get('revision'):
                fail(ident + ': 复查未通过或过期: ' + str(key))
        if issue.get('source') == 'human':
            last = events[-1] if events and isinstance(events[-1], dict) else {}
            boundary = max((i for i, e in enumerate(events) if isinstance(e, dict) and e.get('type') in ('reported', 'reopened')), default=-1)
            fixed = [e for e in events[boundary + 1:-1] if isinstance(e, dict) and e.get('type') == 'fixed']
            if last.get('type') != 'verified' or last.get('role') != 'human' or not fixed or last.get('revision') != fixed[-1].get('revision'):
                fail(ident + ': 人工复核未完成或版本不匹配')
            elif last.get('revision') != report.get('revision'):
                reuse = d.get('human_review_reuse')
                if not isinstance(reuse, dict) or reuse.get('from_revision') != last.get('revision') or reuse.get('to_revision') != report.get('revision') or not reuse.get('target') or not reuse.get('reason') or not isinstance(reuse.get('fields'), list) or not reuse['fields']:
                    fail(ident + ': 人工结论复用缺影响分析、对象/字段或版本')
                else:
                    load(reuse.get('evidence'))
    if set(ds) - seen: fail('处置引用未知问题ID')
    return errors
