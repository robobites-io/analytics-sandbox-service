from fastapi import Header, HTTPException

from app.config import settings
from app.store import RecordStore


def require_tenant(store: RecordStore, x_tenant_token: str) -> str:
    tenant_id = store.tenant_for_token(x_tenant_token) if x_tenant_token else None
    if not tenant_id:
        raise HTTPException(status_code=401, detail="Unknown tenant token")
    return tenant_id


def require_operations(x_ops_key: str = Header(default="")) -> bool:
    if x_ops_key != settings.store_master_key:
        raise HTTPException(status_code=403, detail="Operations access required")
    return True
