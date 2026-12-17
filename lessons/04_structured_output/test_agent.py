import json

import pytest

from agents_from_scratch_py.fake import FakeLLM


def test_lesson04_retries_invalid_json_then_succeeds(agent, script, fake):
    out = json.loads(agent.run(script["task"], llm=fake))
    assert out["population"] == 2100000
    assert len(fake.calls) == 3


def test_gives_up_after_three_bad_replies(agent):
    llm = FakeLLM([{"content": "nope"}] * 3)
    with pytest.raises(ValueError):
        agent.run("x", llm=llm)


def test_validate_rejects_wrong_types(agent):
    assert agent.validate('{"city": "A", "country": "B", "population": true}')[0] is None
