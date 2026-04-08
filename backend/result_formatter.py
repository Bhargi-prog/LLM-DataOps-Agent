from typing import Any

import pandas as pd
import plotly.graph_objects as go


def to_display_table(result: Any) -> pd.DataFrame | None:
    if isinstance(result, pd.DataFrame):
        return result
    if isinstance(result, pd.Series):
        return result.reset_index()
    if isinstance(result, dict):
        return pd.DataFrame([result])
    if isinstance(result, list):
        return pd.DataFrame(result)
    return None


def to_display_chart(figure: Any) -> go.Figure | None:
    if isinstance(figure, go.Figure):
        return figure
    return None
