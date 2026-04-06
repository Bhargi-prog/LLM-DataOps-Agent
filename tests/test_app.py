from io import BytesIO

import pandas as pd
import plotly.express as px
import pytest

from app import create_app
from app.data.profiling import build_dataset_context
from app.execution.executor import RestrictedExecutor, UnsafeCodeError
from app.results.normalize import normalize_execution_result


@pytest.fixture()
def client():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


def test_upload_rejects_unsupported_type(client):
    response = client.post(
        "/api/upload",
        data={"file": (BytesIO(b"hello"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 400


def test_build_dataset_context_contains_profile():
    frame = pd.DataFrame({"region": ["East", "West", None], "sales": [10, 20, 30]})
    profile = build_dataset_context(frame, "sales.csv")
    assert profile["row_count"] == 3
    assert profile["column_count"] == 2
    assert profile["missing_values"]["region"] == 1


def test_executor_blocks_imports():
    executor = RestrictedExecutor()
    with pytest.raises(UnsafeCodeError):
        executor.execute("import os\nresult = 1", pd.DataFrame({"x": [1]}))


def test_executor_supports_safe_table_result():
    executor = RestrictedExecutor()
    result = executor.execute("result = df.groupby('region', as_index=False)['sales'].sum()", pd.DataFrame({"region": ["E"], "sales": [5]}))
    normalized = normalize_execution_result(result, "result = ...", "Totals", True)
    assert normalized["type"] == "table"
    assert normalized["table_data"]["rows"][0]["sales"] == "5"


def test_normalize_chart_result():
    frame = pd.DataFrame({"region": ["East"], "sales": [10]})
    figure = px.bar(frame, x="region", y="sales")
    artifacts = type("Artifacts", (), {"result": figure, "stdout": ""})()
    normalized = normalize_execution_result(artifacts, "result = fig", "Chart", True)
    assert normalized["type"] == "chart"
