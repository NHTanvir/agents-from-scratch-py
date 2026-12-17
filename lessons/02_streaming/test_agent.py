def test_streams_chunks_and_returns_the_text(agent, script, fake, capsys):
    assert agent.run(script["task"], llm=fake) == "Red, blue and yellow."
    assert fake.calls[0]["stream"] is True
    assert "Red, blue and yellow." in capsys.readouterr().out
