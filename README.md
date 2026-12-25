# Smart Task Manager (FastAPI + PostgreSQL)

Backend REST API built with Python, FastAPI, Pydantic, and PostgreSQL (`psycopg`).
Refactored from a local JSON/CLI workflow to persistent relational storage (`tasks_v2`).

## Project Structure
- `api.py` — FastAPI routes (`POST`, `GET`, `PATCH`, `DELETE`, `/health/db`)
- `manager.py` — Database queries, transactions (`cursor`, `fetchone`, `fetchall`, `commit`), and `TaskManager`
- `models.py` — `Task` model and serialization
- `db.py` — PostgreSQL connection helper (`get_connection`)
- `main.py` & `storage.py` — Legacy CLI / JSON reference files

## Setup & Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt