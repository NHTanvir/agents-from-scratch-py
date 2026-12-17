"""01 Raw chat call: one HTTP request to a model and one reply."""

from agents_from_scratch_py.llm import chat


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    reply = llm([{"role": "user", "content": task}])
    return reply["content"]


if __name__ == "__main__":
    print(run(input("task> ")))
