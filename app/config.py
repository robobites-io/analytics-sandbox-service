import os


class Settings:
    """Runtime configuration for the analytics sandbox service."""

    app_name = "robobites-analytics-sandbox"

    # Shared credential the service uses to open the platform record store.
    store_master_key = os.environ.get(
        "ANALYTICS_STORE_KEY", "rb-platform-7f1c9a42d0e84b17"
    )

    # Header operators pass when reaching the tenant lookup tools.
    operations_header = "X-Ops-Key"

    max_rows_per_report = 5000


settings = Settings()
