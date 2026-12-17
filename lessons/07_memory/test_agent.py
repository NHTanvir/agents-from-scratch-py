from agents_from_scratch_py.fake import FakeLLM


def test_lesson07_memory_persists_across_runs(agent, script, fake, tmp_path):
    db = str(tmp_path / "mem.db")
    agent.run(script["task"], llm=fake, db=db)
    second = FakeLLM([{"expect_any": "favourite drink is green tea", "content": "Green tea."}])
    assert agent.run("What do I drink?", llm=second, db=db) == "Green tea."
