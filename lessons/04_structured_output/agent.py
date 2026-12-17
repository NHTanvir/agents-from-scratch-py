"""04 Structured output: ask for JSON, validate it, and send the error back until it is right."""

import json

from agents_from_scratch_py.llm import chat

SYSTEM = 'Reply with JSON only, no prose: {"city": string, "country": string, "population": integer}.'
SHAPE = {"city": str, "country": str, "population": int}


def validate(text: str) -> tuple[dict | None, str]:
    """(value, error). The error text is what we tell the model."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        return None, f"not valid JSON ({error.msg} at position {error.pos})"
    if not isinstance(data, dict):
        return None, "the top level must be an object"
    for key, kind in SHAPE.items():
        if key not in data:
            return None, f'missing key "{key}"'
        if not isinstance(data[key], kind) or isinstance(data[key], bool):
            return None, f'"{key}" must be {kind.__name__}'
    return data, ""


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    for _ in range(min(max_steps, 3)):
        reply = llm(messages)["content"]
        value, error = validate(reply)
        if value is not None:
            return json.dumps(value)
        messages += [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": f"That was rejected: {error}. Reply with corrected JSON only."},
        ]
    raise ValueError(f"no valid JSON after 3 tries; last error: {error}")


if __name__ == "__main__":
    print(run(input("task> ")))
