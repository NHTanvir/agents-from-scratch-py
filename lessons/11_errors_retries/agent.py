"""11 Errors, timeouts and retries: a slow tool or a flaky server must not hang or crash the agent."""

import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout

from agents_from_scratch_py.llm import LLMError, assistant_message, chat, tool_message

TOOLS = [
    {
        "name": "lookup",
        "description": "Look up a short fact about a topic.",
        "parameters": {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]},
    }
]
DELAY = 0.0
ATTEMPTS = {"lookup": 0}


def lookup(topic: str) -> str:
    ATTEMPTS["lookup"] += 1
    time.sleep(DELAY)
    return f"{topic}: a placeholder fact"


def call_tool(fn, args: dict, timeout: float = 5.0, retries: int = 2) -> str:
    """Run a tool with a timeout. Retry on timeout or exception; after the last try, report the error as text."""
    last = ""
    for _ in range(retries + 1):
        pool = ThreadPoolExecutor(max_workers=1)
        try:
            return str(pool.submit(fn, **args).result(timeout=timeout))
        except FutureTimeout:
            last = f"timed out after {timeout}s"
        except Exception as error:
            last = f"{type(error).__name__}: {error}"
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
    return f"error: tool failed after {retries + 1} tries ({last})"


def ask(llm, messages: list[dict], retries: int = 2, sleep=time.sleep) -> dict:
    """Call the model; on a connection or server error wait 1s, 2s, ... and try again."""
    for attempt in range(retries + 1):
        try:
            return llm(messages, tools=TOOLS)
        except LLMError:
            if attempt == retries:
                raise
            sleep(2**attempt)
    raise AssertionError("unreachable")


def run(task: str, llm=chat, max_steps: int = 8, tool_timeout: float = 5.0, sleep=time.sleep) -> str:
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = ask(llm, messages, sleep=sleep)
        if not reply["tool_calls"]:
            return reply["content"]
        messages.append(assistant_message(reply))
        for call in reply["tool_calls"]:
            messages.append(tool_message(call["id"], call_tool(lookup, call["arguments"], tool_timeout)))
    return f"stopped: no final answer after {max_steps} steps"


if __name__ == "__main__":
    print(run(input("task> ")))
