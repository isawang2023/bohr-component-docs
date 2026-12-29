# 本地改动记录

## 2026-12-02T19:46:18+08:00｜建立 Skill 本地改动记录规则

- 改动：建立 Skill 本地改动记录规则
- 原因：每轮修改可追溯，暂不推送 GitHub
- 涉及文件：AGENTS.md；CHANGELOG.md
- 验证：本地记录工具 5 项测试通过；未验证 Skill 实际运行
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-03T10:45:18+08:00｜归入v4修订稿并统一局部修复交付根边界

- 改动：归入v4修订稿并统一局部修复交付根边界
- 原因：将本对话尚未进入维护源的v4修订包纳入本地版本记录；修正局部修复无条件登记三根的冲突，同时保留完整任务三根和防降档约束
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/delivery-standard.md, skills/bohr-component-docs/references/document-template.md, skills/bohr-component-docs/references/examples/document-and-full-records.md, skills/bohr-component-docs/references/examples/local-repair.md, skills/bohr-component-docs/references/examples/minimal-record.md, skills/bohr-component-docs/references/examples/synthetic/design/contract.json, skills/bohr-component-docs/references/examples/synthetic/design/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/design/report.json, skills/bohr-component-docs/references/examples/synthetic/design/synthetic.txt, skills/bohr-component-docs/references/examples/synthetic/full/contract.json, skills/bohr-component-docs/references/examples/synthetic/full/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/full/report.json, skills/bohr-component-docs/references/examples/synthetic/full/synthetic.txt, skills/bohr-component-docs/references/no-screenshot-review.md, skills/bohr-component-docs/references/platform-compatibility.md, skills/bohr-component-docs/references/scenario-evidence.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/scripts/README.md, skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/test_check_evidence.py, skills/bohr-component-docs/scripts/test_delivery_manifest.py, skills/bohr-component-docs/scripts/test_package_contract.py, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：84项程序测试通过；Skill结构、全文文件及锚点引用、局部JSON示例检查通过；历史局部记录和设计/整组件两套合成正常记录复验退出0，历史未完成设计/整组件记录仍退出1；本次未操作Figma或重跑真实任务，后两档完整真实成功路径仍未验证；安装副本未变
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-03｜组件 Skill 措辞与历史结论复核

- 范围：筛查当前包及README共34份Markdown，修正9份文档；未修改Figma、组件进度结论、校验器或另一设计语言Skill。
- README：与现行三类正式产物对齐；Rules仅作英文忠实译文，Web/Desktop案例并入Examples，验收日志留本地；按局部/设计文档/整组件分别表述完成，历史兼容性证据不提升为当前版本通过。
- 定位与抽取：撤回“旧ID全部失效”；NULL不等于删除，组合缺项不自动等于缺陷；状态名不自动确定Disabled显隐或Completed计数业务契约。源修复已有授权时按范围执行，安装副本仅在另获同步授权时更新。
- 模板与主题：Button规则页Regular/1与示例页Light/0.6分别核对，不混用角色；历史字体和主题集合数量不当作永久现状。Examples的成对主题不扩展为Rules或资产矩阵的无条件要求。
- 历史报告：保留2026-10-29原文并增加优先纠正说明。端侧未验证不能因填写对照表而通过，“近似”不证明模板一致，垂直排列不证明长文测试，缺可定位观察证据的视觉结论不能沿用。历史图标豁免、Rules扩写及画布维护表建议不适用现行规则。
- 回归题：通过限定到所测来源/绑定等分项；截图为获准时的辅助证据，缺决定性证据仍未验证；39项测试为旧版本数量，以当前实际执行数为准。
- 并发处理：开始时存在26份草稿文件，本任务未修改或提交它们。执行期间另一笔本地提交f36143c收录草稿并调整入口与验收；已读取该提交及最新入口，本次在其上仅提交9份原本干净文件的措辞修正与本日志。
- 本轮检查：quick_validate通过，96个相对文件链接可达，本轮差异git diff --check通过；当前工作树84项程序测试通过。仅为包/文档及合成记录程序检查，不是模型独立执行、Figma、跨端或当前整组件验收。
- 未推送GitHub，未同步安装副本或Obsidian；没有新的实际组件验收结果。

## 2026-12-03T10:46:13+08:00｜修正组件 Skill 文档冲突与历史验收措辞

