"""
Base Agent class for Career Prophet multi-agent system.

All specialized agents (IndustryAnalyst, SkillDecomposer, PathPlanner, JobMatcher)
inherit from this base class, which provides:
- LLM client abstraction (Xiaomi LLM via API)
- Structured output parsing
- Context window management
- Retry with exponential backoff
"""

import json
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional

import requests


@dataclass
class AgentConfig:
    """Configuration for a single agent."""
    name: str
    model: str = "xiaomi-mixtral-8x7b"  # Default Xiaomi LLM model
    temperature: float = 0.3
    max_tokens: int = 4096
    max_retries: int = 3
    retry_delay: float = 2.0
    system_prompt: str = ""


@dataclass
class AgentResponse:
    """Structured response from an agent."""
    content: str
    parsed_data: dict = field(default_factory=dict)
    tokens_used: int = 0
    latency_ms: float = 0.0
    retry_count: int = 0
    success: bool = True


class BaseAgent(ABC):
    """Abstract base class for all Career Prophet agents.

    Each agent specializes in one phase of the career guidance pipeline:
    1. IndustryAnalyst  - Job market analysis & trend detection
    2. SkillDecomposer   - Role capability reverse-engineering
    3. PathPlanner       - Personalized learning path generation
    4. JobMatcher        - Real-time job matching & aggregation
    """

    def __init__(self, config: AgentConfig, api_endpoint: str, api_key: str):
        self.config = config
        self.api_endpoint = api_endpoint
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    @abstractmethod
    def build_prompt(self, input_data: dict) -> str:
        """Build the complete prompt for this agent given input data.

        Subclasses implement domain-specific prompt engineering.
        """
        ...

    @abstractmethod
    def parse_output(self, raw_output: str) -> dict:
        """Parse raw LLM output into structured data.

        Subclasses implement domain-specific output parsing.
        """
        ...

    def run(self, input_data: dict) -> AgentResponse:
        """Execute the agent with retry logic.

        Args:
            input_data: Agent-specific input (e.g., {"major": "CS", "grade": "junior"})

        Returns:
            AgentResponse with parsed output and metadata
        """
        prompt = self.build_prompt(input_data)
        messages = [
            {"role": "system", "content": self.config.system_prompt},
            {"role": "user", "content": prompt},
        ]

        for attempt in range(self.config.max_retries):
            try:
                start = time.time()
                resp = self.session.post(
                    self.api_endpoint,
                    json={
                        "model": self.config.model,
                        "messages": messages,
                        "temperature": self.config.temperature,
                        "max_tokens": self.config.max_tokens,
                    },
                    timeout=120,
                )
                resp.raise_for_status()
                body = resp.json()

                raw_content = body["choices"][0]["message"]["content"]
                parsed = self.parse_output(raw_content)
                latency = (time.time() - start) * 1000
                tokens = body.get("usage", {}).get("total_tokens", 0)

                return AgentResponse(
                    content=raw_content,
                    parsed_data=parsed,
                    tokens_used=tokens,
                    latency_ms=latency,
                    retry_count=attempt,
                    success=True,
                )

            except (requests.RequestException, json.JSONDecodeError, KeyError) as e:
                if attempt == self.config.max_retries - 1:
                    return AgentResponse(
                        content=str(e),
                        success=False,
                        retry_count=attempt + 1,
                    )
                time.sleep(self.config.retry_delay * (2 ** attempt))

        # Unreachable — kept for type checker
        return AgentResponse(content="Max retries exceeded", success=False)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(model={self.config.model})>"
