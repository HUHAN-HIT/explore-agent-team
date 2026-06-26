# 命令策略

| Command Type | Examples | Default Behavior |
| --- | --- | --- |
| Read-only local scan | `rg --files`, read config | allowed |
| Deterministic local script | snapshot and validation scripts | allowed |
| Local tests | unit tests without external services | allowed when cost is clear |
| Install/build | package install, build tools | ask when cost or side effects are unclear |
| Network/database/container | service probes, integration tests | require explicit approval |
| Destructive | delete, reset, migrations | forbidden unless explicitly requested and approved |

当命令输出支撑报告 claim 时，把证据保存到 `validation/command-evidence/`。