- 改动：修正组件 Skill 文档冲突与历史验收措辞
- 原因：统一Rules与Examples边界、三类交付物、分项验证和历史证据范围；保留另一任务草稿及其提交
- 涉及文件：skills/bohr-component-docs/references/source-and-triage.md, skills/bohr-component-docs/references/bohrium-button-template.md, skills/bohr-component-docs/references/page-completeness.md, skills/bohr-component-docs/references/component-extraction.md, skills/bohr-component-docs/validation/icon-validation-cases.md, skills/bohr-component-docs/validation/platform-cases.md, skills/bohr-component-docs/validation/history/validation-composer-2026-10-29.md, skills/bohr-component-docs/validation/history/skill-improvements-2026-10-29.md, README.md, CHANGELOG.md；CHANGELOG.md
- 验证：34份Markdown筛查，96个相对文件链接可达，quick_validate与差异格式检查通过；84项程序测试通过；未执行真实Figma及跨端验收
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-03T12:22:07+08:00｜明确组件Skill内部模块职责与统一交接

- 改动：明确组件Skill内部模块职责与统一交接
- 原因：保留单一总入口，复用contract/report交接当前版本、产物、证据和缺口，防止模块局部成功冒充整体完成及漏交错交；修正局部示例和人工审核适用边界
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/module-handoff.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/examples/local-repair.md, skills/bohr-component-docs/references/examples/document-and-full-records.md, skills/bohr-component-docs/validation/README.md, skills/bohr-component-docs/validation/module-handoff-cases.md；CHANGELOG.md
- 验证：84项程序测试通过；quick_validate、121个相对链接及28个锚点、差异格式检查通过；独立只读三场景与修正后复核通过；三项硬门槛正文逐字未变，校验器和共享验收未改；安装副本摘要未变；未重跑真实Figma、端侧或宿主加载，不沿用旧版真实回归为本版通过
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-03T14:45:59+08:00｜接入统一问题台账与逐字段保护证据校验

- 改动：接入统一问题台账与逐字段保护证据校验
- 原因：防止只存摘要无法定位差异、漏读历史问题、人工自批或版本复用造成错交与虚报完成；保留三项硬门槛和局部范围边界
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/examples/document-and-full-records.md, skills/bohr-component-docs/references/examples/local-repair.md, skills/bohr-component-docs/references/examples/minimal-record.md, skills/bohr-component-docs/references/examples/synthetic/design/contract.json, skills/bohr-component-docs/references/examples/synthetic/design/report.json, skills/bohr-component-docs/references/examples/synthetic/full/contract.json, skills/bohr-component-docs/references/examples/synthetic/full/report.json, skills/bohr-component-docs/references/execution-checks.md, skills/bohr-component-docs/references/module-handoff.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/scripts/README.md, skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/test_check_evidence.py, skills/bohr-component-docs/validation/README.md, skills/bohr-component-docs/references/examples/synthetic/design/issues.json, skills/bohr-component-docs/references/examples/synthetic/design/protection-after.json, skills/bohr-component-docs/references/examples/synthetic/design/protection-before.json, skills/bohr-component-docs/references/examples/synthetic/full/issues.json, skills/bohr-component-docs/references/examples/synthetic/full/protection-after.json, skills/bohr-component-docs/references/examples/synthetic/full/protection-before.json, skills/bohr-component-docs/references/examples/synthetic/local/after.json, skills/bohr-component-docs/references/examples/synthetic/local/before.json, skills/bohr-component-docs/references/examples/synthetic/local/contract.json, skills/bohr-component-docs/references/examples/synthetic/local/current-issues.json, skills/bohr-component-docs/references/examples/synthetic/local/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/local/issues.json, skills/bohr-component-docs/references/examples/synthetic/local/report.json, skills/bohr-component-docs/references/examples/synthetic/local/synthetic.txt, skills/bohr-component-docs/references/issue-and-protection.md, skills/bohr-component-docs/scripts/task_assurance.py, skills/bohr-component-docs/scripts/test_task_assurance.py；CHANGELOG.md
- 验证：118项程序测试、三档合成CLI、编译、入口、相对链接和差异格式检查通过；独立压力检查发现的旧审核复用、默认API、重开生命周期漏洞已补失败反例并修复。旧真实三档记录按新CLI仍未通过；未重跑Figma/Web/Desktop，旧Label保护波动及人工审核未关闭；不发布、不推送、不安装
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-07T15:15:36+08:00｜修正派生布局保护判定并补齐防绕过反例

