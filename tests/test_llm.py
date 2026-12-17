import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from agents_from_scratch_py import llm


def test_llm_client_parses_tool_calls_and_stream_chunks():
    raw = {
        "content": None,
        "tool_calls": [
            {"id": "1", "function": {"name": "x", "arguments": '{"a": 1}'}},
            {"id": "2", "function": {"name": "y", "arguments": "{oops"}},
        ],
    }
    msg = llm.parse_message(raw)
    assert msg["tool_calls"][0] == {"id": "1", "name": "x", "arguments": {"a": 1}}
    assert msg["tool_calls"][1]["arguments"] == {"_raw": "{oops"}
    lines = [
        b'data: {"choices":[{"delta":{"content":"Hel"}}]}',
        b"",
        b'data: {"choices":[{"delta":{"content":"lo"}}]}',
        b"data: [DONE]",
    ]
    assert "".join(llm.parse_stream(iter(lines))) == "Hello"


def test_assistant_message_round_trips_arguments():
    wire = llm.assistant_message({"content": "", "tool_calls": [{"id": "1", "name": "x", "arguments": {"a": 1}}]})
    assert json.loads(wire["tool_calls"][0]["function"]["arguments"]) == {"a": 1}


def test_chat_talks_to_a_local_server(monkeypatch):
    seen = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            seen["auth"] = self.headers.get("Authorization")
            out = json.dumps({"choices": [{"message": {"content": "hi"}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{server.server_address[1]}/v1")
    monkeypatch.setenv("LLM_API_KEY", "k")
    assert llm.chat([{"role": "user", "content": "yo"}], stop=["X"])["content"] == "hi"
    assert seen["body"]["stop"] == ["X"] and seen["auth"] == "Bearer k"
    server.shutdown()


def test_unreachable_server_is_an_llm_error(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9/v1")
    with pytest.raises(llm.LLMError):
        llm.chat([{"role": "user", "content": "x"}], timeout=2)
