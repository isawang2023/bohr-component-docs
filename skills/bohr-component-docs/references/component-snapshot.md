# 组件属性 JSON（版本 1）

用于把已核对的组件资料交给设计工具或其他 Agent。每个组件集单独生成，保留原始读取和有来源的人工说明。生成成功仅表示输入满足下列结构和关系检查。业务确认、视觉验收和发布各自单独记录。

## 输出的六类信息

| 字段 | 内容 | 使用限制 |
| --- | --- | --- |
| selection | 选型条目 text、source | 保留规则出处 |
| combinations | 组合用途、节点和实例父链 | 仅收录能追溯到本组件集的真实实例 |
| properties | Figma 原始属性名、类型、默认值、选项 | 组件默认值不代表业务初始状态 |
| dimensions | 每个变体的轴、整行尺寸 row_px、控件节点和尺寸 control_px | 宽高单位 px。控件取实际轨道或方框，排除对齐容器 |
| constraints | 边界、替代关系及出处 | 未确认场景不得转为通用规则 |
| cases | 案例节点、平台、日期、状态、实例及主组件 ID | pending 待确认，conflict 有差异，observed 表示有观察记录。均不自动获得人工确认 |

另有 schema_version、source（文件、页面、组件集、读取日期）和 coverage（轴取值组合总数、变体数、缺失组合及原因）。图层 ID 只在同一文件中解释。

## 生成

先按[规则整理](rule-organization.md)取源。scan_component.py 的汇总缺少逐变体测量和实例祖先链，需要再读 Figma 节点。准备两份 UTF-8 JSON，脚本本身不连接 Figma。

- source.json 提供 fileKey、page、name、id、def、variants、refs。def 是组件属性定义，当前支持 VARIANT、BOOLEAN、TEXT、INSTANCE_SWAP。variants 每项含 id、axes、outer（宽高数组）、control（id、name、size 宽高数组）。refs 每项含 id 和 matches。每个匹配项含 id、main 和 chain，按实例到祖先顺序列出 [节点 ID, 名称, 类型]，包含目标祖先。页面作为根时保留页面节点。
- 对于 INSTANCE_SWAP，须通过默认值 ID 查询实际主组件，并把 id、type（COMPONENT）、name、key、remote 存到 targets[完整属性名]。如果所测控件直接绑定该属性，记录变体的 binding.mainComponent 和 control.main 供交叉核对。输出的 swap_targets 只证明默认引用。推荐列表未完整读取时在约束里写明范围，禁止推断全部可用。
- notes.json 提供 file_key、component_set、read_date（YYYY-MM-DD）、selection 和 constraints（均为 text、source 对象数组）、combinations（node、text）、cases（title、platform 为 Web 或 Desktop、node、root、source、date、status）。日期在来源说明中区分读取日与业务观察日。没有证据时组合或案例可传空数组，另记缺口。轴组合有缺失时提供 gap_reason。
- 运行下方命令。输出文件必须尚不存在。同名组件须核对主组件 ID。混用、缺失或类型不支持时，单列原始证据待核对，禁止替换成近似变体或自动补全。重跑写入新文件后比较差异。

```sh
python3 -B scripts/component_snapshot.py source.json notes.json component.json
```
