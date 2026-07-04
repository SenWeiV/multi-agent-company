# OPC V2 Roadmap — 总体演进提案

## 概要

OPC (One-Person Company) 已完成 V1.8.4，核心的 Feishu Phase Discussion 引擎稳定运行。本提案梳理从 V2.0 到 V3.0+ 的完整演进路线，按领域划分为四大工作流：Semantic Convergence、Relationship Graph、Memory Fabric、Agent Plane 深化。

## 动机

当前系统已具备：
- 7 Agent 通过 Feishu 群聊进行结构化多阶段讨论
- LLM 规划 PHASE_PLAN + 确定性编排执行
- 无锁选主、Quick ACK、关系感知排序、收敛检测
- CEO /inject 插话、Phase Extension、取消机制、Gateway 心跳

但仍有关键差距：
1. **停止条件仍依赖轮次限制** — 真正的语义收敛未实现
2. **关系路由是静态权重** — 未支持声明式多类型关系图 + 本地路由决策
3. **Memory 只有 session 级** — 4 层 scope × 5 种 kind 的 Memory Fabric 只有设计文档
4. **OpenClaw 集成是 gateway 调用** — 未实现完整的 workspace bootstrap / skill sync / session binding
5. **12 部门只激活了 7 个 always-on 席位** — on-demand / situational 部门未接入
6. **Operating Recipes 仍是 Phase Discussion 单模式** — Strategy/Build/Launch/Discovery 4 种 recipe 未分化

## 当前已完成版本摘要

| 版本 | 核心能力 |
|------|---------|
| V1.0–1.5 | 7 Agent Feishu 群聊, OpenClaw Gateway, Sequential Handoff, Work Ticket, Run Trace, Delivery Guard, 中断恢复 |
| V1.8.0 | Primary Election, PHASE_PLAN, PhaseOrchestrator, Phase 轮次限制 |
| V1.8.1 | Session 隔离, HANDOFF:none, 自回复防护, /new /end /reset |
| V1.8.2 | Quick ACK, Relationship-Aware 排序, Convergence Detection |
| V1.8.3 | /inject CEO 插话, Phase Extension (PHASE_COMPLETE 驱动), Gateway SSE 心跳 |
| V1.8.4 | Phase 取消机制 (CancellationToken), 用户意见自动入队, webhook to_thread 后台执行 |

## 演进路线总览

```
V1.8.4 (current) ─────────────────────────────────────────────────────
    │
    ├─► V2.0 — Semantic Convergence + Dynamic Re-planning
    │       真正的语义停止条件，COS 动态调整 phases
    │
    ├─► V2.5 — Relationship Graph + Local Routing
    │       声明式多类型关系，agent 自主路由决策
    │
    ├─► V2.8 — Memory Fabric 落地
    │       4 scope × 5 kind，promotion chain，distillation
    │
    ├─► V3.0 — Full Operating Recipes + Department Expansion
    │       4 种 recipe 分化，on-demand 部门激活
    │
    └─► V3.5 — Evaluation & Benchmarks
            TheAgentCompany 适配，过程级指标面板
```

## 领域拆分

### 领域 1: Semantic Convergence (V2.0)

**目标**: 从"轮次限制 + Jaccard 相似度"升级为真正的语义停止条件

- **Semantic Consistency Detection** — 跨轮次 agent 立场稳定性检测
- **Information Saturation** — 新轮次边际信息增量衰减
- **Consensus Signaling** — agent 显式声明对齐
- **Dynamic Phase Re-planning** — COS 中途增删/调整 phases
- **Convergence Metrics Dashboard** — 收敛过程可视化

**依赖**: 当前 ConvergenceDetector 可作为 baseline 扩展

### 领域 2: Relationship Graph (V2.5)

**目标**: 从静态权重排序升级为声明式关系图 + 本地路由引擎

- **Declarative Relationship Model** — YAML/JSON 定义 reporting/collaboration/information/informal 四种关系
- **Relationship-Aware Routing Engine** — 每个 agent 本地决策下一个对话者
- **Visual Org-Chart Editor** — Dashboard 中可视化编辑组织关系
- **Department / Role / Agent Templates** — 快速创建新组织结构

**依赖**: 当前 RelationshipResolver 提供了基础权重机制