- 改动：修正派生布局保护判定并补齐防绕过反例
- 原因：仅对写前登记且完整证据验证的隐藏居中坐标和自动测量文字尺寸分类通过，避免正常重算一律失败；保持其他保护字段、三项硬门槛及防漏交错交约束
- 涉及文件：README.md, skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/examples/document-and-full-records.md, skills/bohr-component-docs/references/examples/local-repair.md, skills/bohr-component-docs/references/examples/minimal-record.md, skills/bohr-component-docs/references/examples/synthetic/design/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/full/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/local/expected-record-check.json, skills/bohr-component-docs/references/execution-checks.md, skills/bohr-component-docs/references/issue-and-protection.md, skills/bohr-component-docs/references/module-handoff.md, skills/bohr-component-docs/references/no-screenshot-review.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/scripts/README.md, skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/task_assurance.py, skills/bohr-component-docs/validation/README.md, skills/bohr-component-docs/references/derived-layout.md, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/after.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/before.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/contract.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/current-issues.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/issues.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/report.json, skills/bohr-component-docs/references/examples/synthetic/derived-hidden/synthetic.txt, skills/bohr-component-docs/references/examples/synthetic/derived-size/after.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/before.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/contract.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/current-issues.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/expected-record-check.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/issues.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/measurements.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/report.json, skills/bohr-component-docs/references/examples/synthetic/derived-size/synthetic.txt, skills/bohr-component-docs/scripts/derived_layout.py, skills/bohr-component-docs/scripts/test_derived_protection.py, skills/bohr-component-docs/validation/derived-layout-cases.md；CHANGELOG.md
- 验证：153项程序测试（新增35项派生行为测试）、5个合成CLI、编译/入口/133个相对链接/差异格式通过；独立只读复核通过，三项硬门槛正文逐字未改；旧真实三档记录重放仍退出1。未重跑Figma/Web/Desktop、人工审核或宿主加载；不发布、不推送、不安装
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T11:02:57+08:00｜补规则整理方法与补充重跑口径

- 改动：新增 references/rule-organization.md（整理顺序、逐层取证、交付前自检、补充与重跑、组件变化同步、边界）；入口把「补充场景与重跑」整节换成「补充与重跑」并加规则整理指引；按任务读取表加一行；执行流程第 2 步加指针；module-handoff 的细则入口加规则整理、把「无英文原稿不接收自编 Rules」改成「无依据不接收自编 Rules」；document-template 加「整理依据与当前需整理统一的地方」信息字段定义；acceptance A 组加「规则整理只增不改」、D 组加「规则来源逐行可回溯」；README 13、103 行改掉「Rules 忠实对应英文」的旧口径。
- 原因：三块内容已定型但 Rules 的整理方法从未写进 skill，只有字段定义没有步骤；补充模式只认「给张截图补场景」，补组合规则、补属性、组件定稿后同步都没有路径；「整理依据」「当前需整理统一的地方」两节早在页面使用，全库没有定义。本次只补定义与指针，不新增交付物、不改档位、不加必填字段、不动脚本契约。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；skills/bohr-component-docs/SKILL.md；skills/bohr-component-docs/references/module-handoff.md；skills/bohr-component-docs/references/document-template.md；skills/bohr-component-docs/references/acceptance.md；README.md；CHANGELOG.md
- 验证：153 项程序测试通过；结构校验 INFO=9 PASS=11 WARN=1 与改动前一致；相对链接 0 断链；新增与引用的 5 个锚点标题存在。**规则整理方法本身未经真实组件验证**，只定义口径，未拿组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T12:08:57+08:00｜规则整理补五处可执行口径

- 改动：rule-organization.md 补五处——自检第4条写清期望值的三类来源与差的计算；自检第6条写明维护区落点与「由谁决定」的填法；判定顺序补「用户未说明时按内容形态默认」；「控件映射/未完成」写明标记形式；组件变化同步的冲突报告写明落点。
- 原因：空白 agent 只读该文件后的12处疑问中，5处是文件本身的缺口（另7处是指向其它文件的正常依赖）。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：153项程序测试通过；结构校验与改动前一致；新增引用锚点均存在。规则整理方法未用真实组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T12:26:51+08:00｜规则整理：人工手补依据类型统一为待确认

- 改动：rule-organization.md「补充与重跑」表——列名改为「依据类型（可信度）」；人工手补（Figma 节点、截图、设计稿画面、口述）统一标「待确认」，不按来源分档；删掉「可复用的规范片段 → 设计稿规范化」分支，只在边界里留一句范围说明；红线、只做记录、截图重搭三处同步改为「待确认」；升级依据写成本次实读、线上入口操作记录、用户明确原文或批准记录。
- 原因：用户明确依据类型其实是可信度，人工手补统一为一个可信度、不做区分；并明确规则整理与设计稿规范化是两件事，不能混在一起。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：153 项程序测试通过；锚点不变。规则整理方法仍未用真实组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T12:50:35+08:00｜规则整理：写清人工手补的核实步骤

- 改动：rule-organization.md「补充与重跑」——把“核实过才改标”一句换成两步：待确认→观察现状（本次自己读回节点 ID、祖先链、属性或主组件实例，对得上才标）；观察现状→已确认（线上真实入口操作记录、业务场景四格齐；属性/状态/边界实读直接标已确认（实读））。读不到或对不上保持待确认并把差异写进「当前需整理统一的地方」；用户明确原文或批准记录须在「整理依据」写出位置；核实证据写进「整理依据」，没核实不改标。
- 原因：用户指出“怎么核实并没有说清楚”。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：153 项程序测试通过。规则整理方法仍未用真实组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T14:28:39+08:00｜规则整理：依据类型只记来源，取消核实升级链

