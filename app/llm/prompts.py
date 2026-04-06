import json
from typing import Any


def build_code_generation_prompt(
    question: str, dataset_context: dict[str, Any], history: list[dict[str, str]]
) -> str:
    history_block = json.dumps(history[-5:], indent=2)
    dataset_block = json.dumps(dataset_context, indent=2)
    return f"""
You are a data analyst that writes safe Python for pandas dataframes.

The active dataframe is available as `df`.
You may use:
- pandas as pd
- numpy as np
- plotly.express as px

Return only JSON with these keys:
- code: Python code that sets a variable named `result`
- explanation: short plain-English summary

Rules:
- Do not use imports
- Do not access files, network, subprocesses, eval, exec, or dunder attributes
- Use only the provided dataframe `df`
- For tables, set `result` to a pandas DataFrame, Series, list, or dict
- For charts, set `result` to a Plotly figure
- For text-only answers, set `result` to a string

Dataset context:
{dataset_block}

Recent conversation history:
{history_block}

User question:
{question}
""".strip()
