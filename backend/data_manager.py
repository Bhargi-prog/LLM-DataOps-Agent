from pathlib import Path
from typing import Any

import pandas as pd


SUPPORTED_EXTENSIONS = {"csv", "xls", "xlsx"}


def load_dataframe(file_path: Path) -> pd.DataFrame:
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(file_path)
    if suffix in {".xls", ".xlsx"}:
        return pd.read_excel(file_path)
    raise ValueError(f"Unsupported file type: {suffix}")


def dataset_profile(dataframe: pd.DataFrame) -> dict[str, Any]:
    columns = []
    for column in dataframe.columns:
        series = dataframe[column]
        columns.append(
            {
                "name": str(column),
                "dtype": str(series.dtype),
                "missing": int(series.isna().sum()),
                "unique": int(series.nunique(dropna=True)),
            }
        )
    return {
        "shape": {"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        "columns": columns,
        "preview": dataframe.head(5),
    }


def schema_context(dataframe: pd.DataFrame) -> dict[str, Any]:
    return {
        "shape": {"rows": int(dataframe.shape[0]), "columns": int(dataframe.shape[1])},
        "columns": [
            {
                "name": str(column),
                "dtype": str(dataframe[column].dtype),
                "sample_values": [repr(value) for value in dataframe[column].dropna().head(3).tolist()],
            }
            for column in dataframe.columns
        ],
        "sample_rows": dataframe.head(5).fillna("").astype(str).to_dict(orient="records"),
    }
