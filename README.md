# DevSphere

DevSphere is a developer productivity and collaboration platform for projects,
tasks, teams, and GitHub activity. It is being built as a production-minded
modular monolith: a typed React client, an async FastAPI API, PostgreSQL for
durable data, and Redis/Celery for short-lived state and background work.

## Current milestone

**Phase 1 — Architecture and project setup.** The workspace foundation,
architecture/schema reference, health endpoints, container stack, and frontend
shell are in place. Feature modules and database migrations are developed in
the roadmap order below; the interface does not claim that unfinished features
are available.

## Architecture and roadmap

See [docs/architecture.md](docs/architecture.md) for the system design, complete
folder map, normalized database schema, and phased development roadmap.

## Run locally

Requirements: Docker Compose, Node.js 20+, and Python 3.12+ for local backend
development.

1. Copy `.env.example` to `.env` and set a unique local `POSTGRES_PASSWORD`.
   Keep `.env` out of version control.
2. Start the development stack:

   ```sh
   docker compose up --build
   ```

3. Open the frontend at <http://localhost:5173>, API docs at
   <http://localhost:8000/docs>, and liveness/readiness at
   <http://localhost:8000/api/v1/health/live> and
   <http://localhost:8000/api/v1/health/ready>.

The readiness endpoint returns HTTP 503 when PostgreSQL or Redis cannot be
reached. Database schema changes will be managed through Alembic migrations;
the application does not create tables at startup.

### Local development

Run the API from `backend/` with `DATABASE_URL` and `REDIS_URL` set in the
environment:

```sh
python -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
uvicorn app.main:app --reload
```

Run the client from `frontend/`:

```sh
npm install
npm run dev
```

## Quality checks

```sh
cd backend
ruff check .
black --check .
pytest

cd ../frontend
npm run lint
npm run build
```

## Security

Never commit `.env`, credentials, OAuth tokens, or user data. Production
deployments must provide secrets through their secret manager and must use
HTTPS, a restrictive CORS allowlist, and a managed PostgreSQL/Redis service.
GitHub access will use OAuth with least-privilege scopes and encrypted token
storage.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please use the issue and pull request
templates when proposing changes.
