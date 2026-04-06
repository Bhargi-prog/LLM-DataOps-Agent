import json
from dataclasses import dataclass
from typing import Any

import httpx

from app.llm.prompts import build_code_generation_prompt


class LLMGenerationError(RuntimeError):
    pass


@dataclass
class LLMGeneration:
    code: str
    explanation: str


class OpenRouterClient:
    def __init__(self, api_key: str, model: str, base_url: str) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    @classmethod
    def from_app_config(cls, config: dict[str, Any]) -> "OpenRouterClient":
        return cls(
            api_key=config.get("OPENROUTER_API_KEY", ""),
            model=config.get("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
            base_url=config.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        )

    def generate_code(
        self, question: str, dataset_context: dict[str, Any], history: list[dict[str, str]]
    ) -> LLMGeneration:
        if not self.api_key:
            raise LLMGenerationError("OPENROUTER_API_KEY is not configured.")

        prompt = build_code_generation_prompt(
            question=question,
            dataset_context=dataset_context,
            history=history,
        )
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You write safe pandas analysis code."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            response = httpx.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60.0,
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise LLMGenerationError(f"OpenRouter request failed: {exc}") from exc

        try:
            content = response.json()["choices"][0]["message"]["content"]
            parsed = json.loads(content)
            return LLMGeneration(
                code=parsed["code"].strip(),
                explanation=parsed.get("explanation", "").strip() or "Generated analysis result.",
            )
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise LLMGenerationError("OpenRouter returned an invalid response payload.") from exc
