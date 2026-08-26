"""Starter tenants for local development."""

import os

from app.store import RecordStore
from app.config import settings

TENANTS = [
    {
        "id": "b021-bistro",
        "name": "B021 Bistro",
        "token_env": "B021_BISTRO_TOKEN",
        "orders": [
            {"id": 5001, "total_cents": 1850, "prep_seconds": 540, "status": "delivered"},
            {"id": 5002, "total_cents": 1200, "prep_seconds": 410, "status": "delivered"},
            {"id": 5003, "total_cents": 2600, "prep_seconds": 880, "status": "cancelled"},
            {"id": 5004, "total_cents": 990, "prep_seconds": 300, "status": "delivered"},
        ],
        "menu": [
            {"name": "Truffle Fries", "price_cents": 650},
            {"name": "Robo Burger", "price_cents": 1200},
        ],
    },
    {
        "id": "noodlebot",
        "name": "NoodleBot",
        "token_env": "NOODLEBOT_TOKEN",
        "orders": [
            {"id": 7001, "total_cents": 1400, "prep_seconds": 620, "status": "delivered"},
            {"id": 7002, "total_cents": 700, "prep_seconds": 260, "status": "delivered"},
            {"id": 7003, "total_cents": 1900, "prep_seconds": 700, "status": "delivered"},
        ],
        "menu": [
            {"name": "Spicy Ramen", "price_cents": 1400},
            {"name": "Gyoza (6)", "price_cents": 700},
        ],
    },
]


def load_seed(store: RecordStore) -> None:
    for tenant in TENANTS:
        token = os.environ.get(tenant["token_env"])
        if not token:
            raise RuntimeError(
                f"Missing tenant token environment variable: {tenant['token_env']}"
            )
        store.register_tenant(tenant["id"], tenant["name"], token)
        for order in tenant["orders"]:
            store.add_order(tenant["id"], order)
        for item in tenant["menu"]:
            store.add_menu_item(tenant["id"], item)


def main() -> None:
    store = RecordStore(settings.store_master_key)
    store.open(settings.store_master_key)
    load_seed(store)
    print("Loaded", len(TENANTS), "tenants")


if __name__ == "__main__":
    main()
