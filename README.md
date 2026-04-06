# AI Data Analyst

Flask-based MVP for a natural-language data analysis assistant that:

- accepts CSV and Excel uploads
- profiles the dataset
- sends dataset context and a user question to OpenRouter
- validates generated Python with AST checks
- executes safe analysis locally against a pandas dataframe
- returns table, chart, or text results

## Quick Start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

Then open `http://127.0.0.1:5000`.

## Project Layout

- `app/web`: Flask routes and server-rendered UI
- `app/data`: dataframe loading and profiling
- `app/llm`: prompt builder and OpenRouter client
- `app/execution`: AST validation and restricted execution
- `app/results`: normalized response shaping
- `tests`: pytest coverage for upload, profiling, executor, and result shaping

## Notes

- Generated code must assign to `result`.
- The local executor is intentionally narrow and blocks imports, dunder access, and risky builtins.
- `OPENROUTER_API_KEY` must be set in `.env` before `/api/query` can call the model.
