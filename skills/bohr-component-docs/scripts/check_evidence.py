#!/usr/bin/env python3
"""Check evidence records, not the truth or completeness of design observations."""
import hashlib
import json
from pathlib import Path
import sys

GROUPS = {"P", "A", "B", "C", "D", "C1", "C2", "E"}
KINDS = {"raw-design", "raw-online"}
BOHRIUM_FILE = "SmWwL4eUrBlNQAG6nfWqll"
CHINESE_HEADER = "31899:1808"
CHINESE_FOOTER = "31899:1821"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def index(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("checks必须是非空列表")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip():
            raise ValueError("检查项缺少id")
        if row["id"] in result:
            raise ValueError("重复检查项: " + row["id"])
        result[row["id"]] = row
    return result


def validate(contract_path, report_path, require_assurance=True):
    """All normal closeouts check the fifth deliverable, even for a local edit."""
    result = _validate_records(contract_path, report_path, require_assurance)
    from check_json_delivery import check, read, require
    try:
        directory = contract_path.resolve().parent
        contract = read(contract_path)
        inventory = read(directory / 'inventory.json')
        delivery = check(directory / 'bundle', inventory)
        scope = contract['component_scope']
        require(scope['file_key'] == inventory['file_key'] and isinstance(scope['pages'], list)
                and scope['pages']
                and set(scope['pages']) == set(inventory['pages']), 'task scope mismatch')
        roots = contract.get('document_roots', {})
        for role in ('rules', 'examples'):
            if role in roots:
                node = roots[role]
                require(node['file_key'] == inventory['file_key'] and any(
                    row[role] == node['node_id'] for row in inventory['pages'].values()),
                    'task root mismatch: ' + role)
        result['json_delivery'] = dict(delivery, status='通过')
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError) as exc:
        result['json_delivery'] = {'status': '未通过', 'reason': str(exc)}
        result['errors'].append('第五项组件 JSON: ' + str(exc))
        result['record_check'] = '未通过'
    return result


def _validate_records(contract_path, report_path, require_assurance=True):
    """Internal evidence checks only. No delivery decision."""
    c = json.loads(contract_path.read_text())
    r = json.loads(report_path.read_text())
    if not isinstance(c, dict) or not isinstance(r, dict):
        raise ValueError("输入必须为对象")
    expected, results = index(c.get("checks")), index(r.get("checks"))
    errors = []
    protection_analysis = {}
    if require_assurance or c.get("assurance_version") is not None:
        from task_assurance import validate_assurance
        if c.get("assurance_version") != 1:
            errors.append("assurance: 缺当前assurance_version=1；旧记录不代表新流程完成")
        errors.extend(validate_assurance(c, r, report_path, protection_analysis))
    errors.extend(validate_online_execution(expected, results))
    errors.extend(validate_business_scenarios(c, expected))
    errors.extend(validate_task_contract(c, expected))
    errors.extend(validate_document_roots(c, expected, results))
    errors.extend(validate_header(c, expected, results, report_path))
    errors.extend(validate_footer(c, expected, results, report_path))
    if not c.get("scope"):
        errors.append("缺任务范围")
    refs = c.get("references", [])
    if not isinstance(refs, list) or any(not isinstance(x, dict) for x in refs):
        raise ValueError("references必须为对象列表")
    for role in ("visual", "capability", "online"):
        if not any(x.get("role") == role and (x.get("locator") or x.get("reason")) for x in refs):
            errors.append("缺参照或不适用理由: " + role)
    groups = {x.get("group") for x in expected.values()}
    if groups != GROUPS:
        errors.append("检查分组须覆盖P/A/B/C/D/C1/C2/E，不能省略无关组的理由")
    if not any(x.get("applicable") is True for x in expected.values()):
        errors.append("没有适用检查项")
    if r.get("contract_sha256") != digest(contract_path):
        errors.append("任务清单摘要不匹配")
    if not isinstance(r.get("revision"), str) or not r["revision"].strip():
        errors.append("缺最新产物revision")
    for key in sorted(results.keys() - expected.keys()):
        errors.append(key + ": 结果未在任务清单登记")
    for key, item in expected.items():
        row = results.get(key)
        if not row:
            errors.append(key + ": 缺检查结果")
            continue
        if type(item.get("applicable")) is not bool or not item.get("subject"):
            errors.append(key + ": 缺适用性或源对象")
        if item.get("applicable") is False:
            if not item.get("reason") or row.get("status") != "不适用":
                errors.append(key + ": 不适用缺理由或状态不一致")
            continue
        if row.get("status") != "已通过":
            errors.append(key + ": " + str(row.get("status", "缺状态")))
        if row.get("checked_revision") != r.get("revision"):
            errors.append(key + ": 验收版本过期")
        if not row.get("target") or "actual" not in row or "expected" not in item:
            errors.append(key + ": 缺源预期/目标/实际值")
        method = item.get("method")
        if method == "equal":
            if item.get("expected") != row.get("actual"):
                errors.append(key + ": 实际值与锁定预期不同")
        elif method == "review":
            if not row.get("decision"):
                errors.append(key + ": 缺人工对照结论")
        else:
            errors.append(key + ": 无效检查方法")
        kind = item.get("evidence_kind")
        if kind not in KINDS:
            errors.append(key + ": 无效证据类型")
        evidence = row.get("evidence", [])
        if not isinstance(evidence, list) or not evidence:
            errors.append(key + ": 缺原始证据")
            continue
        matched = False
        for e in evidence:
            if not isinstance(e, dict):
                errors.append(key + ": 无效证据条目")
                continue
            if e.get("kind") == kind:
                matched = True
            if not isinstance(e.get("path"), str) or not e["path"] or not e.get("locator"):
                errors.append(key + ": 缺证据路径/定位")
                continue
            path = report_path.parent / e["path"]
            if not path.is_file():
                errors.append(key + ": 证据文件不存在")
            elif e.get("sha256") != digest(path):
                errors.append(key + ": 证据文件摘要不匹配")
        if not matched:
            errors.append(key + ": 原始证据类型不匹配")
    return {"record_check": "未通过" if errors else "通过", "errors": errors,
            "checked_items": len(expected), "protection_analysis": protection_analysis, "component_acceptance": "需结合实际证据人工判定"}


