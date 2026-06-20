"""Integration test — simple smoke check that the agent can be imported."""

from app.agent import root_agent

def test_agent_instantiation():
    assert root_agent is not None
