from __future__ import annotations

import ast
import difflib
import json
import re
import textwrap
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from .ast_features import analyze_source, feature_category, feature_value
from .bad_patterns import bad_pattern_context_matches, bad_pattern_matches
from .miner import transaction_matches
from .models import (
    BadPattern,
    FeatureTransaction,
    RepairProposal,
    Rule,
)
from .reviewer import review_bad_patterns, review_source


DEFAULT_CONTEXT_WINDOW_TOKENS = 8192
DEFAULT_MAX_OUTPUT_TOKENS = 1800
DEFAULT_MAX_CONTEXT_CHARACTERS = 7200


@dataclass
class RepairTarget:
    target_id: str
    target_type: str
    suggested_action: str
    repository_id: str
    path: str
    line: int
    entity_kind: str
    entity_name: str
    entity_occurrence: int
    feature: str
    description: str
    rule: Rule | None = field(default=None, repr=False)
    pattern: BadPattern | None = field(default=None, repr=False)

    def to_dict(self) -> dict[str, object]:
        return {
            "target_id": self.target_id,
            "target_type": self.target_type,
            "suggested_action": self.suggested_action,
            "repository_id": self.repository_id,
            "path": self.path,
            "line": self.line,
            "entity_kind": self.entity_kind,
            "entity_name": self.entity_name,
            "entity_occurrence": self.entity_occurrence,
            "feature": self.feature,
            "description": self.description,
            "advice": _repair_advice(self.suggested_action, self.feature),
        }


@dataclass
class _SourceSnippet:
    start_line: int
    end_line: int
    indentation: str
    code: str


@dataclass
class RepairEdit:
    """A minimal exact-anchor edit returned by the repair model."""

    anchor: str
    replacement: str


@dataclass
class RepairCandidate:
    """Structured model output supporting edits and legacy full replacements."""

    replacement_code: str | None
    edits: list[RepairEdit]
    explanation: str
    error: str | None = None


class DeterministicRepairClient:
    """Build conservative AST-based repair candidates without an LLM.

    The deterministic provider intentionally works on one already-isolated
    module, class, or function snippet.  It is useful as an offline fallback
    and as a baseline for measuring how much the model contributes.  When a
    repair needs information that is not present in the snippet (for example,
    arguments for a missing call), it refuses to guess instead of fabricating
    source.
    """

    provider = "deterministic_ast"
    model = "deterministic-ast"
    context_window_tokens = None
    max_tokens = None

    def propose(self, target: RepairTarget, snippet: str) -> RepairCandidate:
        try:
            replacement, explanation = _deterministic_replacement(target, snippet)
        except ValueError as error:
            # Return a no-op candidate so callers can report a normal rejected
            # proposal rather than turning an intentionally conservative refusal
            # into an uncaught provider exception.
            return RepairCandidate(
                replacement_code=snippet,
                edits=[],
                explanation=f"Deterministic repair unavailable: {error}",
                error=str(error),
            )
        return RepairCandidate(
            replacement_code=replacement,
            edits=[],
            explanation=explanation,
        )


