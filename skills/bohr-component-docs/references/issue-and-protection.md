# 问题台账与逐字段保护证据

目的：交付前发现漏交、错交，查清旧对象变化，并让同类错误下次有可执行的防错检查。台账不是第四份设计交付物，不放进 Rules/Examples 正文。

## 一个台账，两类来源

每个工作区沿用一个可定位的 `component-issues.json`（本工作区为 `outputs/component-progress/component-issues.json`；其他工作区先查已有登记位置，无现成约定再在获授权输出目录建立，不重复建表），记录机制检查和人工反馈；不在安装目录存运行数据。开始任务时读取最新台账，保存任务快照及摘要；交付前通过ledger_source引用当前台账并核对与快照一致；有新增则补做影响分析。没有台账时先建立空表；不可读记未验证，不把不可读当空表。

台账每项：`id`、`source`（mechanism/human）、`summary`、`prevention`、`events`；另记录组件、对象链接、关联检查/规则/测试（必需记录；完整性与对应语义由实际验收核对，程序只核对下述核心字段）。事件只追加，保留 `type`（reported/fixed/verified/reopened）、`actor`、`role`（agent/human）、`date`、`revision`、`evidence`（path/sha256/locator）。证据路径统一相对本任务 report；共享台账引用的证据先映射到任务快照，保留原台账定位及摘要。不将诊断推测写成确认原因。修复后出现新问题用新ID或reopened事件，不能覆盖历史反馈。

人工反馈按原文保存，定位实际审核人、日期、端侧、对象和版本；未提供的信息写未知，不编造。缺字段时可先收录为待补记录，但本轮相关项不能通过记录检查。人工问题修复后先追加 fixed、自检证据，保持待人工复核；只有真实人工 verified 与最后 fixed 的版本一致才关闭，Agent 不代填。对较新产物复用历史人工结论须说明对象/字段未受影响并核对证据；实质修改后必须重送审。若复用未受影响的历史人工结论，disposition另填human_review_reuse，包含from_revision/to_revision、target、非空fields、reason、evidence；程序核对引用和版本，不会认证未受影响的事实。并非所有任务都新增人工审批，沿用用户/工作区已适用的审核要求。

每次任务在 report.assurance.dispositions 对台账问题逐项记录：

- `regression`：关联本次适用检查 IDs、当前 checked_revision；这些检查实际通过才允许本次复查通过。适用人工问题还须完成人工复核。
- `outside-scope`：写明原请求与具体无关原因；历史问题保持原状态，不能据此关闭。局部译文修复不因旧整组件Desktop缺证据而扩为整组件；但局部通过也不关闭旧缺口。

没有发现问题仍保存空台账快照和空dispositions，不能省掉“已读取”。校验器检查快照记录，不会自行检索线上新反馈、认证人工身份、判断范围理由真实或阻止他人并发修改。多人更新先核对当前版本，合并各自新增事件，不能覆盖他人反馈。高频且可自动判断的错误固化为校验规则/反例测试；依赖语义或视觉的问题保留明确人工检查。

## 保护证据保存

先完成本次所需字体与能力准备，再锁定写前基线；准备期间发现的旧稿变化也记录，不清除历史失败。只读检查不借此授权改旧对象。正常操作仅修改授权目标；旧稿摘要变化时先查证，不擅自恢复坐标或重写内容。

contract 保持 schema_version=2，新增 `assurance_version: 1`。P适用时填 `protection_scope: [{"id":"file/node", "fields":["characters","parent","main","fills","x","width"]}]`。这是本次实际保护对象与字段的锁定清单，按风险覆盖原稿、用户修改、共享依赖和完整相关子树；局部任务不全库盘点。真实字段名及范围随工具能力确定，不能为通过而删字段、漏隐藏节点或删依赖。

在独立 JSON 文件保存操作前、操作后实际读回：`{"nodes":[{"id":"file/node","fields":{"characters":"...","parent":"...","main":{},"fills":[],"x":4,"width":20}}]}`。节点使用包含文件身份的稳定ID；区分不存在、未读取、空值，不能把缺失字段填null冒充已读取。保存原始工具输出、采集范围/时间/字体准备/显隐状态；分批取回时验证ID覆盖、数量、重复、缺漏及分页是否完成。读取超限继续拆批，不能只存总SHA。

写后独立读回同一范围，保存 `protection-diff.json`，列具体对象、字段、前后值、判定、证据、原因是否确认和受影响检查。摘要用于防文件被替换，不代替字段值。未解释差异、读回不全、前后范围不一致均不能将P记通过。校验器默认严格拒绝差异；只有按 [派生布局保护判定](derived-layout.md) 写前登记且完整证据通过模型的精确字段，才分类为受证派生变化。其他差异继续拒绝，不能自动豁免所有几何或悄悄换基线。

怀疑隐藏布局/字体重算时，仅在获授权的新测试副本复现，分别记录隐藏/显示及前后布局状态。不直接显示或修改受保护旧对象。已复现机制不等于已确认历史具体触发调用；几何解释也不能豁免文字、样式、主组件、变量或结构变化。原失败保留；后续新回归另建基线并标明与历史结论的关系。

## 与 contract/report 的连接

report 增加：

```json
{
  "assurance": {
    "checked_revision": "本次report.revision",
    "ledger_source": {"path":"工作区当前component-issues.json的实际相对路径","sha256":"本次读取摘要","locator":"当前台账"},
    "ledger": {"path":"issues-snapshot.json","sha256":"实际文件摘要","locator":"完整问题快照及原台账定位"},
    "before": {"path":"protection-before.json","sha256":"实际摘要","locator":"锁定范围全部字段"},
    "after": {"path":"protection-after.json","sha256":"实际摘要","locator":"同范围独立读回"},
    "dispositions": [{"id":"问题ID","action":"regression","checks":["检查ID"],"checked_revision":"本次revision"}]
  }
}
```

P确实不适用时沿用P不适用理由，不要求before/after；问题快照和处置仍必需。所有路径相对report。程序不会生成实际Figma证据，也不认证记录语义；不能把合成示例交作真实材料。

现行CLI `python3 scripts/check_evidence.py contract.json report.json` 同时核对原交付记录与上述安全记录。缺assurance版本/记录、仅SHA、未通过模型的保护差异、问题漏处置或相关人工复核未闭环均不能得到通过。旧schema2记录保留；补充实际证据后再按现行CLI复验，不能套用旧通过。Python validate默认也执行安全检查；仅历史单元测试显式require_assurance=False，不能用该历史兼容调用替代当前流程。
