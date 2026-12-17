import os
import re
from pathlib import Path

import pytest

from agents_from_scratch_py import runner
from agents_from_scratch_py.fake import FakeLLM, load_script

LESSONS = sorted(Path(__file__).resolve().parents[1].glob("lessons/[0-9][0-9]_*"))


@pytest.mark.parametrize("folder", LESSONS, ids=lambda p: p.name[:2])
def test_every_lesson_runs_with_fake_backend(folder, capsys):
    script = load_script(folder / "script.json")
    mod = runner.load_agent(folder)
    extra = {k: script[k] for k in ("history",) if k in script}
    out = mod.run(script["task"], llm=FakeLLM(script["turns"]), **extra)
    assert isinstance(out, str) and out


@pytest.mark.parametrize("folder", LESSONS, ids=lambda p: p.name[:2])
def test_lesson_shape(folder):
    assert len((folder / "agent.py").read_text().splitlines()) <= 120
    own = int(folder.name[:2])
    later = [int(n) for n in re.findall(r"[Ll]esson (\d\d)", (folder / "README.md").read_text())]
    assert all(n <= own for n in later), "a lesson README must not point forward"


@pytest.mark.skipif(not os.environ.get("LLM_BASE_URL"), reason="set LLM_BASE_URL to run against a live server")
def test_live_smoke():
    out = runner.load_agent(LESSONS[0]).run("Say hello in one word.")
    assert out
