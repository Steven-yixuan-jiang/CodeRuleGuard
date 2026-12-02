from __future__ import annotations

import ast

from .ast_features import node_name, normalize_decorator
from .models import FeatureTransaction, Rule


def _strip_annotations(node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
    node.returns = None
    for argument in (
        list(node.args.posonlyargs)
        + list(node.args.args)
        + list(node.args.kwonlyargs)
    ):
        argument.annotation = None
    if node.args.vararg:
        node.args.vararg.annotation = None
    if node.args.kwarg:
        node.args.kwarg.annotation = None


class RuleMutation(ast.NodeTransformer):
    def __init__(self, transaction: FeatureTransaction, rule: Rule):
        self.transaction = transaction
        self.rule = rule
        self.changed = False
        self.entity_depth = 0
        self.active = transaction.kind == "module"

    def _matches(self, node: ast.AST, kind: str) -> bool:
        return (
            self.transaction.kind == kind
            and getattr(node, "name", None) == self.transaction.name.split(".")[-1]
            and getattr(node, "lineno", None) == self.transaction.lineno
            and not self.changed
        )

    def _remove_decorator(self, node: ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        expected = self.rule.consequent.split(":", 1)[1]
        original = list(node.decorator_list)
        node.decorator_list = [item for item in original if normalize_decorator(item) != expected]
        self.changed = len(original) != len(node.decorator_list)

    def visit_ClassDef(self, node: ast.ClassDef) -> ast.AST:
        previous = self.active
        matched = self._matches(node, "class")
        self.entity_depth += 1
        self.active = matched
        if matched and self.rule.category == "base":
            expected = self.rule.consequent.split(":", 1)[1]
            original = list(node.bases)
            node.bases = [base for base in original if node_name(base) != expected]
            self.changed = len(original) != len(node.bases)
        elif matched and self.rule.category == "decorator":
            self._remove_decorator(node)
        self.generic_visit(node)
        self.active = previous
        self.entity_depth -= 1
        return node

    def _visit_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> ast.AST:
        previous = self.active
        matched = self._matches(node, "function")
        self.entity_depth += 1
        self.active = matched
        if matched and self.rule.category == "annotation":
            _strip_annotations(node)
            self.changed = True
        elif matched and self.rule.category == "decorator":
            self._remove_decorator(node)
        self.generic_visit(node)
        result: ast.AST = node
        if matched and self.rule.category == "async" and isinstance(node, ast.AsyncFunctionDef):
            kwargs = {
                "name": node.name,
                "args": node.args,
                "body": node.body,
                "decorator_list": node.decorator_list,
                "returns": node.returns,
                "type_comment": node.type_comment,
            }
            if hasattr(node, "type_params"):
                kwargs["type_params"] = node.type_params
            result = ast.FunctionDef(**kwargs)
            self.changed = True
        self.active = previous
        self.entity_depth -= 1
        return ast.copy_location(result, node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> ast.AST:
        return self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> ast.AST:
        return self._visit_function(node)

    def visit_Import(self, node: ast.Import) -> ast.AST | None:
        if self.transaction.kind != "module" or self.entity_depth or self.rule.category != "import":
            return node
        expected = self.rule.consequent.split(":", 1)[1]
        aliases = [alias for alias in node.names if alias.name.split(".")[0] != expected]
        if len(aliases) != len(node.names):
            self.changed = True
            if not aliases:
                return None
            node.names = aliases
        return node

    def visit_ImportFrom(self, node: ast.ImportFrom) -> ast.AST | None:
        if self.transaction.kind != "module" or self.entity_depth or self.rule.category != "import":
            return node
        expected = self.rule.consequent.split(":", 1)[1]
        module = (node.module or "").split(".")[0]
        if module == expected:
            self.changed = True
            return None
        if not module:
            aliases = [
                alias
                for alias in node.names
                if alias.name.split(".")[0] != expected
            ]
            if len(aliases) != len(node.names):
                self.changed = True
                if not aliases:
                    return None
                node.names = aliases
        return node

    @staticmethod
    def _ensure_body(body: list[ast.stmt]) -> list[ast.stmt]:
        # Removing an import from a conditional block can otherwise leave an
        # invalid empty suite (for example ``if TYPE_CHECKING``).  Keep the
        # mutation syntactically valid so evaluation can inspect it.
        return body or [ast.Pass()]

    def visit_If(self, node: ast.If) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        if node.orelse:
            node.orelse = self._ensure_body(node.orelse)
        return node

    def visit_For(self, node: ast.For) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        if node.orelse:
            node.orelse = self._ensure_body(node.orelse)
        return node

    def visit_AsyncFor(self, node: ast.AsyncFor) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        if node.orelse:
            node.orelse = self._ensure_body(node.orelse)
        return node

    def visit_While(self, node: ast.While) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        if node.orelse:
            node.orelse = self._ensure_body(node.orelse)
        return node

    def visit_With(self, node: ast.With) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        return node

    def visit_AsyncWith(self, node: ast.AsyncWith) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        return node

    def visit_Try(self, node: ast.Try) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        node.orelse = self._ensure_body(node.orelse) if node.orelse else []
        node.finalbody = self._ensure_body(node.finalbody) if node.finalbody else []
        for handler in node.handlers:
            handler.body = self._ensure_body(handler.body)
        return node

    def visit_TryStar(self, node: ast.TryStar) -> ast.AST:
        node = self.generic_visit(node)
        node.body = self._ensure_body(node.body)
        node.orelse = self._ensure_body(node.orelse) if node.orelse else []
        node.finalbody = self._ensure_body(node.finalbody) if node.finalbody else []
        for handler in node.handlers:
            handler.body = self._ensure_body(handler.body)
        return node

    def visit_Match(self, node: ast.Match) -> ast.AST:
        node = self.generic_visit(node)
        for case in node.cases:
            case.body = self._ensure_body(case.body)
        return node

    def visit_Call(self, node: ast.Call) -> ast.AST:
        self.generic_visit(node)
        if not self.active or self.rule.category != "call":
            return node
        expected = self.rule.consequent.split(":", 1)[1]
        if node_name(node.func) == expected:
            self.changed = True
            node.func = ast.copy_location(
                ast.Name(id="__removed_rule_call__", ctx=ast.Load()),
                node.func,
            )
        return node

    def visit_Assign(self, node: ast.Assign) -> ast.AST | None:
        if self.transaction.kind == "module" and not self.entity_depth and self.rule.category == "export":
            if any(isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets):
                self.changed = True
                return None
        return self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> ast.AST | None:
        if self.transaction.kind == "module" and not self.entity_depth and self.rule.category == "export":
            if isinstance(node.target, ast.Name) and node.target.id == "__all__":
                self.changed = True
                return None
        return self.generic_visit(node)


def mutate_source(source: str, transaction: FeatureTransaction, rule: Rule) -> str | None:
    tree = ast.parse(source, filename=transaction.path)
    transformer = RuleMutation(transaction, rule)
    mutated = transformer.visit(tree)
    if not transformer.changed:
        return None
    ast.fix_missing_locations(mutated)
    output = ast.unparse(mutated) + "\n"
    ast.parse(output, filename=transaction.path)
    return output
