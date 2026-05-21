"""
Job market data module — aggregates and normalizes job listings 
from multiple Chinese recruitment platforms.

In production, this module connects to:
- Boss直聘 API (aggregated)
- 猎聘 API
- 拉勾 API
- 智联招聘 API

For the public repository, this contains the interface definitions.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class JobListing:
    """Normalized job listing from any platform."""
    title: str
    company: str
    location: str
    salary_min: int  # RMB/month
    salary_max: int
    required_skills: list[str] = field(default_factory=list)
    education: str = "本科"
    experience: str = "应届生"
    posted_date: str = ""
    source: str = ""
    url: str = ""


@dataclass
class MarketTrend:
    """Aggregated job market trend for a specific role."""
    role_name: str
    demand_score: int  # 1-100
    avg_salary_min: int
    avg_salary_max: int
    growth_trend: str  # ↑ / → / ↓
    top_sectors: list[str] = field(default_factory=list)
    open_positions_7d: int = 0
    yoy_growth_pct: float = 0.0


# Sample market data for demo purposes
SAMPLE_TRENDS = {
    "计算机科学与技术": [
        MarketTrend(
            role_name="后端开发工程师",
            demand_score=92,
            avg_salary_min=12000,
            avg_salary_max=25000,
            growth_trend="↑",
            top_sectors=["互联网", "金融科技", "企业服务"],
            open_positions_7d=12500,
            yoy_growth_pct=15.3,
        ),
        MarketTrend(
            role_name="AI/ML工程师",
            demand_score=88,
            avg_salary_min=15000,
            avg_salary_max=35000,
            growth_trend="↑",
            top_sectors=["人工智能", "自动驾驶", "医疗科技"],
            open_positions_7d=8200,
            yoy_growth_pct=28.7,
        ),
        MarketTrend(
            role_name="数据分析师",
            demand_score=78,
            avg_salary_min=10000,
            avg_salary_max=20000,
            growth_trend="→",
            top_sectors=["电商", "金融", "咨询"],
            open_positions_7d=9500,
            yoy_growth_pct=5.2,
        ),
    ],
}
