import ast
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px


BLOCKED_NAMES = {
    "__import__",
    "eval",
    "exec",
    "open",
    "compile",
    "input",
    "globals",
    "locals",
    "vars",
    "os",
    "sys",
    "subprocess",
    "pathlib",
    "socket",
    "shutil",
}

ALLOWED_BUILTINS = {
    "abs": abs,
    "all": all,
    "any": any,
    "bool": bool,
    "dict": dict,
    "enumerate": enumerate,
    "float": float,
    "int": int,
    "len": len,
    "list": list,
    "max": max,
    "min": min,
    "range": range,
    "round": round,
    "set": set,
    "sorted": sorted,
    "str": str,
    "sum": sum,
    "tuple": tuple,
    "zip": zip,
}


class UnsafeCodeError(ValueError):
    pass


class AstGuard(ast.NodeVisitor):
    blocked_nodes = (
        ast.Import,
        ast.ImportFrom,
        ast.With,
        ast.AsyncWith,
        ast.Try,
        ast.Raise,
        ast.ClassDef,
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.Delete,
        ast.Global,
        ast.Nonlocal,
        ast.Lambda,
    )

    def visit(self, node: ast.AST) -> Any:
        if isinstance(node, self.blocked_nodes):
            raise UnsafeCodeError(f"Blocked syntax: {node.__class__.__name__}")
        return super().visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> Any:
        if node.attr.startswith("__"):
            raise UnsafeCodeError("Dunder attribute access is blocked.")
        self.generic_visit(node)

    def visit_Name(self, node: ast.Name) -> Any:
        if node.id in BLOCKED_NAMES:
            raise UnsafeCodeError(f"Blocked name: {node.id}")

    def visit_Call(self, node: ast.Call) -> Any:
        if isinstance(node.func, ast.Name) and node.func.id in BLOCKED_NAMES:
            raise UnsafeCodeError(f"Blocked call: {node.func.id}")
        self.generic_visit(node)


@dataclass
class ExecutionResult:
    result: Any
    figure: Any
    locals_snapshot: dict[str, Any]


class SecurePythonExecutor:
    def validate(self, code: str) -> None:
        try:
            tree = ast.parse(code, mode="exec")
        except SyntaxError as exc:
            raise UnsafeCodeError(f"Invalid syntax: {exc}") from exc
        AstGuard().visit(tree)

    def execute(self, code: str, dataframe: pd.DataFrame) -> ExecutionResult:
        self.validate(code)
        globals_scope = {
            "__builtins__": ALLOWED_BUILTINS,
            "pd": pd,
            "np": np,
            "px": px,
            "df": dataframe.copy(),
        }
        locals_scope: dict[str, Any] = {}
        exec(compile(code, "<llm-analysis>", "exec"), globals_scope, locals_scope)
        if "result" not in locals_scope:
            raise UnsafeCodeError("Generated code must assign a value to `result`.")
        return ExecutionResult(
            result=locals_scope["result"],
            figure=locals_scope.get("fig"),
            locals_snapshot=locals_scope,
        )
