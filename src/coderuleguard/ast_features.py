from __future__ import annotations

import ast
import re
from pathlib import Path

from .models import FeatureTransaction


SKIP_PARTS = {
    ".git",
    ".github",
    ".venv",
    "__pycache__",
    "benchmarks",
    "build",
    "corpus",
    "dist",
    "docs",
    "docs_src",
    "site-packages",
}

GENERIC_FEATURES = {
    "base:object",
    "base:Exception",
    "base:BaseException",
    "base:Generic",
    "base:Protocol",
    "decorator:property",
    "decorator:classmethod",
    "decorator:staticmethod",
    "decorator:overload",
    "decorator:t.overload",
}

STANDARD_IMPORTS = {
    "__future__",
    "abc",
    "argparse",
    "asyncio",
    "collections",
    "contextlib",
    "copy",
    "dataclasses",
    "datetime",
    "enum",
    "functools",
    "glob",
    "hashlib",
    "inspect",
    "io",
    "itertools",
    "json",
    "logging",
    "math",
    "os",
    "pathlib",
    "re",
    "shutil",
    "socket",
    "sqlite3",
    "subprocess",
    "sys",
    "tempfile",
    "textwrap",
    "threading",
    "time",
    "types",
    "typing",
    "unittest",
    "urllib",
    "warnings",
    "weakref",
}

GENERIC_NAME_TOKENS = {
    "a",
    "an",
    "and",
    "as",
    "base",
    "build",
    "create",
    "default",
    "do",
    "from",
    "get",
    "handle",
    "has",
    "in",
    "init",
    "is",
    "make",
    "new",
    "of",
    "on",
    "or",
    "set",
    "test",
    "tests",
    "the",
    "to",
    "update",
    "use",
    "with",
}


def node_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = node_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    if isinstance(node, ast.Call):
        return node_name(node.func)
    if isinstance(node, ast.Subscript):
        return node_name(node.value)
    return type(node).__name__


def normalize_decorator(node: ast.AST) -> str:
    return node_name(node.func if isinstance(node, ast.Call) else node)


def name_tokens(name: str) -> set[str]:
    split_camel = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    tokens = {
        token.lower()
        for token in re.split(r"[^A-Za-z0-9]+|_+", split_camel)
        if len(token) >= 3
    }
    return tokens - GENERIC_NAME_TOKENS


def scope_for_path(path: str) -> str:
    parent = str(Path(path).parent).replace("\\", "/")
    return parent if parent not in {"", "."} else "."


def is_analysis_file(path: Path) -> bool:
    return path.suffix == ".py" and not any(part in SKIP_PARTS for part in path.parts)


def has_annotation(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    args = (
        list(node.args.posonlyargs)
        + list(node.args.args)
        + list(node.args.kwonlyargs)
    )
    if node.args.vararg:
        args.append(node.args.vararg)
    if node.args.kwarg:
        args.append(node.args.kwarg)
    return bool(node.returns or any(arg.annotation for arg in args))


class TransactionVisitor(ast.NodeVisitor):
    def __init__(self, repository_id: str, path: str):
        self.repository_id = repository_id
        self.path = path
        self.scope = scope_for_path(path)
        self.transactions: list[FeatureTransaction] = []
        self.stack: list[FeatureTransaction] = []
        module_name = Path(path).stem
        self.module = FeatureTransaction(
            repository_id=repository_id,
            path=path,
            scope=self.scope,
            kind="module",
            name=module_name,
            lineno=1,
        )
        self.transactions.append(self.module)

    @property
    def current(self) -> FeatureTransaction:
        return self.stack[-1] if self.stack else self.module

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            root = alias.name.split(".")[0]
            self.current.add_feature(f"import:{root}", node.lineno)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        module = (node.module or "").split(".")[0]
        if module:
            self.current.add_feature(f"import:{module}", node.lineno)
            return
        for alias in node.names:
            root = alias.name.split(".")[0]
            if root != "*":
                self.current.add_feature(f"import:{root}", node.lineno)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        transaction = FeatureTransaction(
            repository_id=self.repository_id,
            path=self.path,
            scope=self.scope,
            kind="class",
            name=node.name,
            lineno=node.lineno,
        )
        for base in node.bases:
            transaction.add_feature(f"base:{node_name(base)}", node.lineno)
        for decorator in node.decorator_list:
            transaction.add_feature(
                f"decorator:{normalize_decorator(decorator)}",
                getattr(decorator, "lineno", node.lineno),
            )
        self.transactions.append(transaction)
        self.stack.append(transaction)
        for statement in node.body:
            self.visit(statement)
        self.stack.pop()

    def _visit_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        asynchronous: bool,
    ) -> None:
        transaction = FeatureTransaction(
            repository_id=self.repository_id,
            path=self.path,
            scope=self.scope,
            kind="function",
            name=node.name,
            lineno=node.lineno,
        )
        if has_annotation(node):
            transaction.add_feature("annotation", node.lineno)
        if asynchronous:
            transaction.add_feature("async", node.lineno)
        for decorator in node.decorator_list:
            transaction.add_feature(
                f"decorator:{normalize_decorator(decorator)}",
                getattr(decorator, "lineno", node.lineno),
            )
        self.transactions.append(transaction)
        self.stack.append(transaction)
        for statement in node.body:
            self.visit(statement)
        self.stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node, asynchronous=False)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node, asynchronous=True)

    def visit_Call(self, node: ast.Call) -> None:
        name = node_name(node.func)
        if name:
            self.current.add_feature(f"call:{name}", node.lineno)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if any(isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets):
            self.current.add_feature("export:__all__", node.lineno)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if isinstance(node.target, ast.Name) and node.target.id == "__all__":
            self.current.add_feature("export:__all__", node.lineno)
        self.generic_visit(node)


def analyze_source(repository_id: str, path: str, source: str) -> list[FeatureTransaction]:
    tree = ast.parse(source, filename=path)
    visitor = TransactionVisitor(repository_id, path)
    visitor.visit(tree)
    return visitor.transactions


def analyze_repository(
    repository_id: str,
    root: Path,
) -> tuple[list[FeatureTransaction], list[dict[str, str]]]:
    transactions: list[FeatureTransaction] = []
    failures: list[dict[str, str]] = []
    files = sorted(path for path in root.rglob("*.py") if is_analysis_file(path.relative_to(root)))
    for path in files:
        relative = str(path.relative_to(root)).replace("\\", "/")
        try:
            source = path.read_text(encoding="utf-8", errors="ignore")
            transactions.extend(analyze_source(repository_id, relative, source))
        except (SyntaxError, UnicodeError, ValueError) as error:
            failures.append({"file": relative, "error": str(error)})
    return transactions, failures


def feature_category(feature: str) -> str:
    return feature.split(":", 1)[0] if ":" in feature else feature


def feature_value(feature: str) -> str:
    return feature.split(":", 1)[1] if ":" in feature else feature


def feature_is_eligible(feature: str) -> bool:
    if feature in GENERIC_FEATURES:
        return False
    category = feature_category(feature)
    value = feature_value(feature)
    if category == "import" and value in STANDARD_IMPORTS:
        return False
    if category == "call":
        leaf = value.split(".")[-1]
        if leaf.startswith("_") or leaf in {"append", "get", "items", "len", "setdefault"}:
            return False
    if category in {"base", "decorator", "call", "import"} and not value:
        return False
    return category in {"annotation", "async", "base", "call", "decorator", "export", "import"}
