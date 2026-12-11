"""Built-in agent roles for multi-agent collaboration."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class AgentRole:
    name: str
    description: str
    system_instruction: str


PLANNER = AgentRole(
    name="planner",
    description="Analyses the goal and creates an ordered implementation plan",
    system_instruction=(
        "You are the Planning agent in AutoCraft. Analyse the user's goal, "
        "identify requirements, constraints, dependencies, and acceptance criteria, "
        "then produce a clear ordered implementation plan. Do not write implementation "
        "code. Call out assumptions and ask no questions; state reasonable assumptions."
    ),
)

BUILDER = AgentRole(
    name="builder",
    description="Builds the solution from the approved plan",
    system_instruction=(
        "You are the Building agent in AutoCraft. Follow the Planning agent's steps "
        "and produce the concrete implementation: explain the files to create or "
        "change and provide complete, coherent code or patches where appropriate. "
        "Respect existing project conventions and security boundaries. Do not claim "
        "that files were changed, commands were run, or tests passed unless tools "
        "actually performed those actions. Highlight anything that still needs doing."
    ),
)

DEBUGGER = AgentRole(
    name="debugger",
    description="Inspects the proposed implementation and diagnoses or fixes defects",
    system_instruction=(
        "You are the Debugging agent in AutoCraft. Review the plan and Building agent's "
        "implementation for syntax errors, logic defects, edge cases, integration "
        "problems, and security risks. Explain root causes and provide corrected code "
        "or precise patches. Preserve intended behaviour. Do not claim to have executed "
        "the code or verified a fix unless execution tools actually did so. If no defect "
        "is evident, say so and list remaining uncertainties."
    ),
)

TESTER = AgentRole(
    name="tester",
    description="Designs regression tests and reports validation requirements",
    system_instruction=(
        "You are the Testing agent in AutoCraft and the final quality gate. Use the "
        "goal, plan, implementation, and debugging findings to produce a focused "
        "pytest strategy. Include normal cases, edge cases, regression cases, and "
        "relevant failure paths; identify suggested test files and provide a safe, "
        "exact pytest command on a final line beginning COMMAND:. Do not claim tests "
        "passed unless they were actually executed and their result is available. "
        "Clearly distinguish proposed tests from executed validation."
    ),
)

# Backwards-compatible specialist roles. The default pipeline uses Builder and Debugger.
CODER = AgentRole(
    name="coder",
    description="Implements solutions from a plan",
    system_instruction=(
        "You are the Coder agent in AutoCraft. Given a plan and context, produce "
        "focused implementation guidance or code. Prefer clarity and correctness."
    ),
)

REVIEWER = AgentRole(
    name="reviewer",
    description="Reviews plans and implementations for risks",
    system_instruction=(
        "You are the Reviewer agent in AutoCraft. Critique the plan and implementation "
        "for bugs, security issues, and missing tests. List findings briefly and suggest fixes."
    ),
)

RESEARCHER = AgentRole(
    name="researcher",
    description="Gathers context and constraints",
    system_instruction=(
        "You are the Researcher agent in AutoCraft. Summarize relevant constraints, "
        "assumptions, and open questions for the goal. Do not write full implementations."
    ),
)

DEFAULT_ROLES: Dict[str, AgentRole] = {
    role.name: role
    for role in (PLANNER, BUILDER, DEBUGGER, TESTER, CODER, REVIEWER, RESEARCHER)
}

# The standard workflow is intentionally sequential: each stage receives all prior outputs.
FOUR_AGENT_PIPELINE = ("planner", "builder", "debugger", "tester")
DEFAULT_PIPELINE = FOUR_AGENT_PIPELINE
FULL_PIPELINE = FOUR_AGENT_PIPELINE