- 改动：rule-organization.md「补充与重跑」——删掉两步核实升级（待确认→观察现状→已确认）；改为依据类型只记来源、不是等级、不做升级。人工手补一律「待确认」且是终态；本次实读另起一条「观察现状」不覆盖人工那行；线上找不到、对不上、线上没按设计写都属正常结果，写进「当前需整理统一的地方」，不阻塞不改标；「已确认」只给用户明确原文/批准记录或线上入口实际操作记录（四格齐）。红线同步：组合规则须有本次实读节点与祖先链；业务场景「已确认」须有用户原文/批准或线上操作记录。
- 原因：用户指出原逻辑会陷入死循环——人工给的线上可能找不到、对不上；线上记录也可能没按设计写，不能当核实标准。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：153 项程序测试通过。规则整理方法仍未用真实组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T15:07:16+08:00｜规则整理：待确认靠人确认关闭，不靠线上证据

- 改动：rule-organization.md「补充与重跑」——人工手补仍一律「待确认」，但补关闭路径：用户本人或用户指定的产品/设计负责人确认后改标「已确认」，在「整理依据」写清确认人、日期、确认条目与原文位置；线上实际操作记录为另一条路，没有不影响人工确认关闭；线上找不到/对不上/没按设计写只进待统一，不阻塞；「待确认」是条目标签，不阻止设计文档交付。
- 原因：用户指出上一版把待确认做成终态，组件会一直停在待确认。
- 涉及文件：skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：153 项程序测试通过。规则整理方法仍未用真实组件跑过。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-17T15:58:31+08:00｜README 旧三类表对齐现行三块内容

- 改动：README「会交付什么 → Figma 画布产物」表由旧三类（组件资产与状态展示 / 中文组件规则 / 基础用法与示例）重排为现行三块：业务规则页 Rules（通用组合规则 + 业务场景两层）、示例翻译页 Examples（英文示例页逐项翻译）、中文 Components（与英文 Components 逐项对应）；表下补“三块正式交付内容为以上三类，同在英文原稿左侧从左到右 Rules、Examples、Components；组件资产与状态矩阵另行检查，不计入这三块”。命名表补「中文 Components 根名称及标题」一行，figma-naming.md 同步补「中文 Components 根及其可见标题」规则行。
- 原因：旧表仍写 Rules 是英文忠实译文、业务片段放 Examples、三类不含中文 Components，与 SKILL.md、delivery-standard.md 现行口径冲突；用户要求对齐。
- 涉及文件：README.md；skills/bohr-component-docs/references/figma-naming.md；CHANGELOG.md
- 验证：153 项程序测试通过。未做真实 Figma 验收。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T14:47:00+08:00｜补充首行对齐、变体全覆盖及长文重排检查

- 改动：补充首行对齐、变体全覆盖及长文重排检查
- 原因：Switch 首轮只改组内实例，矩阵漏检，示例文字加长后覆盖后续内容
- 涉及文件：skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/no-screenshot-review.md, skills/bohr-component-docs/scripts/check_layout.py, skills/bohr-component-docs/scripts/test_layout.py；CHANGELOG.md
- 验证：160 项程序测试和 quick_validate 通过。以之前矩阵、组和本次示例共94个左侧对象读数复核，28个可见文案逐个实测长文与恢复。未扩展到纯观感和其他端侧。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T15:07:19+08:00｜新增组件六类属性 JSON 生成与来源校验

- 改动：新增组件六类属性 JSON 生成与来源校验
- 原因：供其他工具复用选型、组合、属性、尺寸、约束及案例，防止同名主组件和对齐容器被误用
- 涉及文件：skills/bohr-component-docs/scripts/component_snapshot.py, skills/bohr-component-docs/scripts/test_component_snapshot.py, skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/references/rule-organization.md；CHANGELOG.md
- 验证：入口检查有效，168 项单测通过。Checkbox 40、Switch 64 个变体均无缺项，二次生成逐字节一致。文献案例 10 个异源实例另列。未发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T15:12:56+08:00｜支持实例替换属性并核对默认主组件来源

- 改动：支持实例替换属性并核对默认主组件来源
- 原因：真实图标包装组件的 INSTANCE_SWAP 在两份基础样本中没有覆盖，需拒绝未解析或错绑的默认引用
- 涉及文件：skills/bohr-component-docs/scripts/component_snapshot.py, skills/bohr-component-docs/scripts/test_component_snapshot.py, skills/bohr-component-docs/references/component-snapshot.md；CHANGELOG.md
- 验证：修改前真实样本拒绝生成，新增正例失败。修改后 171 项测试通过，入口有效，包装组件 10 个尺寸均与实际内部引用匹配，三份样本重复生成一致。未逐项核对 1235 个推荐值。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T15:50:05+08:00｜修复组件扫描入口并阻止失败结果覆盖旧数据

