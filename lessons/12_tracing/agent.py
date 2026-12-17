"""12 Tracing and golden evals: one JSONL event per step, and a way to check the agent still behaves."""

import ast
import json
import operator
import time
from pathlib import Path

from agents_from_scratch_py.llm import assistant_message, chat, tool_message

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}

TOOLS = [
    {
        "name": "calculator",
        "description": "Evaluate an arithmetic expression such as 2+2*3.",
        "parameters": {"type": "object", "properties": {"expression": {"type": "string"}}, "required": ["expression"]},
    }
]


def calculator(expression: str) -> str:
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](ev(n.operand))
        raise ValueError("unsupported expression")

    try:
        return str(ev(ast.parse(expression, mode="eval").body))
    except (ValueError, SyntaxError, ZeroDivisionError) as error:
        return f"error: {error}"


class Trace:
    def __init__(self, path: str | None = None) -> None:
        self.path = Path(path) if path else None
        self.events: list[dict] = []

    def event(self, kind: str, **data) -> None:
        item = {"n": len(self.events) + 1, "ts": round(time.time(), 3), "kind": kind, **data}
        self.events.append(item)
        if self.path:
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")


def run(task: str, llm=chat, max_steps: int = 8, trace: Trace | None = None) -> str:
    trace = trace or Trace()
    messages = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        reply = llm(messages, tools=TOOLS)
        trace.event("llm", content=reply["content"], tool_calls=[c["name"] for c in reply["tool_calls"]])
        if not reply["tool_calls"]:
            trace.event("final", answer=reply["content"])
            return reply["content"]
        messages.append(assistant_message(reply))
        for call in reply["tool_calls"]:
            result = calculator(**call["arguments"])
            trace.event("tool", name=call["name"], arguments=call["arguments"], result=result)
            messages.append(tool_message(call["id"], result))
    trace.event("final", answer=None, reason="max_steps")
    return f"stopped: no final answer after {max_steps} steps"


def evaluate(cases: list[dict], make_llm) -> list[dict]:
    """Golden cases: [{"task": "...", "contains": "..."}]. Each runs with a fresh model object."""
    out = []
    for case in cases:
        answer = run(case["task"], llm=make_llm(case))
        out.append({"task": case["task"], "passed": case["contains"].lower() in answer.lower(), "answer": answer})
    return out


if __name__ == "__main__":
    t = Trace("trace.jsonl")
    print(run(input("task> "), trace=t))
    print(f"{len(t.events)} events written to trace.jsonl")
