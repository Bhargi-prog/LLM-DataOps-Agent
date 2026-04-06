import os
from pathlib import Path

from flask import Flask
from dotenv import load_dotenv

from app.web.routes import web


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__, template_folder=str(Path.cwd() / "templates"))
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY", "change-me"),
        OPENROUTER_API_KEY=os.getenv("OPENROUTER_API_KEY", ""),
        OPENROUTER_MODEL=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        OPENROUTER_BASE_URL=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        MAX_CONTENT_LENGTH=int(os.getenv("MAX_CONTENT_LENGTH", 16 * 1024 * 1024)),
        UPLOAD_FOLDER=os.getenv("UPLOAD_FOLDER", str(Path.cwd() / "uploads")),
        ALLOWED_EXTENSIONS=set(os.getenv("ALLOWED_EXTENSIONS", "csv,xls,xlsx").split(",")),
        SHOW_GENERATED_CODE=os.getenv("SHOW_GENERATED_CODE", "true").lower() == "true",
        SESSION_STORE={},
    )

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    app.register_blueprint(web)
    return app
