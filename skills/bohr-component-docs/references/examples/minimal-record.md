# 示例二：最小 contract/report

这是局部译文修复的结构示例，不是完整文档或整组件报告，不能据此宣称真实验收通过。本例 task_mode=local，故不声明整套 component-documentation，不创建或填写三份 document_roots；以检查项 subject 和结果 target 定位受影响节点。保留全部分组及不适用理由。所有尖括号值必须替换为实际来源；未取得证据时状态应为未验证，不填“已通过”。

contract.json：

```json
{
  "schema_version": 2,
  "task_mode": "local",
  "request_basis": {"text": "仅修正指定译文及受影响排版", "locator": "<真实用户对话引用>", "requested_mode": "local"},
  "scope": "用户原请求引用；仅修正指定译文及受影响排版",
  "references": [
    {"role": "visual", "locator": "<已锁定模板角色>"},
    {"role": "capability", "locator": "<英文源节点>"},
    {"role": "online", "reason": "局部翻译，无业务场景修改"}
  ],
  "checks": [
    {"id": "protect", "group": "P", "subject": "<英文及共享依赖范围>", "applicable": true, "expected": "保护范围无意外变化", "method": "review", "evidence_kind": "raw-design"},
    {"id": "translation", "group": "A", "subject": "<英文条目>", "applicable": true, "expected": "逐条忠实对应，无新增内容", "method": "review", "evidence_kind": "raw-design"},
    {"id": "form", "group": "B", "subject": "<目标文本及容器>", "applicable": true, "expected": "保持模板角色且无意外裁切", "method": "review", "evidence_kind": "raw-design"},
    {"id": "instance", "group": "C", "subject": "<目标实例链>", "applicable": true, "expected": "实例链及编辑关系保留", "method": "review", "evidence_kind": "raw-design"},
    {"id": "web", "group": "D", "platform": "Web", "subject": "Web", "applicable": false, "reason": "无业务修改"},
    {"id": "desktop", "group": "D", "platform": "Desktop", "subject": "Desktop", "applicable": false, "reason": "无业务修改"},
    {"id": "icon-source", "group": "C1", "subject": "图标来源", "applicable": false, "reason": "无图标影响"},
    {"id": "icon-effect", "group": "C2", "subject": "图标表现", "applicable": false, "reason": "无图标影响"},
    {"id": "layout", "group": "E", "subject": "<受影响模板角色>", "applicable": true, "expected": "读回与模板匹配，换行及边界已核对", "method": "review", "evidence_kind": "raw-design"}
  ]
}
```

report.json 的完整行集如下。为避免重复，先定义适用行的形状；其中尖括号不是可执行变量，保存时须展开为实际 JSON。每个 ID 必须有自己的 target、actual、decision 和证据定位，不能批量照抄结论。

```json
{
  "contract_sha256": "<实际contract文件SHA-256>",
  "revision": "r1",
  "checks": [
    {"id": "protect", "target": "<真实保护范围>", "checked_revision": "r1", "actual": "<逐字段前后差异>", "status": "已通过", "decision": "<据实际证据的判断>", "evidence": [{"path": "raw-readback.json", "sha256": "<实际摘要>", "kind": "raw-design", "locator": "<保护读回定位>"}]},
    {"id": "translation", "target": "<真实译文节点>", "checked_revision": "r1", "actual": "<实际译文>", "status": "已通过", "decision": "<双向对账判断>", "evidence": [{"path": "raw-readback.json", "sha256": "<实际摘要>", "kind": "raw-design", "locator": "<译文读回定位>"}]},
    {"id": "form", "target": "<真实文本容器>", "checked_revision": "r1", "actual": "<模板及实际排版读回>", "status": "已通过", "decision": "<形式判断>", "evidence": [{"path": "raw-readback.json", "sha256": "<实际摘要>", "kind": "raw-design", "locator": "<形式读回定位>"}]},
    {"id": "instance", "target": "<真实实例>", "checked_revision": "r1", "actual": "<实际实例链>", "status": "已通过", "decision": "<实例关系判断>", "evidence": [{"path": "raw-readback.json", "sha256": "<实际摘要>", "kind": "raw-design", "locator": "<实例读回定位>"}]},
    {"id": "web", "status": "不适用"},
    {"id": "desktop", "status": "不适用"},
    {"id": "icon-source", "status": "不适用"},
    {"id": "icon-effect", "status": "不适用"},
    {"id": "layout", "target": "<真实布局范围>", "checked_revision": "r1", "actual": "<边界及布局实际值>", "status": "已通过", "decision": "<与模板对照判断>", "evidence": [{"path": "raw-readback.json", "sha256": "<实际摘要>", "kind": "raw-design", "locator": "<布局读回定位>"}]}
  ]
}
```

先保存真实原始证据，再计算证据文件摘要及 contract 摘要并保存 report。运行：

```sh
python3 <skill目录>/scripts/check_evidence.py <任务目录>/contract.json <任务目录>/report.json
```

程序输出和真实退出码另存；不把程序本身“通过”塞入其输入。退出 0 仅代表记录检查通过；实际组件结果仍取决于以上真实证据。完整文档还需 assets/rules/examples/components 四根 document_roots、独立检查 ID、document_role、target_root 及逐根检查；业务案例还需 business_scenarios 和独立端侧执行记录，见 ../task-evidence.md。

完整设计文档与整组件的自包含结构示例见 [两档记录示例](document-and-full-records.md)。

## 当前安全记录补充

以上contract/report还需按 [问题与保护证据](../issue-and-protection.md) 声明assurance_version=1，保存逐字段前后基线、统一问题快照及dispositions后运行现行CLI。无此补充的示意不是当前完整通过样例。局部只保护受影响范围；相关人工问题修复后仍须对应版本复核，范围外旧问题不关闭。可运行的合成记录见synthetic/design与synthetic/full，其数据不是实际交付证据。

派生布局策略不是默认必填，也不扩大本例任务范围。出现计算读数变化时按 [派生判定](../derived-layout.md) 写前登记；未取得模型所需字段或独立测量则保留失败，不能删除保护字段或沿用旧版通过。可运行的正反例在scripts/test_derived_protection.py（合成输入，不是真实运行）。
