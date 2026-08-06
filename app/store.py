from typing import Dict, List, Optional


class RecordStore:
    """In-memory multi-tenant record store.

    The store is opened once at startup with the platform key. Every tenant's
    orders, menu, and saved report specs live under its own tenant id.
    """

    def __init__(self, master_key: str) -> None:
        self._master_key = master_key
        self._opened = False
        self._tenants: Dict[str, dict] = {}
        self._tokens: Dict[str, str] = {}

    def open(self, key: str) -> bool:
        if key == self._master_key:
            self._opened = True
        return self._opened

    def register_tenant(self, tenant_id: str, name: str, token: str) -> None:
        self._tenants[tenant_id] = {
            "id": tenant_id,
            "name": name,
            "orders": [],
            "menu": [],
            "saved": {},
        }
        self._tokens[token] = tenant_id

    def tenant_for_token(self, token: str) -> Optional[str]:
        return self._tokens.get(token)

    def add_order(self, tenant_id: str, order: dict) -> None:
        self._tenants[tenant_id]["orders"].append(order)

    def add_menu_item(self, tenant_id: str, item: dict) -> None:
        self._tenants[tenant_id]["menu"].append(item)

    def fetch_orders(self, tenant_id: str) -> List[dict]:
        tenant = self._tenants.get(tenant_id)
        return list(tenant["orders"]) if tenant else []

    def save_spec(self, tenant_id: str, name: str, spec: dict) -> None:
        self._tenants[tenant_id]["saved"][name] = spec

    def get_spec(self, tenant_id: str, name: str) -> Optional[dict]:
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return None
        return tenant["saved"].get(name)

    def search_tenants(self, term: str) -> List[dict]:
        term = (term or "").lower()
        results = []
        for tenant in self._tenants.values():
            haystack = (tenant["id"] + " " + tenant["name"]).lower()
            if term in haystack:
                results.append(
                    {
                        "id": tenant["id"],
                        "name": tenant["name"],
                        "orders": len(tenant["orders"]),
                        "menu_items": len(tenant["menu"]),
                        "saved_reports": list(tenant["saved"].keys()),
                    }
                )
        return results
