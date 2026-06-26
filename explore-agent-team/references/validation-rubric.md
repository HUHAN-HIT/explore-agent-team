# 验证清单

最终输出前确认：

- `snapshot/project-snapshot.json` 已生成。
- `coverage/coverage-matrix.json` 覆盖 snapshot 中发现的主要模块。
- 所有 `skipped`、`unknown`、`out_of_scope` 模块都有 `reason`。
- 所有主要 claim 都有精确证据路径。
- high confidence finding 至少有两个强证据项，且不能只依赖 documentation/inference。
- evidence path 在目标仓库内真实存在，或是已保存的 command-output artifact。
- 事实、推断和未知项已分离。
- 重要模块没有被静默跳过。
- Runtime 命令已按安全等级分类。
- `run-state.json` 记录了 assignment、attempts、失败类型和 next_action。
- `repair_assignments` 已重派处理，或明确写入 `blocked_assignments`。
- 自动重派没有超过同一模块 2 次失败 attempt。
- 修改过 Claude Code 或 OpenCode assets 时，已通过校验。
- 生成报告包含 overview、module map、有证据时至少一个 flow、tests/verification、risks 和 evidence appendix。

运行门禁：

```bash
python scripts/validate_run_artifacts.py --run-root <artifact-root>
```

该命令失败时，不得把报告标记为“完整分析”。可以交付 partial report，但必须列出失败项、`repair_assignments`、`blocked_assignments` 和后续补查范围。
