from agents_from_scratch_py.fake import FakeLLM


def test_lesson11_tool_timeout_retried_then_reported(agent, script, fake):
    agent.DELAY = 0.3
    agent.ATTEMPTS["lookup"] = 0
    agent.run(
        script["task"],
        llm=FakeLLM([script["turns"][0], {"expect": "timed out", "content": "gave up"}]),
        tool_timeout=0.05,
        sleep=lambda s: None,
    )
    assert agent.ATTEMPTS["lookup"] == 3


def test_model_errors_are_retried_with_backoff(agent):
    waits = []
    llm = FakeLLM([{"raise": "boom"}, {"content": "ok"}])
    assert agent.run("x", llm=llm, sleep=waits.append) == "ok"
    assert waits == [1]
