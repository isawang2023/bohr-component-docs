# 任务清单与证据记录

用于本次任务执行和本地验收，不插入给设计师阅读的画布正文。只检查授权范围；普通局部修复无需补齐无关页面或重新采集无关线上案例。

档位按 [交付细则](delivery-contract.md) 执行；无业务修改的设计文档任务可保留两端不适用理由，整组件阶段交付不得删除原本适用的端侧项。记录状态与实际验收分别报告。

模块职责和阶段交接按 [模块交接](module-handoff.md) 执行，直接引用本文件的 contract/report、检查 ID、实际目标与当前版本，不增加模块专用平行验收台账或 handoff.json。单模块可合并记录；交接不能改变原请求档位、四根总清单或适用检查。模块只报自己的分项成果，由总入口汇总；现有校验器不自动核验模块接收决定。

问题历史与保护字段另按 [问题与保护证据](issue-and-protection.md) 保存；统一问题台账不复制任务验收清单。新任务contract声明assurance_version=1，report引用当前安全记录。

## 生成前

玻尔设计系统文件的中文 Examples 在 B 组分别标记一项 `template_role: "header"` 和一项 `template_role: "footer"`，都关联 examples 根。局部修复只标记涉及的项。结果的 `target_root` 填写 Examples 的 `file_key` 和 `node_id`。按[模板](bohrium-button-template.md)核对后，每项的第一份 `raw-design` 证据使用 [read_component.js](../scripts/read_component.js) 对应的原始 JSON。替换实际页面和 Examples 根后分别请求。

```json
{"fileKey":"SmWwL4eUrBlNQAG6nfWqll","page":"118:2756","roots":["31647:72908"],"setId":"31899:1808","templateRole":"header"}
```

```json
{"fileKey":"SmWwL4eUrBlNQAG6nfWqll","page":"118:2756","roots":["31647:72908"],"setId":"31899:1821","templateRole":"footer"}
```

完整 Figma 组件文档先按 [交付标准](delivery-standard.md) 声明 `component-documentation` 及 `document_roots`，定位 assets/rules/examples/components 四个检查位置并分别关联检查项。业务扩展时，分别记录 components 内组件块清单、rules 内业务展示所属条款、examples 原例对照范围及精选用法的理由、来源和实际可见内容。分别读回实例到所属根、主组件与嵌套状态的引用。纯组合的 assets 指向基础组件，不要求存在中间的业务主组件。确有独立业务组件时增查其引用和嵌套变体。若仅复用外部共享资产，记录子区内实例到原主组件的引用。四处定位只对应三块正式内容；明确跨文件要求另记 `separate_document_files: true`。纯局部修复使用 task_mode=local，只登记受影响节点与检查，不声明代表整套产物的 component-documentation，不要求 document_roots；原完整任务分批不因此改为 local 或删除四根。

