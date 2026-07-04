# Agent Plane 深化 + Operating Recipes (V3.0)

## 概述

将 OpenClaw 从 gateway 调用模式升级为完整 Agent Plane 集成；同时实现 4 种 Operating Recipe 的分化运行，并按需激活剩余部门。

## 当前状态

**Agent Plane**:
- `app/openclaw/services.py` — 通过 HTTP 调用 OpenClaw Gateway `/chat/completions`
- `app/openclaw/provisioner.py` — Agent 配置 provisioning
- `.runtime/openclaw/` — 7 个 agent 的 workspace 文件（IDENTITY/SOUL/TOOLS/AGENTS 等）
- `scripts/sync_skills.py` — skill 同步脚本
- 现状：gateway 调用 + 静态 workspace 文件，无动态 session binding

**Operating Recipes**:
- 当前只有一种模式：Phase Discussion（COS plan → 多 phase → 汇总）
- 设计文档已定义 4 种 recipe，但运行时未分化

**Departments**:
- always-on (7): Executive Office, Product, Research, PM, Design, Engineering, Quality
- 未激活 (5): Growth & Marketing, Sales & Partnerships, Customer Success, Business Operations, Trust/Security/Legal

## 目标能力

### Part A: Agent Plane 深化

#### C1: Workspace Bootstrap

**验收条件**:
- 每个 VirtualEmployee 自动映射到 OpenClaw agentId
- 启动时自动同步 workspace 文件到 OpenClaw
- workspace 变更（IDENTITY/TOOLS 等）自动热更新
- 支持 `EmployeePack → OpenClawWorkspaceBundle` 编译路径

#### C2: Skill Sync (三层 Catalog)

**验收条件**:
- Company Skills: 所有 agent 共享（Feishu messaging, calendar, docs）
- Department Skills: 部门内共享（code review → Engineering）
- Agent-Specific Skills: 单 agent 独有（phase planning → COS）
- `scripts/sync_skills.py` 升级为正式的 SkillCatalogService
- 技能变更 audit trail

#### C3: Session Binding

**验收条件**:
- ConversationThread.thread_id ↔ OpenClaw sessionKey 正式绑定
- 同一 thread 内的多轮对话共享 OpenClaw session context
- /new 命令创建新 session binding
- /end 命令清理 session binding

#### C4: Tool Policy

**验收条件**:
- 按角色定义工具白名单（Engineering → code/test/build）
- 高风险工具需要 approval gate
- sandbox 策略: 代码执行必须在隔离环境
- Budget governance: per-tool cost tracking

### Part B: Operating Recipes 分化

#### C5: CEO Strategy Loop

**验收条件**:
- 触发条件: CEO 方向/优先级/资源决策类指令
- 参与者: COS + Product Lead + Research Lead
- 产出: strategic options → CEO decision → company checkpoint
- 产出区分: 事实 / 推断 / 决策 / 待确认
- 战略决策进入 company_shared memory

#### C6: Product Build Loop

**验收条件**:
- 触发条件: 产品功能需求
- 链路: Product → PM → Design → Engineering → Quality
- Quality 双模式: Evidence mode → Verdict mode
- 最多 3 次 retry，超过升级到 COS + CEO
- 交付物带 EvidenceArtifact + HandoffTag + Checkpoint

#### C7: Launch / Growth Loop

**验收条件**:
- 触发条件: Product milestone ready
- 按需激活: Growth Lead + Customer Success Lead + optional Partnerships
- 产出: 消息/渠道/支持材料/反馈闭环
- 对外材料经过 Trust & Compliance 校验

#### C8: Discovery / Synthesis Loop

**验收条件**:
- 触发条件: 多维调研/分析需求
- 并行产出: Research / Product / Design / optional Growth
- 独立综合阶段: 显式标注结论来源
- 不把不同部门观点混成单一答案

### Part C: Department Expansion

#### C9: On-demand Departments

**验收条件**:
- Growth & Marketing: 上线/增长/品牌任务时自动激活
- Customer Success: 用户反馈/支持/留存任务时激活
- 激活条件可配置（关键词/CEO 指令/recipe 触发）

#### C10: Situational Departments

**验收条件**:
- Sales & Partnerships: BD/合作场景手动激活
- Business Operations: 财务/流程/内部运营场景
- Trust/Security/Legal: 合规/风险/审计场景
- 激活后正式参与 Operating Recipe

## 技术约束

- Recipe 选择应由 COS 基于 CEOCommand 分析自动推荐，CEO 可 override
- 部门激活不能影响已在运行的 Phase Discussion
- Workspace bootstrap 必须幂等（重复执行安全）
- Skill sync 必须处理版本冲突

## 依赖

- Memory Fabric (V2.8) — Recipe 切换依赖上下文记忆
- Relationship Graph (V2.5) — Recipe 内的路由依赖关系图
- `docs/multi-agent-development-plan.md` (完整设计)
- `docs/openclaw-native-agent-plane.md` (Agent Plane 定位)
- `docs/one-person-company-org-model.md` (组织模型)
