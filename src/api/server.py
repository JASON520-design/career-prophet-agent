"""
Career Prophet API Server — FastAPI-based REST API.

Endpoints:
  POST /api/v1/career-plan     — Full 4-phase pipeline
  GET  /api/v1/health           — Health check
  GET  /api/v1/stats            — Usage statistics
"""

import os
import time
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from core.orchestrator import CareerProphetOrchestrator


# --- Models ---

class StudentProfile(BaseModel):
    major: str = Field(..., description="学生专业", example="计算机科学与技术")
    grade: str = Field("大三", description="年级", example="大三")
    gpa: float = Field(3.0, ge=0.0, le=4.0, description="绩点")
    internships: list[str] = Field(default_factory=list, description="实习经历")
    interests: str = Field("", description="职业兴趣方向")
    university_tier: str = Field("双一流", description="学校层次")
    location: str = Field("全国", description="期望工作城市")
    graduation_year: str = Field("2027", description="毕业年份")


class CareerPlanResponse(BaseModel):
    career_directions: list[str]
    top_skills_needed: list[str]
    semester_plan: list[dict]
    job_matches_count: int
    total_tokens: int
    processing_time_seconds: float


class StatsResponse(BaseModel):
    total_requests: int
    total_tokens: int
    avg_latency_ms: float
    uptime_seconds: float


# --- App Setup ---

orchestrator: Optional[CareerProphetOrchestrator] = None
stats = {"total_requests": 0, "total_tokens": 0, "total_latency_ms": 0.0}
start_time = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    global orchestrator
    api_endpoint = os.getenv("XIAOMI_LLM_ENDPOINT", "https://api.xiaomi.com/v1/chat")
    api_key = os.getenv("XIAOMI_LLM_API_KEY", "")
    orchestrator = CareerProphetOrchestrator(api_endpoint, api_key)
    yield


app = FastAPI(
    title="Career Prophet API",
    description="AI-powered career guidance for university students",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/v1/career-plan", response_model=CareerPlanResponse)
async def generate_career_plan(profile: StudentProfile):
    """Generate a personalized career plan using the 4-phase multi-agent pipeline."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="Service not initialized")

    result = orchestrator.run_abbreviated(profile.model_dump())

    stats["total_requests"] += 1
    stats["total_tokens"] += result["total_tokens"]
    return CareerPlanResponse(**result)


@app.get("/api/v1/health")
async def health():
    return {"status": "healthy", "agents": 4, "model": "xiaomi-mixtral-8x7b"}


@app.get("/api/v1/stats", response_model=StatsResponse)
async def get_stats():
    return StatsResponse(
        total_requests=stats["total_requests"],
        total_tokens=stats["total_tokens"],
        avg_latency_ms=(
            stats["total_latency_ms"] / stats["total_requests"]
            if stats["total_requests"] > 0
            else 0.0
        ),
        uptime_seconds=time.time() - start_time,
    )
