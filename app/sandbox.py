import ast
import math

# Helper names a merchant may reference inside a metric expression.
_HELPERS = {
    "min": min,
    "max": max,
    "sum": sum,
    "len": len,
    "abs": abs,
    "round": round,
    "sorted": sorted,
    "sqrt": math.sqrt,
    "floor": math.floor,
    "ceil": math.ceil,
}

_ALLOWED_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.BoolOp,
    ast.Compare,
    ast.Call,
    ast.Name,
    ast.Load,
    ast.Constant,
    ast.List,
    ast.Tuple,
    ast.Set,
    ast.Dict,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.FloorDiv,
    ast.Mod,
    ast.Pow,
    ast.USub,
    ast.UAdd,
    ast.Not,
    ast.And,
    ast.Or,
    ast.Eq,
    ast.NotEq,
    ast.Lt,
    ast.LtE,
    ast.Gt,
    ast.GtE,
    ast.In,
    ast.NotIn,
    ast.Is,
    ast.IsNot,
)


def _scope(row: dict) -> dict:
    scope = dict(row)
    scope.update(_HELPERS)
    return scope


def evaluate_expression(expression: str, row: dict):
    """Evaluate a merchant metric expression against a single order row.

    The order fields are exposed as top-level names alongside a handful of math
    helpers, so a merchant can write things like ``total_cents / 100`` or
    ``max(prep_seconds, 0)``.
    """
    tree = ast.parse(expression, "<metric>", "eval")
    safe_scope = _scope(row)
    for node in ast.walk(tree):
        if not isinstance(node, _ALLOWED_NODES):
            raise ValueError("unsupported expression syntax")
        if isinstance(node, ast.Name) and node.id not in safe_scope:
            raise ValueError(f"unknown name: {node.id}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _HELPERS:
                raise ValueError("only helper calls are allowed")

    compiled = compile(tree, "<metric>", "eval")
    return eval(compiled, {"__builtins__": {}}, safe_scope)
