## 1. 测试回归修复（先做，作为回归基线）

- [ ] 1.1 在 `tests/test_relationship_resolver.py` 的 `_gen` mock 中补 `result.phase_complete = None`（两个用例：test_orchestrator_uses_resolver_for_speaker_order、test_orchestrator_without_resolver_preserves_old_behavior）
- [ ] 1.2 在 `tests/test_convergence_detector.py` 的 orchestrator 集成 mock 中补 `result.phase_complete = None`（两个用例）
- [ ] 1.3 运行这两个文件确认 4 个用例转绿

## 2. 取消 token 生命周期

- [ ] 2.1 在 `app/feishu/services.py` 的编排调用处（~2006-2033）用 `try/finally` 包住 `orchestrator.run()`，`finally` 中调用 `get_active_run_registry().unregister(thread_id)`
- [ ] 2.2 新增 `tests/test_cancellation.py`：覆盖 register→run 正常完成后 unregister、异常后 finally unregister、supersede 取消旧 token、`is_active` 状态迁移
- [ ] 2.3 验证正常完成与异常路径 `registry.is_active(thread_id) == False`

## 3. /end 对齐 /reset 取消

- [ ] 3.1 在 `_handle_end_command`（services.py:1613）中，`end_thread` 前调用 `get_active_run_registry().cancel(thread.thread_id, reason="end_command")` 并 `get_opinion_queue().clear(thread.thread_id)`
- [ ] 3.2 新增测试：`/end` 期间取消 active 讨论，token 被 cancel

## 4. 取消不污染 trace + phase 终态正确

- [ ] 4.1 `phase_orchestrator.py` `run()` 在 phase 循环 break 后、调用 `_maybe_auto_summary()` 前加 `if self._is_cancelled(): return {...}` 守卫
- [ ] 4.2 `_maybe_auto_summary()`（:464）开头加 `if self._is_cancelled(): return`
- [ ] 4.3 `_execute_phase` 末尾（:337）区分退出原因：因取消 break 时不将 `phase.status` 设为 COMPLETED（保留非完成态并 emit 已有的 `phase_cancelled` 事件）
- [ ] 4.4 新增测试：取消后无 `auto_summary_phase` 事件、被取消 phase 不标 COMPLETED、正常完成仍追加总结

## 5. Quick ACK 静态 fallback 模板

- [ ] 5.1 在 `app/openclaw/services.py` 定义按角色的 `_STATIC_ACK_TEMPLATES` 字典 + 通用兜底文案
- [ ] 5.2 `generate_quick_ack` 的 `except` 分支（~1173）返回按角色模板而非 `None`；解析 employee→role
- [ ] 5.3 新增测试：provider 成功用返回值、provider 抛异常用角色模板、未知角色用通用兜底、返回值恒非空

## 6. 配置文档对齐

- [ ] 6.1 对比 `app/core/config.py` 与 `.env.example`，补齐 14 个缺失项（FEISHU_STREAM_ENABLED/CHUNK_CHARS/CHUNK_DELAY_SECONDS、FEISHU_PHASE_DISCUSSION_ENABLED/MAX_PHASES/MAX_TURNS_PER_PHASE/PLAN_RETRY_ENABLED/TURN_EXTENSION_BUDGET、FEISHU_QUICK_ACK_ENABLED/MAX_TOKENS、FEISHU_AUTO_CLEAR_SESSION_ON_SOURCE 等），带默认值与注释
- [ ] 6.2 脚本再比对一次，确认无遗漏

## 7. 清理死代码

- [ ] 7.1 处理 `app/feishu/commands.py` 中未被 `/inject` handler 使用的 `ParsedCommand.targets` 与 `_AT_MENTION_RE`：移除，或让 handler 改用 parsed 结果（二选一，倾向移除以最小化改动）
- [ ] 7.2 确认移除后 `/inject` 解析与相关测试仍通过

## 8. Webhook fire-and-forget（可选，末位）

- [ ] 8.1 `app/api/routes/feishu.py` `/events`：`url_verification` 仍同步返回；普通事件改为 `asyncio.create_task(asyncio.to_thread(handle_callback, ...))` 后立即返回 200，保留 task 引用防 GC
- [ ] 8.2 新增/更新测试：challenge 同步返回、普通事件不阻塞、异常在后台被捕获记录

## 9. 收尾验证

- [ ] 9.1 运行全量 `.venv/bin/python -m pytest -q` 确认全绿
- [ ] 9.2 `openspec validate stabilize-v1-8-4` 通过
- [ ] 9.3 复核 `git status`/`git diff` 干净、无调试残留，准备提交
