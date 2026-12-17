# Lesson 07: memory

## Concept

Memory is state that outlives one run. The simplest durable store is SQLite from the standard library.

## Walkthrough

A `remember` tool inserts facts into a table. At the start of each run the saved facts are put in the system prompt. Set `AFS_DB=memory.db` to keep them between runs.

## Run

```
afs run 7 --fake        # scripted, no model needed
afs run 7               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 7
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
