import pandas as pd


def generate_upload_insights(dataframe: pd.DataFrame) -> list[str]:
    insights: list[str] = []
    rows, cols = dataframe.shape
    insights.append(f"The dataset contains {rows:,} rows across {cols} columns.")

    missing = dataframe.isna().sum().sort_values(ascending=False)
    if not missing.empty and missing.iloc[0] > 0:
        insights.append(
            f"The most incomplete field is {missing.index[0]} with {int(missing.iloc[0])} missing values."
        )

    numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
    if numeric_columns:
        top_variance = dataframe[numeric_columns].var(numeric_only=True).sort_values(ascending=False)
        if not top_variance.empty:
            insights.append(
                f"{top_variance.index[0]} shows the widest spread, which may signal important variation to explore."
            )

    categorical_columns = dataframe.select_dtypes(exclude="number").columns.tolist()
    if categorical_columns:
        unique_count = dataframe[categorical_columns[0]].nunique(dropna=True)
        insights.append(
            f"{categorical_columns[0]} has {int(unique_count)} unique values, making it a strong grouping dimension."
        )

    duplicate_rows = int(dataframe.duplicated().sum())
    insights.append(f"There are {duplicate_rows} duplicate rows in the current dataset.")
    return insights[:5]


def generate_chat_suggestions(dataframe: pd.DataFrame) -> list[str]:
    numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
    categorical_columns = dataframe.select_dtypes(exclude="number").columns.tolist()
    suggestions: list[str] = []

    if numeric_columns and categorical_columns:
        suggestions.append(f"Average {numeric_columns[0]} by {categorical_columns[0]}")
        suggestions.append(f"Show a bar chart of {numeric_columns[0]} by {categorical_columns[0]}")
    if len(numeric_columns) >= 2:
        suggestions.append(f"Show a scatter plot of {numeric_columns[0]} versus {numeric_columns[1]}")
    if numeric_columns:
        suggestions.append(f"Show the distribution of {numeric_columns[0]}")
    suggestions.append("What are the most important patterns in this dataset?")
    return suggestions[:4]


def summarize_result_frame(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "The result is empty, which usually means the current filters returned no matching records."
    return f"The result includes {len(frame):,} rows and {len(frame.columns)} columns."
