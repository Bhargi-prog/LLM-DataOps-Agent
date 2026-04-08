# AI Data Analyst

Streamlit-based multi-page AI data analyst web app that:

- uploads CSV and Excel datasets
- previews schema, shape, and top rows
- generates auto insights and suggested questions
- converts natural-language questions into safe pandas and Plotly code with the OpenAI API
- validates generated code with AST checks
- retries failed analysis up to two times with error-aware repair prompts
- renders business-friendly summaries, analysis notes, tables, and charts in a chat interface

## Quick Start

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

Then open the local Streamlit URL shown in the terminal.

## Project Layout

- `ui/`: Streamlit app shell, pages, and visual theme
- `backend/`: data loading, profiling, insights, and output formatting
- `agents/`: LLM prompts and analysis orchestration
- `execution/`: AST validation and restricted Python execution
- `memory/`: Streamlit session memory for schema, last query, and last result
- `tests/`: backend and execution tests

## Notes

- Generated code must assign to `result`, and charts should assign a Plotly figure to `fig`.
- The secure executor blocks imports, dunder access, file access, `os`, `sys`, and `subprocess`.
- `OPENAI_API_KEY` must be set in `.env` before the chat page can run model-backed analysis.
