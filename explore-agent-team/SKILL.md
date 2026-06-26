---
name: explore-agent-team
description: Evidence-first repository investigation with an agent team. Use when the user asks Codex to understand a large or unfamiliar codebase, analyze business logic by module, map architecture, trace APIs, jobs, CLI flows, data contracts, tests, or produce beginner-friendly onboarding documentation from source code. 中文触发：读懂仓库、分析工程业务逻辑、模块梳理、调用链/架构分析、新人接手导读、用 agent team 生成有证据的代码导读报告；也用于安装或使用 Claude Code/OpenCode 子代理分析代码库。
---

# Explore Agent Team

## 概览

使用本 skill 调查一个代码仓库，并生成面向新人、以证据为先的业务逻辑报告。运行时支持真实子代理时，优先派发真实 agent team；如果只能单上下文执行，必须在报告中说明覆盖能力已降级。

## 快速流程

1. 确认目标仓库和用户关注点。
2. 运行 `scripts/collect_project_snapshot.py <target-root> --output <artifact-root>/snapshot/project-snapshot.json` 采集快照。
3. 阅读 `references/investigation-playbook.md`，完成仓库分类和扫描计划。
4. 派发或模拟角色前，阅读 `references/agent-roles.md`。
5. 所有结论都必须符合 `references/evidence-schema.md`。
6. 默认把产物写入目标仓库的 `docs/explore-agent-team/runs/<run-id>/`，除非用户指定其他输出目录。
7. 生成 `coverage/coverage-matrix.json`，显式记录每个发现模块的 `covered`、`skipped`、`unknown` 或 `out_of_scope` 状态。
8. 运行 `scripts/validate_run_artifacts.py --run-root <artifact-root>` 校验覆盖范围、证据深度和重派计划。
9. 对 `repair_assignments` 进行定向重派；每次 attempt 写入独立目录，只有通过校验的产物进入 accepted findings。
10. 使用 `scripts/merge_findings.py` 合并结构化发现。
11. 修改或打包本 skill 时，使用 `scripts/validate_artifacts.py` 校验 skill/runtime 资产。

## Reference 路由

- 运行构建、测试、安装、网络、数据库、容器或破坏性命令前，阅读 `references/command-policy.md`。
- 用户询问 Claude Code、OpenCode、子代理安装、runtime 兼容或派发方式时，阅读 `references/runtime-adapters.md`。
- 创建或恢复持久化调查运行时，阅读 `references/artifact-layout.md`。
- 写最终报告前，阅读 `references/report-template.md`。
- 需要图示或证据支持图示时，阅读 `references/diagram-guide.md`。
- 最终合并前，必须运行 `scripts/validate_run_artifacts.py --run-root <artifact-root>`；失败时先处理 `repair_assignments` 或记录 `blocked_assignments`，不得把报告标记为完整。
- 做模块级逐项分析时，阅读 `references/module-investigation.md`。
- 最终输出前，阅读 `references/validation-rubric.md`。

## 证据规则

- 不臆造业务意图。没有证据的结论必须标记为 inference 或 unknown。
- 证据必须使用精确相对路径。
- 明确区分事实、推断和未知项。
- 只有保存到运行目录 `validation/command-evidence/` 下的命令输出，才能作为报告证据。
- 未经用户明确批准，不运行生产、网络、数据库或破坏性命令。
- 最终报告默认使用用户语言；用户用中文提问时，报告和说明也使用中文。

## Runtime Agents

打包好的 runtime agent 位于：

- `assets/claude-code/agents/`
- `assets/opencode/agents/`

安装命令：

```bash
python scripts/install_runtime_agents.py --runtime claude-code --target repo --repo <target-repository>
python scripts/install_runtime_agents.py --runtime opencode --target repo --repo <target-repository>
```

Claude Code 和 OpenCode 的 agent 文件不可互换。使用以下命令校验两套资源：

```bash
python scripts/validate_artifacts.py --skill-root <path-to-explore-agent-team>
```

在 Windows 上校验包含中文的 skill 文档时，建议设置 `PYTHONUTF8=1`，避免某些 Python 工具按 GBK 默认编码读取 Markdown。
