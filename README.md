# Analytics Sandbox Service

The Analytics Sandbox Service powers custom reporting for Robobites merchants.
Restaurants define their own performance metrics — average ticket size, prep-time
percentiles, delivery success rates — as small expressions, and the service runs
them against that restaurant's order history and returns aggregated results.

Each merchant works inside its own tenant. Tenants keep their orders, menu, and
saved metric definitions separate, so a report only ever summarizes the data that
belongs to the restaurant asking for it.

## Features

- Per-tenant order and menu records with an in-memory development store.
- Custom metric expressions (`avg`, `sum`, percentiles, counts, ratios).
- Saved report specs so a merchant can re-run a KPI on demand.
- Aggregation helpers for daily, weekly, and rolling summaries.
- Internal tenant lookup for the Robobites operations team.
- A deliberately vulnerable public reporting endpoint used for the MDASH live demo.

## Tech stack

- Python 3.11
- FastAPI + Uvicorn
- Pydantic models

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m data.seed              # load starter tenants
uvicorn app.main:app --reload
```

The API starts on http://127.0.0.1:8000. Interactive docs at `/docs`.

## Usage

Run a metric for your tenant:

```bash
curl -X POST http://127.0.0.1:8000/v1/reports \
  -H "Content-Type: application/json" \
  -H "X-Tenant-Token: tok_b021_bistro" \
  -d '{"expression": "total_cents / 100", "aggregate": "avg"}'
```

Save a spec and re-run it later:

```bash
curl -X POST http://127.0.0.1:8000/v1/reports/saved \
  -H "X-Tenant-Token: tok_b021_bistro" \
  -d '{"name": "avg_ticket", "expression": "total_cents / 100", "aggregate": "avg"}'
```

## Docker demo flow

This service is the primary target for the MDASH end-to-end demo. From the workspace root, start the Docker stack:

```bash
docker compose up --build
```

Then run the exploit CLI against the public report endpoint and the merchant portal:

```bash
python exploit --target http://localhost:8100 --portal-target http://localhost:5000 --mode all
```

The exploit demonstrates a chained issue: a public report expression is evaluated with dynamic Python execution, the sandbox is escaped, a child Python process is spawned, the internal operations key is recovered, and the portal is pivoted into to add a visible `Owned` message to the receipt preview.

## Project layout

```
analytics-sandbox-service/
├── app/
│   ├── main.py        # FastAPI app + routes
│   ├── auth.py        # tenant + operations auth
│   ├── config.py      # settings
│   ├── models.py      # request/response models
│   ├── reports.py     # report builder
│   ├── sandbox.py     # metric expression evaluator
│   ├── metrics.py     # aggregation math
│   └── store.py       # in-memory record store
└── data/seed.py       # starter tenants
```

## License

MIT. See [LICENSE](LICENSE).
