# 执行模式

## Real Subagent Team

当 runtime 能派发角色专属子代理时使用。每个子代理接收 assignment，写入 artifact，并报告覆盖范围和 unknowns。

## Phased Team

大仓库使用该模式。先产出导航图，再按架构、选定模块、流程、数据契约、运行验证和报告审查分阶段推进。

## Redispatch / Rework Mode

当 `scripts/validate_run_artifacts.py --run-root <artifact-root>` 输出 `repair_assignments` 时使用该模式。

规则：

1. 只重派 validator 指出的最小 scope，不重跑整个项目。
2. 每次重派写入 `attempts/<assignment-id>/<attempt>/`，不得覆盖旧 attempt。
3. 只有通过 schema、coverage 和 evidence 校验的 attempt 才能提升到 accepted findings。
4. 同一模块自动重派最多 2 次；超过预算后进入 `blocked_assignments`，由主会话决定人工复查、缩小范围或标记 unknown。
5. 重派 prompt 必须携带失败类型、错误摘要、目标 scope 和 required_outputs，但不能把旧失败结论当作事实证据。

自动重派适用于：`coverage_gap`, `missing_output`, `invalid_schema`, `missing_evidence`, `invalid_evidence_path`, `shallow_analysis`, `missing_linked_finding`。

不自动重派、转人工判断的情况：`conflicting_findings`, `blocked_external`, `destructive_or_network_required`, `retry_budget_exhausted`。

## Degraded Single-Context Fallback

仅在没有子代理能力时使用。报告中必须说明独立性已降级，并把角色覆盖标记为 simulated。即使降级，也必须保留 coverage matrix、run validation 和 blocked assignments。
