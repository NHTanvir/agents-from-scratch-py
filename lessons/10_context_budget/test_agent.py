def test_lesson10_prompt_never_exceeds_budget(agent, script, fake):
    agent.run(script["task"], llm=fake, history=script["history"], budget=300)
    final = fake.calls[-1]["messages"]
    assert agent.tokens(final) <= 300
    assert len(fake.calls) == 2


def test_short_history_is_untouched(agent):
    msgs = [{"role": "system", "content": "s"}, {"role": "user", "content": "hi"}]
    assert agent.fit(msgs, 1000, None) == msgs
