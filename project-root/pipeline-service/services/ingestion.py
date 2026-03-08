import os
import requests
from datetime import datetime, date
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from models.customer import Customer

FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://mock-server:5000")


def fetch_all_customers() -> list[dict]:
    """Fetch all customers from Flask API, handling pagination automatically."""
    all_customers = []
    page = 1
    limit = 50

    while True:
        response = requests.get(
            f"{FLASK_BASE_URL}/api/customers",
            params={"page": page, "limit": limit},
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()

        data = payload.get("data", [])
        all_customers.extend(data)

        total = payload.get("total", 0)
        if len(all_customers) >= total or not data:
            break

        page += 1

    return all_customers


def _parse_customer(record: dict) -> dict:
    """Coerce raw dict fields to proper Python types."""
    dob = record.get("date_of_birth")
    if isinstance(dob, str):
        dob = date.fromisoformat(dob)

    created = record.get("created_at")
    if isinstance(created, str):
        created = datetime.fromisoformat(created.replace("Z", "+00:00"))

    balance = record.get("account_balance")
    if balance is not None:
        balance = Decimal(str(balance))

    return {
        "customer_id": record["customer_id"],
        "first_name": record["first_name"],
        "last_name": record["last_name"],
        "email": record["email"],
        "phone": record.get("phone"),
        "address": record.get("address"),
        "date_of_birth": dob,
        "account_balance": balance,
        "created_at": created,
    }


def upsert_customers(db: Session, records: list[dict]) -> int:
    """Upsert customer records into PostgreSQL. Returns count of processed rows."""
    if not records:
        return 0

    parsed = [_parse_customer(r) for r in records]

    stmt = insert(Customer).values(parsed)
    stmt = stmt.on_conflict_do_update(
        index_elements=["customer_id"],
        set_={
            "first_name": stmt.excluded.first_name,
            "last_name": stmt.excluded.last_name,
            "email": stmt.excluded.email,
            "phone": stmt.excluded.phone,
            "address": stmt.excluded.address,
            "date_of_birth": stmt.excluded.date_of_birth,
            "account_balance": stmt.excluded.account_balance,
            "created_at": stmt.excluded.created_at,
        },
    )

    db.execute(stmt)
    db.commit()
    return len(parsed)
