"""One OpenAI-compatible chat client over urllib. Works with Ollama, LM Studio, llama-server, vLLM and hosted APIs."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from collections.abc import Iterator
from typing import Any, Literal, overload

Message = dict[str, Any]


class LLMError(Exception):
    """Any failure talking to the model server (connection, HTTP status, bad JSON)."""


def settings() -> tuple[str, str, str]:
    base = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    return base, os.environ.get("LLM_MODEL", "llama3.2"), os.environ.get("LLM_API_KEY", "")


def _request(body: dict[str, Any], timeout: float) -> Any:
    base, _, key = settings()
    headers = {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})}
    req = urllib.request.Request(f"{base}/chat/completions", data=json.dumps(body).encode(), headers=headers)
    try:
        return urllib.request.urlopen(req, timeout=timeout)  # noqa: S310
    except urllib.error.HTTPError as error:
        raise LLMError(f"HTTP {error.code}: {error.read().decode('utf-8', 'replace')[:300]}") from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise LLMError(f"cannot reach {base}: {error}") from error


def parse_message(raw: dict[str, Any]) -> Message:
    """The reply as {"content": str, "tool_calls": [{"id", "name", "arguments": dict}]}."""
    calls = []
    for c in raw.get("tool_calls") or []:
        fn = c.get("function", {})
        try:
            args = json.loads(fn.get("arguments") or "{}")
        except json.JSONDecodeError:
            args = {"_raw": fn.get("arguments")}
        calls.append({"id": c.get("id", ""), "name": fn.get("name", ""), "arguments": args})
    return {"content": raw.get("content") or "", "tool_calls": calls}


def parse_stream(lines: Iterator[bytes]) -> Iterator[str]:
    """Text chunks from a server-sent-events stream."""
    for line in lines:
        text = line.decode("utf-8", "replace").strip()
        if not text.startswith("data:") or text[5:].strip() == "[DONE]":
            continue
        try:
            delta = json.loads(text[5:])["choices"][0].get("delta", {})
        except (json.JSONDecodeError, KeyError, IndexError):
            continue
        if delta.get("content"):
            yield str(delta["content"])


@overload
def chat(
    messages: list[Message],
    tools: list[dict[str, Any]] | None = ...,
    stream: Literal[False] = ...,
    stop: list[str] | None = ...,
    timeout: float = ...,
) -> Message: ...
@overload
def chat(
    messages: list[Message],
    tools: list[dict[str, Any]] | None = ...,
    *,
    stream: Literal[True],
    stop: list[str] | None = ...,
    timeout: float = ...,
) -> Iterator[str]: ...
def chat(
    messages: list[Message],
    tools: list[dict[str, Any]] | None = None,
    stream: bool = False,
    stop: list[str] | None = None,
    timeout: float = 120.0,
) -> Message | Iterator[str]:
    body: dict[str, Any] = {"model": settings()[1], "messages": messages, "stream": stream}
    if tools:
        body["tools"] = [{"type": "function", "function": t} for t in tools]
    if stop:
        body["stop"] = stop
    resp = _request(body, timeout)
    if stream:
        return parse_stream(iter(resp))
    with resp:
        try:
            return parse_message(json.loads(resp.read())["choices"][0]["message"])
        except (json.JSONDecodeError, KeyError, IndexError) as error:
            raise LLMError(f"unexpected reply from the server: {error}") from error


def assistant_message(msg: Message) -> Message:
    """The wire form of a parsed reply, to append to the history."""
    out: Message = {"role": "assistant", "content": msg["content"]}
    if msg["tool_calls"]:
        out["tool_calls"] = [
            {
                "id": c["id"],
                "type": "function",
                "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])},
            }
            for c in msg["tool_calls"]
        ]
    return out


def tool_message(call_id: str, content: str) -> Message:
    return {"role": "tool", "tool_call_id": call_id, "content": content}
