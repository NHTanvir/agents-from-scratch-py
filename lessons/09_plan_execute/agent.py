"""09 Plan then execute: one call writes the plan, one call per step does it, one call sums up."""

import json

from agents_from_scratch_py.llm import chat

PLANNER = 'Break the task into 2 to 5 short steps. Reply with JSON only: {"steps": ["...", "..."]}'


def parse_plan(text: str) -> list[str]:
    try:
        steps = json.loads(text)["steps"]
    except (json.JSONDecodeError, KeyError, TypeError):
        raise ValueError('the planner did not return {"steps": [...]}') from None
    if not isinstance(steps, list) or not 1 <= len(steps) <= 5 or not all(isinstance(s, str) and s for s in steps):
        raise ValueError("the plan must be 1 to 5 non-empty strings")
    return steps


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    steps = parse_plan(llm([{"role": "system", "content": PLANNER}, {"role": "user", "content": task}])["content"])[
        :max_steps
    ]
    done: list[str] = []
    for i, step in enumerate(steps, 1):
        context = "\n".join(f"Step {n} result: {r}" for n, r in enumerate(done, 1)) or "(nothing yet)"
        prompt = f"Overall task: {task}\nDone so far:\n{context}\nDo step {i}: {step}\nReply with the result only."
        done.append(llm([{"role": "user", "content": prompt}])["content"])
    summary = "\n".join(f"{n}. {s}: {r}" for n, (s, r) in enumerate(zip(steps, done, strict=True), 1))
    return llm([{"role": "user", "content": f"Task: {task}\nResults:\n{summary}\nWrite the final answer."}])["content"]


if __name__ == "__main__":
    print(run(input("task> ")))
