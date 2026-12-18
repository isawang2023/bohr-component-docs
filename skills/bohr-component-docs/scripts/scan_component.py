#!/usr/bin/env python3
"""读一个组件的设定，以及它在文件里的使用情况。

用法：
    python3 scan_component.py --file-key XXX --component-set 46:112 --name checkbox

输出（--out 指定目录，默认当前目录）：
    <name>-properties.json   组件集属性定义与变体尺寸
    <name>-usage.json        使用位置清单（页面 / 区块 / 嵌套）

说明：
- 本脚本不直接连 Figma。它调用已授权 Figma MCP 的 Codex CLI 执行只读查询。
- 只读，不修改任何节点。
- 结果按组件名命名，重跑覆盖同名文件。
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

CODEX_CANDIDATES = [
    "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex",
    os.path.expanduser("~/.npm-global/bin/codex"),
]

PROPERTIES_PROMPT = """用 figma MCP，fileKey {file_key}，只读，不修改任何节点。

组件集 {component_set}（{name}）。请只输出一个 JSON 对象，不要解释、不要 Markdown 代码围栏：

{{
  "component_set": "{component_set}",
  "name": "{name}",
  "properties": {{
    "<属性名>": {{"type": "VARIANT|TEXT|BOOLEAN", "values": ["..."], "default": "..."}}
  }},
  "variant_count": 0,
  "sizes": {{"<类型名>": [0, 0]}}
}}

要求：
- properties 覆盖组件集上全部属性，含 TEXT 与 BOOLEAN 类。
- VARIANT 类必须列全可选值与默认值。
- sizes 按 Type 或其他区分形态的属性分组，取每组代表变体的整块宽高。
- 读不到就输出 {{"error": "原因"}}。"""

USAGE_PROMPT = """用 figma MCP，fileKey {file_key}，只读，不修改任何节点。

统计组件集 {component_set}（{name}）的全部 INSTANCE 使用情况。只输出一个 JSON 对象，不要解释：

{{
  "total": 0,
  "by_page": [{{"page": "<页面名>", "page_id": "<id>", "count": 0}}],
  "by_block": [{{"page": "<页面名>", "block": "<最近的长辈 Frame/Section 名>", "block_id": "<id>", "count": 0, "ancestors": ["..."], "nested_in_component": false}}],
  "notes": ["..."]
}}

要求：
- 判定：INSTANCE 的 mainComponent 属于该组件集。名称相似但主组件不属于的不算，另记在 notes。
- 排除该组件自己的页面。
- by_block 按数量从多到少排序，最多 60 条。
- ancestors 给出该组一个命中的祖先链（远到近）。
- 只给事实，不给业务推断。"""


def find_codex():
    for p in CODEX_CANDIDATES:
        if pathlib.Path(p).exists():
            return p
    return None


def run_codex(codex, prompt, timeout):
    cmd = [codex, "exec", "--skip-git-repo-check",
           "--sandbox", "read-only", prompt]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return proc.stdout if proc.returncode == 0 else ""


GENERIC_NAMES = re.compile(
    r'^(Column|Col|Flex|Flex Vertical|Container|Row|Div|Grid|Group|Frame|Items|Wrapper|Content|Body|Main|'
    r'Breakpoint=.+|Size=.+|Open=.+|State=.+|Theme=.+|Light|Dark|.*Content|.*Panel|.*Bar)$'
)


def pick_business_block(ancestors):
    """从祖先链挑最像业务区块的一层，跳过布局容器。"""
    for name in ancestors[1:]:
        n = (name or '').strip()
        if not n or GENERIC_NAMES.match(n):
            continue
        if ' / ' in n or re.match(
            r'^(Blocks|Pro Blocks|Composer|Notice|Sidebar|Dialog|Form|Table|Data Table|'
            r'Documentation|Page|Section)', n):
            return n
    for name in ancestors[1:]:
        n = (name or '').strip()
        if n and not GENERIC_NAMES.match(n):
            return n
    return "(未命名区块)"


def regroup_usage(data):
    """按业务区块重新归组，避免被 Column/Flex 这类布局层切碎。"""
    from collections import defaultdict
    agg = defaultdict(lambda: {"count": 0, "nested": 0, "sample_ids": []})
    for b in data.get("by_block", []):
        key = (b.get("page") or "(未知页面)", pick_business_block(b.get("ancestors") or []))
        slot = agg[key]
        slot["count"] += b.get("count", 0)
        if b.get("nested_in_component"):
            slot["nested"] += b.get("count", 0)
        if b.get("block_id") and len(slot["sample_ids"]) < 3:
            slot["sample_ids"].append(b["block_id"])
    rows = sorted(
        ({"page": k[0], "block": k[1], **v} for k, v in agg.items()),
        key=lambda r: -r["count"],
    )
    data["by_business_block"] = rows
    data["note"] = (data.get("note", "") +
                    " by_business_block 为按祖先链重新归组的结果，跳过 Column/Flex/Container 等布局层。").strip()
    return data


def extract_json(text):
    """只接受完整结果，拒绝错误对象或混入的日志。"""
    try:
        data = json.loads(text.strip())
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) and "error" not in data else None


def valid_result(data, label, component_set):
    if not data:
        return False
    if label == "properties":
        return (data.get("component_set") == component_set
                and isinstance(data.get("properties"), dict)
                and type(data.get("variant_count")) is int and data["variant_count"] > 0
                and isinstance(data.get("sizes"), dict))
    return (type(data.get("total")) is int and data["total"] >= 0
            and isinstance(data.get("by_page"), list)
            and isinstance(data.get("by_block"), list)
            and all(isinstance(b, dict) and type(b.get("count")) is int
                    and b["count"] >= 0 and isinstance(b.get("ancestors"), list)
                    and all(isinstance(a, str) for a in b["ancestors"])
                    for b in data["by_block"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file-key", required=True)
    ap.add_argument("--component-set", required=True, help="例如 46:112")
    ap.add_argument("--name", required=True, help="小写标识，例如 checkbox")
    ap.add_argument("--out", default=".", help="输出目录")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--only", choices=["properties", "usage"], help="只跑其中一项")
    args = ap.parse_args()

    codex = find_codex()
    if not codex:
        print("找不到 codex 可执行文件", file=sys.stderr)
        return 2

    out = pathlib.Path(args.out).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    jobs = []
    if args.only != "usage":
        jobs.append(("properties", PROPERTIES_PROMPT, f"{args.name}-properties.json"))
    if args.only != "properties":
        jobs.append(("usage", USAGE_PROMPT, f"{args.name}-usage.json"))

    failed = 0
    for label, tpl, filename in jobs:
        prompt = tpl.format(file_key=args.file_key,
                            component_set=args.component_set,
                            name=args.name)
        print(f"[{label}] 查询中…", flush=True)
        try:
            text = run_codex(codex, prompt, args.timeout)
        except subprocess.TimeoutExpired:
            print(f"[{label}] 超时（{args.timeout}s）", file=sys.stderr)
            failed += 1
            continue

        data = extract_json(text)
        if not valid_result(data, label, args.component_set):
            print(f"[{label}] 查询失败或返回格式不符，未写入。", file=sys.stderr)
            failed += 1
            continue

        if label == "usage":
            data = regroup_usage(data)

        path = out / filename
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{label}] 已写入 {path}")

        if label == "properties":
            print(f"          属性 {len(data.get('properties', {}))} 个，变体 {data.get('variant_count')} 个")
        else:
            print(f"          命中 {data.get('total')} 处，分组 {len(data.get('by_block', []))} 个")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
