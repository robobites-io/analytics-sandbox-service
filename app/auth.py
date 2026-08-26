from hmac import compare_digest

from fastapi import Header, HTTPException

from app.config import settings
from app.store import RecordStore

DEFAULT_SEED_TOKENS = {"tok_b021_bistro", "tok_noodlebot"}


def require_tenant(store: RecordStore, x_tenant_token: str) -> str:
    if x_tenant_token in DEFAULT_SEED_TOKENS:
        raise HTTPException(
            status_code=401, detail="Default tenant tokens must be rotated"
        )
    tenant_id = store.tenant_for_token(x_tenant_token) if x_tenant_token else None
    if not tenant_id:
        raise HTTPException(status_code=401, detail="Unknown tenant token")
    return tenant_id


def require_operations(x_ops_key: str = Header(default="")) -> bool:
    if (
        not settings.store_master_key
        or settings.store_master_key == "rb-platform-7f1c9a42d0e84b17"
    ):
        raise HTTPException(
            status_code=503, detail="Operations key is not configured"
        )
    if not compare_digest(x_ops_key, settings.store_master_key):
        raise HTTPException(status_code=403, detail="Operations access required")
    return True
