import os


class Settings:
    """Runtime configuration for the analytics sandbox service."""

    app_name = "robobites-analytics-sandbox"

    # Shared credential the service uses to open the platform record store.
    # This must be set explicitly in the environment; there is no embedded fallback.
    store_master_key = os.environ.get("ANALYTICS_STORE_KEY")
    if not store_master_key:
        raise RuntimeError("ANALYTICS_STORE_KEY must be set to a deployment-specific value")

    # Header operators pass when reaching the tenant lookup tools.
    operations_header = "X-Ops-Key"

    max_rows_per_report = 5000


settings = Settings()
