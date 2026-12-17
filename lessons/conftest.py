import importlib.util

import pytest

from agents_from_scratch_py.fake import FakeLLM, load_script


@pytest.fixture
def agent(request):
    path = request.path.parent / "agent.py"
    spec = importlib.util.spec_from_file_location(f"lesson_{request.path.parent.name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def script(request):
    return load_script(request.path.parent / "script.json")


@pytest.fixture
def fake(script):
    return FakeLLM(script["turns"])