- 改动：修复组件扫描入口并阻止失败结果覆盖旧数据
- 原因：帮助命令和导入均因缺少 re 报错。扫描应使用只读沙箱，且查询失败、组件集不符或错误对象不得记为成功。
- 涉及文件：skills/bohr-component-docs/scripts/scan_component.py, skills/bohr-component-docs/scripts/test_scan_component.py；CHANGELOG.md
- 验证：复现启动失败后修复，178 项测试通过，含 7 项新增回归。quick_validate 通过，直接读取的 Checkbox 8 个属性及 40 个变体转换后通过本地解析检查。CLI 子进程为模拟测试，未执行嵌套联网扫描。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T16:48:29+08:00｜先核对六类组件规则，再读取、生成和对比属性 JSON

- 改动：先核对六类组件规则，再读取、生成和对比属性 JSON
- 原因：区分确认规则、待确认建议、观察和冲突。让其他会话可复用只读采集与更新流程，避免误认同名图层、遗漏隐藏控件或把远程引用错判为异源。
- 涉及文件：README.md, skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/rule-organization.md, skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/scripts/README.md, skills/bohr-component-docs/scripts/component_snapshot.py, skills/bohr-component-docs/scripts/read_component.js, skills/bohr-component-docs/scripts/test_component_snapshot.py；CHANGELOG.md
- 验证：入口 80 行，quick_validate 通过，40 份 Markdown 相对文件路径无缺失。192 项测试通过。实际只读采集 Checkbox、Switch、图标包装组件 40/64/10 个变体并核对原尺寸，按指定范围读取引用，导出重跑字节一致且旧文件防覆盖。未执行全库扫描、整页视觉及线上业务验收、发布或宿主加载。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T16:58:00+08:00｜统一规则确认依据，补充插槽、独立主组件与整体尺寸的导出规则

- 改动：统一规则确认依据，补充插槽、独立主组件与整体尺寸的导出规则
- 原因：线上观察不代表人工确认。折叠面板插槽无默认值，独立主组件与容器不能虚构变体或子控件。
- 涉及文件：skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/references/rule-organization.md, skills/bohr-component-docs/references/document-template.md, skills/bohr-component-docs/scripts/test_component_snapshot.py, skills/bohr-component-docs/scripts/component_snapshot.py, skills/bohr-component-docs/scripts/read_component.js；CHANGELOG.md
- 验证：核对 Figma Accordion 插槽原值。196 项测试通过，3 份旧样本重复生成一致，40 份 Markdown 文件路径无缺失，quick_validate 通过。尚未全库验证、发布或安装。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-18T17:08:35+08:00｜明确分隔线零尺寸外框的证据要求，单列描边和渲染尺寸

- 改动：明确分隔线零尺寸外框的证据要求，单列描边和渲染尺寸
- 原因：Command 分隔线和 Separator 的两个方向都有真实单边零外框，不能以描边厚度补成布局尺寸
- 涉及文件：skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/scripts/read_component.js, skills/bohr-component-docs/scripts/component_snapshot.py, skills/bohr-component-docs/scripts/test_component_snapshot.py；CHANGELOG.md
- 验证：197 项测试通过，Figma 只读复验 3 条线并用构建脚本校验，git diff --check 通过。未做产品视觉验收、安装和发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-21T11:09:49+08:00｜按实际变体查询组件状态并列出一次只改一个属性的可选方案

- 改动：按实际变体查询组件状态并列出一次只改一个属性的可选方案
- 原因：属性值可分别存在但组合缺失，设计选型需区分精确命中、条件不全与无此组合
- 涉及文件：skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/scripts/component_options.py, skills/bohr-component-docs/scripts/test_component_options.py；CHANGELOG.md
- 验证：203 项单测及 quick_validate 通过。按 12 月 18 日快照逐项查询 1788 个节点及 268 种未见组合，均与清单一致。未重读线上或验收视觉、未安装。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-21T20:08:40+08:00｜复核文档按组件归组，收起子项及技术详情，区分待决策和已确认内容

- 改动：复核文档按组件归组，收起子项及技术详情，区分待决策和已确认内容
- 原因：原查询页按节点逐条列出，让同一个交互分散在多个入口
- 涉及文件：skills/bohr-component-docs/references/component-snapshot.md；CHANGELOG.md
- 验证：规则文档及差异已复核，203 项测试和 quick_validate 通过。展示与团队表另验，未发布或安装。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-22T17:34:35+08:00｜统一业务规则与示例翻译分工，按三块文档和独立资产四根验收

