"""06 Agent loop: call the model, run its tools, repeat, and stop at max_steps."""

import ast
import operator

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


SYSTEM = "You can call the calculator tool as often as you need. Give the final answer when you are sure."


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    for step in range(1, max_steps + 1):
        reply = llm(messages, tools=TOOLS)
        if not reply["tool_calls"]:
            return reply["content"]
        messages.append(assistant_message(reply))
        for call in reply["tool_calls"]:
            print(f"[step {step}] {call['name']}({call['arguments']})")
            messages.append(tool_message(call["id"], calculator(**call["arguments"])))
    return f"stopped: reached max_steps ({max_steps}) without a final answer"


if __name__ == "__main__":
    print(run(input("task> ")))