### 领域 3: Memory Fabric (V2.8)

**目标**: 从 session-only memory 升级为 4 层 scope × 5 种 kind 的正式 Memory Fabric

- **Scope 实现**: run / agent_private / department_shared / company_shared
- **Kind 实现**: working / episodic / semantic / procedural / evidence
- **Promotion Chain**: L1 auto → L2 dept approval → L3 company approval
- **Memory Distillation**: 长 trace → 摘要 → 嵌入 → 长期记忆
- **Recall API**: scope_filter + kind_filter + tags + time_window 组合查询
- **Self-Improving**: LearningCandidate → EvolutionReview → promoted MemoryRecord
- **Storage**: Redis (working) + Postgres (episodic/meta) + Qdrant (semantic) + MinIO (evidence)

**依赖**: `app/memory/` 已有模型骨架；设计文档 `docs/memory-fabric-design.md` 完整

### 领域 4: Agent Plane 深化 + Operating Recipes (V3.0)

**目标**: OpenClaw 从 gateway 调用升级为完整 Agent Plane；4 种 Operating Recipe 分化运行

**Agent Plane**:
- **Workspace Bootstrap** — 每个 VirtualEmployee 对应真实 OpenClaw agentId + workspace
- **Skill Sync** — company/department/agent 三层 skill catalog 同步
- **Session Binding** — ConversationThread ↔ OpenClaw sessionKey 正式绑定
- **Tool Policy** — 按角色的工具白名单 + sandbox 策略

**Operating Recipes**:
- **CEO Strategy Loop** — Product + Research 并行 → strategic options → CEO 拍板
- **Product Build Loop** — Product → PM → Design → Engineering → Quality 链式
- **Launch / Growth Loop** — Growth + Customer Success + Partnerships 按需激活
- **Discovery / Synthesis Loop** — 多部门并行 → Cross-Agent Synthesis

**Department Expansion**:
- on-demand: Growth & Marketing, Customer Success
- situational: Sales & Partnerships, Business Operations, Trust/Security/Legal

### 领域 5: Evaluation & Benchmarks (V3.5)

**目标**: 建立可量化的评估体系

- 适配 TheAgentCompany 场景
- 过程级指标: convergence speed, fairness, information flow
- 对比基准: flat / hierarchical / OPC 三种拓扑
- 经营指标: 目标完成率、CEO 介入率、重试率

## 技术栈 (不变)

| 组件 | 技术 | 角色 |
|------|------|------|
| Company Control Plane | FastAPI + Pydantic + Postgres | 工单/任务图/治理/审批 |
| Agent Plane | OpenClaw | 单 agent runtime/skills/tools/session |
| Workflow Orchestration | LangGraph | 公司级 workflow graph |
| Persona Assets | agency-agents | PersonaPack 来源 |
| Communication | Feishu (V1), Slack (V2+) | 可见沟通表面 |
| Memory Storage | Redis + Postgres + Qdrant + MinIO | 多层存储 |
| Dashboard | Vue + Tailwind | 观察与管理面 |

## 优先级建议

```
紧迫性  ████████████  Semantic Convergence (V2.0)
        ████████      Memory Fabric (V2.8)
        ██████        Relationship Graph (V2.5)
        ████          Operating Recipes (V3.0)
        ██            Evaluation (V3.5)

价值     ████████████  Memory Fabric
        ████████████  Semantic Convergence
        ████████      Operating Recipes
        ██████        Relationship Graph
        ████          Evaluation
```

推荐执行顺序: V2.0 → V2.8 → V2.5 → V3.0 → V3.5
（Memory Fabric 价值最高但依赖基础设施搭建时间，Semantic Convergence 可先行因为有现成 baseline）

## 开放问题

1. V2.0 的语义一致性检测用 embedding cosine 还是 LLM-as-judge？
2. Memory Fabric 的 Qdrant 是否与 OpenClaw 自带的 memory 集成？还是独立部署？
3. Relationship Graph 是否需要运行时动态修改（agent 自行建立关系）？还是只允许 CEO/配置文件修改？
4. Operating Recipes 的分化是否需要先完成 Memory Fabric？（Recipe 切换依赖上下文记忆）
5. 评估基准是否需要外部参与者（对比人类团队 baseline）？
