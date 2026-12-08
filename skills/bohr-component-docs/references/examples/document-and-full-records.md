# 设计文档与整组件记录示例

以下均为明确标注的合成数据，只演示完整可运行结构，绝不是真实业务或 Figma 证据。不能复制“已通过”或 synthetic:// 定位到真实任务。

- [设计文档 contract](synthetic/design/contract.json) 与 [report](synthetic/design/report.json)：task_mode=design，四个独立交付根；各根独立检查及 target_root。该示例无业务改动或验收，两端均保留检查项并注明不适用依据，不要求无关访问。
- [整组件 contract](synthetic/full/contract.json) 与 [report](synthetic/full/report.json)：task_mode=full，四根文档及 business-cases，Web/Desktop 两个独立场景，分别映射对应 D 项。

每套目录含 synthetic.txt 作为合成输入及 expected-record-check.json 预期。可运行 `python3 <skill目录>/scripts/check_evidence.py <示例目录>/contract.json <示例目录>/report.json`；这只验证样例结构可被程序接受。真实任务用真实请求、目标、独立读回及原始观察替换，重新计算摘要，不把示例当验收结果。

反例测试见 scripts/test_package_contract.py：漏 assets、共用根/检查、目标归属错误、完整任务删声明、免除端侧、未经用户指令降档、非法平台、跨端借来源、只交单端场景均须被拒绝。假用户引用、虚构节点和漏列真实源项仍需实际核对。

## 同一任务的阶段交接示例

以下是桌面推演，不是新的真实证据或必填 JSON。交接采用 [模块交接六项](../module-handoff.md#一份交接格式引用现有记录)，检查 ID、目标和摘要从具体任务的 contract/report 引用。

| 交接 | 接收决定与接续 |
| --- | --- |
| 示例与组件翻译 → 统一验收：产物已到 r2，但读回仍是 r1 | 保留制作成果，退回当前版本通过声明；由示例与组件翻译/模板与版式按受影响内容补读或修复，再独立复验。仅有影响分析、摘要核对和复用依据时复用未受影响项 |
| 业务规则与案例 → 统一验收：Web 有有效观察，Desktop 有真实失败记录 | 接收 Web 来源及 Desktop 失败记录，制作有据的 Web 完整片段；Desktop 保持未验证并携恢复条件接续，不能以接收记录代替该端通过 |
| 各模块 → 总入口：Rules/Examples 已制作，但资产缺定位或检查未齐 | 不关闭三份文档或整组件；资产缺项回资产与状态模块，保留原 full 档与四根清单。不能为了结束任务改成 local，也不能以另一份文档补缺 |

只有三份设计交付物的全部适用实际检查通过，才可报告设计文档完成；整体还缺端侧或按工作区要求适用的人工审核时，单列保留。模块间交接不会发布、安装或代替人工批准。对应可复用回归题见 [模块交接回归](../../validation/module-handoff-cases.md)。

## 当前安全记录补充

以上contract/report还需按 [问题与保护证据](../issue-and-protection.md) 声明assurance_version=1，保存逐字段前后基线、统一问题快照及dispositions后运行现行CLI。无此补充的示意不是当前完整通过样例。局部只保护受影响范围；相关人工问题修复后仍须对应版本复核，范围外旧问题不关闭。可运行的合成记录见synthetic/design与synthetic/full，其数据不是实际交付证据。

派生布局策略不是默认必填，也不扩大本例任务范围。出现计算读数变化时按 [派生判定](../derived-layout.md) 写前登记；未取得模型所需字段或独立测量则保留失败，不能删除保护字段或沿用旧版通过。可运行的正反例在scripts/test_derived_protection.py（合成输入，不是真实运行）。
