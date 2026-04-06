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
    "help",
    "dir",
    "os",
    "sys",
    "subprocess",
    "pathlib",
    "shutil",
    "socket",
    "requests",
    "httpx",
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
    "print": print,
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


class SafeAstValidator(ast.NodeVisitor):
    blocked_nodes = (
        ast.Import,
        ast.ImportFrom,
        ast.With,
        ast.AsyncWith,
        ast.Try,
        ast.Raise,
        ast.Lambda,
        ast.ClassDef,
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.Global,
        ast.Nonlocal,
        ast.Delete,
        ast.Await,
        ast.Yield,
        ast.YieldFrom,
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
class ExecutionArtifacts:
    result: Any
    stdout: str


class RestrictedExecutor:
    def validate(self, code: str) -> ast.AST:
        try:
            tree = ast.parse(code, mode="exec")
        except SyntaxError as exc:
            raise UnsafeCodeError(f"Invalid Python syntax: {exc}") from exc
        SafeAstValidator().visit(tree)
        return tree

    def execute(self, code: str, dataframe: pd.DataFrame) -> ExecutionArtifacts:
        self.validate(code)
        global_scope = {
            "__builtins__": ALLOWED_BUILTINS,
            "pd": pd,
            "np": np,
            "px": px,
            "df": dataframe.copy(),
        }
        local_scope: dict[str, Any] = {}
        exec(compile(code, "<generated-analysis>", "exec"), global_scope, local_scope)
        if "result" not in local_scope:
            raise UnsafeCodeError("Generated code must define a `result` variable.")
        return ExecutionArtifacts(result=local_scope["result"], stdout="")
