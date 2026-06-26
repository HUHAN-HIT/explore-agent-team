# Runtime Adapters

Claude Code 和 OpenCode 的 agent 文件不可互换。

## Claude Code

安装位置：

- `<target-repository>/.claude/agents/`
- `~/.claude/agents/`

必需 frontmatter：

```markdown
---
name: explore-module-analyst
description: Investigate one assigned project module and produce evidence-backed module findings.
tools: Read, Grep, Glob
---
```

`tools` 必须是逗号分隔列表。Coordinator 可以包含 `Bash`，但仅用于只读扫描和确定性本地脚本。Report Editor 可以包含 `Write`，用于写入 artifact。

派发示例：

```text
Use explore-agent-team on this repository. Dispatch explore-module-analyst for src/orders and write artifacts under docs/explore-agent-team/runs/<run-id>/.
```

## OpenCode

安装位置：

- `<target-repository>/.opencode/agents/`
- `~/.config/opencode/agents/`

必需 frontmatter：

```markdown
---
description: Investigate one assigned project module and produce evidence-backed module findings.
mode: subagent
temperature: 0.1
tools:
  write: false
  edit: false
  bash: false
---
```

文件名就是 agent 名称。`mode: subagent` 是强制要求。`tools` 必须是 map。

派发示例：

```text
@explore-module-analyst investigate assignment module-orders and return schema-valid findings.
```

## 兼容矩阵

| Role | Claude Code | OpenCode |
| --- | --- | --- |
| Coordinator | `explore-coordinator.md` | `explore-coordinator.md` |
| Architecture Mapper | `explore-architecture-mapper.md` | `explore-architecture-mapper.md` |
| Module Analyst | `explore-module-analyst.md` | `explore-module-analyst.md` |
| Business Flow Tracer | `explore-business-flow-tracer.md` | `explore-business-flow-tracer.md` |
| Data Contract Analyst | `explore-data-contract-analyst.md` | `explore-data-contract-analyst.md` |
| Runtime Test Analyst | `explore-runtime-test-analyst.md` | `explore-runtime-test-analyst.md` |
| Report Editor | `explore-report-editor.md` | `explore-report-editor.md` |

## 验证

对每个 runtime 运行 `scripts/install_runtime_agents.py`，然后运行 `scripts/validate_artifacts.py --skill-root <skill-root>`。
