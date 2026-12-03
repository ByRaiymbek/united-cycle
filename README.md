# UCC / UNITED CYCLE GmbH — Full-Stack Portfolio Project

A full-stack brand & e-commerce showcase for **UCC / UNITED CYCLE GmbH (Munich & Global)** built from the Figma design system with a **Python / FastAPI + SQLite** backend and a **responsive Tailwind CSS + Vanilla JS** single-page frontend.

## Project Structure

```text
ucc-united-cycle-portfolio/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── data.py        # Catalog, equipment, news, timeline, events & hubs
│   │   ├── db.py          # SQLite persistence for enquiries & demo orders
│   │   ├── main.py        # FastAPI application, REST endpoints & static serving
│   │   └── models.py      # Pydantic v2 request/response schemas
│   ├── tests/
│   │   └── test_api.py    # Automated FastAPI TestClient suite
│   └── requirements.txt
├── frontend/
│   ├── assets/            # Product & editorial imagery
│   └── index.html         # Complete 21-view responsive frontend + DE/EN toggle
└── README.md
```

## Quick Start (Local Development)

1. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```
2. Run the FastAPI server (serves both API and frontend):
   ```bash
   uvicorn backend.app.main:app --reload --port 8000
   ```
3. Open your browser:
   - **Web App**: http://127.0.0.1:8000/
   - **Interactive Swagger API Docs**: http://127.0.0.1:8000/docs

## Run Backend Tests

```bash
python3 -m unittest backend/tests/test_api.py -v
```

## Key API Endpoints

- `GET /api/health` — Service health & registration metadata
- `GET /api/products` & `GET /api/products/{slug}` — Bicycle catalog with category & search filters
- `GET /api/equipment` — Equipment categories
- `GET /api/news` & `GET /api/news/{slug}` — Editorial cycling stories
- `GET /api/timeline` — Interactive 1990–2026 Enterprise History milestones
- `GET /api/events` & `GET /api/hubs` — Riding Club events & German market hubs
- `GET /api/search?q=...` — Cross-site live search
- `POST /api/enquiries` & `GET /api/enquiries` — Submit and list persisted enquiries
- `POST /api/orders` & `GET /api/orders/{reference}` — Create and retrieve demo orders
