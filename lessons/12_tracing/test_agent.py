import json

from agents_from_scratch_py.fake import FakeLLM


def test_lesson12_trace_has_one_event_per_step(agent, script, fake, tmp_path):
    trace = agent.Trace(str(tmp_path / "t.jsonl"))
    agent.run(script["task"], llm=fake, trace=trace)
    assert [e["kind"] for e in trace.events] == ["llm", "tool", "llm", "final"]
    assert len((tmp_path / "t.jsonl").read_text().splitlines()) == 4


def test_golden_cases_pass(agent, script):
    cases = json.loads((__import__("pathlib").Path(__file__).parent / "golden.json").read_text())
    results = agent.evaluate(cases, lambda case: FakeLLM(script["turns"]))
    assert all(r["passed"] for r in results)
