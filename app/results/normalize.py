from typing import Any

import pandas as pd
import plotly.graph_objects as go

from app.execution.executor import ExecutionArtifacts
from app.results.schemas import AnalysisResponse, TableData


def dataframe_payload(frame: pd.DataFrame) -> dict[str, Any]:
    return TableData(
        columns=[str(column) for column in frame.columns],
        rows=frame.fillna("").astype(str).to_dict(orient="records"),
    ).model_dump()


def normalize_execution_result(
    raw_result: ExecutionArtifacts,
    generated_code: str,
    llm_summary: str,
    show_generated_code: bool,
) -> dict[str, Any]:
    result = raw_result.result
    payload = {
        "type": "text",
        "summary": llm_summary,
        "table_data": None,
        "chart_data": None,
        "generated_code": generated_code if show_generated_code else None,
    }

    if isinstance(result, go.Figure):
        payload["type"] = "chart"
        payload["chart_data"] = result.to_plotly_json()
    elif isinstance(result, pd.Series):
        payload["type"] = "table"
        payload["table_data"] = dataframe_payload(result.reset_index())
    elif isinstance(result, pd.DataFrame):
        payload["type"] = "table"
        payload["table_data"] = dataframe_payload(result)
    elif isinstance(result, dict):
        payload["type"] = "table"
        payload["table_data"] = dataframe_payload(pd.DataFrame([result]))
    elif isinstance(result, list):
        payload["type"] = "table"
        frame = pd.DataFrame(result)
        payload["table_data"] = dataframe_payload(frame)
    else:
        payload["summary"] = str(result) if not llm_summary else llm_summary
    return AnalysisResponse(**payload).model_dump()
