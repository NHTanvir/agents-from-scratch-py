import pytest

from agents_from_scratch_py.fake import FakeLLM


def test_plan_steps_summary(agent, script, fake):
    assert "check" in agent.run(script["task"], llm=fake)
    assert len(fake.calls) == 4


def test_bad_plan_is_rejected(agent):
    with pytest.raises(ValueError):
        agent.run("x", llm=FakeLLM([{"content": "no json"}]))
