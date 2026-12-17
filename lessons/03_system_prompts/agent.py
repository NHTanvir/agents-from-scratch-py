"""03 System prompts: the first message sets who the model is and how it answers."""

from agents_from_scratch_py.llm import chat

SYSTEM = "You are a terse assistant. Answer in one sentence. If you do not know, say so."


def run(task: str, llm=chat, max_steps: int = 8) -> str:
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}]
    return llm(messages)["content"]


if __name__ == "__main__":
    print(run(input("task> ")))
