import json
from typing import Any


def build_analysis_prompt(
    user_query: str,
    schema: dict[str, Any],
    memory_summary: dict[str, Any],
    previous_code: str | None = None,
    previous_error: str | None = None,
) -> str:
    repair_block = ""
    if previous_code and previous_error:
        repair_block = f"""
Previous attempt failed.
Failed code:
{previous_code}

Error:
{previous_error}

Repair the code and avoid the issue above.
""".strip()

    return f"""
You are a senior business data analyst.
Write safe pandas and plotly express code for the dataframe `df`.

Return ONLY valid JSON in this format:
{{
"summary": "2 line business summary",
"analysis": "detailed explanation with insights",
"type": "table or chart",
"code": "valid python code using pandas or plotly"
}}
Do NOT return anything outside JSON.

Rules for the code:
- Use only df, pandas as pd, numpy as np, and plotly.express as px
- Never import anything
- Never use os, sys, subprocess, file access, eval, exec, globals, locals, or dunder attributes
- Always assign the main answer to `result`
- If a chart is appropriate, assign a Plotly figure to `fig`
- Supported charts: bar, line, scatter, histogram
- Keep code concise and deterministic

Dataset schema:
{json.dumps(schema, indent=2)}

Conversation memory:
{json.dumps(memory_summary, indent=2)}

User request:
{user_query}

{repair_block}
""".strip()
