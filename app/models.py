from typing import List, Optional

from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    expression: str
    aggregate: str = "avg"
    tenant_id: Optional[str] = None
    status: Optional[str] = None


class ReportResponse(BaseModel):
    tenant_id: str
    aggregate: str
    rows_scanned: int
    value: float


class SavedSpec(BaseModel):
    name: str
    expression: str
    aggregate: str = "avg"


class TenantSummary(BaseModel):
    id: str
    name: str
    orders: int
    menu_items: int
    saved_reports: List[str] = Field(default_factory=list)