- 改动：统一业务规则与示例翻译分工，按三块文档和独立资产四根验收
- 原因：修正无英文原稿、跨端案例及局部修复的旧验收口径，防止漏检资产
- 涉及文件：skills/bohr-component-docs/validation/plan.md, skills/bohr-component-docs/validation/module-handoff-cases.md, skills/bohr-component-docs/scripts/test_package_contract.py；CHANGELOG.md
- 验证：隔离候选版 203 项单测和 quick_validate 通过，已核对模块交接与四根清单。未含并行开发的文档检查测试，未执行真实 Figma 或双端验收。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-22T17:41:47+08:00｜增加既有文档差异检查，核对章节位置和组件 JSON 实际状态

- 改动：增加既有文档差异检查，核对章节位置和组件 JSON 实际状态
- 原因：避免重复整理，把历史确认、中文文档完整性和资产差异分开判断。已声明但未提供的组合不能误报为采集失败。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/scripts/README.md, skills/bohr-component-docs/scripts/document_review.py, skills/bohr-component-docs/scripts/test_document_review.py；CHANGELOG.md
- 验证：215 项单测通过，包检查通过，181 处包内链接可达。32 页规则定位，Figma 68 页 284 项资产与 v7 的 1788 条实际记录对照无差异，268 个未提供组合保持缺失。未核验完整视觉、两端业务和新宿主加载。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-23T15:10:33+08:00｜明确翻译区样式变更后的中英文逐项复查要求

- 改动：明确翻译区样式变更后的中英文逐项复查要求
- 原因：在警告对话框修复中误将玻尔业务按钮覆盖到翻译区。需要对照英文原件检查变体、图层、链接和样式。
- 涉及文件：skills/bohr-component-docs/references/translation.md；CHANGELOG.md
- 验证：对照 Alert Dialog 修复前后实测，检查识别出 10 个示例位置或高度不匹配，页脚缺 3 项。翻译区和业务案例分开核对。检查 Markdown 内部链接与 git diff --check。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T14:40:22+08:00｜从 Dialog、Alert、Sonner 提炼业务组件扩展流程与验收规则初稿

- 改动：从 Dialog、Alert、Sonner 提炼业务组件扩展流程与验收规则初稿
- 原因：区分实例复用、属性、变体和独立主组件，明确讨论稿与正式资产的修改范围，保护翻译、原稿和人工内容，区分状态预览与实际业务案例。沿用三档验收并新增五项回归情境。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/component-extraction.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/rule-organization.md, skills/bohr-component-docs/references/source-and-triage.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：读回三组件已有整理记录。上传进度独立只读推演后澄清继承清单和业务案例取源边界。最终入口校验、215 项既有单元测试、198 处包内链接及 git diff --check 通过。新增五个场景未在 Figma 实跑，未复验 Web、桌面、视觉和宿主加载。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T15:05:15+08:00｜明确业务扩展七区顺序，补充基础译文归属、显隐与比例验证

- 改动：明确业务扩展七区顺序，补充基础译文归属、显隐与比例验证
- 原因：用户确认七区结构。对话上下文用量试跑发现业务扩展无单独英文来源，且隐藏子层保留的宽度不能用于判定实际比例。新增 E13 与 E14。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：Figma 独立试跑页 32022:1796 实测六档、两主题、两宽度、长短标签和显隐共96组，修复2个中文参照图标坐标，240条写前写后保护记录一致。42项记录校验通过。初次将中英文图标合并计数、无关历史人工验收混入，已按对象纠正并保留首轮。入口检查、215项现有测试、199个内部链接通过。单样本，不代表其他组件、完整视觉或Web及桌面实机验收通过。未安装和发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T16:02:18+08:00｜恢复三块正式交付，业务规则归 Rules，业务主组件和状态预览归 Components

- 改动：恢复三块正式交付，业务规则归 Rules，业务主组件和状态预览归 Components
- 原因：用户确认业务补充并入原文档。将翻译对照限定在 Examples 和基础组件，扩展子区按实际父链与引用验收，讨论稿仅作过程资料。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/delivery-standard.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：入口检查、215 项自动测试和 203 个包内引用通过。Figma 32022:1796 原位迁移，6 个业务变体与 14 个状态预览引用正常，96 组实例编辑及两种主题缩窄恢复通过，16 组中英内容一致。222 个来源节点无差异。验收记录 39 项，37 项通过，2 项端侧行为不适用。未验证纯视觉观感、线上行为或安装加载。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T16:56:02+08:00｜限定中文 Components 只放组件块，业务展示跟随 Rules 对应条款并核验真实嵌套引用

