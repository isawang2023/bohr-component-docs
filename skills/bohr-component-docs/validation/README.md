# 维护与验证材料

仅在维护 Skill、回归失败案例或检查跨组件一致性时读取。日常组件任务从 SKILL.md 按需选路。

- [验证方案](plan.md)：分层验证、真实执行与放行边界。
- [图标验证用例](icon-validation-cases.md)：专项测试输入。
- [历史 Composer 验证](history/validation-composer-2026-10-29.md)与[历史改进建议](history/skill-improvements-2026-10-29.md)：保留原始结论与失败；建议不自动成为现行规则，历史通过不证明本版本通过。

本次任务原始记录放工作区任务目录，不持续加入本目录；只将可复用的测试案例纳入维护材料。

- [跨平台回归题](platform-cases.md)：平台加载、依赖映射、受限能力及路径可移植性；按实际执行层级报告。
- [模块交接回归题](module-handoff-cases.md)：同一 Skill 的职责分工、证据版本、部分接收和缺项回流；只读推演不证明真实 Figma 运行通过。

- 问题闭环与逐字段证据：`scripts/test_task_assurance.py`为合成正反例；真实历史失败及当前未解问题留工作区统一问题台账，不混入可发布包。机制与人工反馈统一登记不等于已自动阻止所有交付错误。

- [派生保护回归](derived-layout-cases.md)：`scripts/test_derived_protection.py`。合成验证两种有证据派生路径与严格拒绝路径；不沿用历史Figma回归为本版通过。最新真实三档、人工审核及宿主加载须另证。
