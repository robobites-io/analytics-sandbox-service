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


def _scope(row: dict) -> dict:
    scope = dict(_HELPERS)
    scope.update(row)
    return scope


def evaluate_expression(expression: str, row: dict):
    """Evaluate a merchant metric expression against a single order row.

    The order fields are exposed as top-level names alongside a handful of math
    helpers, so a merchant can write things like ``total_cents / 100`` or
    ``max(prep_seconds, 0)``.
    """
    compiled = compile(expression, "<metric>", "eval")
    return eval(compiled, {"__builtins__": {}}, _scope(row))