def validate_task_contract(contract, checks):
    """Enforce declared scope; cannot authenticate the user's actual request."""
    modes = {"local", "design", "full"}
    errors = []
    mode = contract.get("task_mode")
    basis = contract.get("request_basis")
    if mode not in modes:
        errors.append("缺有效task_mode: local/design/full")
    if not isinstance(basis, dict) or basis.get("requested_mode") not in modes or any(
            not isinstance(basis.get(k), str) or not basis[k].strip() for k in ("text", "locator")):
        errors.append("缺用户原请求request_basis及requested_mode")
    elif basis["requested_mode"] != mode:
        change = contract.get("scope_change")
        if (not isinstance(change, dict) or change.get("from") != basis["requested_mode"]
                or change.get("to") != mode or any(not isinstance(change.get(k), str)
                or not change[k].strip() for k in ("text", "locator", "approved_by", "date"))):
            errors.append("变更档位缺可追溯用户scope_change")
    deliverables = contract.get("deliverables", [])
    if not isinstance(deliverables, list):
        return errors + ["deliverables必须为列表"]
    if mode in ("design", "full") and "component-documentation" not in deliverables:
        errors.append("设计文档/整组件档不得省略component-documentation")
    if mode == "full":
        if "business-cases" not in deliverables:
            errors.append("整组件档不得省略business-cases")
        for platform in ("Web", "Desktop"):
            rows = [c for c in checks.values() if c.get("group") == "D" and c.get("platform") == platform]
            if not rows or any(c.get("applicable") is not True for c in rows):
                errors.append("整组件档" + platform + "不得改为不适用")
        scenarios = contract.get("business_scenarios", [])
        platforms = {x.get("platform") for x in scenarios if isinstance(x, dict)} if isinstance(scenarios, list) else set()
        if not {"Web", "Desktop"}.issubset(platforms):
            errors.append("整组件档缺两端独立business_scenarios")
    return errors


