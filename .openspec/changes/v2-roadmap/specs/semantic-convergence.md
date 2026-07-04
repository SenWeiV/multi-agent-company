# Semantic Convergence (V2.0)

## 概述

将 Phase Discussion 的停止条件从"轮次限制 + 简单 Jaccard 相似度"升级为多维度语义收敛检测系统。

## 当前状态

`app/orchestration/convergence_detector.py` 已实现：
- Jaccard similarity + length decay
- `suggest_wrap_up` / `force_complete` 两级建议
- 与 PhaseOrchestrator 集成

## 目标能力

### C1: Semantic Consistency Detection

Agent 跨轮次的立场/观点向量稳定性检测。

**验收条件**:
- 使用 embedding 计算每个 agent 在连续 N 轮中的 position vector
- position drift < threshold 时判定为 stabilized
- 支持 per-agent 和 whole-phase 两种粒度

### C2: Information Saturation

新轮次对整体讨论的边际信息增量。

**验收条件**:
- 计算每轮新增内容相对已有上下文的 novelty score
- novelty 连续 K 轮低于阈值 → 触发 saturation signal
- 区分 "重复已有观点" 和 "补充新视角"

### C3: Consensus Signaling

Agent 显式声明对齐的协议。

**验收条件**:
- 定义 `CONSENSUS: agree/partial/disagree` 结构化信号
- agent 可在回复中声明对其他 agent 观点的态度
- 全部 agree 或 supermajority agree → 触发 consensus signal

### C4: Dynamic Phase Re-planning

COS 在讨论进行中调整 PHASE_PLAN。

**验收条件**:
- COS 可发出 `PHASE_REPLAN: {...}` 信号
- 支持: 跳过后续 phase / 插入新 phase / 合并 phases / 调整参与者
- Re-plan 必须记录原因到 RunTrace

### C5: Convergence Metrics Dashboard

收敛过程可视化。

**验收条件**:
- Dashboard 展示每个 phase 的收敛曲线
- 标注 stabilization point、saturation point、consensus point
- 支持回放已完成讨论的收敛过程

## 技术约束

- Embedding 调用应使用异步 + 缓存，避免阻塞主循环
- 收敛判定必须支持配置化阈值（不同任务类型阈值不同）
- 向后兼容：简单场景仍可只用轮次限制

## 依赖

- 当前 ConvergenceDetector 作为 baseline
- Embedding 服务（可复用 OpenClaw gateway 或独立部署）