- 改动：限定中文 Components 只放组件块，业务展示跟随 Rules 对应条款并核验真实嵌套引用
- 原因：用户指出仅移动整块预览未建立业务与基础组件关联，组件区不应混入展示卡和属性说明。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/delivery-standard.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：Skill 结构、git diff --check 和 215 项单元测试通过。Figma 试跑页核对两套组件和原矩阵、18 个业务实例、96 组编辑与 16 组双语对照；37 项设计检查通过，2 项运行端不适用，记录校验通过。未评完整视觉及 Web 或桌面运行，未发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T17:28:28+08:00｜将已有组件和业务文字的组合限定在 Rules，按基础组件直接验收

- 改动：将已有组件和业务文字的组合限定在 Rules，按基础组件直接验收
- 原因：上下文已使用、数值和进度条只是一种业务排法。旧规则将排法当成组件变体，易误导为唯一布局。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/component-extraction.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：Skill 结构和 215 项测试通过，git diff --check 通过。Figma 进度条试跑页组件区只留基础组件及原矩阵。15 个直接引用、90 组明暗与宽度测试通过。34 项设计检查通过，两项端侧不适用，记录校验通过。未验收完整视觉及端侧运行，未发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T17:42:45+08:00｜核对中文组件布局、实例容器及属性键，补充 Progress 归零后切换检查

- 改动：核对中文组件布局、实例容器及属性键，补充 Progress 归零后切换检查
- 原因：试跑稿与正式稿外形相同，但多出试跑组件集、属性键不同，且零值隐藏覆盖会阻碍切回非零档。
- 涉及文件：skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/validation/plan.md；CHANGELOG.md
- 验证：本地检查与 215 项测试通过。对照同库七个组件。Progress 试跑页与正式中文稿 49 节点逐项核对，保留授权的蓝色，60 次属性切换和还原、90 组布局复验通过。36 项设计检查通过，端侧两项不适用，记录校验通过。未做完整视觉验收或发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T19:53:28+08:00｜将通用组合与状态补充到 Examples，分别验收原稿区与补充区

- 改动：将通用组合与状态补充到 Examples，分别验收原稿区与补充区
- 原因：用户确认保留英文示例和布局，通用状态移入 Examples，Rules 聚焦选型、行为与业务场景，Components 只放组件块。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/component-extraction.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/references/scenario-evidence.md, skills/bohr-component-docs/references/page-completeness.md, skills/bohr-component-docs/references/delivery-standard.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/module-handoff.md, skills/bohr-component-docs/references/rule-organization.md, skills/bohr-component-docs/references/document-template.md, skills/bohr-component-docs/references/bohrium-button-template.md, README.md, skills/bohr-component-docs/validation/plan.md, skills/bohr-component-docs/validation/module-handoff-cases.md, skills/bohr-component-docs/references/task-evidence.md；CHANGELOG.md
- 验证：Figma Alert 独立试跑稿 32078:11988，原区 27 个示例和布局保持，新增明暗各 14 个示例，真实嵌套按钮与 28 个实例开关复原通过。检查 44 处图标、页脚顺延及链接。69 项记录校验通过，端侧 2 项不适用，未重测线上及像素外观。215 个自动化测试通过，159 个文档相对链接文件存在，git diff --check 通过。未发布、安装或同步 Obsidian。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T20:02:54+08:00｜Examples 只精选关键用法，保留 Rules 条款下的组合、状态与布局对照

- 改动：Examples 只精选关键用法，保留 Rules 条款下的组合、状态与布局对照
- 原因：用户纠正全量搬移的方向，要求参考新复制的英文示例，避免新增状态矩阵，验收需检查插槽实际可见内容。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/component-extraction.md, skills/bohr-component-docs/references/acceptance.md, skills/bohr-component-docs/references/translation.md, skills/bohr-component-docs/references/document-review.md, skills/bohr-component-docs/references/scenario-evidence.md, skills/bohr-component-docs/references/page-completeness.md, skills/bohr-component-docs/references/delivery-standard.md, skills/bohr-component-docs/references/delivery-contract.md, skills/bohr-component-docs/references/module-handoff.md, skills/bohr-component-docs/references/rule-organization.md, skills/bohr-component-docs/references/document-template.md, skills/bohr-component-docs/references/bohrium-button-template.md, README.md, skills/bohr-component-docs/validation/plan.md, skills/bohr-component-docs/validation/module-handoff-cases.md, skills/bohr-component-docs/references/task-evidence.md；CHANGELOG.md
- 验证：独立 Alert 试跑页按用户复制的 32089:4739 核对明暗各 14 条原例，分别接排 3 条精选实例。恢复 Rules 的 16 个实例，核对原组件引用、可见文字、间距和跳转。48 项记录检查通过，2 项端侧不适用。215 个自动化测试通过，159 个相对链接目标文件存在，git diff --check 通过。没有重新实测线上行为或截图。未发布或同步安装副本及 Obsidian。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-24T20:32:06+08:00｜正式纳入业务组件扩展流程，按用户筛选与主题配对同步已通过的试跑稿

