"""A scripted stand-in for the model. It fails loudly when the lesson asks for something the script did not expect."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from .llm import LLMError, Message


class UnexpectedRequest(AssertionError):
    pass


class FakeLLM:
    """turns: [{"expect": "text in the last message", "content": "...", "tool_calls": [{"name": "x", "arguments": {}}], "stream": ["a", "b"], "raise": "error text"}]"""

    def __init__(self, turns: list[dict[str, Any]]) -> None:
        self.turns = list(turns)
        self.calls: list[dict[str, Any]] = []
        self._ids = 0

    def __call__(
        self,
        messages: list[Message],
        tools: list[dict[str, Any]] | None = None,
        stream: bool = False,
        stop: list[str] | None = None,
        timeout: float = 0,
    ) -> Any:
        self.calls.append(
            {"messages": json.loads(json.dumps(messages)), "tools": tools, "stop": stop, "stream": stream}
        )
        if not self.turns:
            raise UnexpectedRequest(
                f"no scripted turn left for call {len(self.calls)}; last message: {json.dumps(messages[-1])[:200]}"
            )
        turn = self.turns.pop(0)
        want = turn.get("expect")
        if want and want not in json.dumps(messages[-1], ensure_ascii=False):
            raise UnexpectedRequest(
                f"call {len(self.calls)} expected {want!r} in the last message, got {json.dumps(messages[-1])[:200]}"
            )
        want_all = turn.get("expect_any")
        if want_all and want_all not in json.dumps(messages, ensure_ascii=False):
            raise UnexpectedRequest(f"call {len(self.calls)} expected {want_all!r} somewhere in the messages")
        if "raise" in turn:
            raise LLMError(str(turn["raise"]))
        if stream:
            return self._chunks(turn)
        calls = []
        for c in turn.get("tool_calls") or []:
            self._ids += 1
            calls.append({"id": f"call_{self._ids}", "name": c["name"], "arguments": c.get("arguments", {})})
        return {"content": turn.get("content", ""), "tool_calls": calls}

    @staticmethod
    def _chunks(turn: dict[str, Any]) -> Iterator[str]:
        yield from turn.get("stream") or [w + " " for w in str(turn.get("content", "")).split()]


def load_script(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data
