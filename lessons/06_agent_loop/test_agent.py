from agents_from_scratch_py.fake import FakeLLM


def test_runs_tools_until_the_answer(agent, script, fake):
    assert "512" in agent.run(script["task"], llm=fake)


def test_lesson06_loop_stops_at_max_steps(agent):
    llm = FakeLLM([{"tool_calls": [{"name": "calculator", "arguments": {"expression": "1+1"}}]}] * 3)
    assert agent.run("loop", llm=llm, max_steps=3).startswith("stopped: reached max_steps (3)")
    assert len(llm.calls) == 3