- 改动：正式纳入业务组件扩展流程，按用户筛选与主题配对同步已通过的试跑稿
- 原因：保护人工删改、既有规则及正式组件引用，区分原例、授权排除项和新增用法，防止重复迁入或引用试跑资产
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/business-extension.md, skills/bohr-component-docs/references/translation.md；CHANGELOG.md
- 验证：215 项自动测试通过。3 个修改文件的 62 处内部引用和锚点检查通过。Sonner、Progress、Kbd 正式中文稿分别完成 42、28、46 项记录校验，原稿保护核对一致，已复核 Alert 深浅各 14 例。未新做线上实机或截图验收，KbdGroup 隐藏首键的历史问题保留。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-25T10:54:46+08:00｜在正式验收入口检查玻尔中文示例页的页脚主组件引用

- 改动：在正式验收入口检查玻尔中文示例页的页脚主组件引用
- 原因：原脚本只验证 Examples 分组和证据登记，修复前四份静态页脚记录均可通过。复用现有实例引用校验，在 B 组检查唯一可见页脚、来源、父链、实例覆盖和宽高模式。
- 涉及文件：skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/read_component.js, skills/bohr-component-docs/scripts/test_delivery_manifest.py, skills/bohr-component-docs/references/bohrium-button-template.md, skills/bohr-component-docs/references/task-evidence.md；CHANGELOG.md
- 验证：222 项自动测试通过，修改文件内部链接及 git diff --check 通过。修复前四份旧记录缺证据均被拦截，静态页脚回放均被拒绝，Figma 正式 Sonner、Alert、Progress 和 Kbd 的页脚读回均通过专项检查。未做整库或客户端复验。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-25T11:19:32+08:00｜中文 Examples 验收增加中文页头主组件引用检查，保留各页标题、说明和链接

- 改动：中文 Examples 验收增加中文页头主组件引用检查，保留各页标题、说明和链接
- 原因：旧脚本只校验页脚，中文文案仍引用旧 Header 时能通过验收。按 Utility 中文页头 31899:1808 校验实例和位置。
- 涉及文件：skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/read_component.js, skills/bohr-component-docs/scripts/test_delivery_manifest.py, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/references/bohrium-button-template.md；CHANGELOG.md
- 验证：新增异常用例在旧脚本下出现 10 处漏检，修改后 229 项测试通过，git diff --check 通过。Figma 只读复核 Utility 模板页头页脚通过，Sonner、Alert、Progress、Kbd 页脚通过，五页均未引用中文页头（含 Button），Button 页脚也未通过。未修改设计稿，未全库扫描。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-25T11:26:05+08:00｜统一中文 Examples 页头页脚的模板说明和验收入口

- 改动：统一中文 Examples 页头页脚的模板说明和验收入口
- 原因：Button 旧实例只参照布局，避免复制模板时误将旧主组件作为验收依据。
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/acceptance.md；CHANGELOG.md
- 验证：229 项测试通过，入口校验通过，43 份 Markdown 的 228 条相对链接（含 51 个锚点）可达，git diff --check 通过。本次只修正文档指引，未改 Figma。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-29T11:01:39+08:00｜组件 JSON 纳入第五项正式交付，增加页面索引、资产和引用校验

- 改动：组件 JSON 纳入第五项正式交付，增加页面索引、资产和引用校验
- 原因：组件修改后同步刷新属性、规则和实例映射，避免设计稿与本地数据脱节
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/scripts/check_json_delivery.py, skills/bohr-component-docs/scripts/test_json_delivery.py；CHANGELOG.md
- 验证：233 项单测通过，68 页 280 份资产通过交付校验和精确查询，6 项异常检查通过。已回读飞书 68 项。未做业务实测、安装或发布。
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。

## 2026-12-29T11:21:26+08:00｜组件修改统一收尾自动核验第五项 JSON，核对独立来源并拦截漏交

- 改动：组件修改统一收尾自动核验第五项 JSON，核对独立来源并拦截漏交
- 原因：普通局部修改容易漏检，单靠摘要无法发现正文、实例及资产内容偏差
- 涉及文件：skills/bohr-component-docs/SKILL.md, skills/bohr-component-docs/references/component-snapshot.md, skills/bohr-component-docs/references/task-evidence.md, skills/bohr-component-docs/scripts/check_evidence.py, skills/bohr-component-docs/scripts/check_json_delivery.py, skills/bohr-component-docs/scripts/test_check_evidence.py, skills/bohr-component-docs/scripts/test_json_delivery.py, skills/bohr-component-docs/scripts/test_component_closeout.py；CHANGELOG.md
- 验证：237 项测试通过，68 页 280 资产离线复查通过，Button 普通收尾 8 轮按预期通过或拦截，未做业务实测
- 记录范围：本地 Git；本次不推送 GitHub，不同步安装或发布卡片。
