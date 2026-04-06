from typing import Any

import pandas as pd


def summarize_columns(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    columns = []
    for column in dataframe.columns:
        series = dataframe[column]
        columns.append(
            {
                "name": str(column),
                "dtype": str(series.dtype),
                "missing": int(series.isna().sum()),
                "unique": int(series.nunique(dropna=True)),
                "sample_values": [repr(value) for value in series.dropna().head(3).tolist()],
            }
        )
    return columns


def build_dataset_context(dataframe: pd.DataFrame, original_filename: str) -> dict[str, Any]:
    return {
        "filename": original_filename,
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "columns": summarize_columns(dataframe),
        "sample_rows": dataframe.head(5).fillna("").astype(str).to_dict(orient="records"),
        "missing_values": {str(name): int(value) for name, value in dataframe.isna().sum().items()},
    }
