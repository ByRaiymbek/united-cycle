import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

DB_PATH = Path(os.environ.get("UCC_DB_PATH", Path(__file__).resolve().parent.parent / "ucc_portfolio.db"))


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT NOT NULL UNIQUE,
                topic TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                city_country TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Received',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL,
                delivery_method TEXT NOT NULL,
                dealer_hub TEXT NOT NULL,
                items_json TEXT NOT NULL,
                subtotal_eur REAL NOT NULL,
                shipping_eur REAL NOT NULL,
                total_eur REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Confirmed (Demo)',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def create_enquiry(topic: str, name: str, email: str, city_country: str, message: str) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO enquiries (reference, topic, name, email, city_country, message, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            ("TEMP", topic, name, email, city_country, message, "Received", now),
        )
        row_id = cur.lastrowid
        ref = f"UCC-ENQ-{row_id:04d}"
        conn.execute("UPDATE enquiries SET reference = ? WHERE id = ?", (ref, row_id))
        conn.commit()
        row = conn.execute("SELECT * FROM enquiries WHERE id = ?", (row_id,)).fetchone()
        return dict(row)


def list_enquiries() -> List[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM enquiries ORDER BY id DESC LIMIT 50").fetchall()
        return [dict(r) for r in rows]


def create_order(
    full_name: str,
    email: str,
    delivery_method: str,
    dealer_hub: str,
    items: List[dict],
) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    subtotal = round(sum(i["unit_price_eur"] * i["quantity"] for i in items), 2)
    shipping = 0.0 if "collection" in delivery_method.lower() else 49.0
    total = round(subtotal + shipping, 2)
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO orders (
                reference, full_name, email, delivery_method, dealer_hub,
                items_json, subtotal_eur, shipping_eur, total_eur, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "TEMP",
                full_name,
                email,
                delivery_method,
                dealer_hub,
                json.dumps(items),
                subtotal,
                shipping,
                total,
                "Confirmed (Demo)",
                now,
            ),
        )
        row_id = cur.lastrowid
        ref = f"UCC-PREVIEW-{row_id:03d}"
        conn.execute("UPDATE orders SET reference = ? WHERE id = ?", (ref, row_id))
        conn.commit()
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (row_id,)).fetchone()
        return _format_order(row)


def get_order(reference: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM orders WHERE reference = ?", (reference,)).fetchone()
        return _format_order(row) if row else None


def list_orders() -> List[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 50").fetchall()
        return [_format_order(r) for r in rows]


def _format_order(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["items"] = json.loads(d.pop("items_json"))
    return d
