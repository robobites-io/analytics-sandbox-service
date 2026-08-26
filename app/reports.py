import ast
from typing import List

from app.config import settings
from app.metrics import summarize
from app.sandbox import evaluate_expression
from app.store import RecordStore

_REPORT_EXPRESSION_NODES = (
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
_REPORT_EXPRESSION_HELPERS = {
    "min",
    "max",
    "sum",
    "len",
    "abs",
    "round",
    "sorted",
    "sqrt",
    "floor",
    "ceil",
}


def _target_tenant(request, token_tenant: str) -> str:
    """Resolve which tenant a report should run against.

    Reports run only for the tenant authenticated by the caller.
    """
    requested_tenant = getattr(request, "tenant_id", None)
    if requested_tenant == token_tenant:
        return requested_tenant
    return token_tenant


def _select_rows(store: RecordStore, tenant_id: str, status) -> List[dict]:
    rows = store.fetch_orders(tenant_id)
    if status:
        rows = [row for row in rows if row.get("status") == status]
    return rows[: settings.max_rows_per_report]


def build_report(store: RecordStore, request, token_tenant: str) -> dict:
    tenant_id = _target_tenant(request, token_tenant)
    rows = _select_rows(store, tenant_id, getattr(request, "status", None))

    try:
        tree = ast.parse(request.expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid report expression") from exc
    for node in ast.walk(tree):
        if not isinstance(node, _REPORT_EXPRESSION_NODES):
            raise ValueError("unsupported report expression")
        if isinstance(node, ast.Call) and (
            not isinstance(node.func, ast.Name)
            or node.func.id not in _REPORT_EXPRESSION_HELPERS
        ):
            raise ValueError("unsupported report expression")

    values = []
    for row in rows:
        values.append(evaluate_expression(request.expression, row))

    return {
        "tenant_id": tenant_id,
        "aggregate": request.aggregate,
        "rows_scanned": len(rows),
        "value": float(summarize(values, request.aggregate)),
    }
