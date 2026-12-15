from src.agent.orchestrator import MultiAgentOrchestrator, create_team
from src.agent.roles import DEFAULT_PIPELINE, DEFAULT_ROLES, FOUR_AGENT_PIPELINE
from src.llm.provider import MockProvider


def test_default_roles_registered():
    team = create_team(use_mock=True)
    names = {r["name"] for r in team.list_roles()}
    assert names >= {"planner", "builder", "debugger", "tester"}


def test_default_pipeline_has_four_agents_in_required_order():
    assert DEFAULT_PIPELINE == ("planner", "builder", "debugger", "tester")
    assert FOUR_AGENT_PIPELINE == DEFAULT_PIPELINE
    assert create_team(use_mock=True).pipeline == list(DEFAULT_PIPELINE)


def test_pipeline_runs_all_four_roles_in_order_and_shares_context():
    team = create_team(use_mock=True)
    result = team.run("Build a hello world API")
    assert result.goal == "Build a hello world API"
    assert [step.role for step in result.steps] == [
        "planner", "builder", "debugger", "tester"
    ]
    assert result.final.startswith("Team:")
    assert "PLANNER output" in result.steps[1].input
    assert "BUILDER output" in result.steps[2].input
    assert "DEBUGGER output" in result.steps[3].input
    assert "PLANNER output" in result.steps[3].input


def test_custom_pipeline():
    team = MultiAgentOrchestrator(
        shared_llm=MockProvider(),
        pipeline=("researcher",),
    )
    result = team.run("Investigate caching")
    assert len(result.steps) == 1
    assert result.steps[0].role == "researcher"


def test_run_role_single():
    team = create_team(use_mock=True)
    out = team.run_role("planner", "Ship auth")
    assert isinstance(out, str)
    assert len(out) > 0


def test_legacy_roles_remain_available():
    names = set(DEFAULT_ROLES)
    assert {"coder", "reviewer", "researcher"} <= names


def test_unknown_role_raises():
    team = MultiAgentOrchestrator(shared_llm=MockProvider())
    try:
        team.run("x", pipeline=("nope",))
        assert False, "expected KeyError"
    except KeyError as e:
        assert "nope" in str(e)


def test_result_to_dict():
    team = create_team(use_mock=True)
    d = team.run("goal").to_dict()
    assert "goal" in d and "steps" in d and "final" in d
    assert [step["role"] for step in d["steps"]] == list(DEFAULT_PIPELINE)
