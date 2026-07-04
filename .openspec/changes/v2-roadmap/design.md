# V2 Roadmap — Design Overview

## 架构演进图

```
V1.8.4 (当前)                          V3.0+ (目标)
═══════════════                        ═══════════════

┌────────────────────┐                 ┌────────────────────┐
│   Feishu Group     │                 │   Feishu / Slack   │
│   Phase Discussion │                 │   Multi-Recipe     │
│   (单模式)          │                 │   (4 种 Recipe)    │
└────────┬───────────┘                 └────────┬───────────┘
         │                                      │
┌────────▼───────────┐                 ┌────────▼───────────┐
│  PhaseOrchestrator │                 │  RecipeDispatcher  │
│  ─────────────────  │                 │  ─────────────────  │
│  轮次限制 + Jaccard │                 │  Semantic Conv.    │
│  Extension + Cancel │                 │  Dynamic Replan    │
│                    │                 │  Consensus Signal  │
└────────┬───────────┘                 └────────┬───────────┘
         │                                      │
┌────────▼───────────┐                 ┌────────▼───────────┐
│  RelationResolver  │                 │  Relationship      │
│  (静态权重)         │                 │  Graph Engine      │
│                    │                 │  (声明式 + 本地路由) │
└────────┬───────────┘                 └────────┬───────────┘
         │                                      │
┌────────▼───────────┐                 ┌────────▼───────────┐
│  OpenClaw Gateway  │                 │  OpenClaw Agent    │
│  (HTTP 调用)        │                 │  Plane (full)      │
│                    │                 │  workspace/skill/  │
│                    │                 │  session/sandbox   │
└────────┬───────────┘                 └────────┬───────────┘
         │                                      │
┌────────▼───────────┐                 ┌────────▼───────────┐
│  Session Memory    │                 │  Memory Fabric     │
│  (per-session only)│                 │  4 scope × 5 kind  │
│                    │                 │  promotion chain   │
│                    │                 │  distillation      │
└────────────────────┘                 └────────────────────┘
```

## 领域间依赖关系

```
┌──────────────────────────────────────────────────────────┐
│                                                          │
│   V2.0 Semantic          V2.5 Relationship               │
│   Convergence            Graph                           │
│       │                      │                           │
│       │    ┌─────────────────┤                           │
│       │    │                 │                           │
│       ▼    ▼                 ▼                           │
│   V2.8 Memory Fabric                                     │
│       │                                                  │
│       │                                                  │
│       ▼                                                  │
│   V3.0 Agent Plane + Operating Recipes                   │
│       │                                                  │
│       │                                                  │
│       ▼                                                  │
│   V3.5 Evaluation & Benchmarks                           │
│                                                          │
└──────────────────────────────────────────────────────────┘

依赖说明:
- V2.0 和 V2.5 可并行开发（互不依赖）
- V2.8 Memory Fabric 依赖 V2.0 的收敛信号做 distillation 触发
- V3.0 Recipes 依赖 Memory Fabric (上下文记忆) + Relationship Graph (路由)
- V3.5 Evaluation 依赖前面所有系统稳定运行
```

## 关键设计决策

### D1: 收敛检测策略

**决策**: 多信号融合，不依赖单一指标

```
                    ┌──────────────┐
                    │   Fusion     │
                    │   Engine     │
                    └──────┬───────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
    │Semantic │      │ Info    │      │Consensus│
    │Stability│      │Saturat.│      │Signaling│
    └─────────┘      └─────────┘      └─────────┘

    Weighted vote: 任意 2/3 信号触发 → suggest_wrap_up
                   全部 3/3 触发 → force_complete
```

**理由**: 单一指标容易被特殊场景欺骗（如 agent 换了表述但立场未变）

### D2: Memory 写入时机

**决策**: lazy write + end-of-run distillation

- 讨论进行中只写 `run` scope (Redis)
- Run 结束后触发 distillation pipeline
- Distillation 产出 LearningCandidate → 进入 promotion 流程

**理由**: 避免讨论中频繁写入影响响应延迟；蒸馏后的记忆质量更高

### D3: Recipe 选择机制

**决策**: COS 推荐 + CEO override

```
CEOCommand
    │
    ▼
┌──────────────────┐
│ COS Recipe       │
│ Classifier       │
│ (LLM-based)      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐
│ Recommended:     │────▶│ CEO confirms     │
│ Product Build    │     │ or overrides     │
└──────────────────┘     └──────────────────┘
```

**理由**: CEO 不需要记住有哪些 recipe；COS 智能推荐，CEO 只需确认或改

### D4: Agent Plane 集成模式

**决策**: 增量深化，不一次性全切

```
Phase 1: Gateway 调用 (当前) ← 保持
Phase 2: + Workspace bootstrap (自动同步身份/工具)
Phase 3: + Session binding (thread ↔ session)
Phase 4: + Skill catalog sync (三层 skill)
Phase 5: + Full sandbox policy
```

**理由**: 每一步可独立验证，失败可回退

## 数据流全景 (V3.0 目标态)

```
CEO Command
    │
    ▼
Executive Office (COS)
    │
    ├─► Recipe Classification
    │       │
    │       ▼
    ├─► Department Activation
    │       │
    │       ▼
    ├─► TaskGraph Construction
    │       │
    │       ▼
    └─► Phase Orchestration
            │
            ├─► Relationship Graph → Speaker Selection
            │
            ├─► Memory Recall → Context Injection
            │
            ├─► OpenClaw Agent Plane → LLM + Tools
            │
            ├─► Convergence Detection → Stop/Continue
            │
            ├─► CEO /inject → Opinion Queue
            │
            └─► Phase Complete → Next Phase or Synthesis
                    │
                    ▼
            End-of-Run Pipeline
                    │
                    ├─► Memory Distillation
                    ├─► RunTrace Finalization
                    ├─► Checkpoint Creation
                    └─► CEO Summary Delivery
```
