from openai import OpenAI

from app.core.config import settings
from app.domain.exceptions import LLMGenerationError
from app.infrastructure.llm.llm_client import LLMClient


class RealLLMClient(LLMClient):

    def __init__(self):

        if not settings.llm_api_key:
            raise ValueError(
                "LLM_API_KEY is not configured."
            )

        if not settings.llm_base_url:
            raise ValueError(
                "LLM_BASE_URL is not configured."
            )

        self.client = OpenAI(
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
        )

    def generate(self, prompt: str) -> str:

        try:

            response = self.client.chat.completions.create(
                model=settings.llm_model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
            )

            content = response.choices[0].message.content

            if not content:
                raise LLMGenerationError(
                    "LLM returned an empty response."
                )

            return content.strip()

        except LLMGenerationError:
            raise

        except Exception as exc:
            raise LLMGenerationError(
                f"LLM generation failed: {exc}"
            ) from exc