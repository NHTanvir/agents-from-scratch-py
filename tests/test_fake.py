import pytest

from agents_from_scratch_py.fake import FakeLLM, UnexpectedRequest


def test_fake_llm_fails_on_unexpected_request():
    fake = FakeLLM([{"content": "one"}])
    fake([{"role": "user", "content": "a"}])
    with pytest.raises(UnexpectedRequest):
        fake([{"role": "user", "content": "b"}])


def test_fake_checks_the_expectation():
    with pytest.raises(UnexpectedRequest):
        FakeLLM([{"expect": "needle", "content": "x"}])([{"role": "user", "content": "hay"}])
