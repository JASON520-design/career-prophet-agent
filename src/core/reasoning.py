"""
Long-Chain Reasoning Engine for Career Path Planning.

Implements structured multi-hop reasoning (6-hop):
1. Assessment → 2. Target → 3. Gap Analysis → 4. Resources → 5. Timeline → 6. Contingency

Key feature: Each reasoning step's output is explicitly passed as context
to the next step, enabling coherent long-form plans without hallucination.
"""

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class ReasoningStep:
    """A single hop in the reasoning chain."""
    name: str
    prompt_template: str
    depends_on: list = field(default_factory=list)  # Names of prior steps


@dataclass
class ReasoningChain:
    """Ordered sequence of reasoning steps that build on each other."""
    steps: list
    context_accumulator: dict = field(default_factory=dict)

    def execute(self, llm_call: Callable, initial_context: dict) -> dict:
        """Execute the chain, passing each step's output to subsequent steps."""
        context = dict(initial_context)
        results = {}

        for step in self.steps:
            # Build prompt by injecting accumulated context
            prompt = step.prompt_template.format(
                **context,
                prior_results=results,
            )
            output = llm_call(prompt)
            results[step.name] = output
            context[step.name] = output

        return results


# Pre-defined 6-hop chain for career path planning
CAREER_PATH_CHAIN = ReasoningChain(steps=[
    ReasoningStep(
        name="assessment",
        prompt_template="Analyze the student's current state: {student_profile}",
    ),
    ReasoningStep(
        name="target_definition",
        prompt_template=(
            "Define the ideal candidate profile for {target_role}. "
            "Assessment result: {assessment}"
        ),
        depends_on=["assessment"],
    ),
    ReasoningStep(
        name="gap_analysis",
        prompt_template=(
            "Compare current state vs target. "
            "Current: {assessment}. Target: {target_definition}. "
            "Quantify each gap."
        ),
        depends_on=["assessment", "target_definition"],
    ),
    ReasoningStep(
        name="resource_mapping",
        prompt_template=(
            "For each gap in {gap_analysis}, identify specific resources "
            "(courses, projects, certificates)."
        ),
        depends_on=["gap_analysis"],
    ),
    ReasoningStep(
        name="timeline",
        prompt_template=(
            "Build a 6-semester timeline using resources from {resource_mapping}. "
            "Sequence actions by priority and prerequisites."
        ),
        depends_on=["resource_mapping"],
    ),
    ReasoningStep(
        name="contingency",
        prompt_template=(
            "Given the plan in {timeline}, identify risks and mitigation strategies."
        ),
        depends_on=["timeline"],
    ),
])
