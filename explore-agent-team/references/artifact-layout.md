# Artifact Layout

默认根目录：

```text
docs/explore-agent-team/runs/<run-id>/
```

布局：

```text
run-state.json
snapshot/
  project-snapshot.json
  tree.md
  classification.json
assignments/
  assignment-map.json
attempts/
  <assignment-id>/
    1/
      findings.json
      module-fragment.json
      module-report.md
      stderr.txt
    2/
      findings.json
coverage/
  coverage-matrix.json
findings/
  <assignment-id>.accepted.findings.json
fragments/
diagrams/
reports/
validation/
  command-evidence/
  run-validation.json
  schema-validation.json
  merge-warnings.json
  review-checklist.md
```

`run-state.json` 记录 stage、assignments、open questions、merge status 和 validation status。允许的 stage 是 `intake`, `snapshot`, `classify`, `assign_agents`, `investigate`, `collect_evidence`, `synthesize`, `draw_diagrams`, `review`, `done`。

## Run State Assignment Ledger

`run-state.json` 必须记录每个 assignment 的生命周期。失败和重派都不能消失。

```json
{
  "schema_version": "explore-agent-team.run-state.v1",
  "stage": "investigate",
  "assignments": [
    {
      "assignment_id": "module-orders",
      "module": "orders",
      "role": "explore-module-analyst",
      "status": "failed",
      "scope": {"include_paths": ["src/orders"]},
      "attempts": [
        {
          "attempt": 1,
          "status": "failed",
          "failure_type": "shallow_analysis",
          "artifact_paths": ["attempts/module-orders/1/findings.json"],
          "errors": ["high confidence finding has fewer than 2 strong evidence items"]
        }
      ],
      "next_action": "redispatch"
    }
  ]
}
```

状态值：`pending`, `dispatched`, `completed`, `failed`, `blocked`, `accepted`。

Attempt 规则：

- 每次重派必须创建新的 attempt 目录。
- 旧 attempt 只作为审计证据，不得覆盖。
- 通过 `validate_run_artifacts.py` 的产物才能复制或提升到 `findings/*.accepted.findings.json`。
- 同一模块自动失败 attempt 达到 2 次后，validator 应输出 `blocked_assignments`，不再自动重派。

## Coverage Matrix

`coverage/coverage-matrix.json` 是防止漏分析的核心产物。每个从 snapshot 推断出的主要模块都必须出现，状态只能是：

- `covered`: 已分析并链接至少一个 finding。
- `skipped`: 明确跳过，必须写 `reason`。
- `unknown`: 已发现但本轮无法确认，必须写 `reason`。
- `out_of_scope`: 用户或阶段范围外，必须写 `reason`。

示例：

```json
{
  "schema_version": "explore-agent-team.coverage-matrix.v1",
  "modules": [
    {
      "module": "orders",
      "paths": ["src/orders/service.py"],
      "status": "covered",
      "entry_points": ["src/orders/service.py"],
      "findings": ["finding-orders-approval"]
    },
    {
      "module": "payments",
      "paths": ["src/payments/service.py"],
      "status": "unknown",
      "reason": "No payment flow entry point was confirmed in this pass.",
      "findings": []
    }
  ]
}
```

## Run Validation Output

`validate_run_artifacts.py` 输出 `repair_assignments` 和 `blocked_assignments`。

- `repair_assignments`: 可以自动重派的最小 scope。
- `blocked_assignments`: 超过重试预算或需要人工判断的项。

主会话必须优先处理这些输出，再进入最终报告合并。
