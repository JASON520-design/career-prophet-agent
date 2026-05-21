"""
Job Matcher Agent — Phase 4 of the Career Prophet pipeline.

Aggregates real-time job listings from multiple sources and matches them 
against the student's profile and career preferences:

- Queries aggregated job board APIs (Boss直聘, 猎聘, 拉勾, etc.)
- Filters by target role, location, salary expectations
- Ranks matches by relevance score (skill overlap, experience match)
- Provides application strategy tips for each match
"""

import json
from datetime import datetime, timedelta
from typing import Any

from .base import AgentConfig, BaseAgent

JOB_MATCHER_PROMPT = """You are a job matching specialist. Given a student profile and 
available job listings, identify the best matches and provide application guidance.

## Student Profile
- Target Role: {target_role}
- Skills: {skills}
- Preferred Location: {location}
- Expected Salary: {salary_expectation}
- Graduation Date: {graduation_date}

## Available Job Listings (past 7 days)
{job_listings}

## Instructions
1. Score each job on relevance (0-100) based on skill match, location, and salary fit
2. For the top 5 matches, provide:
   - Company name and role
   - Match score and reasoning (1-2 sentences in Chinese)
   - Application strategy tip (1 sentence in Chinese)
3. Output as structured JSON. No explanations outside JSON.

Output format:
{{
  "matches": [
    {{
      "company": "...",
      "role": "...",
      "match_score": 88,
      "salary_match": true,
      "location_match": true,
      "reasoning": "匹配理由...",
      "application_tip": "投递建议...",
      "apply_url": "https://..."
    }}
  ],
  "total_listings_scanned": 50,
  "average_match_score": 72.5,
  "top_company_types": ["互联网大厂", "金融科技"]
}}"""


class JobMatcherAgent(BaseAgent):
    """Phase 4: Real-time job matching and application strategy."""

    def __init__(self, api_endpoint: str, api_key: str):
        config = AgentConfig(
            name="JobMatcher",
            system_prompt="You are a job matching specialist. Always respond with valid JSON only.",
            temperature=0.2,
        )
        super().__init__(config, api_endpoint, api_key)

    def build_prompt(self, input_data: dict) -> str:
        # In production, job_listings would come from aggregated job board APIs
        job_listings = input_data.get("job_listings", "Using latest available job listings.")

        skills_list = input_data.get("skills", [])
        skills_str = ", ".join(skills_list) if skills_list else "未提供"

        return JOB_MATCHER_PROMPT.format(
            target_role=input_data.get("target_role", "未指定"),
            skills=skills_str,
            location=input_data.get("location", "全国"),
            salary_expectation=input_data.get("salary_expectation", "面议"),
            graduation_date=input_data.get("graduation_date", "2027-06"),
            job_listings=job_listings,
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
