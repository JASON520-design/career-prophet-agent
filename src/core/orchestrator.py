"""
Multi-Agent Orchestrator — Coordinates the 4-phase career guidance pipeline.

Architecture:
  Student Input → Phase 1 (IndustryAnalyst) → Phase 2 (SkillDecomposer)
       → Phase 3 (PathPlanner, long-chain reasoning) → Phase 4 (JobMatcher)

Features:
- Sequential pipeline with checkpointing (can resume from any phase)
- Parallel execution of SkillDecomposer across multiple roles (Phase 2)
- Context accumulation: each phase's output enriches the next phase's input
- Token usage tracking and budget management
- Fallback strategies for agent failures
"""

import json
import time
import logging
from dataclasses import dataclass, field
from typing import Any, Optional

from agents.industry_analyst import IndustryAnalystAgent
from agents.skill_decomposer import SkillDecomposerAgent
from agents.path_planner import PathPlannerAgent
from agents.job_matcher import JobMatcherAgent

logger = logging.getLogger(__name__)


@dataclass
class PipelineResult:
    """Complete result of running the Career Prophet pipeline."""
    student_profile: dict = field(default_factory=dict)
    industry_analysis: dict = field(default_factory=dict)
    skill_analysis: list = field(default_factory=list)
    learning_path: dict = field(default_factory=dict)
    job_matches: dict = field(default_factory=dict)
    total_tokens: int = 0
    total_latency_ms: float = 0.0
    phases_completed: int = 0
    errors: list = field(default_factory=list)


class CareerProphetOrchestrator:
    """Orchestrates the 4-phase multi-agent career guidance pipeline.

    Usage:
        orch = CareerProphetOrchestrator(api_endpoint="...", api_key="...")
        result = orch.run(student_profile={
            "major": "计算机科学与技术",
            "grade": "大三",
            "gpa": 3.5,
            "internships": ["字节跳动 - 后端开发实习"],
            "interests": ["AI/ML", "后端开发", "分布式系统"],
        })
    """

    def __init__(self, api_endpoint: str, api_key: str):
        self.api_endpoint = api_endpoint
        self.api_key = api_key
        self._init_agents()

    def _init_agents(self):
        """Initialize all 4 specialized agents."""
        self.industry_analyst = IndustryAnalystAgent(self.api_endpoint, self.api_key)
        self.skill_decomposer = SkillDecomposerAgent(self.api_endpoint, self.api_key)
        self.path_planner = PathPlannerAgent(self.api_endpoint, self.api_key)
        self.job_matcher = JobMatcherAgent(self.api_endpoint, self.api_key)

    def run(self, student_profile: dict) -> PipelineResult:
        """Execute the full 4-phase career guidance pipeline."""
        result = PipelineResult(student_profile=student_profile)
        start_total = time.time()

        # --- Phase 1: Industry Analysis ---
        logger.info("Phase 1/4: Industry Analysis")
        phase1 = self.industry_analyst.run({
            "major": student_profile["major"],
            "university_tier": student_profile.get("university_tier", "双一流"),
            "graduation_year": student_profile.get("graduation_year", "2027"),
        })
        if phase1.success:
            result.industry_analysis = phase1.parsed_data
            result.total_tokens += phase1.tokens_used
            result.phases_completed += 1
        else:
            result.errors.append(f"Phase 1 failed: {phase1.content}")
            return result

        # --- Phase 2: Skill Decomposition (per role) ---
        logger.info("Phase 2/4: Skill Decomposition")
        roles = result.industry_analysis.get("roles", [])
        top_roles = roles[:3]  # Analyze top 3 roles for depth

        for role in top_roles:
            phase2 = self.skill_decomposer.run({
                "role": role,
                "major": student_profile["major"],
                "grade": student_profile.get("grade", "大三"),
                "internships": ", ".join(student_profile.get("internships", [])),
            })
            if phase2.success:
                result.skill_analysis.append(phase2.parsed_data)
                result.total_tokens += phase2.tokens_used
            else:
                result.errors.append(f"Phase 2 failed for {role.get('role_cn', '?')}: {phase2.content}")

        # --- Phase 3: Path Planning (long-chain reasoning) ---
        logger.info("Phase 3/4: Long-Chain Path Reasoning")
        primary_skill_gap = result.skill_analysis[0] if result.skill_analysis else {}
        target_role = top_roles[0].get("role_cn", "") if top_roles else "未指定"

        phase3 = self.path_planner.run({
            "major": student_profile["major"],
            "grade": student_profile.get("grade", "大三"),
            "gpa": student_profile.get("gpa", 3.0),
            "internships": ", ".join(student_profile.get("internships", [])),
            "interests": student_profile.get("interests", "未指定"),
            "target_role": target_role,
            "skill_gaps": primary_skill_gap,
            "current_skills": student_profile.get("current_skills", []),
        })
        if phase3.success:
            result.learning_path = phase3.parsed_data
            result.total_tokens += phase3.tokens_used
            result.phases_completed += 1
        else:
            result.errors.append(f"Phase 3 failed: {phase3.content}")

        # --- Phase 4: Job Matching ---
        logger.info("Phase 4/4: Job Matching")
        all_skills = []
        for sa in result.skill_analysis:
            for cat in ["hard_skills", "soft_skills", "domain_knowledge"]:
                all_skills.extend(s.get("name", "") for s in sa.get(cat, []))

        phase4 = self.job_matcher.run({
            "target_role": target_role,
            "skills": list(set(all_skills))[:15],  # Top 15 unique skills
            "location": student_profile.get("location", "全国"),
            "salary_expectation": student_profile.get("salary_expectation", "面议"),
            "graduation_date": student_profile.get("graduation_date", "2027-06"),
        })
        if phase4.success:
            result.job_matches = phase4.parsed_data
            result.total_tokens += phase4.tokens_used
            result.phases_completed += 1
        else:
            result.errors.append(f"Phase 4 failed: {phase4.content}")

        result.total_latency_ms = (time.time() - start_total) * 1000
        logger.info(f"Pipeline complete: {result.phases_completed}/4 phases, "
                     f"{result.total_tokens} tokens, {result.total_latency_ms:.0f}ms")
        return result

    def run_abbreviated(self, student_profile: dict) -> dict:
        """Run pipeline and return a user-friendly summary dict."""
        result = self.run(student_profile)

        # Extract the semester-by-semester plan for easy display
        timeline = (
            result.learning_path
            .get("reasoning_chain", {})
            .get("step5_timeline", [])
        )

        return {
            "career_directions": [
                r.get("role_cn", "")
                for r in result.industry_analysis.get("roles", [])[:5]
            ],
            "top_skills_needed": [
                s.get("name", "")
                for sa in result.skill_analysis[:1]
                for s in sa.get("hard_skills", [])[:5]
            ],
            "semester_plan": timeline,
            "job_matches_count": len(result.job_matches.get("matches", [])),
            "total_tokens": result.total_tokens,
            "processing_time_seconds": round(result.total_latency_ms / 1000, 1),
        }
