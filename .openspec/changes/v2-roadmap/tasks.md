# V2 Roadmap — Tasks

## Phase 1: V2.0 Semantic Convergence

### 1.1 Embedding 基础设施
- [ ] 选定 embedding 模型（OpenClaw 内置 vs 独立部署）
- [ ] 实现异步 embedding 调用 + LRU 缓存
- [ ] 集成到 PhaseOrchestrator 循环中

### 1.2 Semantic Stability Detection
- [ ] 定义 agent position vector 表示
- [ ] 实现跨轮次 position drift 计算
- [ ] 定义 stability threshold 配置
- [ ] 单元测试: 稳定/不稳定场景

### 1.3 Information Saturation
- [ ] 实现 novelty score 计算（新轮 vs 已有上下文）
- [ ] 定义 saturation threshold + 连续 K 轮规则
- [ ] 单元测试: 重复 vs 新信息场景

### 1.4 Consensus Signaling Protocol
- [ ] 定义 `CONSENSUS: agree/partial/disagree` 信号格式
- [ ] 修改 agent prompt 引导产出 consensus 信号
- [ ] 实现 consensus 统计 + supermajority 判定
- [ ] 与 PhaseOrchestrator 集成

### 1.5 Convergence Fusion Engine
- [ ] 实现 multi-signal weighted vote
- [ ] 2/3 → suggest_wrap_up, 3/3 → force_complete
- [ ] 替换/增强当前 ConvergenceDetector
- [ ] 集成测试: 完整讨论 → 自动收敛

### 1.6 Dynamic Phase Re-planning
- [ ] 定义 PHASE_REPLAN 信号格式
- [ ] COS prompt 增加 re-plan 能力
- [ ] PhaseOrchestrator 支持中途 plan 变更
- [ ] RunTrace 记录 replan 事件

### 1.7 Convergence Dashboard
- [ ] Dashboard API: 收敛曲线数据接口
- [ ] 前端: 实时收敛可视化组件
- [ ] 支持历史讨论回放

---

## Phase 2: V2.5 Relationship Graph

### 2.1 Relationship Schema
- [ ] 定义 YAML schema (4 种关系类型)
- [ ] 实现 schema 验证（无孤立节点、无循环 reporting）
- [ ] 默认 7-agent 关系图配置
- [ ] 迁移当前硬编码权重到 YAML

### 2.2 Routing Engine
- [ ] 实现本地路由决策接口
- [ ] 基于关系类型 + 上下文的路由逻辑
- [ ] 多跳路由支持
- [ ] RunTrace 记录路由决策
- [ ] 替换当前 RelationshipResolver

### 2.3 Org-Chart Editor
- [ ] Dashboard API: 关系图 CRUD
- [ ] 前端: 力导向图可视化
- [ ] 拖拽编辑 + 实时验证
- [ ] 导出 YAML

### 2.4 Templates
- [ ] 定义 3 种预设模板
- [ ] 一键创建功能
- [ ] 模板自定义 + 保存

---

## Phase 3: V2.8 Memory Fabric

### 3.1 Storage Layer
- [ ] Redis adapter (working/run scope)
- [ ] Postgres schema (episodic/checkpoint/metadata)
- [ ] Qdrant collection setup (semantic)
- [ ] MinIO bucket setup (evidence)
- [ ] 统一 MemoryStore 接口

### 3.2 Scope & Kind 实现
- [ ] MemoryRecord 完整实现 (scope × kind 矩阵)
- [ ] MemoryNamespace 管理
- [ ] 读写策略引擎
- [ ] TTL / retention 管理

### 3.3 Recall API
- [ ] RecallQuery 实现
- [ ] 向量 + 元数据混合检索
- [ ] scope_filter 强制校验
- [ ] 集成到 PhaseOrchestrator (task-start recall)

### 3.4 Promotion Chain
- [ ] LearningCandidate 数据模型
- [ ] EvolutionReview 审批流程
- [ ] L1/L2/L3 promotion 逻辑
- [ ] 审批 UI (Dashboard)

### 3.5 Distillation Pipeline
- [ ] Run 结束触发 hook
- [ ] 长 trace 摘要 → LearningCandidate
- [ ] 自动 L1 写入
- [ ] L2/L3 候选排队

### 3.6 Bridge with OpenClaw
- [ ] OpenClaw session memory ↔ run scope 同步
- [ ] 避免双写冲突

---

## Phase 4: V3.0 Agent Plane + Recipes

### 4.1 Workspace Bootstrap
- [ ] EmployeePack → OpenClawWorkspaceBundle 编译
- [ ] 启动时自动 provision
- [ ] 热更新机制

### 4.2 Skill Catalog Service
- [ ] 三层 skill 注册表
- [ ] sync_skills.py → SkillCatalogService
- [ ] Skill 变更 audit

### 4.3 Session Binding
- [ ] thread_id ↔ sessionKey mapping
- [ ] /new /end 对应 session 操作

### 4.4 Recipe Dispatcher
- [ ] COS Recipe Classifier (LLM-based)
- [ ] 4 种 recipe 路由逻辑
- [ ] CEO override 机制

### 4.5 Individual Recipes
- [ ] CEO Strategy Loop 实现
- [ ] Product Build Loop 实现
- [ ] Launch/Growth Loop 实现
- [ ] Discovery/Synthesis Loop 实现

### 4.6 Department Expansion
- [ ] 激活条件配置化
- [ ] on-demand department runtime
- [ ] situational department runtime

---

## Phase 5: V3.5 Evaluation

### 5.1 Benchmark Harness
- [ ] TheAgentCompany 场景选取 + 映射
- [ ] 自动化运行 + 评分框架

### 5.2 Metrics
- [ ] 过程级指标采集
- [ ] 经营指标采集
- [ ] Dashboard 指标面板

### 5.3 Comparison
- [ ] Flat/Hierarchical/OPC 三种 topology 实现
- [ ] 对比报告生成
