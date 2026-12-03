# 设计文档与整组件记录示例

以下均为明确标注的合成数据，只演示完整可运行结构，绝不是真实业务或 Figma 证据。不能复制“已通过”或 synthetic:// 定位到真实任务。

- [设计文档 contract](synthetic/design/contract.json) 与 [report](synthetic/design/report.json)：task_mode=design，三个独立交付根；各根独立检查及 target_root。该示例无业务改动或验收，两端均保留检查项并注明不适用依据，不要求无关访问。
- [整组件 contract](synthetic/full/contract.json) 与 [report](synthetic/full/report.json)：task_mode=full，三根文档及 business-cases，Web/Desktop 两个独立场景，分别映射对应 D 项。

每套目录含 synthetic.txt 作为合成输入及 expected-record-check.json 预期。可运行 `python3 <skill目录>/scripts/check_evidence.py <示例目录>/contract.json <示例目录>/report.json`；这只验证样例结构可被程序接受。真实任务用真实请求、目标、独立读回及原始观察替换，重新计算摘要，不把示例当验收结果。

反例测试见 scripts/test_package_contract.py：漏 assets、共用根/检查、目标归属错误、完整任务删声明、免除端侧、未经用户指令降档、非法平台、跨端借来源、只交单端场景均须被拒绝。假用户引用、虚构节点和漏列真实源项仍需实际核对。