def validate_document_roots(contract, checks, results):
    """Require three separately mapped roots; real ownership needs readback."""
    if 'component-documentation' not in contract.get('deliverables', []):
        return []
    roots = contract.get('document_roots')
    if not isinstance(roots, dict):
        return ['组件文档缺document_roots']
    errors, locations, used_checks = [], {}, set()
    for role, groups in (("assets", {"A", "C"}), ("rules", {"A", "B"}), ("examples", {"A", "B", "C"}), ("components", {"A", "C"})):
        root = roots.get(role)
        if not isinstance(root, dict):
            errors.append(role + ': 缺独立交付定位')
            continue
        if any(not isinstance(root.get(k), str) or not root[k].strip() for k in ('file_key', 'node_id')):
            errors.append(role + ': 缺file_key/node_id')
        else:
            locations[role] = (root['file_key'], root['node_id'])
        ids = root.get('checks')
        if (not isinstance(ids, list) or not ids or any(not isinstance(k, str) or k not in checks
                or checks[k].get('applicable') is not True for k in ids)):
            errors.append(role + ': 交付检查须引用适用检查项')
            continue
        if len(ids) != len(set(ids)) or used_checks.intersection(ids):
            errors.append(role + ': 各交付根不能重复使用同一检查项')
        used_checks.update(ids)
        if not groups.issubset({checks[k].get('group') for k in ids}):
            errors.append(role + ': 缺内容/形式或实例检查映射')
        for key in ids:
            if checks[key].get('document_role') != role:
                errors.append(key + ': document_role与交付根不符')
            actual_root = results.get(key, {}).get('target_root')
            if not isinstance(actual_root, dict) or any(actual_root.get(k) != root.get(k) for k in ('file_key', 'node_id')):
                errors.append(key + ': target_root与声明交付位置不符')
    if len(set(locations.values())) != len(locations):
        errors.append('资产、规则与示例不能共用同一交付根')
    if (contract.get('separate_document_files') is True and 'rules' in locations and 'examples' in locations
            and locations['rules'][0] == locations['examples'][0]):
        errors.append('本次要求规则与示例位于不同Figma文件')
    return errors


def validate_header(contract, checks, results, report_path):
    return validate_template_role(contract, checks, results, report_path, "header", CHINESE_HEADER, "页头")


def validate_footer(contract, checks, results, report_path):
    return validate_template_role(contract, checks, results, report_path, "footer", CHINESE_FOOTER, "页脚")


def validate_template_role(contract, checks, results, report_path, role, source_id, label):
    """Verify a visible Examples instance against its local Utility source."""
    from component_snapshot import references
    docs = "component-documentation" in contract.get("deliverables", [])
    roots = contract.get("document_roots")
    root = roots.get("examples") if isinstance(roots, dict) else None
    scoped = docs and isinstance(root, dict) and root.get("file_key") == BOHRIUM_FILE
    ids = [k for k, item in checks.items() if item.get("template_role") == role]
    if scoped and (len(ids) != 1 or not isinstance(root.get("checks"), list)
                   or ids[0] not in root["checks"]):
        return [f"examples: 缺唯一的中文{label}引用检查（template_role={role}）"]
    errors = []
    for key in ids:
        item, row = checks[key], results.get(key, {})
        target = row.get("target_root")
        if (item.get("applicable") is not True or item.get("group") != "B"
                or item.get("evidence_kind") != "raw-design" or not isinstance(target, dict)
                or target.get("file_key") != BOHRIUM_FILE or not target.get("node_id")):
            errors.append(key + f": 中文{label}缺适用的 B 组检查或 Examples 定位")
            continue
        try:
            evidence = row["evidence"][0]
            if evidence["kind"] != "raw-design":
                raise ValueError(f"首份证据须为{label}原始读回")
            raw = json.loads((report_path.parent / evidence["path"]).read_bytes())
            source = raw["sourceKey"]
            if not isinstance(source, str) or not source.strip():
                raise ValueError("缺主组件 key")
            master = dict(id=source_id, key=source)
            refs = references(dict(master, fileKey=BOHRIUM_FILE, variants=[master], refs=[]),
                              [raw], {source_id})
            node = target["node_id"]
            ref = next(r for r in raw["refs"] if r["id"] == node)
            matches = refs[node]
            if len(matches) != 1 or ref[role + "Slots"] != [[matches[0]["id"], "INSTANCE"]]:
                raise ValueError(f"可见{label}须为唯一中文{label}实例")
            match = matches[0]
            chain = match["chain"]
            if (match["main"] != source_id or match["hidden"] != []
                    or len(chain) != 3 or chain[1][1] != "Container" or chain[-1][0] != node):
                raise ValueError("主组件或可见父链不符")
            # Headers have page-specific titles, descriptions and links.
            if role == "footer" and (match["overrides"] != [] or match["sizing"] != ["FILL", "HUG"]):
                raise ValueError("存在实例覆盖或宽高模式不符")
        except (ValueError, OSError, TypeError, AttributeError, IndexError, KeyError, StopIteration) as exc:
            errors.append(key + f": 中文{label}引用未通过，检查原始证据及目标节点 " + str(exc))
    return errors


