import json
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

from agents.prompts import build_analysis_prompt
from backend.config import settings


class AgentError(RuntimeError):
    pass


@dataclass
class AnalysisPlan:
    summary: str
    analysis: str
    type: str
    code: str


class DataAnalysisAgent:
    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = api_key or settings.openai_api_key
        self.model = model or settings.openai_model
        if self.api_key and self.api_key.startswith("sk-or-"):
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.api_key,
                default_headers={
                    "HTTP-Referer": "http://localhost:8501",
                    "X-Title": "Data Analysis Agent",
                }
            )
        else:
            self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def generate_plan(
        self,
        user_query: str,
        schema: dict[str, Any],
        memory_summary: dict[str, Any],
        previous_code: str | None = None,
        previous_error: str | None = None,
    ) -> AnalysisPlan:
        if not self.client:
            raise AgentError("API key (OPENROUTER_API_KEY or OPENAI_API_KEY) is not configured.")

        prompt = build_analysis_prompt(
            user_query=user_query,
            schema=schema,
            memory_summary=memory_summary,
            previous_code=previous_code,
            previous_error=previous_error,
        )

        response = self.client.chat.completions.create(
            model=self.model,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": "You are a precise data analyst that returns strict JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        content = response.choices[0].message.content or "{}"

        try:
            payload = json.loads(content)
            return AnalysisPlan(
                summary=str(payload.get("summary", "")).strip(),
                analysis=str(payload.get("analysis", "")).strip(),
                type=str(payload.get("type", "")).strip(),
                code=str(payload.get("code", "")).strip(),
            )
        except Exception:
            print("RAW LLM RESPONSE:", content)
            return AnalysisPlan(
                summary="Unable to parse structured response",
                analysis=content,
                type="text",
                code="",
            )
