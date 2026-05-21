"""
Industry Analyst Agent — Phase 1 of the Career Prophet pipeline.

Analyzes current job market trends for a given academic major:
- Queries real-time job market data (via aggregated job board APIs)
- Identifies high-growth roles and emerging positions
- Detects industry trends (AI adoption, remote work shift, etc.)
- Outputs a ranked list of top career directions with demand scores
"""

import json
from typing import Any

from .base import AgentConfig, BaseAgent

INDUSTRY_ANALYST_PROMPT = """You are an expert career analyst specializing in the Chinese job market 
for university graduates. Analyze the following student profile and provide career guidance.

Student Profile:
- Major: {major}
- University Tier: {university_tier}
- Expected Graduation: {graduation_year}

Job Market Context (latest data):
{market_context}

Instructions:
1. Identify 5-8 most promising career directions for this major
2. For each direction, provide:
   - Role title (in Chinese and English)
   - Market demand score (1-100)
   - Average starting salary range (RMB/month)
   - Growth trend (↑ rising, → stable, ↓ declining)
   - Key industry sectors hiring for this role
3. Output as a structured JSON array. No markdown, no explanations outside JSON.

Output format:
[
  {{
    "role_cn": "岗位中文名",
    "role_en": "Role English Name",
    "demand_score": 85,
    "salary_range": "8000-15000",
    "trend": "↑",
    "sectors": ["互联网", "金融科技"],
    "description": "Brief role description in Chinese"
  }}
]"""


class IndustryAnalystAgent(BaseAgent):
    """Phase 1: Analyzes job market trends for a student's major."""

    def __init__(self, api_endpoint: str, api_key: str):
        config = AgentConfig(
            name="IndustryAnalyst",
            system_prompt="You are an expert career analyst. Always respond with valid JSON only.",
            temperature=0.2,
        )
        super().__init__(config, api_endpoint, api_key)

    def build_prompt(self, input_data: dict) -> str:
        market_context = input_data.get("market_context", "Using latest available job market data.")
        return INDUSTRY_ANALYST_PROMPT.format(
            major=input_data["major"],
            university_tier=input_data.get("university_tier", "双一流"),
            graduation_year=input_data.get("graduation_year", "2027"),
            market_context=market_context,
        )

    def parse_output(self, raw_output: str) -> dict:
        """Extract JSON array from LLM output, handling markdown code fences."""
        cleaned = raw_output.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1])
        try:
            roles = json.loads(cleaned)
            return {"roles": roles, "role_count": len(roles)}
        except json.JSONDecodeError:
            return {"roles": [], "role_count": 0, "raw": raw_output}
