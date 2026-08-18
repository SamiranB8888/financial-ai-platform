from app.infrastructure.llm.llm_client import LLMClient


class FakeLLMClient(LLMClient):

    def generate(self, prompt: str) -> str:
        return f"Fake LLM response for: {prompt}"

    