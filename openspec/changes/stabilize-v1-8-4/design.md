## Context

V1.8.4 的三个功能以未提交 WIP 落地，经 5 路并行审查智能体 + 逐点代码核实，确认了一组缺陷。当前 `git status` 有 13 个改动文件 + 2 个未跟踪新模块（`cancellation.py`、`opinion_queue.py`），4 个测试失败。本 change 只做止血：让工作区干净、测试全绿、可安全提交，不引入新功能，不动对外 API 与数据模型。

关键约束：
- 生产消息入口是 `app/feishu/long_connection.py`（7 个 WebSocket bot 进程调用 `handle_payload`），HTTP `/events` 是备用/测试路径 —— 故 webhook 修复优先级最低。
- `state_store_backend` 默认 `memory`（进程内 dict，无锁）。
- 测试用 `.venv/bin/python -m pytest`。

## Goals / Non-Goals

**Goals:**
- 4 个 stale 测试恢复绿色，全量 pytest 通过。
- 取消机制生命周期正确：注册必配注销、`/reset` 与 `/end` 都能取消、取消后不烧 token 也不污染 trace。
- 被取消/超时的 phase 终态标记正确，不再一律 COMPLETED。
- Quick ACK 失败时回退静态模板，永不返回空。
- `.env.example` 与 `config.py` 对齐。
- 清理 `commands.py` 死代码。

**Non-Goals:**
- 不实现 V2 任何新能力（语义收敛、Memory Fabric、关系图等）。
- 不改 README 的过度宣称（用户已明确暂缓）。
- 不把 opinion 注入从 `/inject` 改回"自动检测无 @"（保持当前显式命令设计）。
- 不重构 InMemoryModelStore 加锁（TOCTOU 去重问题仅影响 HTTP 备用路径，记入 Open Questions）。

## Decisions

**D1: 取消 token 注销用 `try/finally` 包住 `orchestrator.run()`，而非在 orchestrator 内部注销。**
理由：注册发生在 service 层（`services.py:2006`），注销也应在同层对称完成，orchestrator 不应感知 registry 单例。备选（orchestrator 内部 `finally` 注销）会让 orchestrator 依赖全局 registry，破坏其可测试性。

**D2: phase 终态用显式状态区分，而非复用 COMPLETED。**
`_execute_phase` 末尾（:337）依据退出原因设置状态：正常/lead 信号/收敛 → COMPLETED；取消 → 不标 COMPLETED（保留 ACTIVE 或新增语义）；超时 → 保持 COMPLETED 但已有 `phase_forced_completion` 事件。`_maybe_auto_summary` 只统计"因 lead 信号或收敛而 COMPLETED"的 phase。最小改动方案：`run()` 与 `_maybe_auto_summary()` 开头加 `if self._is_cancelled(): return`，并在 :337 前判断是否因取消退出。

**D3: 测试修复走"补 mock 属性"，不改生产代码的 `getattr` 逻辑。**
根因是测试 mock 未设 `phase_complete`（`bool(MagicMock().phase_complete) == True`）。生产代码 `signal.phase_complete or getattr(result, "phase_complete", False)` 是合理的双来源判断。修复应在测试侧补 `result.phase_complete = None`，与已修好的 `test_phase_orchestrator.py` 保持一致。备选（改生产代码显式 `is True` 判断）会掩盖测试的不真实性。

**D4: ACK fallback 用按角色静态模板字典 + 通用兜底。**
在 `generate_quick_ack` 的 `except` 分支返回 `_STATIC_ACK_TEMPLATES.get(role, 通用兜底)`，而非 `None`。角色映射复用现有 employee→role 解析。

**D5: webhook fire-and-forget 用 `asyncio.create_task` 后台执行，立即返回 200 —— 但用 config flag `feishu_webhook_async_enabled` 门控，默认 false。**
异步模式下 `asyncio.create_task(asyncio.to_thread(handle_callback, ...))` + 立即返回 `{"status":"accepted"}`，`url_verification` 仍同步返回，后台 task 保留强引用防 GC 并在内部 `try/except` 吞异常。默认关闭是因为：生产走长连接（`handle_payload`），HTTP `/events` 是备用/测试路径，且现有 30 个 HTTP 测试依赖同步响应体（`thread_id`/`work_ticket_id` 等）。默认保留同步行为、按需开启异步，兼顾"不回归测试"与"提供 ack 超时逃生阀"。

## Risks / Trade-offs

- **[改 `/end` 语义可能影响既有用户习惯]** → `/end` 现在会取消正在进行的讨论。这是期望行为（对齐计划），且 `/end` 语义本就是"结束"，风险低。
- **[phantom summary phase 判断改动可能误伤正常总结]** → 用取消状态精确 gate，配套新增测试覆盖"取消后不总结"与"正常完成仍总结"两条路径。
- **[fire-and-forget 后台任务异常无人接收]** → 后台 task 内部已有 `try/except` 记日志；`create_task` 需保留引用防 GC。因非生产主路径，风险可控。
- **[静态 ACK 模板与角色不匹配]** → 提供通用兜底文案，未知角色不报错。

## Migration Plan

1. 先改测试（D3），确认 4 个失败转绿。
2. 改 orchestrator 取消/终态逻辑（D1、D2），加新测试。
3. 加 ACK fallback（D4）+ 测试。
4. `/end` 接 cancel + 测试。
5. 补 `.env.example`（D 无关，纯文档）。
6. 清死代码（commands.py）。
7. webhook（D5，可选）。
8. 全量 pytest 绿 → 提交。
回滚：本 change 均为局部修复，`git checkout` 单文件即可回退。

## Open Questions

- `InMemoryModelStore` 无锁的 check-then-save（TOCTOU）去重问题，是否在本 change 处理，还是留到 webhook 路径正式启用时？（倾向留到后续，因生产走长连接单进程 `handle_payload`。）
- 扩展模式（extension mode）硬编码只让 lead 发言，导致 opinion 指向非 lead 会丢 —— 属于功能 2 的设计缺陷，是否纳入本止血范围？（倾向记录但不在本 change 修，因它是功能完整性而非"回归/泄漏"类止血项。）
- **范围外的既有失败（非本 change 引入，clean main 9e66529 即存在）**，见 tasks.md 第 10 节：
  - `test_feishu_api.py` 6 例：WIP 已把 source-turn 的正文+follow-up 合并为单条发送（`combined_reply`），但这些测试仍断言 `reply_count==3`/分条。是 WIP 行为变更遗留的 stale 测试，需在功能层面决策"合并发送 vs 分条发送"后再改测试或回滚行为。
  - `test_runtime_api.py`（7 例，409 Conflict）、`test_openclaw_api.py::...provision_sync`、`test_command_intake.py::...checkpoint_restore`（`'restored'` 未在 `WorkTicketStatus` 枚举）：均为独立的既有 bug。
  - `test_command_intake.py` / `test_memory_api.py` / `test_artifact_api.py` / `test_dead_letter_cleanup.py`：依赖 Postgres/MinIO 等外部 infra，本地无服务时挂起或失败。建议后续引入 `pytest-timeout` + infra fixture 门控（`state_store_backend=memory` 或 mark skip）。
