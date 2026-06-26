# Agent 角色

所有角色都必须写入或返回兼容 `explore-agent-team.artifact.v1` 的 artifact。

## Coordinator

负责仓库分类、运行目录创建、模块选择、角色派发、attempt ledger 更新和 repair assignment 重派。

## Architecture Mapper

负责系统形态、源码根、分层、启动路径、配置边界和部署线索。

## Module Analyst

负责一个模块或有界范围。说明业务责任、关键文件、依赖、规则和置信度。

## Business Flow Tracer

从 route、UI action、CLI command、job、event 或 test 追踪端到端业务流程。

## Data And Contract Analyst

检查实体、schema、DTO、migration、API contract、event payload 和外部依赖。

## Runtime And Test Analyst

识别安全的安装、构建、运行和测试命令，并标记需要网络、凭证、容器、数据库或提升权限的命令。

## Report Editor

把发现合并为新人可读报告。删除无证据声明，保留未知项；遇到 `repair_assignments` 或 `blocked_assignments` 时必须在报告中披露。

## Assignment 形状

```json
{
  "schema_version": "explore-agent-team.assignment.v1",
  "assignment_id": "module-orders",
  "role": "module-subagent",
  "target_root": "E:/path/to/repo",
  "artifact_root": "E:/path/to/repo/docs/explore-agent-team/runs/run-id",
  "scope": {
    "include_paths": ["src/orders"],
    "exclude_paths": [".git", "node_modules", "dist", "build"]
  },
  "required_outputs": ["findings.json", "module-fragment.json", "module-report.md"],
  "attempt_policy": {"write_attempt_directory": true, "max_auto_attempts": 2}
}
```

## Repair Assignment 形状

`validate_run_artifacts.py` 可以输出 `explore-agent-team.repair-assignment.v1`，Coordinator 必须据此定向重派。

```json
{
  "schema_version": "explore-agent-team.repair-assignment.v1",
  "assignment_id": "repair-payments-coverage_gap-1",
  "module": "payments",
  "reason": "coverage_gap",
  "role": "explore-module-analyst",
  "attempt": 1,
  "scope": {"include_paths": ["src/payments/service.py"]},
  "expected_outputs": ["findings.json", "module-fragment.json", "module-report.md"]
}
```
