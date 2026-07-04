# Memory Fabric (V2.8)

## 概述

从 session-only memory 升级为 4 层 scope × 5 种 kind 的正式 Memory Fabric，支持知识沉淀、跨 session 记忆、自我进化和审批治理。

## 当前状态

- `app/memory/models.py` + `app/memory/services.py` — 模型骨架已存在
- `docs/memory-fabric-design.md` — 完整设计文档（source of truth）
- OpenClaw Gateway 有 per-agent session memory，但仅限当前会话
- 无持久化的 department/company 级别记忆

## 目标能力

### C1: Scope 实现 (4 层)

**验收条件**:
- `run` scope: 当前 TaskGraph 执行期间有效，session 结束自动清理
- `agent_private` scope: 单个 VirtualEmployee 的持久私有记忆
- `department_shared` scope: 部门内所有席位共享
- `company_shared` scope: 全公司共享，由 Executive Office 管理
- 每个 scope 有独立 namespace + 读写策略

### C2: Kind 实现 (5 种)

**验收条件**:
- `working`: 当前任务上下文 / scratchpad
- `episodic`: 阶段事件、执行历史、失败经验
- `semantic`: 知识库条目、检索摘要、术语定义
- `procedural`: SOP、checklist、recipe 步骤、工具偏好
- `evidence`: 测试结果、验证观察、审批证据
- 每种 kind 有独立的写入/检索/过期策略

### C3: Promotion Chain

**验收条件**:
- L1 `agent_private` 自动写入（agent 产出即存）
- L2 `department_shared` 需部门席位或 COS 审批
- L3 `company_shared` 需 COS 审批，高影响项需 CEO 确认
- 审批记录持久化为 EvolutionReview
- 支持 reject + 降级回原 scope

### C4: Memory Distillation

**验收条件**:
- 长对话/长 trace 不直接入库，先经过摘要蒸馏
- 蒸馏产出 LearningCandidate（可复用经验）
- 蒸馏保留 source_trace 引用
- 支持手动触发和自动触发（run 结束时）

### C5: Recall API

**验收条件**:
- 统一 RecallQuery 对象: scope_filter + kind_filter + tags + project + department + time_window + min_confidence
- 不允许全库裸搜（必须有至少一个 filter）
- 返回结果带 confidence score + source_trace
- 支持向量相似度 + 元数据过滤混合检索

### C6: Self-Improving Mechanism

**验收条件**:
- Agent 每次 run 后可提炼 LearningCandidate
- LearningCandidate 包含: candidate_type, proposed_scope, evidence_refs, confidence
- 自动触发 L1 存储
- L2/L3 进入审批队列
- 已 promote 的 memory 可被后续 run 的 recall 检索到

### C7: Storage Mapping

**验收条件**:
- working/run → Redis (TTL-based)
- episodic/checkpoint/metadata → Postgres
- semantic retrieval → Qdrant (vector search)
- procedural → Postgres + versioned registry
- evidence → MinIO (object) + Postgres (index)

## 技术约束

- Memory 写入不能阻塞主 Phase Discussion 循环
- Recall 延迟 < 500ms (p95)
- company_shared 写入必须有 audit trail
- 兼容 OpenClaw 自带 session memory（不冲突，做 bridge）

## 依赖

- `docs/memory-fabric-design.md` (设计文档)
- `app/memory/` (模型骨架)
- Qdrant / Redis / Postgres / MinIO 基础设施 (docker-compose 已有)
