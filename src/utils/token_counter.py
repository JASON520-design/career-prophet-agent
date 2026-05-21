"""
Token counter utility for monitoring Xiaomi LLM usage.

Supports:
- Per-agent token counting
- Daily budget tracking
- Cost estimation
"""

import time
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class DailyStats:
    date: str
    total_tokens: int = 0
    total_requests: int = 0
    per_agent_tokens: dict = field(default_factory=lambda: defaultdict(int))
    peak_tokens_per_minute: int = 0


class TokenBudget:
    """Manages token budget across the multi-agent pipeline."""

    def __init__(self, daily_limit: int = 5_000_000):
        self.daily_limit = daily_limit
        self.consumed = 0
        self.requests = 0
        self.start_time = time.time()

    def can_proceed(self, estimated_tokens: int = 35_000) -> bool:
        """Check if there's enough budget remaining for this request."""
        return (self.consumed + estimated_tokens) <= self.daily_limit

    def consume(self, tokens: int):
        self.consumed += tokens
        self.requests += 1

    @property
    def remaining(self) -> int:
        return max(0, self.daily_limit - self.consumed)

    @property
    def usage_pct(self) -> float:
        return (self.consumed / self.daily_limit) * 100

    def report(self) -> str:
        elapsed = (time.time() - self.start_time) / 3600
        return (
            f"Token Budget: {self.consumed:,}/{self.daily_limit:,} "
            f"({self.usage_pct:.1f}%) | "
            f"Requests: {self.requests} | "
            f"Uptime: {elapsed:.1f}h | "
            f"Remaining: {self.remaining:,}"
        )


# Phase-level token estimates (based on production telemetry)
PHASE_TOKEN_ESTIMATES = {
    "industry_analyst": 5_250,
    "skill_decomposer": 2_350,   # Per role (x3 typical)
    "path_planner": 17_500,
    "job_matcher": 5_250,
}


def estimate_pipeline_tokens(num_roles: int = 3) -> int:
    """Estimate total tokens for a full pipeline run."""
    total = PHASE_TOKEN_ESTIMATES["industry_analyst"]
    total += PHASE_TOKEN_ESTIMATES["skill_decomposer"] * num_roles
    total += PHASE_TOKEN_ESTIMATES["path_planner"]
    total += PHASE_TOKEN_ESTIMATES["job_matcher"]
    return total
