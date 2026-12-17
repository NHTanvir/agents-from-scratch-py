from agents_from_scratch_py.fake import FakeLLM


def test_native_tool_call(agent, script, fake):
    assert "84" in agent.run(script["task"], llm=fake)
    assert fake.calls[0]["tools"]


def test_lesson05_text_fallback_when_no_native_tools(agent):
    llm = FakeLLM(
        [
            {"raise": "tools are not supported"},
            {"content": 'ACTION: calculator {"expression": "2+2"}'},
            {"expect": "Tool result: 4", "content": "It is 4."},
        ]
    )
    assert agent.run("2+2?", llm=llm) == "It is 4."
    assert llm.calls[1]["tools"] is None
