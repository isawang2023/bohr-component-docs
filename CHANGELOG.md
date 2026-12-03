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
