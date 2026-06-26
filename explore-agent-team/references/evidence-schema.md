# 证据 Schema

## Finding

```json
{
  "schema_version": "explore-agent-team.artifact.v1",
  "artifact_type": "finding",
  "artifact_id": "finding-orders-approval",
  "claim": "Orders can be approved only from the pending state.",
  "business_area": "Orders",
  "module": "orders",
  "confidence": "high",
  "evidence": [
    {
      "type": "test",
      "path": "tests/orders/test_approval.py",
      "symbol": "test_pending_order_can_be_approved",
      "note": "Shows allowed approval transition."
    }
  ],
  "reasoning": "The test covers the transition and the service enforces it.",
  "unknowns": []
}
```

## Evidence 类型

只使用这些值：`file`, `function`, `class`, `route`, `schema`, `migration`, `test`, `config`, `command-output`, `documentation`, `inference`。

## Confidence

- `high`: 由代码、测试、schema、route 或已保存命令输出直接支持。
- `medium`: 由结构、命名和部分调用链支持。
- `low`: 证据不完整，只能作为合理推断。

缺少证据的 claim 必须移动到 unknowns、标记为低置信推断，或直接删除。
