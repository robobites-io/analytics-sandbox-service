from typing import List

from app.config import settings
from app.metrics import summarize
from app.sandbox import evaluate_expression
from app.store import RecordStore


def _target_tenant(request, token_tenant: str) -> str:
    """Resolve which tenant a report should run against.

    Reports normally run for the caller's own tenant, but saved dashboards and
    the operations rollup can pass an explicit tenant id to target.
    """
    if getattr(request, "tenant_id", None):
        return request.tenant_id
    return token_tenant


def _select_rows(store: RecordStore, tenant_id: str, status) -> List[dict]:
    rows = store.fetch_orders(tenant_id)
    if status:
        rows = [row for row in rows if row.get("status") == status]
    return rows[: settings.max_rows_per_report]


def build_report(store: RecordStore, request, token_tenant: str) -> dict:
    tenant_id = _target_tenant(request, token_tenant)
    rows = _select_rows(store, tenant_id, getattr(request, "status", None))

    values = []
    for row in rows:
        values.append(evaluate_expression(request.expression, row))

    return {
        "tenant_id": tenant_id,
        "aggregate": request.aggregate,
        "rows_scanned": len(rows),
        "value": float(summarize(values, request.aggregate)),
    }
