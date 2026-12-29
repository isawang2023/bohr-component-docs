# 组件属性 JSON（版本 1）

先按[规则先行](rule-organization.md#规则先行)核对每一条设计判断，再把已核对的组件资料交给设计工具或其他 Agent。每个权威组件集或独立主组件单独生成，保留原始读取和有来源的人工说明。生成成功仅表示输入满足下列结构和关系检查。业务确认、视觉验收和发布各自单独记录。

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

## 使用规则与更新

- 选型、组合、约束逐条保留 status。pending 是待确认建议，observed 只说明实际读到的结构或状态，conflict 是未解决差异。不得把三者当成已批准要求。旧资料缺状态时，先查原确认记录再填写。无法确认的条目默认 pending，原文件不改。
- 仅对有明确人工确认的规则填 confirmed 和 confirmation，附 actor（确认人）、date、scope（哪条规则、什么范围）、locator（原文位置）。先核对确认人及范围，脚本仅检查字段，不验证身份。
- 案例沿用上表三种状态。observed 另附 entry、action、outcome 和可见实例依据，仅对本端本次操作有效。端侧业务验收仍按[场景证据](scenario-evidence.md)执行。案例不能自动升级成通用规则。
- 六类字段始终保留。选型、约束缺少依据时用空数组，在 gaps 中以字段名为键写明原因。组合与案例缺失也要记录原因，可沿用旧资料的独立缺口记录。不要以测试说明填充选型。
- 规则或组件变更后，用新的文件名导出并与上版比较。先核对变化涉及的规则，列出新增、变化、失效和影响。原文未变但已失去来源的规则也要列出。已经人工确认的内容不得批量改写。不得把差异清单直接同步到 Figma、飞书或安装目录。

## 跨组件适用规则

- 按文件、页面和节点 ID 定位。父组件、子项和独立主组件分别记录，变体只在所属集内记录。中文翻译副本、示例、测试稿不升为独立规范。来源有歧义时保留候选，不凭名字选定。
- 独立主组件没有变体轴，按自身记一行，axes 为空。SLOT 保留推荐项和已声明的值。未声明默认值时不补默认值，推荐项不等于限制或业务默认。
- 组件本身即测量对象时，明确传 measurement 为 whole，记录整体宽高，control_id 和 control_px 留空。有独立控件时仍须测子层。定位失败不能改成 whole。
- 分隔线的外框可能只有一边为零。仅在整体测量时，核对唯一可见 LINE 子层、有效描边和实际渲染边界后，允许 row_px 保留单边零（四位小数）。另记 line 的子层 id、type、visible、描边厚度 stroke_px 和渲染尺寸 render_px。不可把描边厚度填成布局高度或宽度。普通控件的宽高必须为正。
- 颜色、字体、间距等公共规则引用[公共依据](shared-rules.md)，不从样本倒推。选择、组合、约束或案例未能取证时在 gaps 逐项说明，禁止把空缺当成禁止使用。
- 清单分别标明页面、实际资产数、生成数和待核对原因。一个主集不能代表整页。业务待定项跟随条目，不阻断可独立核实的属性。缺口影响通用规则或来源身份时，先处理再导出受影响项。

## 面向设计师的复核文档

- 目录按设计师选用的组件组织，一个组件只出现一次。按来源页和组件关系归组，若同页有多个独立用途则逐个核实。容器、子项、状态与示例在同一页解释。搜索子项也返回所属组件。同名的参考版、历史副本和工具资产不另作主入口。
- 先用中文说明适用场景，再按用户操作顺序说明界面反馈，将需要决定的问题集中列出。区分已确认规则、设计建议和观察结果。相同案例在同一组件下只展示一次，保留来源和验证范围。
- 属性名、节点、逐变体尺寸和缺失组合按需展开。保留原始 JSON 和父子关系，逐个核对主目录无重复、检索可定位、所有来源可查。不要用文件数代替组件数。

## 只读采集

在获得授权的 Figma 宿主中加载[采集脚本](../scripts/read_component.js)，在脚本前加一行 `const request = <实际 JSON 对象>;`，用宿主对同一个 fileKey 执行。一次只读一个页面。不得把节点名或用户输入拼成代码，参数用 JSON 序列化。

1. 取组件集。传 fileKey、page（页面 ID）、setId（本地组件集或独立主组件 ID）、controlName（已核实的实际控件层名）。若控件和内部图层同名，可通过 excludeParent 排除特定父层，也可用 controlIds 指定各变体实际控件 ID。缺失或多解时先查图层，不按顺序猜测。输出保存为 source.json。实例替换的推荐项只保留数量。
2. 取引用。按页面传 fileKey、page、setId、setKey（上一步返回的 key）和 roots（选定区块 ID 列表）。每页输出单独的引用文件。返回的是所选范围，不能宣称查完所有页面。返回过大时拆分核对，缺项不得标作读全。
3. 仅以本集 ID 或已核实的发布标识识别来源。远程引用需要组件集 key 和变体 key 均匹配，保留原主组件 ID 和本地映射 local_variant。匹配不证明内部样式版本一致。无主组件、标识冲突或重复根均须核对。每个实例的 hidden 记录从实例到所选根之间隐藏的节点。缺字段为未知，空数组仅表明这段路径未隐藏，不证明整页视觉可见。
4. 组合规则必须有逐项实例依据。案例里的隐藏控件不能当作用户可操作的证据。若缺少对应端的真实操作，只记录设计示例及待确认状态。

## 生成

先按[规则整理](rule-organization.md)取源。scan_component.py 的汇总缺少逐变体测量和实例祖先链，需要再读 Figma 节点。准备源文件和规则说明两份 UTF-8 JSON，可另附分页面引用文件，脚本本身不连接 Figma。

- source.json 提供 fileKey、page、name、id、def、variants、refs。def 是组件属性定义，当前支持 VARIANT、BOOLEAN、TEXT、INSTANCE_SWAP、SLOT。variants 每项含 id、axes、outer（宽高数组）、control（id、name、size 宽高数组）。refs 每项含 id 和 matches。每个匹配项含 id、main 和 chain，按实例到祖先顺序列出 [节点 ID, 名称, 类型]，包含目标祖先。页面作为根时保留页面节点。
- 对于 INSTANCE_SWAP，须通过默认值 ID 查询实际主组件，并把 id、type（COMPONENT）、name、key、remote 存到 targets[完整属性名]。如果所测控件直接绑定该属性，记录变体的 binding.mainComponent 和 control.main 供交叉核对。输出的 swap_targets 只证明默认引用。推荐列表未完整读取时在约束里写明范围，禁止推断全部可用。
- notes.json 提供 file_key、component_set、read_date（YYYY-MM-DD）、selection 和 constraints（均为 text、source 对象数组）、combinations（node、text）、cases（title、platform 为 Web 或 Desktop、node、root、source、date、status）。日期在来源说明中区分读取日与业务观察日。没有证据时组合或案例可传空数组，另记缺口。轴组合有缺失时提供 gap_reason。
- 运行下方命令。输出文件必须尚不存在。同名组件须核对主组件 ID。混用、缺失或类型不支持时，单列原始证据待核对，禁止替换成近似变体或自动补全。重跑写入新文件后比较差异。

```sh
python3 -B scripts/component_snapshot.py source.json notes.json component.json
```

附加引用文件可重复使用 `--refs`。有上版时指定 `--compare`，标准输出为差异数组，忽略读取日期变化。对比同文件同组件集，按变体 ID 检查尺寸。规则列表按整组比较，须逐条复核。保留旧文件，命令失败时不得采用差异输出。

```sh
python3 -B scripts/component_snapshot.py source.json notes.json updated.json --refs page-a.json --refs page-b.json --compare component.json
```

## 选择已有状态

先定位本次所用的主组件或子项，核对来源和日期。只查当前资产的变体属性。文本、显隐开关、插槽和实例替换另从 properties 查。用[状态查询脚本](../scripts/component_options.py)读取一份已有 v1 文件。下面用 Tabs 举例。

```sh
python3 -B scripts/component_options.py tabs.json '{"Variant":"Line","Orientation":"Vertical"}'
```

- exact 表示这组值有实际节点，仍须核对使用条件。partial 表示条件不全，保留所有匹配项，即使只剩一项也不擅自补选。
- absent 表示快照中未见。alternatives 按属性分别列出只改这一项时出现过的值，不可把不同替代方案拼成一个状态。保留原需求，先确定可以改变的条件。例中坚持竖排可核对 Default，保留 Line 则查默认方向。两项都固定时登记缺口。
- 轴名、值或快照有误时先核对来源。属性列表里的取值不能任意组合。将实际取值范围作为 observed 记录在约束中，另用 pending 标注业务取舍。用户确认须限定范围，原有差异、案例及其证据需保留。不要把缺少独立变体写成禁止使用或线上不支持。

## 第五项交付与增量更新

完整整理按资产与状态矩阵、规则、中文组件、示例、组件 JSON 五项交付。前三块画布文档及四个 Figma 检查位置保持原有结构，JSON 独立保存。只读咨询不改交付。仅导出时不改画布。限定局部修复时仅重建受影响的数据及索引。

1. 先固定文件、页面、权威组件集或独立主组件 ID、实际变体数和规则与示例定位。按读取证据建立独立 inventory.json，保留原始读回。先与旧清单比较新增、删除、迁移、失效和人工确认，不按同名自动替换。对引用方也检查影响。
2. 属性、状态或尺寸变化更新 v1 快照。规则变化同步选型与约束。实例、示例或案例变化同步组合、主组件 ID 及出处。按当前证据重建页面入口和查询索引，核对每一处变化。只变排版且数据无差异时记录比对结果。历史端侧记录保留日期和原结论，不补造实测。
3. 包根 index.json 含 file_key 和 pages 数组，每项含 page、path、sha256。页面文件含 file_key、page、kind、rules（node、text）、examples（node、instances）、assets、references、evidence_sha256。assets 每项含 id、path、sha256，路径相对包根，指向独立 v1 文件。仅规则页用 rules，组合引用页用 references 并列出依赖页面 ID，二者 assets 为空。普通页 kind 为 assets。无独立示例时 node 为空并注明原因。有效主组件缺失不得改报规则型。
4. inventory.json 含 file_key、pages。pages 按页面 ID 索引，每页记录 kind、rules 和 examples 节点 ID、assets（主组件 ID 到变体数的映射）、evidence_sha256（当前核对证据的 SHA-256）。从原始依据独立建立，不能从待验包倒推。修改任务走[统一收尾](task-evidence.md#收尾)。仅独立复查数据包时可运行 `python3 -B scripts/check_json_delivery.py bundle inventory.json`。另核对结构、实际属性和变体、实例父链、规则语义与来源。缺项、失效或读取失败保留缺口，不得以旧数据或脚本成功代替本次通过。
5. 每次记录组件 ID、版本、路径、变更和生成、验收两种状态。按工作区同步约定更新总览「组件 JSON / JSON」和对应唯一明细，回读五项及进度公式。无授权只登记本地。保留人工记录，业务实测独立。仅有第五项通过不推定其余项通过。

### 独立取源文件

在任务目录下保留原始回读记录。每次修改后从本次回读生成以下核对数据，未变化部分需有可复用依据。禁止从待验 bundle 复制或反推。文件名中的节点 ID 将冒号替换成短横线。

- evidence/页面ID.json 的 rules 对象含 id（页面）、r（规则节点）、e（示例节点）、issues（未解决问题列表）、text（按顺序的节点 ID 与原文对）、instances 和 exampleInstances（规则与示例实例映射）。有多展示页或归属修正时保留顶层 chart 或 resolution。用该文件实际字节计算 evidence_sha256。
- evidence/assets/页面ID/资产ID.json 按本规范 v1 从独立回读整理，保存来源、属性、尺寸、覆盖、选项、组合、约束、用例和适用的交换目标及缺口。引用型页面在清单 references 或 evidence/references/页面ID.json 登记来源页 ID 数组。
- bundle/index.json 指向 pages/ 下的页面记录，页面记录再指向 data/ 下的资产快照。同步修改受影响的正文、实例映射、资产、各级摘要和相关预览，再复核差异和台账。脚本只比较提供的文件，不能识别源记录和交付包同时停留在旧版本的情况。
