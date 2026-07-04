# Relationship Graph (V2.5)

## 概述

从静态权重排序升级为声明式多类型关系图 + 本地路由引擎，让每个 agent 基于关系上下文自主决定协作对象。

## 当前状态

`app/orchestration/relationship_resolver.py` 已实现：
- 静态权重映射：`escalates_to=1.0`, `delegates_to=0.8`, `collaborates_with=0.5`
- PhaseOrchestrator 使用它排序发言顺序
- 关系定义硬编码在代码中

## 目标能力

### C1: Declarative Relationship Model

**验收条件**:
- 支持 YAML/JSON 格式定义组织关系
- 四种关系类型：
  - `reporting` (上下级，审批/授权)
  - `collaboration` (跨职能日常协作)
  - `information` (单向广播/知会)
  - `informal` (非正式咨询)
- 关系图可版本化（Git-backed）
- 支持双向和单向关系
- 验证: 无孤立节点、无循环 reporting

### C2: Relationship-Aware Routing Engine

**验收条件**:
- 每个 agent 可基于当前上下文 + 关系图做本地路由决策
- 路由逻辑: "我需要预算审批 → 关系图中 reporting 线上的 Finance"
- 路由决策记录到 RunTrace
- 支持多跳路由（A 找不到直接关系 → 通过 B 间接联系 C）

### C3: Visual Org-Chart Editor

**验收条件**:
- Dashboard 中可视化展示组织关系图
- 支持拖拽编辑关系
- 实时验证关系约束
- 导出为 YAML/JSON 配置

### C4: Department / Role / Agent Templates

**验收条件**:
- 预设组织模板：startup (5人) / studio (7人) / full (12人)
- 一键创建新部门 + 席位 + 默认关系
- 模板可自定义并保存

## 技术约束

- 关系图变更必须通过 CEO 或配置文件，agent 不能自行修改
- 路由引擎必须是确定性的（相同输入 → 相同路由结果）
- 关系图大小限制：V2.5 最多 50 nodes（12 部门 × ~4 席位）

## 依赖

- 当前 RelationshipResolver 作为 baseline
- Dashboard 基础框架（dashboard-web/）
