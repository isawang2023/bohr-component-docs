# 派生布局保护判定

用于解释受保护节点的计算读数变化，不授权修改旧稿，不放宽忠实翻译、真实业务取源、Button模板对齐三项门槛。默认逐字段严格一致；只有下列模型在完整证据上验证成立时，才将精确节点的精确字段分类为“受证派生变化”。其他字段、未声明变化、缺证据和未知模型继续拒绝。

## 写前登记，写后分类

在原contract的protection_scope中保留全部实际字段，不能删除原始坐标或尺寸。操作前另登记：

```json
{"derived_layout":[{"id":"file/文字节点","model":"hidden-centered-x","fields":["x"],"layout_check":"E-对应布局检查"}]}
```

id必须与保护快照中的稳定ID一致；parent/children也使用同一ID体系。一个节点只能一条策略；不支持任意允许值、范围、容差、忽略字段或整节点豁免。不能在看到失败后篡改原contract，将旧失败改成成功；新规则要另建回归，保留旧版与差异。

layout_check必须对应适用E检查；report该项为当前revision通过，derived_targets列明该保护节点ID，并保存实际原始证据。E检查仍需按原模板和无截图检查要求执行，不是为了派生模型增加一个虚假“通过”。模型通过不替代模板、溢出、裁切、错位或业务/人工验收。

## 模型一：hidden-centered-x

只允许TEXT的x；必须同时满足：

- 文字、字体、字号、绘制颜色/绑定、宽高、y、层级及所有其他已保存字段保持一致，相关字段实际读全。
- layoutPositioning=AUTO，父容器为HORIZONTAL/CENTER；左右padding相等且非负，父宽及文字宽为有限正数，文字能放入内容区。
- 父容器、祖先字段前后相同。读取完整无环父链至根（parent=null）或PAGE；至少一个受保护节点visible=false，不能自行写“隐藏”。PAGE可仅保存type/parent等必要边界字段，不把本次获授权新增节点的页面children误设为不可变。
- 父children完整、唯一、双向父链正确；每个子项的可见性和可见子项的布局参与状态均有实际值。目标必须是唯一可见、AUTO参与布局的子项；其他可见AUTO子项存在时不能套此公式。
- 两次x各自必须精确等于父paddingLeft或(parent.width-text.width)/2；居中值不能进入padding区域。任意坐标、可见节点漂移、ABSOLUTE定位、缺父对齐或可见性信息均拒绝。

此模型覆盖隐藏快捷键从继承内边距到居中计算的读数变化，不允许移动旧稿。非对称padding、其他布局方向或多个布局子项不在当前模型范围，保留未通过，不能自编近似公式。

## 模型二：intrinsic-text-size

只允许TEXT的width和/或height；textAutoResize必须为WIDTH_AND_HEIGHT。固定尺寸、其他轴模式、未知尺寸变化不套此模型。

完整保存文字、fontName/fontSize/lineHeight/letterSpacing、fills/boundVariables、explicitVariableModes，以及measurementContext。context须包含fontsReady=true、renderer和非空resolvedFonts；前后环境和所有非派生字段一致。字段不存在不能补null冒充读全。每个涉及的尺寸还须在稳定父容器边界内；相关E验收继续核查实际版式。

除前后快照，还须在获授权的独立新副本测量，不能改保护对象或把目标自身读回重复充作独立测量。report.assurance中登记：

```json
{"derived_evidence":[{"id":"file/文字节点","measurement":{"path":"measurements.json","sha256":"实际摘要","locator":"该目标的四个独立测量"}}]}
```

测量文件：target=保护节点ID，revision=当前report.revision，samples恰好四条。before/after各两个不同新副本probe，四个probe互不相同且不属于保护范围；保存原始工具记录及副本定位供实际核验。每条包含phase、probe、inputs、probe_inputs、width、height。inputs必须精确等于对应阶段该节点的全部fields去掉width/height；probe_inputs保存测量副本实际读回的输入，须精确匹配源fields去掉width/height/parent/x/y/visible/layoutPositioning；这些排除项是副本身份和摆放差异，不是字体或内容豁免。不能只抄源描述而不读取副本。尺寸为有限正数，并与该阶段实际快照精确一致。只提供19/25允许值、一个副本、旧版本、不同字体或测量输入、无实际测量，均不放行。

源节点的measurementContext是实际采集元数据，不能把未知fallback字体写成已确认字体。无法取得可靠的字体环境或独立测量时，继续保留未验证；解释“可能自动重算”不等于通过。本模型不证明字体渲染视觉正确。

## 输出与限制

原始protection-before/after、protection-diff均保留。check-result的protection_analysis.derived_changes记录通过模型的实际前后差异；汇报“存在受证派生变化”，不能写“完全无变化”。模型不成立会给出原因，其他保护差异和相关问题台账仍按原规则失败回流。

校验器不连接Figma，不认证采集、测量副本、renderer、人工身份或E结论的真实性。实际取源、独立读回和审核不能省略。历史记录缺少新增输入时不追填猜测、不直接换revision；新建完整回归验证，不自动把历史P改判通过。
