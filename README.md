# UCC — UNITED CYCLE GmbH

Full-stack cycling brand and e-commerce website built with **FastAPI, SQLite, Tailwind CSS, and Vanilla JavaScript**.

## Demo

[Watch the project demo](https://github.com/user-attachments/assets/6d274c37-d04d-4b0a-b1bf-caa973f96414)

## Features

- Interactive homepage and bike configurator
- Product catalog with filters and detailed product pages
- Shopping cart and demo checkout
- Company timeline and dealer network
- News, search, and contact forms
- German / English language switch
- Responsive design

## Tech Stack

- **Frontend:** HTML, Tailwind CSS, Vanilla JavaScript
- **Backend:** Python, FastAPI, Pydantic
- **Database:** SQLite

## Getting Started

**1. Install dependencies**

```bash
pip install -r backend/requirements.txt
```

**2. Run the application**

```bash
uvicorn backend.app.main:app --reload --port 8000
```

**3. Open in your browser**

- Website: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs

## Run Tests

```bash
python -m unittest backend/tests/test_api.py -v
```
