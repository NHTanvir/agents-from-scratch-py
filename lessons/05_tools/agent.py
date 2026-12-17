"""05 Tools: native tool calls, with a text fallback for models that cannot do them."""

import ast
import json
import operator
import re

from agents_from_scratch_py.llm import LLMError, assistant_message, chat, tool_message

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


FALLBACK = 'You can use a tool. To call it, reply with exactly one line: ACTION: calculator {"expression": "2+2"}. Otherwise answer normally.'
ACTION = re.compile(r"^ACTION:\s*(\w+)\s*(\{.*\})\s*$", re.M)


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    messages = [{"role": "user", "content": task}]
    native = True
    for _ in range(max_steps):
        try:
            reply = llm(messages, tools=TOOLS if native else None)
        except LLMError:
            if not native:
                raise
            native = False  # this server cannot do tool calls: describe the tool in text instead
            messages.insert(0, {"role": "system", "content": FALLBACK})
            continue
        if native and reply["tool_calls"]:
            messages.append(assistant_message(reply))
            for call in reply["tool_calls"]:
                messages.append(tool_message(call["id"], calculator(**call["arguments"])))
            continue
        match = ACTION.search(reply["content"]) if not native else None
        if match:
            result = calculator(**json.loads(match.group(2)))
            messages += [
                {"role": "assistant", "content": reply["content"]},
                {"role": "user", "content": f"Tool result: {result}"},
            ]
            continue
        return reply["content"]
    return f"stopped: no final answer after {max_steps} steps"


if __name__ == "__main__":
    print(run(input("task> ")))
