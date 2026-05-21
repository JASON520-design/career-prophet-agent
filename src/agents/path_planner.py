"""
Path Planner Agent — Phase 3 of the Career Prophet pipeline.

This is the core reasoning engine. It uses long-chain reasoning (chain-of-thought)
to generate personalized, time-sequenced learning paths:

Inputs:
- Student profile (major, grade, GPA, internships, interests)
- Skill gap analysis (from SkillDecomposerAgent)
- Target career direction (from IndustryAnalystAgent)

Reasoning Chain (6-hop):
1. Current state assessment — where is the student now?
2. Target state definition — what does the target role require?
3. Gap quantification — what's missing, by how much?
4. Resource identification — what courses/projects/certificates fill each gap?
5. Timeline construction — sequence actions across semesters
6. Contingency planning — what if Plan A doesn't work?

Output: A semester-by-semester action plan with measurable milestones.
"""

import json
from typing import Any

from .base import AgentConfig, BaseAgent

PATH_PLANNER_PROMPT = """You are a career development strategist. Using long-chain reasoning 
(chain-of-thought), generate a personalized 6-semester career preparation plan.

## Student Profile
- Major: {major}
- Grade: {grade}
- GPA: {gpa}
- Prior Internships: {internships}
- Career Interests: {interests}
- Target Role: {target_role}

## Skill Gap Analysis
Current Skills: {current_skills}
Required Skills for Target Role:
{required_skills}

## Reasoning Instructions
Think step by step through this 6-hop reasoning chain:

**Step 1 — Current State Assessment**
What does this student already have? List their strengths and existing assets.

**Step 2 — Target State Definition**
What does the target role require at graduation? Define the ideal candidate profile.

**Step 3 — Gap Quantification**
For each missing skill, quantify the gap: how much learning is needed?
Rate each gap as: minor (1-2 months), moderate (3-6 months), major (6+ months).

**Step 4 — Resource Identification**
For each gap, identify specific resources:
- University courses (course codes if possible)
- Online courses / MOOCs
- Project ideas (describe briefly)
- Certificates to pursue
- Internship types to target

**Step 5 — Timeline Construction**
Build a semester-by-semester plan (6 semesters):
- Semester N: Actions, milestones, expected outcomes
- Include: courses, self-study, projects, internship applications, competitions
- Each semester should have 3-5 concrete action items

**Step 6 — Contingency Planning**
Identify 2-3 risks (e.g., competitive market, course availability) and mitigation strategies.

## Output Format
Return a JSON object with ALL of the above reasoning steps included:

{{
  "student_profile": {{...}},
  "target_role": "...",
  "reasoning_chain": {{
    "step1_assessment": {{...}},
    "step2_target": {{...}},
    "step3_gaps": [...],
    "step4_resources": {{...}},
    "step5_timeline": [
      {{
        "semester": "大三上",
        "actions": ["行动1", "行动2"],
        "milestones": ["里程碑1"],
        "expected_outcomes": "..."
      }}
    ],
    "step6_contingency": [...]
  }},
  "total_prep_months": 18,
  "confidence_score": 0.85
}}"""


class PathPlannerAgent(BaseAgent):
    """Phase 3: Long-chain reasoning for personalized career path generation.

    This agent implements a 6-hop reasoning chain to go from
    "I'm a CS junior" → "Here's exactly what to do each semester."
    """

    def __init__(self, api_endpoint: str, api_key: str):
        config = AgentConfig(
            name="PathPlanner",
            system_prompt=(
                "You are a strategic career planner. Use chain-of-thought reasoning "
                "to generate detailed, actionable semester-by-semester plans. "
                "Always respond with valid JSON only."
            ),
            temperature=0.5,  # Slightly higher for creative path generation
            max_tokens=8192,   # Long reasoning chains need more tokens
            max_retries=3,
        )
        super().__init__(config, api_endpoint, api_key)

    def build_prompt(self, input_data: dict) -> str:
        skill_gaps = input_data.get("skill_gaps", {})
        current_skills = json.dumps(input_data.get("current_skills", []), ensure_ascii=False)

        # Format required skills from skill gap analysis
        req_parts = []
        for category in ["hard_skills", "soft_skills", "domain_knowledge"]:
            skills = skill_gaps.get(category, [])
            if skills:
                req_parts.append(f"\n{category}:")
                for s in skills:
                    req_parts.append(f"  - {s.get('name', '?')} "
                                     f"(proficiency: {s.get('proficiency', '?')}, "
                                     f"priority: {s.get('priority', '?')})")

        return PATH_PLANNER_PROMPT.format(
            major=input_data["major"],
            grade=input_data.get("grade", "大三"),
            gpa=input_data.get("gpa", "3.0"),
            internships=input_data.get("internships", "无"),
            interests=input_data.get("interests", "未指定"),
            target_role=input_data.get("target_role", "未指定"),
            current_skills=current_skills,
            required_skills="\n".join(req_parts) if req_parts else "未提供",
        )

    def parse_output(self, raw_output: str) -> dict:
        cleaned = raw_output.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1])
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {"error": "parse_failed", "raw": raw_output}
