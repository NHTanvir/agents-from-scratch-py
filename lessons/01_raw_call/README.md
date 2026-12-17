# Lesson 01: raw call

## Concept

A model is an HTTP endpoint. You POST a list of messages and get a message back. Nothing else is needed to start.

## Walkthrough

`llm.chat` builds the request for any OpenAI-compatible server and returns `{content, tool_calls}`. `agent.run` sends one user message and returns the text.

## Run

```
afs run 1 --fake        # scripted, no model needed
afs run 1               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 1
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
