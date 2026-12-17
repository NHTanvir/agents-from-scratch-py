"""10 Context budget: summarise old turns so the prompt never exceeds a token budget."""

from agents_from_scratch_py.llm import chat

SYSTEM = "You are a helpful assistant."


def tokens(messages: list[dict]) -> int:
    """A rough estimate: 4 characters per token plus a few tokens of overhead per message."""
    return sum(len(str(m.get("content") or "")) // 4 + 4 for m in messages)


def summarise(old: list[dict], llm) -> dict:
    text = "\n".join(f"{m['role']}: {str(m['content'])[:300]}" for m in old)
    reply = llm([{"role": "user", "content": f"Summarise this conversation in under 60 words:\n{text}"}])["content"]
    return {"role": "system", "content": f"Summary of the earlier conversation: {reply[:400]}"}


def fit(messages: list[dict], budget: int, llm) -> list[dict]:
    """Keep the system prompt and the newest message; replace the oldest turns by one summary, then trim if still too big."""
    if tokens(messages) <= budget or len(messages) <= 2:
        return messages
    keep_tail = messages[-3:] if len(messages) > 4 else messages[-1:]
    old = messages[1 : len(messages) - len(keep_tail)]
    fitted = [messages[0], *([summarise(old, llm)] if old else []), *keep_tail]
    while tokens(fitted) > budget and len(fitted) > 2:
        del fitted[1]
    last = fitted[-1]
    if tokens(fitted) > budget:
        room = max(0, (budget - tokens(fitted[:-1]) - 4) * 4)
        fitted[-1] = {**last, "content": str(last["content"])[:room]}
    return fitted


def run(task: str, llm=chat, max_steps: int = 8, history: list[dict] | None = None, budget: int = 1000) -> str:
    messages = [{"role": "system", "content": SYSTEM}, *(history or []), {"role": "user", "content": task}]
    return llm(fit(messages, budget, llm))["content"]


if __name__ == "__main__":
    print(run(input("task> ")))
