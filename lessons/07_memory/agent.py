"""07 Memory: facts the agent saves in SQLite come back in the next run."""

import os
import sqlite3

from agents_from_scratch_py.llm import assistant_message, chat, tool_message

TOOLS = [
    {
        "name": "remember",
        "description": "Save one fact about the user for future conversations.",
        "parameters": {"type": "object", "properties": {"fact": {"type": "string"}}, "required": ["fact"]},
    }
]


def open_db(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS facts (id INTEGER PRIMARY KEY, text TEXT UNIQUE)")
    return db


def run(task: str, llm=chat, max_steps: int = 8, db: str = os.environ.get("AFS_DB", ":memory:")) -> str:
    conn = open_db(db)
    known = [row[0] for row in conn.execute("SELECT text FROM facts ORDER BY id")]
    memory = (
        "Known facts about the user:\n" + "\n".join(f"- {f}" for f in known)
        if known
        else "You know nothing about the user yet."
    )
    messages = [
        {
            "role": "system",
            "content": f"{memory}\nUse the remember tool when the user tells you something worth keeping.",
        },
        {"role": "user", "content": task},
    ]
    for _ in range(max_steps):
        reply = llm(messages, tools=TOOLS)
        if not reply["tool_calls"]:
            conn.close()
            return reply["content"]
        messages.append(assistant_message(reply))
        for call in reply["tool_calls"]:
            conn.execute("INSERT OR IGNORE INTO facts (text) VALUES (?)", (call["arguments"].get("fact", ""),))
            conn.commit()
            messages.append(tool_message(call["id"], "saved"))
    conn.close()
    return f"stopped: no final answer after {max_steps} steps"


if __name__ == "__main__":
    print(run(input("task> ")))
