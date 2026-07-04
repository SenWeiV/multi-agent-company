# Evaluation & Benchmarks (V3.5)

## 概述

建立可量化的多 agent 协作评估体系，适配学术基准并定义内部经营指标。

## 当前状态

- RunTrace 记录了所有执行事件
- 无结构化指标面板
- 无对比基准

## 目标能力

### C1: TheAgentCompany 场景适配

**验收条件**:
- 选取 TheAgentCompany 中 10+ 典型场景
- 映射为 OPC 的 CEOCommand + 预期产出
- 可自动化运行并评分

### C2: 过程级指标面板

**验收条件**:
- Convergence metrics: 收敛速度、收敛轮次、提前终止率
- Fairness metrics: 发言均匀度、information flow balance
- Efficiency metrics: 有效信息比、空转轮次比

### C3: 经营指标

**验收条件**:
- 目标完成率 (GoalRequest → 最终 verdict)
- CEO 介入率 (escalation frequency)
- 部门激活频次分布
- 交付时间 / 重试率 / rollback 率 / GO/NO-GO 比

### C4: 对比基准

**验收条件**:
- Flat topology (所有 agent 对等)
- Hierarchical topology (固定管理者分配)
- OPC topology (关系图 + 自主路由)
- 相同任务三种拓扑对比: 质量 / 效率 / token 消耗

## 技术约束

- 评估运行不应影响生产数据
- 指标采集对主流程零性能影响
- 支持离线 replay 模式（基于 RunTrace 重放）

## 依赖

- RunTrace 系统（已完成）
- Convergence Metrics (V2.0)
- Memory Fabric (V2.8) — 用于评估知识积累效果
