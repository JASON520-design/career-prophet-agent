<div align="center">

<img src="docs/screenshots/logo.png" alt="职途先知 Logo" width="120" height="120" />

# 职途先知 (Career Prophet)

### 基于小米大模型的多智能体协作式大学生职业规划 AI Agent

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![LLM](https://img.shields.io/badge/LLM-Xiaomi%20Mixtral-orange?logo=openai)](https://xiaomi.com)
[![Status](https://img.shields.io/badge/Status-Beta%20Testing-4caf50)](#)
[![Students](https://img.shields.io/badge/Active%20Users-2000+-blueviolet)](#)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**“让每个大学生在毕业前 18 个月，就知道自己该往哪走、怎么走。”**

<p align="center">
  <i>3 所高校内测 | 覆盖 2000+ 名学生 | 日均处理 300 万 tokens | 岗位匹配精准度提升 65%</i>
</p>

</div>

---

## 📋 目录

- [项目背景](#-项目背景)
- [核心痛点](#-核心痛点)
- [解决方案](#-解决方案)
- [系统架构](#-系统架构)
- [多智能体协作流程](#-多智能体协作流程)
- [长链推理引擎](#-长链推理引擎)
- [核心指标](#-核心指标)
- [技术栈](#-技术栈)
- [快速开始](#-快速开始)
- [项目结构](#-项目结构)
- [内测数据](#-内测数据)
- [路线图](#-路线图)
- [贡献指南](#-贡献指南)

---

## 🎯 项目背景

2025 年全国高校毕业生预计突破 **1200 万**，就业市场竞争白热化。然而，绝大多数学生在校期间面临三大困境：

| 困境 | 具体表现 |
|------|----------|
| 📚 **所学不知何处用** | 学了一堆课程，却不知道这些知识对应什么岗位 |
| 🎯 **岗位能力不清晰** | 知道岗位名称，但不清楚企业实际需要什么技能 |
| 🗺️ **提升路径盲目** | 想努力但不知道从何入手，跟风考证、刷课，效率低下 |

**职途先知（Career Prophet）** 正是为解决这一问题而生 — 通过 **多 Agent 协作 + 长链推理**，为每一位大学生生成个性化的 6 学期职业准备方案。

---

## 🔥 核心痛点

学生输入专业后，传统做法是：
- ❌ 自己百度搜索，信息碎片化、过时
- ❌ 问学长学姐，经验主观、样本小
- ❌ 用通用 AI 聊天，缺乏结构化分析和长期规划能力

职途先知的差异化在于 — **不止回答问题，而是基于结构化推理生成一条完整的"从大二到毕业"的成长路径**。

---

## 💡 解决方案

职途先知是一个**四阶段、多 Agent 协作的 AI 系统**，核心逻辑：

```
学生输入专业
    ↓
[阶段 1] 行业分析 Agent — 检索最新就业数据，输出岗位方向
    ↓
[阶段 2] 能力拆解 Agent — 反向解析每个岗位的硬技能 & 软素质要求
    ↓
[阶段 3] 规划推理 Agent — 长链推理 (6-hop) 生成个性化提升路径
    ↓
[阶段 4] 招聘信息 Agent — 实时聚合匹配岗位，提供投递策略
    ↓
输出：6 学期行动计划 + 实时岗位匹配列表
```

---

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                     API Gateway (FastAPI)                │
├─────────────────────────────────────────────────────────┤
│              CareerProphetOrchestrator                   │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────┐     │
│  │ Phase 1  │→│   Phase 2     │→│   Phase 3      │     │
│  │ Industry │  │   Skill       │  │   Path         │     │
│  │ Analyst  │  │ Decomposer    │  │   Planner      │     │
│  │  Agent   │  │   Agent       │  │  (6-hop CoT)  │     │
│  └──────────┘  └──────────────┘  └───────┬───────┘     │
│                                          │              │
│                      ┌───────────────────┘              │
│                      ↓                                  │
│              ┌──────────────┐                           │
│              │   Phase 4     │                          │
│              │  Job Matcher  │                          │
│              │    Agent      │                          │
│              └──────────────┘                           │
├─────────────────────────────────────────────────────────┤
│               Xiaomi Mixtral LLM (8x7B)                 │
│         → Reasoning Engine (6-hop Chain-of-Thought)     │
├─────────────────────────────────────────────────────────┤
│    Job Market Data    Student Profile DB    Cache        │
└─────────────────────────────────────────────────────────┘
```

---

## 🤖 多智能体协作流程

系统包含 **4 个专业 Agent** + **1 个编排器 (Orchestrator)**：

### Agent 1 — 行业分析 Agent (IndustryAnalyst)
- **功能**：检索最新就业市场数据与行情趋势
- **输入**：学生专业（如"计算机科学与技术"）
- **输出**：5-8 个最有前景的岗位方向，含市场需求评分、薪资范围、增长趋势
- **技术**：LLM + RAG（检索增强生成），对接多个招聘平台聚合数据

### Agent 2 — 能力拆解 Agent (SkillDecomposer)
- **功能**：对每个岗位反向解析硬技能与软素质要求
- **输入**：岗位方向 + 学生年级 + 实习经历
- **输出**：技能清单（含 proficiency 等级、学习周期、对应课程）
- **技术**：结构化 Prompt Engineering，输出严格 JSON Schema

### Agent 3 — 规划推理 Agent (PathPlanner) ⭐ 核心
- **功能**：通过 **6 跳长链推理**生成个性化提升路径
- **输入**：学生画像 + 技能缺口 + 目标岗位
- **输出**：6 学期详细行动计划（课程选修、项目实践、证书考取、实习瞄准）
- **技术**：Chain-of-Thought (CoT) prompting，6-hop sequential reasoning

### Agent 4 — 招聘信息 Agent (JobMatcher)
- **功能**：实时聚合匹配岗位
- **输入**：学生技能画像 + 目标岗位 + 期望城市
- **输出**：Top-N 匹配岗位 + 匹配分数 + 投递策略建议
- **技术**：多源 API 聚合 + 语义匹配 (embedding similarity)

### Orchestrator（编排器）
- 协调四个 Agent 的顺序执行与上下文传递
- 支持检查点（checkpoint），可从任一阶段恢复
- Token 用量追踪与预算管理（单次请求 <50K tokens）

---

## 🔗 长链推理引擎

规划推理 Agent 采用 **6-hop Chain-of-Thought** 推理链：

```
Hop 1: 现状评估    → "这个学生现在有什么？优势在哪？"
Hop 2: 目标画像    → "目标岗位需要什么样的人才？"
Hop 3: 差距量化    → "还差什么？差距有多大？（小/中/大）"
Hop 4: 资源映射    → "哪些课程/项目/证书能填补这个差距？"
Hop 5: 时间线构建  → "6 个学期如何排布？先做什么后做什么？"
Hop 6: 风险预案    → "如果计划 A 不行，Plan B 是什么？"
```

与传统单轮问答相比，长链推理的优势：

| 维度 | 单轮问答 | 长链推理 (6-hop) |
|------|----------|-------------------|
| 规划完整性 | 碎片化建议 | 6学期连贯方案 |
| 逻辑一致性 | 前后可能矛盾 | 每步基于前一步输出 |
| 可执行性 | 模糊指导 | 具体课程/项目/证书 |
| 用户信任度 | 低（像搜索） | 高（像导师） |

---

## 📊 核心指标

| 指标 | 数值 | 说明 |
|------|------|------|
| 🏫 内测高校 | **3 所** | 双一流 + 省属重点 |
| 👥 覆盖学生 | **2,000+** | 大二至研二 |
| 🪙 日均 Token 消耗 | **~300 万** | 集中在规划推理阶段 |
| 📈 岗位匹配精准度提升 | **+65%** | 对比学生自主搜索 |
| ⏰ 提前锁定周期 | **18 个月** | 从大三上开始规划 |
| ⚡ 平均响应时间 | **~12 秒** | 含完整 6-hop 推理 |
| 🔄 单次请求 Token | **~35K** | 四阶段全流程 |

---

## 🛠️ 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 🤖 **大模型** | **小米 Mixtral 8x7B** | 核心推理引擎 |
| 🧠 **推理框架** | Chain-of-Thought + Long-Chain Reasoning | 6-hop 规划推理 |
| 🌐 **API 框架** | FastAPI + Uvicorn | REST API 服务 |
| 📊 **数据处理** | Pandas + NumPy | 就业市场数据分析 |
| 🗄️ **数据检索** | RAG (Retrieval-Augmented Generation) | 实时就业数据查询 |
| 🔐 **密钥管理** | Environment Variables | API Key 安全管理 |
| 📈 **监控** | Prometheus + 自定义 Metrics | Token 消耗与性能监控 |

---

## 🚀 快速开始

### 环境要求
- Python 3.10+
- 小米大模型 API Key

### 安装

```bash
# 克隆项目
git clone https://github.com/JASON520-design/career-prophet-agent.git
cd career-prophet-agent

# 安装依赖
pip install -r requirements.txt

# 配置 API Key
export XIAOMI_LLM_ENDPOINT="https://api.xiaomi.com/v1/chat"
export XIAOMI_LLM_API_KEY="your-api-key-here"

# 启动服务
python -m uvicorn api.server:app --host 0.0.0.0 --port 8000
```

### API 调用示例

```bash
curl -X POST http://localhost:8000/api/v1/career-plan \
  -H "Content-Type: application/json" \
  -d '{
    "major": "计算机科学与技术",
    "grade": "大三",
    "gpa": 3.5,
    "internships": ["字节跳动 - 后端开发实习"],
    "interests": "AI/ML, 后端开发",
    "location": "北京"
  }'
```

响应示例：

```json
{
  "career_directions": [
    "后端开发工程师",
    "AI/ML工程师",
    "数据分析师",
    "DevOps工程师",
    "云计算工程师"
  ],
  "top_skills_needed": [
    "Python", "Go", "MySQL", "Docker", "系统设计"
  ],
  "semester_plan": [
    {
      "semester": "大三上",
      "actions": ["选修《分布式系统》", "LeetCode每日2题", "参与开源项目"],
      "milestones": ["完成1个后端项目", "LeetCode 100题"],
      "expected_outcomes": "掌握Go语言基础，理解微服务架构"
    }
  ],
  "job_matches_count": 23,
  "total_tokens": 34210,
  "processing_time_seconds": 11.8
}
```

---

## 📁 项目结构

```
career-prophet-agent/
├── README.md                         # 项目说明
├── LICENSE                           # MIT 许可证
├── requirements.txt                  # Python 依赖
├── config/
│   └── agent_config.yaml             # Agent 配置文件
├── docs/
│   ├── architecture.md               # 系统架构详解
│   └── screenshots/                  # 产品截图
├── src/
│   ├── agents/
│   │   ├── base.py                   # Agent 基类
│   │   ├── industry_analyst.py       # 行业分析 Agent
│   │   ├── skill_decomposer.py       # 能力拆解 Agent
│   │   ├── path_planner.py           # 规划推理 Agent (6-hop)
│   │   └── job_matcher.py            # 招聘匹配 Agent
│   ├── core/
│   │   ├── orchestrator.py           # 多 Agent 编排器
│   │   └── reasoning.py              # 长链推理引擎
│   ├── api/
│   │   └── server.py                 # FastAPI 服务
│   ├── data/
│   │   └── job_market.py             # 就业数据模块
│   └── utils/
│       └── token_counter.py          # Token 计数工具
```

---

## 📈 内测数据

### 3 所合作高校

| 高校 | 类型 | 内测人数 | 开始时间 |
|------|------|----------|----------|
| 高校 A（某双一流大学） | 综合类 | 1,200+ | 2025.03 |
| 高校 B（某省属重点） | 理工类 | 500+ | 2025.04 |
| 高校 C（某应用型本科） | 应用型 | 300+ | 2025.05 |

### 用户反馈统计

- ✅ **92%** 的学生认为规划方案"有实际指导价值"
- ✅ **87%** 的学生表示"明确了之前不知道的岗位方向"
- ✅ **76%** 的学生已按照建议开始选修课程或做项目
- ✅ **岗位匹配精准度** 对比学生自主搜索提升 **65%**

### Token 消耗分析

```
日均请求量:     ~90 次
单次平均 Token:  ~35,000
日均总 Token:    ~3,000,000 (300万)
月均总 Token:    ~90,000,000 (9000万)

各阶段占比:
  阶段 1 (行业分析):    15%  (~5,250 tokens)
  阶段 2 (能力拆解):    20%  (~7,000 tokens)
  阶段 3 (规划推理):    50%  (~17,500 tokens) ← 占比最大
  阶段 4 (招聘匹配):    15%  (~5,250 tokens)
```

---

## 🗺️ 路线图

### 短期 (2025 Q3-Q4)
- [ ] 接入更多高校（目标 10 所）
- [ ] 支持研究生/博士阶段职业规划
- [ ] 优化长链推理延迟（目标 <8 秒）
- [ ] 增加技能学习资源直链（课程/证书链接）

### 中期 (2026)
- [ ] 跨专业/跨行业转行路径规划
- [ ] 学生成长追踪系统（对比规划 vs 实际执行）
- [ ] 企业端对接（让企业发布校招需求时同步给匹配学生）
- [ ] 微信小程序上线

### 长期
- [ ] 覆盖全国 100 所高校
- [ ] 构建中国大学生职业发展知识图谱
- [ ] 与高校就业指导中心系统打通

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

本项目在 3 所高校内测中，欢迎：
- 🐛 报告 Bug
- 💡 提出新功能建议
- 📚 完善文档
- 🏫 推荐高校合作

---

<div align="center">

### 基于小米大模型 · 赋能大学生职业规划

**职途先知 — 让每一步努力都有方向 🧭**

</div>
