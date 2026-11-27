import pytest
from pydantic import BaseModel

from agents.base import AgentError, GuardedAgent


class Result(BaseModel):
    value: int


def test_agent_enforces_step_cap():
    agent = GuardedAgent(max_steps=1)
    agent.run(lambda: '{"value": 1}', Result)
    with pytest.raises(AgentError, match="step limit"):
        agent.run(lambda: '{"value": 2}', Result)


def test_agent_rejects_invalid_schema():
    with pytest.raises(AgentError, match="schema"):
        GuardedAgent().run(lambda: '{"value": "not-an-integer"}', Result)
