def test_system_prompt_is_first(agent, script, fake):
    agent.run(script["task"], llm=fake)
    first = fake.calls[0]["messages"][0]
    assert first["role"] == "system" and first["content"] == agent.SYSTEM
