# Customer Data Pipeline

A data pipeline built with Flask, FastAPI, and PostgreSQL running in Docker.

## Architecture

```
Flask Mock Server (port 5000) → FastAPI Pipeline (port 8000) → PostgreSQL (port 5432)
```

## Prerequisites

- Docker Desktop (running)
- Docker Compose

## Quick Start

```bash
# Start all services
docker-compose up -d

# Check service health
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health
```

## Flask Mock Server (port 5000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/customers` | GET | Paginated customer list |
| `/api/customers/{id}` | GET | Single customer |

```bash
# Paginated list
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Single customer
curl http://localhost:5000/api/customers/CUST001
```

## FastAPI Pipeline Service (port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/ingest` | POST | Ingest Flask data into PostgreSQL |
| `/api/customers` | GET | Paginated results from DB |
| `/api/customers/{id}` | GET | Single customer from DB |

```bash
# Ingest all data from Flask into PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# Query paginated results from DB
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from DB
curl http://localhost:8000/api/customers/CUST001
```

## Interactive API Docs

FastAPI auto-generates docs at: http://localhost:8000/docs

## Stopping Services

```bash
docker-compose down
# Remove volumes too
docker-compose down -v
```
