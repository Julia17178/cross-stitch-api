# Cross-Stitch Catalog API
![Cross-Stitch API Automation Pipeline](https://github.com/Julia17178/cross-stitch-api/actions/workflows/ci.yml/badge.svg)


A REST API built with FastAPI for cross-stitch hobbyists and pattern designers to organize cross-stitch charts, track leftover DMC thread, and automatically generate a thread shopping list for any pattern.

For full architectural trade-offs and design decisions, see [API_DESIGN_REFLECTION.md](API_DESIGN_REFLECTION.md).

## Project Structure

```text
cross-stitch-api/
├── .github/
│   └── workflows/
├── app/
│   ├── auth/
│   │   ├── dependencies.py
│   │   └── users.py
│   ├── core/
│   │   ├── config.py
│   │   ├── error_handlers.py
│   │   └── exceptions.py
│   ├── routers/
│   │   ├── floss.py
│   │   └── patterns.py
│   ├── schemas/
│   │   ├── problem_details.py
│   │   └── schemas.py
│   ├── services/
│   │   ├── floss_service.py
│   │   └── pattern_service.py
│   └── main.py
├── docs/
│   ├── swagger-overview.png
│   └── swagger-post-pattern.png
├── tests/
│   ├── conformance/
│   │   └── test_openapi_and_negative.py
│   ├── integration/
│   │   └── test_api_workflows.py
│   ├── unit/
│   │   └── test_services_and_schemas.py
│   └── conftest.py
├── .dockerignore
├── .env.example
├── API_DESIGN_REFLECTION.md
├── Dockerfile
├── pyproject.toml
├── README.md
└── test_main.py
```

## Architecture Overview

The codebase separates HTTP routing, authentication, validation, and business rules into distinct layers:

- **Entry (`app/main.py`):** Initializes application state, attaches global Problem Details error handlers, and serves system and feature-flagged tool routes.
- **Authentication (`app/auth/`):** Validates Bearer tokens and enforces `member` vs. `admin` role permissions.
- **Core (`app/core/`):** Loads environment settings (`Settings`) and formats all client/server errors using RFC 9457 Problem Details (`application/problem+json`).
- **Schemas (`app/schemas/`):** Pydantic models validating input constraints (such as whitespace trimming, positive dimensions, a 20-color limit, and `extra="forbid"`).
- **Services (`app/services/`):** In-memory storage and business rules for duplicate prevention and comparing pattern colors against owned thread.
- **Routers (`app/routers/`):** HTTP endpoints for `/patterns` and `/floss`.

## Setup and Running Locally

1. Create and activate a virtual environment:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **Mac / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
2. Install dependencies:
   ```bash
   pip install fastapi uvicorn pydantic-settings pytest httpx
   ```
3. Copy `.env.example` to `.env` if you want to customize feature flags (`ENABLE_FABRIC_CALCULATOR`, `ENABLE_STITCH_TIMER`).
4. Start the API server:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open interactive Swagger UI documentation at **http://localhost:8000/docs**.

## Authentication & Demo Tokens

Protected routes require an `Authorization: Bearer <token>` header (or clicking **Authorize** in Swagger UI):

| Role | Demo Token | Permissions |
| :--- | :--- | :--- |
| **Member** | `member-demo-token` | Read patterns, floss, and shopping lists (`GET`) |
| **Admin** | `admin-demo-token` | All `GET` routes plus create, update, and delete (`POST`, `PUT`, `DELETE`) |

## Endpoints Summary

### System & Tools (Public)
- `GET /` — Welcome message and link to `/docs`
- `GET /health` — Service health status, request counter, and active feature flags
- `GET /patterns/fabric-calculator` — Fabric size calculator (`200 OK` if enabled, `404 Not Found` if disabled)
- `GET /patterns/stitch-timer` — Project completion timer (`200 OK` if enabled, `404 Not Found` if disabled)

### Patterns (`/patterns`)
- `GET /patterns` — List all patterns (`member` or `admin`)
- `POST /patterns` — Create a new pattern (`admin` only, `201 Created` or `409 Conflict` on duplicate)
- `GET /patterns/{pattern_id}` — Get one pattern by ID (`member` or `admin`)
- `PUT /patterns/{pattern_id}` — Update an existing pattern (`admin` only)
- `DELETE /patterns/{pattern_id}` — Delete a pattern (`admin` only, `204 No Content`)
- `GET /patterns/{pattern_id}/shopping-list` — Compare a pattern's required colors against your owned thread (`member` or `admin`)

### Floss Stash (`/floss`)
- `GET /floss` — List all tracked DMC thread colors (`member` or `admin`)
- `POST /floss` — Add a new DMC thread color to your stash (`admin` only, `201 Created` or `409 Conflict` on duplicate)
- `GET /floss/{floss_id}` — Get one floss item by ID (`member` or `admin`)
- `PUT /floss/{floss_id}` — Update owned thread count (`admin` only; set `thread_owned` to `0` when empty)

## Example Requests

### Create a Pattern (`POST /patterns`)
```json
{
  "title": "Starry Night",
  "designer": "Crafty Designs",
  "fabric_count": 14,
  "grid_width": 140,
  "grid_height": 140,
  "colors": ["DMC 310", "DMC 820", "DMC 725"]
}
```

### Add Thread to Stash (`POST /floss`)
```json
{
  "dmc_code": "DMC 310",
  "color_name": "Black",
  "thread_owned": 2
}
```

## Running Automated Tests

Run the full layered test suite (unit, integration, and OpenAPI conformance tests):

```bash
pytest -v
```

## Running with Docker

Build and run the containerized API:

```bash
docker build -t cross-stitch-api .
docker run -p 8000:8000 cross-stitch-api
```
