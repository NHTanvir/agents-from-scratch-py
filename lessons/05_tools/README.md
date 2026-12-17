# Lesson 05: tools

## Concept

A tool is a function plus a JSON schema the model can see. The model replies with a tool call; your code runs it and returns the result as a `tool` message.

## Walkthrough

Native tool calls use the `tools` parameter. If the server rejects it, the lesson falls back to a text protocol: one `ACTION: name {json}` line, answered with `Tool result: ...`.

## Run

```
afs run 5 --fake        # scripted, no model needed
afs run 5               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 5
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
