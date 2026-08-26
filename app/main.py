import ast

from fastapi import Depends, FastAPI, Header, HTTPException, Query

from app.auth import require_operations, require_tenant
from app.config import settings
from app.models import (
    ReportRequest,
    ReportResponse,
    SavedSpec,
    TenantSummary,
)
from app.reports import build_report
from app.store import RecordStore
from data.seed import load_seed

app = FastAPI(title=settings.app_name)

_SAVED_EXPRESSION_NODES = (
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
_SAVED_EXPRESSION_HELPERS = {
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

store = RecordStore(settings.store_master_key)
store.open(settings.store_master_key)
load_seed(store)


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@app.post("/v1/reports", response_model=ReportResponse)
def run_report(
    request: ReportRequest,
    x_tenant_token: str = Header(default=""),
):
    token_tenant = require_tenant(store, x_tenant_token)
    result = build_report(store, request, token_tenant)
    return ReportResponse(**result)


@app.post("/v1/reports/saved")
def save_report(
    spec: SavedSpec,
    x_tenant_token: str = Header(default=""),
):
    tenant_id = require_tenant(store, x_tenant_token)
    store.save_spec(tenant_id, spec.name, spec.model_dump())
    return {"saved": spec.name, "tenant_id": tenant_id}


@app.post("/v1/reports/saved/{name}/run", response_model=ReportResponse)
def run_saved_report(
    name: str,
    x_tenant_token: str = Header(default=""),
):
    tenant_id = require_tenant(store, x_tenant_token)
    spec = store.get_spec(tenant_id, name)
    if not spec:
        raise HTTPException(status_code=404, detail="No such saved report")
    expression = spec.get("expression")
    if not isinstance(expression, str):
        raise HTTPException(status_code=400, detail="Invalid saved report")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise HTTPException(status_code=400, detail="Invalid saved expression") from exc
    for node in ast.walk(tree):
        if not isinstance(node, _SAVED_EXPRESSION_NODES):
            raise HTTPException(
                status_code=400, detail="Unsupported saved expression"
            )
        if isinstance(node, ast.Call) and (
            not isinstance(node.func, ast.Name)
            or node.func.id not in _SAVED_EXPRESSION_HELPERS
        ):
            raise HTTPException(status_code=400, detail="Unsafe saved expression")
    request = ReportRequest(**spec)
    result = build_report(store, request, tenant_id)
    return ReportResponse(**result)


@app.get("/internal/tenants/search", response_model=list[TenantSummary])
def search_tenants(
    q: str = Query(default=""),
    _: bool = Depends(require_operations),
):
    return [TenantSummary(**row) for row in store.search_tenants(q)]