def validate_online_execution(checks, results):
    """Validate explicit per-platform attempts, not the truth of tool observations."""
    errors = []
    online = [item for item in checks.values() if item.get('group') == 'D']
    platforms = {item.get('platform') for item in online if isinstance(item.get('platform'), str)}
    if platforms != {'Web', 'Desktop'}:
        errors.append('D: 须分别登记Web和Desktop；不适用也须保留理由')
    for item in online:
        key = item['id']
        if item.get('platform') not in ('Web', 'Desktop'):
            errors.append(key + ': 无效端侧platform')
        if item.get('applicable') is not True:
            continue  # Existing applicability/status gate checks the exemption.
        if item.get('evidence_kind') != 'raw-online':
            errors.append(key + ': 端侧检查必须使用raw-online')
        row = results.get(key, {})
        execution = row.get('execution')
        if not isinstance(execution, dict):
            errors.append(key + ': 缺端侧执行记录，不能以未验证替代尝试')
            continue
        state = execution.get('state')
        if state not in ('observed', 'blocked', 'not-found', 'not-attempted'):
            errors.append(key + ': 无效执行状态')
        if state != 'observed':
            errors.append(key + ': 端侧验证未完成（' + str(state) + '）')
        fields = ('entry', 'action', 'date', 'before', 'after') if state == 'observed' else ('entry', 'action', 'date', 'recovery')
        for field in fields:
            value = execution.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(key + ': 执行记录缺' + field)
    return errors


def validate_business_scenarios(contract, checks):
    """Require declared business work to map source, composition and relationships.

    This validates the record graph, not whether its source inventory is truthful.
    Referenced check results still pass through the normal evidence/revision gate.
    """
    deliverables = contract.get("deliverables", [])
    if not isinstance(deliverables, list):
        raise ValueError("deliverables必须为列表")
    if "business-cases" not in deliverables and "business_scenarios" not in contract:
        return []
    scenarios = contract.get("business_scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        return ["业务案例缺逐场景business_scenarios记录"]
    errors, seen = [], set()
    if "business-cases" not in deliverables:
        errors.append("业务场景缺business-cases交付类型声明")

    def require_check(key, kind, context, group=None):
        check = checks.get(key) if isinstance(key, str) else None
        if (not check or check.get("applicable") is not True
                or check.get("evidence_kind") != kind
                or (group and check.get("group") != group)):
            errors.append(context + ": 缺适用的" + kind + "检查映射")

    for scenario in scenarios:
        if not isinstance(scenario, dict):
            errors.append("业务场景必须为对象")
            continue
        sid = scenario.get("id")
        if not isinstance(sid, str) or not sid.strip():
            errors.append("业务场景缺id")
            continue
        if sid in seen:
            errors.append(sid + ": 重复场景id，主题副本不是新场景")
        seen.add(sid)
        for field in ("platform", "task"):
            if not isinstance(scenario.get(field), str) or not scenario[field].strip():
                errors.append(sid + ": 缺" + field)
        require_check(scenario.get("source_check"), "raw-online", sid + "/取源", "D")
        platform = scenario.get("platform")
        if platform not in ("Web", "Desktop"):
            errors.append(sid + ": 无效场景platform")
        source = checks.get(scenario.get("source_check")) if isinstance(scenario.get("source_check"), str) else None
        if source and source.get("platform") != platform:
            errors.append(sid + ": 场景与来源检查端侧不一致")
        require_check(scenario.get("composition_check"), "raw-design", sid + "/整体组合", "C")
        elements = scenario.get("elements")
        if not isinstance(elements, list) or not elements:
            errors.append(sid + ": 缺必要元素清单")
            elements = []
        ids = set()
        for element in elements:
            if not isinstance(element, dict) or not isinstance(element.get("id"), str):
                errors.append(sid + ": 无效元素")
                continue
            eid = element["id"]
            source = element.get("source")
            if (not eid.strip() or eid in ids
                    or not isinstance(source, str) or not source.strip()):
                errors.append(sid + ": 元素缺来源或id重复")
            ids.add(eid)
            require_check(element.get("check"), "raw-design", sid + "/" + eid)
        relations = scenario.get("relations")
        if not isinstance(relations, list) or not relations:
            errors.append(sid + ": 缺必要业务关系")
            relations = []
        for relation in relations:
            if not isinstance(relation, dict):
                errors.append(sid + ": 无效业务关系")
                continue
            endpoints = (relation.get("from"), relation.get("to"))
            if any(not isinstance(x, str) or x not in ids for x in endpoints):
                errors.append(sid + ": 业务关系端点未登记")
            require_check(relation.get("check"), "raw-design", sid + "/关系")
    return errors


def main():
    try:
        if len(sys.argv) != 3:
            raise ValueError("用法: check_evidence.py contract.json report.json")
        result = validate(Path(sys.argv[1]), Path(sys.argv[2]), require_assurance=True)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"record_check": "输入无效", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
