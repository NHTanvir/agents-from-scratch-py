def test_lesson08_react_runs_multiple_cycles(agent, script, fake):
    assert agent.run(script["task"], llm=fake) == "50"
    assert len(fake.calls) == 3
    assert all(c["stop"] == ["Observation:"] for c in fake.calls)


def test_parser_is_strict(agent):
    assert agent.parse("I think it is 4")[0] == "error"
    assert agent.parse("Thought: x\nAction: calculator\nAction Input: {bad")[0] == "error"
