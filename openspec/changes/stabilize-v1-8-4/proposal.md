## Why

V1.8.4 的三个功能（Phase 取消机制、用户意见注入、ACK 可靠性）以未提交 WIP 的状态半落地，经代码核实存在若干确凿缺陷：取消 token 从不注销导致泄漏且 `is_active()` 永久为真、`/end` 不触发取消、被取消的 phase 仍被标记 COMPLETED 并追加 phantom 总结阶段污染 trace、计划中的 ACK 静态 fallback 模板完全未实现、4 个测试因 `MagicMock` 真值性回归而失败。这些必须在推进任何 V2 功能之前止血，让工作区干净、测试全绿、可安全提交。

## What Changes

- **修复 4 个 stale 测试**：`test_relationship_resolver.py` 与 `test_convergence_detector.py` 的 orchestrator 集成用例，mock 补 `phase_complete=None`（根因：`bool(MagicMock().phase_complete) == True` 使 phase 首轮即误判完成）。
- **取消 token 生命周期**：`ActiveRunRegistry.unregister()` 当前从不调用；在 `orchestrator.run()` 外包 `try/finally` 保证注销，杜绝泄漏与 `is_active()` 永真。
- **`/end` 对齐 `/reset`**：`_handle_end_command` 增加 `registry.cancel(...)`，使 `/end` 也能停止正在进行的讨论、停止烧 token。
- **取消不再污染 trace**：`run()`/`_maybe_auto_summary()` 增加 `_is_cancelled()` 守卫，取消后不再创建 phantom 总结阶段（虽不烧 token 但会 emit 假事件）。
- **被取消/超时的 phase 不再误标 COMPLETED**：`phase_orchestrator.py:337` 依据退出原因区分 `COMPLETED` 与取消/超时状态。
- **ACK 静态 fallback 模板**：`generate_quick_ack` 在 provider 调用失败时返回按角色预设的静态 ACK，而非 `None`（计划功能 3 的核心，此前未做）。
- **`.env.example` 补齐**：补上 14 个 `config.py` 中已定义但缺失的配置项（`FEISHU_PHASE_*`、`FEISHU_QUICK_ACK_*`、`FEISHU_STREAM_*`、`FEISHU_AUTO_CLEAR_SESSION_ON_SOURCE`）。
- **webhook fire-and-forget（低优先）**：`/events` 收到事件后立即返回 200，后台处理，避免飞书 3s 超时重发（生产走长连接，影响面小）。
- **清理死代码**：`commands.py` 中 `ParsedCommand.targets` 与 `_AT_MENTION_RE` 解析未被 `/inject` handler 使用，移除或接入。

## Capabilities

### New Capabilities
- `phase-discussion-lifecycle`: Phase 讨论的取消/完成/总结生命周期的正确性契约——取消传播、token 注册与注销、终态标记（COMPLETED vs CANCELLED）、取消后不追加总结阶段。
- `quick-ack-reliability`: Quick ACK 的可靠性契约——provider 调用失败时必须回退到按角色的静态模板，保证每个 agent 发言前都有回执，绝不返回空。
- `feishu-webhook-ingestion`: 飞书 webhook `/events` 的接收契约——在飞书超时窗口内应答，处理与应答解耦，避免重复投递。

### Modified Capabilities
<!-- 无既有基线 spec（本项目 openspec/specs/ 为空），全部作为新能力引入 -->

## Impact

- **代码**：`app/orchestration/phase_orchestrator.py`、`app/orchestration/cancellation.py`、`app/feishu/services.py`、`app/openclaw/services.py`、`app/api/routes/feishu.py`、`app/feishu/commands.py`、`.env.example`。
- **测试**：`tests/test_relationship_resolver.py`、`tests/test_convergence_detector.py`；新增 `tests/test_cancellation.py`、`tests/test_opinion_queue.py`、ACK fallback 与 `/end` 取消用例。
- **行为**：`/end` 语义增强（现在会取消）、Quick ACK 永不为空、webhook 应答时机改变。均为向后兼容的修复，无对外 API 破坏。
- **无破坏性变更**：不改动数据模型与对外 REST 契约。
