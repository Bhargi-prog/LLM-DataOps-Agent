# AI Data Analyst - Project Analysis

## 📋 Project Overview
An LLM-powered, Flask-based MVP for autonomous data analysis with secure code execution. Users upload datasets (CSV/Excel), ask questions in natural language, and the system generates safe Python code using an LLM, validates it with AST checks, and executes it locally.

## 🎯 Core Architecture

### 1. **Web Layer** (`app/web/routes.py`)
- **GET `/`**: Renders main UI (index.html)
- **POST `/api/upload`**: Accepts CSV/Excel uploads, profiles dataset, stores session
- **POST `/api/query`**: Processes user questions, orchestrates LLM code generation, validation, execution

### 2. **Data Processing** (`app/data/`)
- **loader.py**: Loads CSV/Excel files using pandas
- **profiling.py**: Extracts dataset context (rows, columns, sample values, missing data)

### 3. **LLM Integration** (`app/llm/`)
- **client.py**: OpenRouter HTTP client for code generation via LLMs (uses nvidia/nemotron-3-nano-30b-a3b:free by default)
- **prompts.py**: Constructs system prompts ensuring safe pandas code generation

### 4. **Secure Execution** (`app/execution/`)
- **executor.py**: 
  - **AST Validation**: Blocks dangerous syntax (imports, eval, exec, file ops, network, lambdas, classes)
  - **Safe Builtins**: Only allows essential functions (len, sum, max, min, sorted, etc.)
  - **Sandbox**: Executes code with restricted global scope (only `df`, `pd`, `np`, `px`)
  - **Result Enforcement**: Generated code must assign to `result` variable

### 5. **Result Normalization** (`app/results/`)
- **normalize.py**: Converts raw execution results into JSON payloads
  - Supports: Tables (DataFrame/Series/List/Dict) and Charts (Plotly figures)
- **schemas.py**: Pydantic models for type safety (AnalysisResponse, TableData)

## 🔐 Security Model

| Threat | Mitigation |
|--------|-----------|
| **Code Injection** | AST static analysis before execution |
| **Import Smuggling** | Blocks all import statements |
| **File/Network Access** | Blocks open(), requests, socket, subprocess, pathlib, shutil |
| **Eval/Exec** | Blocks eval, exec, compile, __import__ |
| **Privilege Escalation** | Restricts globals to safe functions + pandas/numpy/plotly libraries |
| **Infinite Loops** | Timeout at HTTP level (60s) |
| **Memory Exhaustion** | MAX_CONTENT_LENGTH limit (16MB files) |

## 📊 Data Flow

```
User Interface (HTML)
     ↓
Upload CSV/Excel
     ↓ /api/upload
Load → Profile → Store Session
     ↓
Ask Question
     ↓ /api/query
LLM Client (OpenRouter)
     ↓ (generates Python code)
AST Validator (Safe Executor)
     ↓ (checks code safety)
Restricted Execution (pandas sandbox)
     ↓ (executes code)
Result Normalizer
     ↓
JSON Response (table/chart/text)
     ↓
Render in Browser
```

## 🛠 Environment Configuration

From `.env.example`:
- `OPENROUTER_API_KEY`: API token for LLM calls (CRITICAL - must be set)
- `OPENROUTER_MODEL`: Default "nvidia/nemotron-3-nano-30b-a3b:free" (free tier)
- `SHOW_GENERATED_CODE`: Whether to expose generated code in responses (default: true)
- `ALLOWED_EXTENSIONS`: CSV, XLS, XLSX
- `MAX_CONTENT_LENGTH`: 16MB max upload

## 📦 Dependencies

| Package | Use |
|---------|-----|
| Flask 3.0.3 | Web server |
| Pandas 2.2.2 | Data manipulation |
| NumPy 2.1.1 | Numerical computing |
| Plotly 5.24.1 | Interactive charts |
| httpx 0.27.2 | LLM HTTP client |
| Pydantic 2.9.2 | Data validation |
| openpyxl 3.1.5 | Excel support |
| pytest 8.3.3 | Testing |

## 🧪 Test Coverage

Located in `tests/test_app.py`:
1. ✅ Upload validation (rejects unsupported file types)
2. ✅ Dataset profiling (extracts metadata correctly)
3. ✅ Executor security (blocks imports, dunder access)
4. ✅ Table result generation
5. ✅ Chart result handling

## 🚀 Key Features

### ✨ Strengths
- **Out-of-the-box safety**: Comprehensive AST validation
- **Conversational context**: Maintains history for multi-turn analysis
- **Rich output types**: Tables, charts (Plotly), text
- **Type-safe responses**: Pydantic validation
- **Modern UI**: Clean, responsive interface with Plotly integration

### ⚠️ Limitations
- **Requires LLM API**: Needs OpenRouter key (not local inference)
- **Stateful sessions**: Stores data in memory (not persistent)
- **No auth**: Single-node, no multi-user isolation
- **Python-only**: Locked to pandas/numpy/plotly capabilities

## 📁 File Structure Summary

```
app/
├── __init__.py           (Flask app factory)
├── web/routes.py         (HTTP endpoints - upload, query)
├── data/
│   ├── loader.py         (CSV/Excel loading)
│   └── profiling.py      (Dataset introspection)
├── llm/
│   ├── client.py         (OpenRouter integration)
│   └── prompts.py        (Prompt templates)
├── execution/
│   └── executor.py       (AST validator + sandbox)
└── results/
    ├── normalize.py      (Result formatting)
    └── schemas.py        (Pydantic models)

templates/index.html      (Frontend - uploads, queries, results)
tests/test_app.py         (Pytest coverage)
run.py                    (Entry point)
```

## 🔧 Typical Usage Workflow

1. **User uploads dataset** → Profiled and stored in session
2. **User asks question** → LLM generates pandas code
3. **Code validated** → AST checks ensure safety
4. **Code executed** → Runs in restricted sandbox
5. **Results formatted** → Converted to JSON (table/chart/text)
6. **Displayed in UI** → Renders in browser
7. **History maintained** → Available for follow-up questions

## 🎓 Security Best Practices Applied

- ✅ Whitelist approach (only allow safe builtins)
- ✅ Static analysis before execution (AST validator)
- ✅ Principle of least privilege (restricted globals)
- ✅ Input validation (file type, size checks)
- ✅ Defense in depth (multiple validation layers)
- ✅ Type safety (Pydantic models)

---
**Generated**: April 6, 2026  
**Status**: Ready for deployment/testing
