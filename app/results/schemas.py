from typing import Any, Literal

from pydantic import BaseModel, Field


class TableData(BaseModel):
    columns: list[str]
    rows: list[dict[str, Any]]


class AnalysisResponse(BaseModel):
    type: Literal["table", "chart", "text", "mixed"]
    summary: str
    table_data: TableData | None = None
    chart_data: dict[str, Any] | None = None
    generated_code: str | None = Field(default=None)
