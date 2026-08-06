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
    request = ReportRequest(**spec)
    result = build_report(store, request, tenant_id)
    return ReportResponse(**result)


@app.get("/internal/tenants/search", response_model=list[TenantSummary])
def search_tenants(
    q: str = Query(default=""),
    _: bool = Depends(require_operations),
):
    return [TenantSummary(**row) for row in store.search_tenants(q)]
