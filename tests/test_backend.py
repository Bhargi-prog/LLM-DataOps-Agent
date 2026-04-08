import pandas as pd
import pytest

from backend.data_manager import dataset_profile, schema_context
from backend.insights import generate_chat_suggestions, generate_upload_insights
from execution.sandbox import SecurePythonExecutor, UnsafeCodeError


def test_schema_context_contains_shape_and_columns():
    frame = pd.DataFrame({"region": ["East", "West"], "sales": [10, 20]})
    schema = schema_context(frame)
    assert schema["shape"]["rows"] == 2
    assert schema["columns"][0]["name"] == "region"


def test_dataset_profile_preview_returns_frame():
    frame = pd.DataFrame({"a": [1, 2, 3]})
    profile = dataset_profile(frame)
    assert list(profile["preview"]["a"]) == [1, 2, 3]


def test_upload_insights_and_suggestions_have_content():
    frame = pd.DataFrame({"region": ["East", "West"], "sales": [100, 150]})
    assert len(generate_upload_insights(frame)) >= 3
    assert len(generate_chat_suggestions(frame)) >= 2


def test_executor_blocks_unsafe_imports():
    executor = SecurePythonExecutor()
    with pytest.raises(UnsafeCodeError):
        executor.execute("import os\nresult = 1", pd.DataFrame({"x": [1]}))


def test_executor_runs_safe_code_and_returns_result():
    executor = SecurePythonExecutor()
    outcome = executor.execute(
        "result = df.groupby('region', as_index=False)['sales'].sum()",
        pd.DataFrame({"region": ["East"], "sales": [5]}),
    )
    assert outcome.result.iloc[0]["sales"] == 5
