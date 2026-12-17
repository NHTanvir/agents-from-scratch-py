"""02 Streaming: print the reply as it is generated."""

import sys

from agents_from_scratch_py.llm import chat


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    parts = []
    for chunk in llm([{"role": "user", "content": task}], stream=True):
        sys.stdout.write(chunk)
        sys.stdout.flush()
        parts.append(chunk)
    sys.stdout.write("\n")
    return "".join(parts)


if __name__ == "__main__":
    run(input("task> "))
