import uuid
from pathlib import Path

from flask import Blueprint, current_app, jsonify, render_template, request
from werkzeug.utils import secure_filename

from app.data.loader import load_dataframe
from app.data.profiling import build_dataset_context
from app.execution.executor import RestrictedExecutor
from app.llm.client import LLMGenerationError, OpenRouterClient
from app.results.normalize import normalize_execution_result

web = Blueprint("web", __name__)


@web.get("/")
def index():
    return render_template("index.html")


@web.post("/api/upload")
def upload_dataset():
    file = request.files.get("file")
    if not file or not file.filename:
        return jsonify({"error": "A CSV or Excel file is required."}), 400

    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in current_app.config["ALLOWED_EXTENSIONS"]:
        return jsonify({"error": "Unsupported file type."}), 400

    dataset_id = str(uuid.uuid4())
    filename = f"{dataset_id}_{secure_filename(file.filename)}"
    saved_path = Path(current_app.config["UPLOAD_FOLDER"]) / filename
    file.save(saved_path)

    dataframe = load_dataframe(saved_path)
    context = build_dataset_context(dataframe, original_filename=file.filename)

    current_app.config["SESSION_STORE"][dataset_id] = {
        "dataset_id": dataset_id,
        "file_path": str(saved_path),
        "filename": file.filename,
        "context": context,
        "history": [],
    }
    return jsonify({"dataset_id": dataset_id, "profile": context})


@web.post("/api/query")
def run_query():
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get("dataset_id")
    question = (payload.get("question") or "").strip()

    if not dataset_id or not question:
        return jsonify({"error": "dataset_id and question are required."}), 400

    session = current_app.config["SESSION_STORE"].get(dataset_id)
    if not session:
        return jsonify({"error": "Dataset session not found."}), 404

    dataframe = load_dataframe(Path(session["file_path"]))
    llm_client = OpenRouterClient.from_app_config(current_app.config)

    try:
        generation = llm_client.generate_code(
            question=question,
            dataset_context=session["context"],
            history=session["history"],
        )
    except LLMGenerationError as exc:
        return jsonify({"error": str(exc)}), 502

    executor = RestrictedExecutor()
    try:
        raw_result = executor.execute(generation.code, dataframe)
    except ValueError as exc:
        return jsonify(
            {
                "error": str(exc),
                "generated_code": generation.code if current_app.config["SHOW_GENERATED_CODE"] else None,
            }
        ), 400

    normalized = normalize_execution_result(
        raw_result=raw_result,
        generated_code=generation.code,
        llm_summary=generation.explanation,
        show_generated_code=current_app.config["SHOW_GENERATED_CODE"],
    )

    session["history"].append({"question": question, "summary": normalized["summary"]})
    return jsonify(normalized)
