def test_returns_the_reply(agent, script, fake):
    assert agent.run(script["task"], llm=fake) == script["turns"][0]["content"]
    assert fake.calls[0]["messages"] == [{"role": "user", "content": script["task"]}]
