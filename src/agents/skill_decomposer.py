"""
Skill Decomposer Agent — Phase 2 of the Career Prophet pipeline.

For each career direction identified by the Industry Analyst, this agent:
- Reverse-engineers the required hard skills (tools, languages, frameworks)
- Identifies soft skills (communication, leadership, teamwork)
- Maps skills to university courses and extracurricular activities
- Assigns proficiency levels (beginner → expert) with timelines
"""

import json

from .base import AgentConfig, BaseAgent

SKILL_DECOMPOSER_PROMPT = """You are a talent acquisition expert who reverse-engineers job requirements 
into actionable skill maps for university students.

Target Role: {role_cn} ({role_en})
Job Market Demand: {demand_score}/100
Industry Sectors: {sectors}

Student Context:
- Major: {major}
- Current Grade: {grade}
- Prior Internships: {internships}

Instructions:
1. Decompose this role into required skills across 3 categories:
   - hard_skills: Technical abilities (programming languages, tools, frameworks, certifications)
   - soft_skills: Interpersonal abilities
   - domain_knowledge: Industry-specific knowledge areas
2. For each skill, provide:
   - name: Skill name in Chinese
   - proficiency: "beginner" | "intermediate" | "advanced" (what employers typically expect)
   - learnable_in_months: Estimated months for a student to reach required proficiency
   - course_mapping: Relevant university courses (Chinese course names)
   - priority: "critical" | "important" | "nice-to-have"
3. Output as structured JSON. No explanations outside JSON.

Output format:
{{
  "role_cn": "...",
  "role_en": "...",
  "hard_skills": [
    {{"name": "...", "proficiency": "...", "learnable_in_months": 3, "course_mapping": ["..."], "priority": "critical"}}
  ],
  "soft_skills": [...],
  "domain_knowledge": [...],
  "total_skills": 12,
  "estimated_prep_months": 18
}}"""


class SkillDecomposerAgent(BaseAgent):
    """Phase 2: Breaks down job roles into actionable skill requirements."""

    def __init__(self, api_endpoint: str, api_key: str):
        config = AgentConfig(
            name="SkillDecomposer",
            system_prompt="You are a talent acquisition expert. Always respond with valid JSON only.",
            temperature=0.3,
            max_tokens=4096,
        )
        super().__init__(config, api_endpoint, api_key)

    def build_prompt(self, input_data: dict) -> str:
        role = input_data["role"]
        return SKILL_DECOMPOSER_PROMPT.format(
            role_cn=role.get("role_cn", "未知岗位"),
            role_en=role.get("role_en", "Unknown"),
            demand_score=role.get("demand_score", 50),
            sectors=", ".join(role.get("sectors", [])),
            major=input_data["major"],
            grade=input_data.get("grade", "大三"),
            internships=input_data.get("internships", "无"),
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
