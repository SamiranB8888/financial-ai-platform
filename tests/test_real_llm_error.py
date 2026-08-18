import pytest

from app.domain.exceptions import LLMGenerationError
from app.infrastructure.llm.real_llm_client import RealLLMClient


def test_real_llm_handles_provider_failure(monkeypatch):

    llm_client = RealLLMClient()

    def fake_api_call(*args, **kwargs):
        raise Exception("Simulated provider failure")

    monkeypatch.setattr(
        llm_client.client.chat.completions,
        "create",
        fake_api_call,
    )

    with pytest.raises(LLMGenerationError):
        llm_client.generate(
            "What is the current ratio?"
        )