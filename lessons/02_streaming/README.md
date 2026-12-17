# Lesson 02: streaming

## Concept

With `stream: true` the server sends chunks as they are generated, so users see text sooner.

## Walkthrough

`chat(..., stream=True)` yields text chunks parsed from server-sent events. The lesson prints each chunk and joins them.

## Run

```
afs run 2 --fake        # scripted, no model needed
afs run 2               # your model server (LLM_BASE_URL, LLM_MODEL, LLM_API_KEY)
afs test 2
```

Live run on a small local model: not done yet; the lesson is covered by its scripted test.
