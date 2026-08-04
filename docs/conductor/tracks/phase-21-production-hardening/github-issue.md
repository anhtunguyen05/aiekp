# [Phase 21] Production Hardening

## 🎯 Objective
To prepare AIEKP for real-world usage at scale, we need to transition from "works on my machine" to "production-ready". This phase replaces SQLite with PostgreSQL for multi-tenant auth, adds rate limiting to prevent API abuse, enforces startup health checks, enables SSE streaming in VSCode, sets up CI/CD, and adds structured observability.

## 📝 Prerequisites
- [x] Phase 20 (Graph Export API) Complete
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-21-production-hardening/spec.md`

## 🛠️ Scope of Work

### 1. Auth Migration (SQLite → PostgreSQL)
- [ ] Update `auth/database.py` to use PostgreSQL via `asyncpg`.
- [ ] Write Alembic migration for `users` and `tenants` tables.
- [ ] Update Docker Compose to ensure Postgres starts before the API.

### 2. API Stability & Security
- [ ] Integrate `slowapi` rate limiting per endpoint category (Auth, AI, Export, Read).
- [ ] Add `verify_neo4j_connection()`, `verify_qdrant_connection()`, and `verify_postgres_connection()` to the `lifespan` context manager.
- [ ] Update `GET /health` to report individual dependency statuses.

### 3. VSCode Streaming
- [ ] Implement SSE streaming in `ChatPanel.ts` (using `fetch` + `ReadableStream`).
- [ ] Add or update `GET /reason/stream` endpoint for SSE.

### 4. CI/CD & Observability
- [ ] Set up GitHub Actions (`ci.yml` for tests/linting on PRs, `release.yml` for PyPI/VSIX publishing).
- [ ] Integrate `structlog` for JSON-formatted logging and replace existing `print()` statements.
- [ ] Add `GET /metrics` endpoint providing Prometheus-compatible metrics.

## ✅ Acceptance Criteria
- [ ] Auth works with PostgreSQL; no `auth.db` SQLite file is generated.
- [ ] API rejects excessive requests with `429 Too Many Requests`.
- [ ] `GET /health` reports full dependency connection statuses.
- [ ] API fails fast on startup if Neo4j or Qdrant is unreachable.
- [ ] VSCode extension streams chat responses in real-time (< 3s time-to-first-token).
- [ ] GitHub Actions CI passes automatically on every PR.
- [ ] API logs are emitted in JSON format via `structlog`.

## 🚫 Out of Scope
- Kubernetes deployment configurations (Phase 22).
- Distributed tracing (Jaeger / Zipkin).
- Multi-region deployment.
- SLA monitoring / alerting integrations (e.g., PagerDuty).

## 🔗 References
- **Project Context**: `docs/project-context.md`
- **Roadmap**: `docs/conductor/roadmap.md`
- **Detailed Spec**: `docs/conductor/tracks/phase-21-production-hardening/spec.md`
