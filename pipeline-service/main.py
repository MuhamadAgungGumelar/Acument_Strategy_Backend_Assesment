from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import fetch_all_customers, upsert_customers


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Customer Pipeline Service", lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "pipeline-service"}


@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    """Fetch all customer data from Flask mock server and upsert into PostgreSQL."""
    try:
        records = fetch_all_customers()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch from mock server: {exc}")

    try:
        count = upsert_customers(db, records)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Database upsert failed: {exc}")

    return {"status": "success", "records_processed": count}


@app.get("/api/customers")
def list_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    """Return paginated customers from the database."""
    if page < 1 or limit < 1:
        raise HTTPException(status_code=400, detail="page and limit must be positive integers")

    total = db.query(Customer).count()
    offset = (page - 1) * limit
    customers = db.query(Customer).offset(offset).limit(limit).all()

    def serialize(c: Customer) -> dict:
        return {
            "customer_id": c.customer_id,
            "first_name": c.first_name,
            "last_name": c.last_name,
            "email": c.email,
            "phone": c.phone,
            "address": c.address,
            "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
            "account_balance": float(c.account_balance) if c.account_balance is not None else None,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }

    return {
        "data": [serialize(c) for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """Return a single customer by ID."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")

    return {
        "data": {
            "customer_id": customer.customer_id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
            "account_balance": float(customer.account_balance) if customer.account_balance is not None else None,
            "created_at": customer.created_at.isoformat() if customer.created_at else None,
        }
    }
