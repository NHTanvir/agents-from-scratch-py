"""08 ReAct: Thought, Action, Observation cycles in plain text, with a strict parser."""

import ast
import json
import operator
import re

from agents_from_scratch_py.llm import chat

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


SYSTEM = """Answer the question by reasoning step by step. Use exactly this format.
To use a tool:
Thought: why you need it
Action: calculator
Action Input: {"expression": "2+2"}
Then stop and wait for the Observation.
When you know the answer:
Thought: I now know the answer
Final Answer: the answer"""
FINAL = re.compile(r"Final Answer:\s*(.+)", re.S)
STEP = re.compile(r"Thought:.*?\nAction:\s*(\w+)\s*\nAction Input:\s*(\{.*\})", re.S)


def parse(text: str):
    """("final", answer) | ("action", name, args) | ("error", message)."""
    if m := FINAL.search(text):
        return ("final", m.group(1).strip())
    if m := STEP.search(text):
        try:
            return ("action", m.group(1), json.loads(m.group(2)))
        except json.JSONDecodeError:
            return ("error", "Action Input must be valid JSON")
    return ("error", "Reply with Thought/Action/Action Input or Thought/Final Answer")


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    for _ in range(max_steps):
        text = llm(messages, stop=["Observation:"])["content"]
        kind, *rest = parse(text)
        messages.append({"role": "assistant", "content": text})
        if kind == "final":
            return rest[0]
        if kind == "error":
            messages.append({"role": "user", "content": f"Format error: {rest[0]}"})
        elif rest[0] != "calculator":
            messages.append({"role": "user", "content": f"Observation: unknown tool {rest[0]}"})
        else:
            messages.append({"role": "user", "content": f"Observation: {calculator(**rest[1])}"})
    return f"stopped: no final answer after {max_steps} steps"


if __name__ == "__main__":
    print(run(input("task> ")))