保存 `contract.json`：先声明 task_mode 与 request_basis，档位变更按 [当前记录格式](delivery-contract.md#当前记录格式schema_version-2) 保存 scope_change。任务范围、三类参照（视觉模板、组件能力/案例、线上来源；不适用说明原因）、参考案例/状态逐项清单和检查项。P/A/B/C/D/C1/C2/E沿用acceptance.md；每组至少一项，局部任务的无关组记不适用及理由。适用组按实际案例/状态展开，不能只留“整体检查通过”一行。每个参考案例和要求的端侧场景至少关联一个检查项。以主组件链、状态、内容区分案例，不按名称或数量替代。

检查项包括：唯一id、group、subject（源节点/状态或场景ID）、applicable、expected、method（equal或review）、evidence_kind。不适用项填写reason。equal用于锁定数值/结构/属性的客观比较；review用于需要判断的视觉、语义和来源对应。D的线上案例项使用raw-online，源库设计项使用raw-design；两者不能互换。其他检查通常使用raw-design。

每条三类参照含role、locator和适用说明；源清单的完整性由实际读取验证，校验器不能替你发现未列的参考案例。线上端侧在scope中分别列明，未检查或受阻仍保留为适用待完成项，不能改成不适用。

## 逐端执行记录

所有新任务的 D 组分别包含 `platform: "Web"` 和 `platform: "Desktop"` 检查项。每端可按场景增加多项，不能以一条“线上验证”合并两端。纯翻译、局部图标或布局修复可以逐端标 `applicable: false`，写清不涉及线上行为的范围，结果为“不适用”。整组件验收默认两端适用；设计文档或局部任务中的业务案例制作、实质修改或真实业务验收按实际相关端适用，另一端保留范围理由；纯排版不新增来源结论；用户明确限定一端时，另一端注明本次授权范围。工具不可用、没时间、旧任务失败都不是不适用理由。

开始时先列入口与拟执行操作。适用项先检查当前工具与真实入口，再尝试相关状态，保存脱敏原始返回；入口未确定时先查可用应用、标签页与已有来源。某个控件失败仅阻断该操作；继续其他可检查场景与另一端。业务案例取源可截图，并同时保留端侧、入口、日期、条件与操作记录，截图只作观察证据；模板对照不使用截图。观察与取消不等于授权保存、删除或提交真实业务。

每条适用 D 项的 report 结果增加 `execution`，与该项已有 `evidence` 一起保存：

```json
{
  "state": "observed",
  "entry": "实际URL或桌面应用与入口",
  "action": "实际执行的操作",
  "date": "实际检查日期",
  "before": "操作前观察到的状态",
  "after": "操作后观察到的状态"
}
```

| execution.state | 含义与记录要求 | 验收结果 |
| --- | --- | --- |
| observed | 已执行并观察；填写入口、操作、日期、前后状态，关联 raw-online 原始证据 | 结合预期与原始证据判定，不自动通过 |
| blocked | 尝试后受阻；填写入口、尝试操作、日期、recovery（具体阻碍与恢复条件），关联失败原始返回 | 未验证 |
| not-found | 已检查但在所查范围未找到；填写入口、检查操作、日期、recovery（后续取源路径），关联检索原始记录 | 未验证，不推断整端不存在 |
| not-attempted | 尚未尝试；entry/action/date 记录计划或尚不明确的事实，recovery 写待执行步骤；不得伪造原始证据 | 未验证，属于执行遗漏，不能称环境阻断 |

收尾逐端列出执行状态、验收状态、证据位置与剩余动作。未尝试且当前可执行的适用项继续执行；实际受阻时保留部分成果和恢复条件。历史证据只有在核对当前对象、范围与有效性后才能复用，保留原观察日期与本次复核依据，不能把历史摘要当本次操作。

校验器要求两端登记、适用项 execution 完整且为 observed、证据类型为 raw-online；受阻或未尝试保持非零退出码。该检查验证记录结构，不证明字段属实，也不能发现执行者虚构范围或跳过脚本。旧记录缺 task_mode、request_basis 或其它字段时保留原件，按真实记录迁移或重新取源，不补写并未发生的操作。

## 生成与复验

## 业务场景结构记录

交付Web／桌面业务案例时，contract顶层必须包含 `deliverables: ["business-cases"]` 及非空 `business_scenarios`。纯局部图标修复不声明此交付类型，不要求补建业务页面。每个场景使用下列结构，引用同一contract中的检查项id；不是另写一套自评结果。

```json
{
  "id": "feedback-web",
  "platform": "Web",
  "task": "描述问题并提交反馈",
  "source_check": "feedback-web-source",
  "composition_check": "feedback-web-composition",
  "elements": [
    {"id": "description", "source": "原始观察中的问题描述输入", "check": "feedback-input"},
    {"id": "consent", "source": "原始观察中的日志复选框", "check": "feedback-checkbox"},
    {"id": "submit", "source": "原始观察中的提交按钮", "check": "feedback-submit"}
  ],
  "relations": [
    {"from": "consent", "to": "submit", "check": "feedback-consent-before-submit"}
  ]
}
```

`source_check`引用适用的D/raw-online检查，`composition_check`引用适用的C/raw-design检查；元素及关系引用适用的raw-design检查。每项预期来自锁定的源，report中必须有目标节点、实际读回、证据及当前版本，沿用下文检查机制。整体组合检查的target是完整片段根，actual覆盖必要子节点/关系；元素检查的target是对应控件节点。场景缺失、映射悬空、必要项被标不适用、来源混用均不放行。源码列表未收录的元素、捏造节点或整体检查实为单体，仍须人工对照原始证据拦截；脚本不认证这些事实。

### 结果与版本

保存 `report.json`，引用contract文件的SHA-256，并填写最新产物revision及每项checked_revision。任何修改递增revision；只重新检查受影响项，未受影响项可在完成影响分析后重用，必须写明复用依据并核对文件摘要。不能无依据批量替换revision。

声明 component-documentation 的整套交付中，文档根关联检查须在 contract 填 document_role，在 report 填 target_root（file_key/node_id）；四根各有独立检查 ID。纯局部任务用既有 subject/target 定位受影响节点，不为单段修复补四根或其映射字段，详见 delivery-standard.md。

每项结果包括id、target（真实目标节点/文档段落）、actual、status（已通过/未通过/未验证/不适用）、evidence。review通过还需decision，描述如何从证据得出结论。证据项包含path、sha256、kind、locator；路径相对report文件，指向保存的原始返回或观察记录，locator定位其中的节点/操作/字段。在线原始记录须脱敏，保留入口、端侧、日期、操作和前后状态。工具原始输出与整理说明分文件存放；禁止将自写摘要改名为原始证据。

映射以「检查项subject → 结果target」表示；一个源案例可有多个检查项。翻译允许合理增高，业务扩展允许新增案例，不要求页高/总数量完全相等；固定字段依批准参照判断。授权字体例外、模板变更先更新contract并记录授权范围和依据，然后重新验收相关项；不能为了消除错误而悄悄修改预期。

最小结构示意（完整任务还须列齐八组，以下不能直接作为通过报告）：

```json
{
  "task_mode": "local",
  "request_basis": {"text": "用户实际原文", "locator": "可定位对话引用", "requested_mode": "local"},
  "scope": "指定组件基础示例的局部布局修复；无业务场景制作、实质修改或真实性验收",
  "references": [
    {"role": "visual", "locator": "file/node"},
    {"role": "capability", "locator": "file/node"},
    {"role": "online", "reason": "本次仅局部布局修复，无业务改动或真实性验收"}
  ],
  "checks": [
    {"id": "example-light-composition", "group": "C", "subject": "源案例节点/Light", "applicable": true, "expected": {"composition": "完整组件", "gap": 4}, "method": "equal", "evidence_kind": "raw-design"}
  ]
}
```

```json
{
  "contract_sha256": "contract.json文件的完整SHA-256",
  "revision": "r1",
  "checks": [
    {"id": "example-light-composition", "target": "file/目标节点", "checked_revision": "r1", "actual": {"composition": "完整组件", "gap": 4}, "status": "已通过", "evidence": [{"path": "readback.json", "sha256": "原始文件的完整SHA-256", "kind": "raw-design", "locator": "目标节点及布局字段"}]}
  ]
}
```

## 收尾

所有组件修改任务（包括只改文案）都从这里收尾。任务开始时在 contract.json 增加 `"component_scope":{"file_key":"实际文件键","pages":["34:6"]}`，页面 ID 按实际范围填写，包含必需的引用来源页。按[第五项交付与增量更新](component-snapshot.md#第五项交付与增量更新)在合同同目录准备 inventory.json、evidence/ 和 bundle/。范围应与本次交付包完全一致，单组件可使用独立子包。旧任务补全这些输入后再验收。

普通命令自动执行第五项检查。读取结果中的 json_delivery.status 和 errors。缺证据先重新取源，内容有差异时按实际设计更新交付文件和索引后重跑，不能只改摘要。单独检查 JSON 不替代总验收。

```sh
python3 <skill目录>/scripts/check_evidence.py contract.json report.json > check-result.json
```

退出码0仅代表记录和第五项数据校验通过；1表示缺项、差异、未通过/未验证或过期证据；2表示输入无效。记录校验失败时保留已做工作并继续修复可修项；受阻项写恢复条件，实际产物按对应档位的适用验收独立判定，记录检查未通过另报，不称流程全部完成。不得删检查项、将受阻项改不适用或伪造原始记录来获得0。

已执行校验时，最终报告引用check-result.json及人工验收结论，按acceptance.md判定任务状态；未执行时按下节报告未运行及恢复条件。没有宿主级强制拦截；本脚本不能阻止执行者跳过检查，更不能认证工具输出的真实性。脚本通过不等于视觉、业务、发布或宿主加载通过。

## 无本地命令或文件系统的平台

按 [跨平台受限处理](platform-compatibility.md#缺少能力时) 保存可导出的真实原始证据、任务清单与实际结果，明确校验器“未运行”及恢复条件。可由获授权的代码执行环境运行同一校验器，但须实际取到退出状态和输出；人工核对或模型推演不能伪造 check-result.json、摘要或退出码。不能运行时记录检查保持未运行，实际产物按对应档位证据独立判定，不称本次流程全部完成，不删减验收要求。

## 派生布局差异

保护字段默认严格一致。只有按 [派生布局保护判定](derived-layout.md) 在原清单写前登记、完整采集并通过关联E复验的精确字段，才记受证派生变化；原始差异保留，不称完全无变化。未知几何、缺证据、文字/样式/引用/层级变化仍拒绝。该分类不替代三项硬门槛、实际视觉或业务及适用人工审核。
