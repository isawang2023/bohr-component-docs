# 正式交付标准

范围、档位、批准依据和证据表统一定义于 [交付合同](delivery-contract.md)，本文件只列正式产物及验收映射，不另定义完成层次。

## 三块内容

| 内容 | 要求 | 适用实际验收 |
| --- | --- | --- |
| 业务规则页 Rules | 独立根；内容分两层。**通用组合规则**：本组件与其它组件怎么搭、怎么嵌套，跨业务通用，须有节点证据，不冠业务场景名。**业务场景**：只写玻尔 Web 与客户端的真实使用，记录端侧与日期，“典型场景”用中文 Components 搭完整可编辑案例。区块库、参考区块与英文库样例只支撑组合规则，不得据此写业务场景 | P/A/B/C/E，业务涉及 D，适用 C1/C2 |
| 示例翻译页 Examples | 独立根；与英文示例页逐项对应，数量与顺序一致，含浅色与深色 | P/A/B/C/E，适用 C1/C2 |
| 中文 Components | 独立根；基础部分与英文 Components 逐项对应，有英文单词的翻成中文，没有单词的保持原样；版式与视觉逐节点对齐英文 Components 本身 | P/A/C/E，适用 C1/C2 |

业务补充规则放入 Rules。业务主组件、属性与状态和布局预览放入中文 Components 的[业务扩展子区](business-extension.md#最终产物放在哪里)。其实际资产用 assets 单独定位检查，不能另设第四块。讨论稿与原稿参照不计入正式交付。

Web 与 Desktop 是场景来源维度，contract/report/check-result 是本地记录，均不是新增设计交付物。未要求专文不增加 Markdown 交付分母。新业务案例不抵消矩阵或基础示例缺项。

设计文档档检验以上三块内容；业务真实性另报。整组件档必须同时完成两端取源、对应完整业务实例及全部实际验收；设计文档阶段通过不关闭整体缺口。纯局部任务只登记并检验授权范围内的真实节点及受影响项，不要求三块内容或 document_roots；单改文档段落不声明整套 component-documentation。完整任务的阶段或微批仍保留原档位及四根清单。

## 开工及收尾

完整设计文档和整组件档声明 component-documentation，document_roots 必须登记 assets/rules/examples/components 四个不同定位。每根使用独立检查 ID，检查项 document_role 与所属根一致，结果 target_root 对应其实际 file_key/node_id。assets 至少关联 A/C；rules 至少 A/B；examples 至少 A/B/C；components 至少 A/C；其余适用检查照常展开。

整组件档同时声明 business-cases，business_scenarios 分别关联 Web/Desktop 的适用 D 检查。设计文档或局部业务制作、实质修改、真实业务验收追加该类型，纯排版调整不产生新来源结论。未取得真实节点或场景时保留待完成，不为校验伪造 ID。

四根应分别保存 page、模板来源、内容映射及版本。脚本只核对声明和引用一致性；真实父链、mainComponent、内容及状态完整性仍须独立读回。需要规则/示例跨文件时按用户原文声明 separate_document_files，不能拿两个 Frame 冒充不同文件。

最终按 [统一验收](acceptance.md) 判定实际产物；记录检查单列。三表从同一记录生成，不新建六类交付清单或另一套完成分级。接续保留当前有效用户范围、全部未完成项、保护差异明细及恢复条件，不将互相矛盾的历史要求同时下发。