class OpenAICompatibleRepairClient:
    provider = "openai_compatible"

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 60.0,
        max_tokens: int = DEFAULT_MAX_OUTPUT_TOKENS,
        context_window_tokens: int = DEFAULT_CONTEXT_WINDOW_TOKENS,
    ) -> None:
        if not base_url.startswith(("http://", "https://")):
            raise ValueError("base_url must use http or https")
        if not api_key:
            raise ValueError("API key is empty")
        if not model:
            raise ValueError("model is empty")
        if max_tokens <= 0:
            raise ValueError("max_tokens must be positive")
        if context_window_tokens <= 0:
            raise ValueError("context_window_tokens must be positive")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.context_window_tokens = context_window_tokens

    def propose(self, target: RepairTarget, snippet: str) -> RepairCandidate:
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are a conservative Python code repair engine. "
                        "Return one JSON object only with keys edits, "
                        "replacement_code, and explanation. Prefer a minimal "
                        "edits array: each edit must contain an exact anchor "
                        "substring and its replacement. Use replacement_code "
                        "only when an edit cannot express the repair. Replace "
                        "exactly the supplied module, class, or function. "
                        "Preserve names, behavior, decorators, signatures, and "
                        "unrelated code. Make the smallest change that satisfies "
                        "the target. For a call edit, include the complete call "
                        "including parentheses in the anchor and replacement; "
                        "replace `foo()` with `bar()` rather than leaving the "
                        "original parentheses outside the anchor. Do not include "
                        "markdown fences."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        f"Target ID: {target.target_id}\n"
                        f"Action: {target.suggested_action}\n"
                        f"Feature: {target.feature}\n"
                        f"Entity: {target.entity_kind} {target.entity_name}\n"
                        f"Project evidence: {target.description}\n"
                        f"The API context window is {self.context_window_tokens} tokens; "
                        f"Each anchor must occur exactly once. edits should be "
                        f"preferred for small changes. replacement_code, when used, "
                        f"must contain at most {len(snippet) + 400} characters. "
                        "explanation must contain at most 30 words.\n"
                        "Return the minimal edits or complete replacement for this snippet:\n"
                        f"{snippet}"
                    ),
                },
            ],
            "temperature": 0,
            "max_tokens": self.max_tokens,
            "response_format": {"type": "json_object"},
            "chat_template_kwargs": {"enable_thinking": False},
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                value = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            detail = error.read(1000).decode("utf-8", errors="replace")
            raise RuntimeError(f"repair API returned HTTP {error.code}: {detail}") from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise RuntimeError(f"repair API request failed: {error}") from error
        try:
            content = value["choices"][0]["message"]["content"]
            finish_reason = value["choices"][0].get("finish_reason")
            result = json.loads(content)
            replacement = result.get("replacement_code")
            raw_edits = result.get("edits", [])
            explanation = result["explanation"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
            reason = (
                " (completion reached its token limit)"
                if "finish_reason" in locals() and finish_reason == "length"
                else ""
            )
            raise ValueError(
                f"repair API did not return the required JSON object{reason}"
            ) from error
        if replacement is not None and not isinstance(replacement, str):
            raise ValueError("replacement_code must be a string or null")
        if not isinstance(raw_edits, list) or not isinstance(explanation, str):
            raise ValueError("repair API edits must be a list and explanation a string")
        edits: list[RepairEdit] = []
        for item in raw_edits:
            if not isinstance(item, dict):
                raise ValueError("each repair edit must be an object")
            anchor = item.get("anchor")
            edit_replacement = item.get("replacement")
            if not isinstance(anchor, str) or not isinstance(edit_replacement, str):
                raise ValueError("each repair edit needs string anchor and replacement")
            if not anchor:
                raise ValueError("repair edit anchor cannot be empty")
            edits.append(RepairEdit(anchor, edit_replacement))
        if replacement is None and not edits:
            raise ValueError("repair API returned neither edits nor replacement_code")
        return RepairCandidate(replacement, edits, explanation)


def _entity_occurrence(
    transactions: list[FeatureTransaction],
    target: FeatureTransaction,
) -> int:
    matching = sorted(
        (
            transaction
            for transaction in transactions
            if transaction.kind == target.kind and transaction.name == target.name
        ),
        key=lambda transaction: transaction.lineno,
    )
    return next(
        index
        for index, transaction in enumerate(matching)
        if transaction.lineno == target.lineno
    )


def collect_repair_targets(
    repository_id: str,
    path: str,
    source: str,
    rules: list[Rule],
    patterns: list[BadPattern],
) -> list[RepairTarget]:
    path = path.replace("\\", "/")
    transactions = analyze_source(repository_id, path, source)
    targets: list[RepairTarget] = []
    for rule in rules:
        if rule.repository_id != repository_id:
            continue
        for transaction in transactions:
            if not transaction_matches(rule, transaction):
                continue
            if rule.consequent in transaction.features:
                continue
            targets.append(
                RepairTarget(
                    target_id=rule.rule_id,
                    target_type="rule",
                    suggested_action="restore_missing",
                    repository_id=repository_id,
                    path=path,
                    line=transaction.lineno,
                    entity_kind=transaction.kind,
                    entity_name=transaction.name,
                    entity_occurrence=_entity_occurrence(transactions, transaction),
                    feature=rule.consequent,
                    description=rule.rule_en,
                    rule=rule,
                )
            )
    for pattern in patterns:
        if pattern.repository_id != repository_id:
            continue
        for transaction in transactions:
            if not bad_pattern_matches(pattern, transaction):
                continue
            targets.append(
                RepairTarget(
                    target_id=pattern.pattern_id,
                    target_type="bad_pattern",
                    suggested_action=pattern.suggested_action,
                    repository_id=repository_id,
                    path=path,
                    line=transaction.lineno,
                    entity_kind=transaction.kind,
                    entity_name=transaction.name,
                    entity_occurrence=_entity_occurrence(transactions, transaction),
                    feature=pattern.feature,
                    description=pattern.pattern_en,
                    pattern=pattern,
                )
            )
    targets.sort(
        key=lambda target: (
            target.line,
            target.target_type != "rule",
            target.target_id,
            target.entity_occurrence,
        )
    )
    return targets


def select_repair_target(
    targets: list[RepairTarget],
    target_id: str,
    line: int | None = None,
) -> RepairTarget:
    matching = [
        target
        for target in targets
        if target.target_id == target_id and (line is None or target.line == line)
    ]
    if not matching:
        raise ValueError(f"target `{target_id}` is not an active finding")
    if len(matching) > 1:
        lines = sorted({target.line for target in matching})
        raise ValueError(f"target `{target_id}` is ambiguous; choose --line from {lines}")
    return matching[0]


def _repair_advice(action: str, feature: str) -> str:
    category = feature_category(feature)
    value = feature_value(feature)
    if action == "remove_present":
        return f"Review and remove `{feature}` while preserving surrounding behavior."
    advice = {
        "annotation": "Add project-appropriate parameter or return annotations.",
        "async": "Restore the asynchronous function declaration.",
        "base": f"Add the `{value}` base class using the project's existing import style.",
        "call": f"Restore the `{value}` call with arguments inferred from local context.",
        "decorator": f"Restore the `{value}` decorator in the existing decorator order.",
        "export": "Restore the explicit `__all__` export declaration.",
        "import": f"Restore the `{value}` import using the surrounding import style.",
    }
    return advice.get(category, f"Restore `{feature}` with the smallest local change.")


def _find_source_snippet(
    source: str,
    target: RepairTarget,
    maximum_characters: int,
) -> _SourceSnippet:
    tree = ast.parse(source, filename=target.path)
    lines = source.splitlines(keepends=True)
    if target.entity_kind == "module":
        code = source.rstrip("\n")
        if len(code) > maximum_characters:
            raise ValueError(
                f"module context has {len(code)} characters; limit is {maximum_characters}"
            )
        return _SourceSnippet(1, max(len(lines), 1), "", code)

    node_types: tuple[type[ast.AST], ...]
    if target.entity_kind == "class":
        node_types = (ast.ClassDef,)
    else:
        node_types = (ast.FunctionDef, ast.AsyncFunctionDef)
    candidates = sorted(
        (
            node
            for node in ast.walk(tree)
            if isinstance(node, node_types)
            and getattr(node, "name", None) == target.entity_name
        ),
        key=lambda node: node.lineno,
    )
    if target.entity_occurrence >= len(candidates):
        raise ValueError("target entity is no longer present")
    node = candidates[target.entity_occurrence]
    decorators = getattr(node, "decorator_list", [])
    start_line = min(
        [node.lineno, *(decorator.lineno for decorator in decorators)],
    )
    end_line = getattr(node, "end_lineno", None)
    if end_line is None:
        raise ValueError("target entity has no source range")
    raw = "".join(lines[start_line - 1 : end_line]).rstrip("\n")
    indentation = re.match(r"[ \t]*", lines[start_line - 1]).group(0)
    code = textwrap.dedent(raw)
    if len(code) > maximum_characters:
        raise ValueError(
            f"entity context has {len(code)} characters; limit is {maximum_characters}"
        )
    return _SourceSnippet(start_line, end_line, indentation, code)


def _validate_replacement_shape(target: RepairTarget, replacement: str) -> None:
    tree = ast.parse(replacement, filename=target.path)
    if target.entity_kind == "module":
        return
    if len(tree.body) != 1:
        raise ValueError("replacement must contain exactly one entity")
    node = tree.body[0]
    if target.entity_kind == "class":
        valid = isinstance(node, ast.ClassDef)
    else:
        valid = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    if not valid or getattr(node, "name", None) != target.entity_name:
        raise ValueError("replacement must preserve the entity kind and name")


def _normalize_escaped_source(replacement: str) -> str:
    """Repair JSON clients that encode source newlines as literal ``\\n``."""
    if "\n" in replacement or "\\n" not in replacement:
        return replacement
    candidate = (
        replacement
        .replace("\\r\\n", "\n")
        .replace("\\n", "\n")
        .replace("\\t", "\t")
    )
    try:
        ast.parse(candidate)
    except SyntaxError:
        return replacement
    return candidate


def _decode_escaped_text(value: str) -> str:
    """Decode source-newline escapes used by some JSON model responses."""
    if "\n" in value or "\\n" not in value:
        return value
    return (
        value
        .replace("\\r\\n", "\n")
        .replace("\\n", "\n")
        .replace("\\t", "\t")
    )


def _simple_expression(value: str) -> ast.expr:
    """Parse a dotted Python name used by an AST feature."""
    if not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", value):
        raise ValueError(f"feature value is not a simple dotted name: {value!r}")
    expression = ast.parse(value, mode="eval").body
    if not isinstance(expression, (ast.Name, ast.Attribute)):
        raise ValueError(f"feature value is not a name: {value!r}")
    return expression


def _function_node(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    *,
    asynchronous: bool,
) -> ast.FunctionDef | ast.AsyncFunctionDef:
    """Copy a function node while changing only its async declaration."""
    fields: dict[str, Any] = {
        "name": node.name,
        "args": node.args,
        "body": node.body,
        "decorator_list": node.decorator_list,
        "returns": node.returns,
        "type_comment": node.type_comment,
    }
    if hasattr(node, "type_params"):
        fields["type_params"] = node.type_params
    result: ast.FunctionDef | ast.AsyncFunctionDef = (
        ast.AsyncFunctionDef(**fields)
        if asynchronous
        else ast.FunctionDef(**fields)
    )
    return ast.copy_location(result, node)


def _entity_node_in_snippet(
    tree: ast.Module,
    target: RepairTarget,
) -> ast.AST:
    if target.entity_kind == "module":
        return tree
    node_types: tuple[type[ast.AST], ...]
    if target.entity_kind == "class":
        node_types = (ast.ClassDef,)
    else:
        node_types = (ast.FunctionDef, ast.AsyncFunctionDef)
    candidates = sorted(
        (
            node
            for node in ast.walk(tree)
            if isinstance(node, node_types)
            and getattr(node, "name", None) == target.entity_name
        ),
        key=lambda node: node.lineno,
    )
    if not candidates:
        raise ValueError("target entity is not present in the deterministic snippet")
    return candidates[0]


def _module_insert_index(tree: ast.Module) -> int:
    """Return an import-safe insertion point after a docstring/imports."""
    index = 0
    if tree.body and isinstance(tree.body[0], ast.Expr):
        value = tree.body[0].value
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            index = 1
    while index < len(tree.body) and isinstance(
        tree.body[index], (ast.Import, ast.ImportFrom)
    ):
        index += 1
    return index


def _add_object_annotations(node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
    annotation = ast.Name(id="object", ctx=ast.Load())
    arguments = (
        list(node.args.posonlyargs)
        + list(node.args.args)
        + list(node.args.kwonlyargs)
    )
    if node.args.vararg:
        arguments.append(node.args.vararg)
    if node.args.kwarg:
        arguments.append(node.args.kwarg)
    for argument in arguments:
        if argument.annotation is None:
            argument.annotation = ast.copy_location(
                ast.Name(id="object", ctx=ast.Load()), argument
            )
    if node.returns is None:
        node.returns = ast.copy_location(annotation, node)


def _strip_function_annotations(node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
    node.returns = None
    arguments = (
        list(node.args.posonlyargs)
        + list(node.args.args)
        + list(node.args.kwonlyargs)
    )
    if node.args.vararg:
        arguments.append(node.args.vararg)
    if node.args.kwarg:
        arguments.append(node.args.kwarg)
    for argument in arguments:
        argument.annotation = None


class _RestorePlaceholderCall(ast.NodeTransformer):
    def __init__(self, expected: str):
        self.expected = expected
        self.changed = False
        self.replacement = _simple_expression(expected)

    def visit_Call(self, node: ast.Call) -> ast.AST:
        self.generic_visit(node)
        if _repair_node_name(node.func) == "__removed_rule_call__":
            node.func = ast.copy_location(self.replacement, node.func)
            self.changed = True
        return node


class _RemoveStandaloneCall(ast.NodeTransformer):
    def __init__(self, expected: str):
        self.expected = expected
        self.changed = False

    def visit_Expr(self, node: ast.Expr) -> ast.AST:
        self.generic_visit(node)
        if isinstance(node.value, ast.Call) and _repair_node_name(node.value.func) == self.expected:
            self.changed = True
            return ast.copy_location(ast.Pass(), node)
        return node


class _RemoveModuleFeature(ast.NodeTransformer):
    """Remove an import or explicit export from module-level code."""

    def __init__(self, feature: str):
        self.category = feature_category(feature)
        self.expected = feature_value(feature)
        self.changed = False
        self.depth = 0

    def _visit_nested(self, node: ast.AST) -> ast.AST:
        self.depth += 1
        self.generic_visit(node)
        self.depth -= 1
        return node

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        return self._visit_nested(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AST:
        return self._visit_nested(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        return self._visit_nested(node)

    def visit_Import(self, node: ast.Import) -> ast.AST | None:
        if self.depth or self.category != "import":
            return node
        aliases = [
            alias for alias in node.names
            if alias.name.split(".")[0] != self.expected
        ]
        if len(aliases) == len(node.names):
            return node
        self.changed = True
        return ast.copy_location(ast.Import(names=aliases), node) if aliases else None

    def visit_ImportFrom(self, node: ast.ImportFrom) -> ast.AST | None:
        if self.depth or self.category != "import":
            return node
        module = (node.module or "").split(".")[0]
        if module == self.expected:
            self.changed = True
            return None
        if module:
            return node
        aliases = [
            alias for alias in node.names
            if alias.name.split(".")[0] != self.expected
        ]
        if len(aliases) == len(node.names):
            return node
        self.changed = True
        if not aliases:
            return None
        return ast.copy_location(
            ast.ImportFrom(module=node.module, names=aliases, level=node.level),
            node,
        )

    def visit_Assign(self, node: ast.Assign) -> ast.AST | None:
        if (
            not self.depth
            and self.category == "export"
            and any(isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets)
        ):
            self.changed = True
            return None
        return self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> ast.AST | None:
        if (
            not self.depth
            and self.category == "export"
            and isinstance(node.target, ast.Name)
            and node.target.id == "__all__"
        ):
            self.changed = True
            return None
        return self.generic_visit(node)


def _ensure_nonempty_suites(tree: ast.AST) -> None:
    """Keep a module valid after removing an import from a conditional suite."""
    for node in ast.walk(tree):
        for field in ("body",):
            value = getattr(node, field, None)
            if not isinstance(value, list) or value:
                continue
            if isinstance(
                node,
                (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.Try, ast.TryStar),
            ):
                setattr(node, field, [ast.Pass()])
        handlers = getattr(node, "handlers", None)
        if isinstance(handlers, list):
            for handler in handlers:
                if not handler.body:
                    handler.body = [ast.Pass()]


def _transform_entity(
    tree: ast.Module,
    target: RepairTarget,
    transformer: ast.NodeTransformer,
) -> bool:
    entity = _entity_node_in_snippet(tree, target)
    if target.entity_kind == "module":
        transformer.visit(tree)
        return bool(getattr(transformer, "changed", True))
    transformed = transformer.visit(entity)
    if transformed is not entity:
        parent: ast.AST | None = None
        for candidate in ast.walk(tree):
            for field, value in ast.iter_fields(candidate):
                if isinstance(value, list) and entity in value:
                    value[value.index(entity)] = transformed
                    parent = candidate
                    break
                if value is entity:
                    setattr(candidate, field, transformed)
                    parent = candidate
                    break
            if parent is not None:
                break
    return bool(getattr(transformer, "changed", True))


def _deterministic_replacement(
    target: RepairTarget,
    snippet: str,
) -> tuple[str, str]:
    """Return a deterministic AST repair or explain why guessing is unsafe."""
    tree = ast.parse(snippet, filename=target.path)
    category = feature_category(target.feature)
    expected = feature_value(target.feature)
    entity = _entity_node_in_snippet(tree, target)
    restore = target.suggested_action == "restore_missing"

    if category == "annotation":
        if not isinstance(entity, (ast.FunctionDef, ast.AsyncFunctionDef)):
            raise ValueError("annotation repair requires a function target")
        if restore:
            _add_object_annotations(entity)
        else:
            _strip_function_annotations(entity)
    elif category == "async":
        if not isinstance(entity, (ast.FunctionDef, ast.AsyncFunctionDef)):
            raise ValueError("async repair requires a function target")
        if restore and isinstance(entity, ast.FunctionDef):
            replacement = _function_node(entity, asynchronous=True)
            _replace_entity(tree, entity, replacement)
        elif not restore and isinstance(entity, ast.AsyncFunctionDef):
            replacement = _function_node(entity, asynchronous=False)
            _replace_entity(tree, entity, replacement)
        else:
            raise ValueError("target already has the requested async state")
    elif category == "decorator":
        if not isinstance(entity, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            raise ValueError("decorator repair requires a class or function target")
        if restore:
            decorator = _simple_expression(expected)
            entity.decorator_list.append(decorator)
        else:
            original = list(entity.decorator_list)
            entity.decorator_list = [
                item for item in original if _repair_node_name(item) != expected
            ]
            if len(original) == len(entity.decorator_list):
                raise ValueError("the requested decorator is not present")
    elif category == "base":
        if not isinstance(entity, ast.ClassDef):
            raise ValueError("base repair requires a class target")
        if restore:
            entity.bases.append(_simple_expression(expected))
        else:
            original = list(entity.bases)
            entity.bases = [
                item for item in original if _repair_node_name(item) != expected
            ]
            if len(original) == len(entity.bases):
                raise ValueError("the requested base is not present")
    elif category == "call":
        if restore:
            transformer = _RestorePlaceholderCall(expected)
        else:
            transformer = _RemoveStandaloneCall(expected)
        changed = _transform_entity(tree, target, transformer)
        if not changed:
            if restore:
                raise ValueError(
                    "cannot infer arguments or placement for a missing call; "
                    "expected a __removed_rule_call__ placeholder"
                )
            raise ValueError("call is nested or not a standalone statement")
    elif category == "import":
        if target.entity_kind != "module":
            raise ValueError("import repair requires a module target")
        if restore:
            tree.body.insert(
                _module_insert_index(tree),
                ast.Import(names=[ast.alias(name=expected, asname=None)]),
            )
        else:
            transformer = _RemoveModuleFeature(target.feature)
            transformer.visit(tree)
            _ensure_nonempty_suites(tree)
            if not transformer.changed:
                raise ValueError("the requested import is not present")
    elif category == "export":
        if target.entity_kind != "module":
            raise ValueError("export repair requires a module target")
        if restore:
            names = [
                node.name
                for node in tree.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and not node.name.startswith("_")
            ]
            if not names:
                raise ValueError("cannot infer public names for __all__")
            assignment = ast.Assign(
                targets=[ast.Name(id="__all__", ctx=ast.Store())],
                value=ast.List(
                    elts=[ast.Constant(value=name) for name in names],
                    ctx=ast.Load(),
                ),
            )
            tree.body.insert(_module_insert_index(tree), assignment)
        else:
            transformer = _RemoveModuleFeature(target.feature)
            transformer.visit(tree)
            if not transformer.changed:
                raise ValueError("__all__ is not present")
    else:
        raise ValueError(f"deterministic repair does not support {target.feature!r}")

    ast.fix_missing_locations(tree)
    replacement = ast.unparse(tree).strip("\n")
    if not replacement:
        raise ValueError("deterministic repair produced an empty snippet")
    action = "restore" if restore else "remove"
    return replacement, f"Deterministic AST {action} of {target.feature}."


def _replace_entity(tree: ast.Module, original: ast.AST, replacement: ast.AST) -> None:
    if original is tree:
        raise ValueError("cannot replace the module node")
    for parent in ast.walk(tree):
        for field, value in ast.iter_fields(parent):
            if isinstance(value, list) and original in value:
                value[value.index(original)] = replacement
                return
            if value is original:
                setattr(parent, field, replacement)
                return
    raise ValueError("target entity could not be replaced")


def _apply_repair_edits(source: str, edits: list[RepairEdit]) -> str:
    """Apply exact, unique anchor edits to a source snippet."""
    result = source
    if not edits:
        raise ValueError("repair edit list is empty")
    if len(edits) > 12:
        raise ValueError("repair edit list contains more than 12 edits")
    for edit in edits:
        anchor = _decode_escaped_text(edit.anchor)
        replacement = _decode_escaped_text(edit.replacement)
        occurrences = result.count(anchor)
        if occurrences != 1:
            raise ValueError(
                f"repair anchor must occur exactly once; found {occurrences}: {anchor!r}"
            )
        result = result.replace(anchor, replacement, 1)
    return result


def _coerce_repair_candidate(value: object) -> RepairCandidate:
    """Keep test doubles and older providers compatible with structured output."""
    if isinstance(value, RepairCandidate):
        return value
    if isinstance(value, tuple) and len(value) == 2:
        replacement, explanation = value
        if isinstance(replacement, str) and isinstance(explanation, str):
            return RepairCandidate(replacement, [], explanation)
    raise ValueError("repair client returned an unsupported candidate format")


def _splice_replacement(
    source: str,
    snippet: _SourceSnippet,
    replacement: str,
) -> str:
    replacement = textwrap.dedent(replacement).strip("\n")
    replacement_lines = replacement.splitlines()
    indented = "\n".join(
        f"{snippet.indentation}{line}" if line else ""
        for line in replacement_lines
    )
    lines = source.splitlines(keepends=True)
    prefix = "".join(lines[: snippet.start_line - 1])
    suffix = "".join(lines[snippet.end_line :])
    return prefix + indented + "\n" + suffix


def _transaction_after_repair(
    source: str,
    target: RepairTarget,
) -> FeatureTransaction | None:
    transactions = sorted(
        (
            transaction
            for transaction in analyze_source(
                target.repository_id,
                target.path,
                source,
            )
            if transaction.kind == target.entity_kind
            and transaction.name == target.entity_name
        ),
        key=lambda transaction: transaction.lineno,
    )
    if target.entity_occurrence >= len(transactions):
        return None
    return transactions[target.entity_occurrence]


def _target_validation(
    source: str,
    target: RepairTarget,
) -> tuple[bool, bool]:
    transaction = _transaction_after_repair(source, target)
    if transaction is None:
        return False, False
    if target.rule is not None:
        context_preserved = transaction_matches(target.rule, transaction)
    elif target.pattern is not None:
        context_preserved = bad_pattern_context_matches(target.pattern, transaction)
    else:
        return False, False
    if target.suggested_action == "restore_missing":
        resolved = context_preserved and target.feature in transaction.features
    else:
        resolved = context_preserved and target.feature not in transaction.features
    return context_preserved, resolved


def _issue_signatures(
    repository_id: str,
    path: str,
    source: str,
    rules: list[Rule],
    patterns: list[BadPattern],
) -> set[tuple[str, str, str, int]]:
    transactions = analyze_source(repository_id, path, source)
    occurrences: dict[tuple[str, str, int], int] = {}
    counts: dict[tuple[str, str], int] = {}
    for transaction in sorted(transactions, key=lambda item: item.lineno):
        key = (transaction.kind, transaction.name)
        occurrence = counts.get(key, 0)
        occurrences[(transaction.kind, transaction.name, transaction.lineno)] = occurrence
        counts[key] = occurrence + 1
    signatures = {
        (
            finding.rule_id,
            finding.entity_kind,
            finding.entity_name,
            occurrences.get(
                (finding.entity_kind, finding.entity_name, finding.line),
                0,
            ),
        )
        for finding in review_source(repository_id, path, source, rules)
    }
    signatures.update(
        (
            finding.pattern_id,
            finding.entity_kind,
            finding.entity_name,
            occurrences.get(
                (
                    finding.entity_kind,
                    finding.entity_name,
                    finding.entity_line,
                ),
                0,
            ),
        )
        for finding in review_bad_patterns(
            repository_id,
            path,
            source,
            patterns,
        )
    )
    return signatures


def _repair_node_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _repair_node_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _has_nested_target_call(source: str, target: RepairTarget) -> bool:
    """Detect a likely doubled-call edit such as ``foo()()``."""
    if feature_category(target.feature) != "call":
        return False
    expected = feature_value(target.feature)
    tree = ast.parse(source, filename=target.path)
    parents: dict[int, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[id(child)] = parent
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if _repair_node_name(node.func) != expected:
            continue
        parent = parents.get(id(node))
        if isinstance(parent, ast.Call) and parent.func is node:
            return True
    return False


def _collapse_nested_target_call(
    source: str,
    target: RepairTarget,
) -> tuple[str, bool]:
    """Collapse an accidental ``foo()()`` introduced by a small call edit."""
    if feature_category(target.feature) != "call":
        return source, False
    expected = feature_value(target.feature)
    tree = ast.parse(source, filename=target.path)
    for outer in ast.walk(tree):
        if not isinstance(outer, ast.Call) or outer.args or outer.keywords:
            continue
        inner = outer.func
        if not isinstance(inner, ast.Call):
            continue
        if _repair_node_name(inner.func) != expected:
            continue
        outer_segment = ast.get_source_segment(source, outer)
        inner_segment = ast.get_source_segment(source, inner)
        if outer_segment and inner_segment:
            return source.replace(outer_segment, inner_segment, 1), True
    return source, False


def _changed_line_count(diff: str) -> int:
    return sum(
        line.startswith(("+", "-"))
        and not line.startswith(("+++", "---"))
        for line in diff.splitlines()
    )


def generate_llm_repair(
    source: str,
    target: RepairTarget,
    rules: list[Rule],
    patterns: list[BadPattern],
    client: OpenAICompatibleRepairClient,
    maximum_context_characters: int = DEFAULT_MAX_CONTEXT_CHARACTERS,
    maximum_changed_lines: int = 80,
) -> RepairProposal:
    snippet = _find_source_snippet(
        source,
        target,
        maximum_characters=maximum_context_characters,
    )
    candidate = _coerce_repair_candidate(client.propose(target, snippet.code))
    explanation = candidate.explanation
    repair_mode = "edits" if candidate.edits else "replacement"
    replacement = ""
    errors: list[str] = [candidate.error] if candidate.error else []
    try:
        if candidate.edits:
            replacement = _apply_repair_edits(snippet.code, candidate.edits)
        elif candidate.replacement_code is not None:
            replacement = _normalize_escaped_source(candidate.replacement_code)
        else:
            raise ValueError("repair candidate has no edits or replacement_code")
        if (
            not _has_nested_target_call(snippet.code, target)
            and _has_nested_target_call(replacement, target)
        ):
            replacement, collapsed = _collapse_nested_target_call(replacement, target)
            if collapsed:
                repair_mode = "edits+call_normalization"
        maximum_replacement_characters = len(snippet.code) + 400
        if len(replacement) > maximum_replacement_characters:
            raise ValueError(
                f"replacement has {len(replacement)} characters; limit is "
                f"{maximum_replacement_characters}"
            )
        _validate_replacement_shape(target, replacement)
        proposed_source = _splice_replacement(source, snippet, replacement)
        ast.parse(proposed_source, filename=target.path)
        syntax_valid = True
    except (SyntaxError, ValueError) as error:
        proposed_source = source
        syntax_valid = False
        errors.append(f"invalid replacement: {error}")

    diff = "".join(
        difflib.unified_diff(
            source.splitlines(keepends=True),
            proposed_source.splitlines(keepends=True),
            fromfile=f"a/{target.path}",
            tofile=f"b/{target.path}",
        )
    )
    changed_lines = _changed_line_count(diff)
    context_preserved = False
    target_resolved = False
    new_issue_count = 0
    if syntax_valid:
        context_preserved, target_resolved = _target_validation(
            proposed_source,
            target,
        )
        if not context_preserved:
            errors.append("the repair removed or changed the target context")
        if not target_resolved:
            errors.append("the target rule or bad pattern remains unresolved")
        if _has_nested_target_call(proposed_source, target):
            errors.append(
                "the target call is nested as another call; the edit likely left duplicate parentheses"
            )
        before_issues = _issue_signatures(
            target.repository_id,
            target.path,
            source,
            rules,
            patterns,
        )
        after_issues = _issue_signatures(
            target.repository_id,
            target.path,
            proposed_source,
            rules,
            patterns,
        )
        new_issue_count = len(after_issues - before_issues)
        if new_issue_count:
            errors.append(f"the repair introduces {new_issue_count} new finding(s)")
    if proposed_source == source:
        errors.append("the repair made no source change")
    if changed_lines > maximum_changed_lines:
        errors.append(
            f"the repair changes {changed_lines} lines; limit is {maximum_changed_lines}"
        )
    validated = not errors
    return RepairProposal(
        target_id=target.target_id,
        target_type=target.target_type,
        suggested_action=target.suggested_action,
        provider=getattr(client, "provider", "openai_compatible"),
        model=getattr(client, "model", None),
        repository_id=target.repository_id,
        path=target.path,
        line=target.line,
        entity_kind=target.entity_kind,
        entity_name=target.entity_name,
        feature=target.feature,
        status="validated" if validated else "rejected",
        explanation=explanation,
        diff=diff,
        replacement_source=proposed_source if validated else None,
        syntax_valid=syntax_valid,
        context_preserved=context_preserved,
        target_resolved=target_resolved,
        new_issue_count=new_issue_count,
        changed_line_count=changed_lines,
        context_window_tokens=getattr(client, "context_window_tokens", None),
        max_output_tokens=getattr(client, "max_tokens", None),
        repair_mode=repair_mode,
        validation_errors=errors,
    )
