# Career Prophet — System Architecture

## Overview

Career Prophet (职途先知) is a multi-agent AI system that generates personalized career development plans for university students. It uses **4 specialized agents** orchestrated through a **sequential pipeline**, powered by **Xiaomi Mixtral 8x7B LLM** with **long-chain reasoning (6-hop Chain-of-Thought)**.

---

## Architecture Diagram

```
                        ┌─────────────────────┐
                        │    Student Input     │
                        │  (major, grade,      │
                        │   gpa, internships)  │
                        └──────────┬──────────┘
                                   │
                                   ▼
              ┌────────────────────────────────────────┐
              │        CareerProphetOrchestrator        │
              │  ┌──────────────────────────────────┐  │
              │  │  Phase 1: IndustryAnalystAgent   │  │
              │  │  ┌────────────────────────────┐  │  │
              │  │  │ Job Market Data (RAG)       │  │  │
              │  │  │ ┌──────────┐ ┌──────────┐  │  │  │
              │  │  │ │ Boss直聘  │ │  猎聘    │  │  │  │
              │  │  │ │ 数据      │ │  数据    │  │  │  │
              │  │  │ └──────────┘ └──────────┘  │  │  │
              │  │  └────────────────────────────┘  │  │
              │  │  Output: Ranked career directions │  │
              │  └───────────────┬──────────────────┘  │
              │                  │                      │
              │                  ▼                      │
              │  ┌──────────────────────────────────┐  │
              │  │  Phase 2: SkillDecomposerAgent    │  │
              │  │  ┌────────────────────────────┐  │  │
              │  │  │ Per-role analysis (x3 top)  │  │  │
              │  │  │ • Hard skills                │  │  │
              │  │  │ • Soft skills                │  │  │
              │  │  │ • Domain knowledge           │  │  │
              │  │  └────────────────────────────┘  │  │
              │  │  Output: Skill gap matrices       │  │
              │  └───────────────┬──────────────────┘  │
              │                  │                      │
              │                  ▼                      │
              │  ┌──────────────────────────────────┐  │
              │  │  Phase 3: PathPlannerAgent ⭐      │  │
              │  │  ┌────────────────────────────┐  │  │
              │  │  │ Long-Chain Reasoning (6-hop) │  │  │
              │  │  │                              │  │  │
              │  │  │  1️⃣ 现状评估                  │  │  │
              │  │  │  2️⃣ 目标画像                  │  │  │
              │  │  │  3️⃣ 差距量化                  │  │  │
              │  │  │  4️⃣ 资源映射                  │  │  │
              │  │  │  5️⃣ 时间线构建                │  │  │
              │  │  │  6️⃣ 风险预案                  │  │  │
              │  │  └────────────────────────────┘  │  │
              │  │  Output: 6-semester action plan   │  │
              │  └───────────────┬──────────────────┘  │
              │                  │                      │
              │                  ▼                      │
              │  ┌──────────────────────────────────┐  │
              │  │  Phase 4: JobMatcherAgent         │  │
              │  │  ┌────────────────────────────┐  │  │
              │  │  │ Semantic match + ranking    │  │  │
              │  │  │ • Skill overlap scoring     │  │  │
              │  │  │ • Location/salary matching  │  │  │
              │  │  │ • Application strategy      │  │  │
              │  │  └────────────────────────────┘  │  │
              │  │  Output: Top-N matched positions  │  │
              │  └──────────────────────────────────┘  │
              └────────────────────────────────────────┘
                                   │
                                   ▼
                        ┌─────────────────────┐
                        │   Career Plan JSON  │
                        │  + Top Job Matches  │
                        └─────────────────────┘
```

---

## Data Flow

### Sequential Pipeline
The system follows a **strict sequential pipeline** because each phase depends on the output of the previous phase:

```
Input → Phase1(Roles) → Phase2(Skills) → Phase3(Plan) → Phase4(Jobs) → Output
```

Phase 2 runs **in parallel across multiple roles** (up to 3) since each role's skill decomposition is independent.

### Context Accumulation
Each agent's output enriches the input context for subsequent agents:

```
Phase 1 Output: [{role, demand_score, trend, sectors}]
                    ↓ enriches
Phase 2 Input:   {role, major, grade} + Phase1 context
                    ↓ enriches
Phase 3 Input:   {major, grade, gpa} + {target_role} + {skill_gaps}
                    ↓ enriches
Phase 4 Input:   {skills, target_role, location} + Phase1-3 context
```

---

## Agent Communication Protocol

All agents communicate through the Orchestrator using a standardized interface:

```python
class BaseAgent:
    def build_prompt(input_data: dict) -> str: ...
    def parse_output(raw_output: str) -> dict: ...
    def run(input_data: dict) -> AgentResponse: ...

@dataclass
class AgentResponse:
    content: str          # Raw LLM output
    parsed_data: dict     # Structured parsed output
    tokens_used: int      # Token consumption
    latency_ms: float     # Response time
    success: bool         # Execution status
```

---

## Token Budget Management

The system enforces a **token budget** per user request to prevent runaway costs:

| Phase | Typical Tokens | Budget Cap |
|-------|---------------|------------|
| Phase 1 (Industry Analyst) | ~5,000 | 10,000 |
| Phase 2 (Skill Decomposer x3) | ~7,000 | 15,000 |
| Phase 3 (Path Planner) | ~18,000 | 25,000 |
| Phase 4 (Job Matcher) | ~5,000 | 10,000 |
| **Total** | **~35,000** | **50,000** |

Daily aggregate: ~3,000,000 tokens (across ~90 requests).

---

## Error Handling & Resilience

1. **Retry with exponential backoff**: Each agent retries up to 3 times
2. **Phase-level checkpointing**: If Phase 3 fails, can resume from Phase 2 output
3. **Graceful degradation**: If Phase 4 fails, still return Phase 1-3 results
4. **Fallback prompts**: Simplified prompts when responses are malformed

---

## Security

- API keys managed via environment variables (never in code)
- Student data anonymized in logs
- Rate limiting at API Gateway level
- No persistent storage of LLM conversation history

---

## Performance Benchmarks

| Metric | Value |
|--------|-------|
| Avg. Pipeline Latency | ~12 seconds |
| Phase 3 (Reasoning) Latency | ~7 seconds |
| Concurrent Requests (current) | ~5/sec |
| Max Concurrent (projected) | 20/sec |
| Token throughput | ~250K tokens/min |
