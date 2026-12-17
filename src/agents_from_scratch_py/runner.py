"""afs list | run NN [--fake] [--task TEXT] | test NN"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

from . import __version__
from .fake import FakeLLM, load_script
from .llm import LLMError, chat


def lessons_dir() -> Path:
    bundled = Path(__file__).parent / "lessons"
    return bundled if bundled.exists() else Path(__file__).resolve().parents[2] / "lessons"


def find(number: str) -> Path:
    prefix = number.zfill(2)
    hits = sorted(p for p in lessons_dir().glob(f"{prefix}_*") if p.is_dir())
    if not hits:
        raise SystemExit(f"error: no lesson {number}. Try: afs list")
    return hits[0]


def load_agent(folder: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"lesson_{folder.name}", folder / "agent.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cmd_list(_: argparse.Namespace) -> int:
    for p in sorted(lessons_dir().glob("[0-9][0-9]_*")):
        doc = (load_agent(p).__doc__ or "").strip().splitlines()
        print(f"{p.name[:2]}  {doc[0] if doc else p.name}")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    folder = find(args.lesson)
    mod = load_agent(folder)
    llm: Any = chat
    task = args.task
    extra: dict[str, Any] = {}
    if args.fake:
        script = load_script(folder / "script.json")
        llm = FakeLLM(script["turns"])
        task = task or script["task"]
        extra = {k: script[k] for k in ("history",) if k in script}
    task = task or input("task> ")
    try:
        print(mod.run(task, llm=llm, **extra))
    except LLMError as error:
        print(
            f"error: {error}\nIs a model server running? Set LLM_BASE_URL, LLM_MODEL and LLM_API_KEY, or try --fake.",
            file=sys.stderr,
        )
        return 1
    return 0


def cmd_test(args: argparse.Namespace) -> int:
    return subprocess.call([sys.executable, "-m", "pytest", "-q", str(find(args.lesson))])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="afs", description="Twelve tested lessons that build an AI agent from scratch.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    r = sub.add_parser("run")
    r.add_argument("lesson")
    r.add_argument("--fake", action="store_true", help="replay the lesson's script.json instead of calling a model")
    r.add_argument("--task")
    r.set_defaults(fn=cmd_run)
    t = sub.add_parser("test")
    t.add_argument("lesson")
    t.set_defaults(fn=cmd_test)
    args = p.parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    raise SystemExit(main())
