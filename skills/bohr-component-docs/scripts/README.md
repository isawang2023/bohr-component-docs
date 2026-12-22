# 自带程序与外部工具

本目录提供只读采集、离线生成和证据检查。读取 Figma 需要已授权的宿主工具。预算实验已暂停。

| 内容 | 职责 | 不证明什么 |
| --- | --- | --- |
| `scan_component.py` | 通过 Codex CLI 做初步盘点。无授权或缺工具时直接用宿主读取 | 汇总不代替逐变体测量 |
| [read_component.js](read_component.js) | 通过 Figma 插件接口读取指定组件集或指定区块的实例来源 | 只读指定范围，不搜索整库 |
| [component_snapshot.py](component_snapshot.py) | [生成和对比六类属性](../references/component-snapshot.md)，强制保留已有输出文件 | 不能确认业务含义或自动同步安装版 |
| [document_review.py](document_review.py) | [核对既有文档](../references/document-review.md)的位置、章节顺序及实测资产与 JSON 的差异 | 不推断缺失内容，不修改画布或验收状态 |
| [check_layout.py](check_layout.py) | 复核首行中心、长文重排和恢复数据 | 不代替完整视觉验收 |
| `check_evidence.py` | 核对安全记录（逐字段保护、问题处置与人工复核版本）、声明档位及用户依据字段、四根独立映射、两端场景、检查项、结果版本及证据引用 | 不认证证据真实、来源穷尽、视觉质量或业务行为 |
| `test_check_evidence.py`、`test_business_evidence.py`、`test_online_execution.py` | 使用测试数据检查校验器逻辑 | 不等于真实 Figma 或线上运行验收 |
| 宿主提供的外部 Figma 工具 | 由 Agent 调用，读取和修改获授权的 Figma 文件 | 安装本 Skill 不会提供连接、权限或自动执行能力 |

可从 Skill 目录执行；从其他工作目录启动时，将下列脚本路径替换成已解析的 Skill 绝对路径，任务路径也用实际绝对路径。路径含空格时按当前执行环境正确传参；不要把示例占位符直接执行。无终端环境按 [受限处理](../references/platform-compatibility.md#缺少能力时) 保存待运行项：

```sh
python3 scripts/check_evidence.py /任务目录/contract.json /任务目录/report.json
python3 -m unittest discover -s scripts -p 'test_*.py'
```

校验器参数与退出状态见 [证据记录](../references/task-evidence.md#收尾)。真实 Figma 操作按 [平台能力核对](../references/platform-compatibility.md#操作规范与能力映射) 加载当前平台的操作规范；有 `figma-use`、`figma-generate-library` 时按任务读取。操作后由 Agent 独立读取最终产物，不能用写入参数冒充读回结果。

Figma 模板和库资产保留在 Figma；本 Skill 保存使用要求与来源指引。任务记录保留在工作区，不写进程序或安装副本。本次结构整理没有新增自动修图标、自动补状态或自动验收能力；后续工具需按真实失败案例另行验证。

## 已暂停的实验草稿

`validation_guard.py`及其测试保留为未启用的历史实验，不属于当前组件流程，不要求初始化账本、预留名额或先执行门禁。当前仍使用`check_evidence.py`核对验收记录；它不代替真实交付检查。

当前记录格式及旧记录迁移见 [交付合同](../references/delivery-contract.md#当前记录格式schema_version-2)。test_package_contract.py 为本轮新增合成反例；历史预算实验仍停用。脚本不能认证用户依据真实或源清单穷尽，不能替代实际读回。

## 当前安全记录

新任务须保存assurance_version=1及report.assurance，见 [问题与保护证据](../references/issue-and-protection.md)。CLI始终检查，不提供跳过开关。`task_assurance.py`仅核对本地记录；不能认证人工身份、工具真实性或自动豁免布局变化。Python validate默认执行相同安全检查；显式require_assurance=False只供历史单元测试，不能代表当前完整流程通过。新增test_task_assurance.py验证仅摘要、字段漏读、隐藏几何漂移、问题漏处置、人工自批、版本过期与局部范围边界。

## 派生布局分类

`derived_layout.py`仅校验写前登记的hidden-centered-x和intrinsic-text-size两种模型；输入、关联E证据和限制见 [派生判定](../references/derived-layout.md)。`test_derived_protection.py`包含有据重算、任意/可见漂移、文字/样式/引用变化、隐藏状态/父链、多个布局子项、测量缺失/过期/复用及溢出等合成正反例。check-result.protection_analysis保留已分类差异，不把通过改写为无变化。
