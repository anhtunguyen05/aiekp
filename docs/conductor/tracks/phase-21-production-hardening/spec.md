# Phase 21: Production Hardening

> **Context**: Read `docs/project-context.md` before implementing.
> **Prerequisite**: Phase 20 (Graph Export API) ✅ Done
> **Goal**: Bring AIEKP from "works on my machine" to "production-ready for real teams."

---

## 1. Background

After Phase 20, AIEKP has a complete feature set. However, before rolling it out to real engineering teams at scale, several outstanding technical issues must be resolved to ensure the platform is stable, secure, and easy to operate:

1. **Auth SQLite → PostgreSQL**: SQLite cannot handle concurrent multi-tenant writes in production.
2. **Rate Limiting**: No protection against API abuse or brute-force attacks.
3. **Startup Health Checks**: The API does not verify connectivity to Neo4j or Qdrant on startup.
4. **VSCode Streaming**: The extension uses a basic request/response pattern with no SSE streaming.
5. **CI/CD Pipeline**: No automated testing runs on pull requests.
6. **Observability**: No structured logging, metrics, or tracing.

---

## 2. Goals

1. Migrate Auth storage from SQLite to PostgreSQL (already present in Docker Compose).
2. Add a rate limiting middleware to FastAPI.
3. Add startup health checks for all external dependencies.
4. Enable SSE streaming in the VSCode Extension chat.
5. Set up a CI/CD pipeline (GitHub Actions) with automated tests.
6. Add structured JSON logging and a basic metrics endpoint.

---

## 3. Core Improvements

### 3.1. Auth Migration: SQLite → PostgreSQL

**Current issue:**
- `apps/api/src/auth/database.py` uses SQLite (`auth.db`).
- SQLite does not support concurrent writes → race conditions under load.
- The SQLite file is in `.gitignore` with no backup strategy.

**Solution:**
- Migrate the auth models (`User`, `Tenant`) to PostgreSQL via Prisma (already at `apps/api/prisma/`) or SQLAlchemy async with the `asyncpg` driver.
- Database migration via `alembic` or Prisma migrations.

**Schema (unchanged — only the backend is being swapped):**
```python
class User(Base):
    id: UUID
    email: str  # unique
    hashed_password: str
    tenant_id: UUID
    role: str   # "admin" | "member"
    created_at: datetime

class Tenant(Base):
    id: UUID
    name: str
    description: str
    created_at: datetime
```

**Code changes:**
- `apps/api/src/auth/database.py`: switch engine from SQLite to PostgreSQL.
- `apps/api/src/auth/models.py`: ORM models remain unchanged.
- Update `apps/api/.env.example` to include `DATABASE_URL` for PostgreSQL.

---

### 3.2. Rate Limiting Middleware

**Solution**: Use `slowapi` (a Starlette-compatible rate limiter built on the `limits` library).

```python
# apps/api/src/middleware/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Per-endpoint limits:
@router.post("/reason/query")
@limiter.limit("30/minute")     # AI queries: 30/min per IP
async def query(request: Request, ...): ...

@router.post("/graph/export")
@limiter.limit("60/minute")     # Export: 60/min per IP
async def export(request: Request, ...): ...

@router.post("/auth/login")
@limiter.limit("10/minute")     # Auth: brute-force protection
async def login(request: Request, ...): ...
```

**Rate limit tiers (MVP):**

| Endpoint Category | Limit |
|---|---|
| Auth endpoints | 10 req/min (brute-force protection) |
| AI endpoints (reason, docs) | 30 req/min |
| Export endpoints | 60 req/min |
| Read endpoints (graph, stats) | 300 req/min |

---

### 3.3. Startup Health Checks

**Current issue**: The API starts and accepts traffic even when Neo4j or Qdrant is unreachable. Connection errors only surface on the first request.

**Solution**: In the `lifespan` context manager, verify all connections before accepting traffic:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 1. Init databases
    init_db()
    init_auth_db()

    # 2. Verify external connections [NEW]
    await verify_neo4j_connection()    # Raises if Neo4j is unreachable
    await verify_qdrant_connection()   # Raises if Qdrant is unreachable
    await verify_postgres_connection() # Raises if Postgres is unreachable

    # 3. Ready to serve
    await init_dependencies()
    yield
    await close_dependencies()
```

Improve `GET /health` to report per-dependency status:
```json
{
  "status": "healthy",
  "dependencies": {
    "neo4j": "connected",
    "qdrant": "connected",
    "postgres": "connected"
  },
  "version": "1.0.0"
}
```

---

### 3.4. VSCode Extension — Streaming Chat

**Current issue**: `ChatPanel.ts` sends a single request and waits for the full response. For complex queries involving multi-agent reasoning, the user waits 10–30 seconds with no feedback.

**Solution**: Implement SSE streaming in the VSCode WebView (mirroring the Dashboard):

```typescript
// ChatPanel.ts
const response = await fetch(`${apiUrl}/reason/stream`, {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${token}` },
    body: JSON.stringify({ query, session_id })
});

const reader = response.body!.getReader();
// Stream chunks → postMessage to the WebView panel
```

---

### 3.5. CI/CD Pipeline (GitHub Actions)

Create `.github/workflows/` with the following jobs:

**`ci.yml` — Runs on every PR:**
```yaml
jobs:
  lint:
    - ruff check .
    - mypy packages/

  test-api:
    - uv run pytest apps/api/tests/ -v --tb=short

  test-packages:
    - uv run pytest packages/ -v --tb=short

  test-plugins:
    - uv run pytest plugins/ -v --tb=short

  build-dashboard:
    - cd apps/dashboard && npm ci && npm run build

  build-vscode:
    - cd apps/vscode-extension && npm ci && npm run compile
```

**`release.yml` — Runs on `v*` tag push:**
```yaml
jobs:
  publish-pypi:
    - uv build
    - uv publish  # Publish to PyPI

  package-vsix:
    - vsce package
    - Upload artifact
```

---

### 3.6. Structured Logging & Metrics

**Logging**: Add `structlog` for JSON-formatted log output:
```python
import structlog
logger = structlog.get_logger()

# Replace all print(...) calls:
logger.info("graph.export", tenant_id=tenant_id, format=format, node_count=len(nodes))
logger.error("neo4j.connection_failed", error=str(e))
```

**Metrics**: Add a `GET /metrics` endpoint (Prometheus-compatible):
```
# HELP aiekp_requests_total Total number of requests
# TYPE aiekp_requests_total counter
aiekp_requests_total{endpoint="/reason/query",status="200"} 1234
aiekp_graph_nodes_total{tenant="my-org"} 5432
```

---

## 4. Implementation Steps

### Phase 1: Auth Migration (3–4 days)

- [ ] **1.1** Set up PostgreSQL connection in `apps/api/src/auth/database.py` using `asyncpg`.
- [ ] **1.2** Write an Alembic migration to create the `users` and `tenants` tables in PostgreSQL.
- [ ] **1.3** Write a one-time data migration script from SQLite → PostgreSQL.
- [ ] **1.4** Update Docker Compose: ensure the PostgreSQL service starts before the API.
- [ ] **1.5** Test: register, login, and `/auth/me` endpoint all work with the PostgreSQL backend.

### Phase 2: Rate Limiting (1–2 days)

- [ ] **2.1** Add `slowapi` to the API dependencies.
- [ ] **2.2** Configure the limiter in `main.py`.
- [ ] **2.3** Apply rate limit decorators per router group / tier.
- [ ] **2.4** Test: verify a `429 Too Many Requests` response with a `Retry-After` header when the limit is exceeded.

### Phase 3: Health Checks (1 day)

- [ ] **3.1** Implement `verify_neo4j_connection()`, `verify_qdrant_connection()`, `verify_postgres_connection()`.
- [ ] **3.2** Integrate all three into the `lifespan` context manager.
- [ ] **3.3** Update `GET /health` to return per-dependency status.

### Phase 4: VSCode Streaming (2–3 days)

- [ ] **4.1** Add `GET /reason/stream` endpoint with SSE (or add a `stream=true` flag to the existing `/reason/query`).
- [ ] **4.2** Update `ChatPanel.ts`: use `fetch` + `ReadableStream` instead of `apiClient.post`.
- [ ] **4.3** WebView receives chunks and appends them to the chat bubble in real time.
- [ ] **4.4** Repackage the `.vsix` file, bump the version.

### Phase 5: CI/CD (2–3 days)

- [ ] **5.1** Create `.github/workflows/ci.yml`.
- [ ] **5.2** Create `.github/workflows/release.yml`.
- [ ] **5.3** Write test fixtures to mock Neo4j/Qdrant in unit tests (avoid requiring a live DB in CI).
- [ ] **5.4** Confirm CI passes on 3 test PRs.

### Phase 6: Logging & Metrics (2 days)

- [ ] **6.1** Add `structlog` to dependencies and configure the JSON formatter.
- [ ] **6.2** Replace all `print()` statements in the API with `logger.*` calls.
- [ ] **6.3** Add `GET /metrics` endpoint with basic Prometheus-formatted metrics.

---

## 5. Technology Stack

| Library | Purpose |
|---|---|
| `asyncpg` | Async PostgreSQL driver |
| `alembic` | Database migration management |
| `slowapi` | Rate limiting for FastAPI |
| `structlog` | Structured JSON logging |
| `prometheus-client` | Metrics endpoint |
| GitHub Actions | CI/CD automation |

---

## 6. Acceptance Criteria

- [ ] Auth works with a PostgreSQL backend — no `auth.db` SQLite file is created.
- [ ] Excessive requests receive `429 Too Many Requests` with a `Retry-After` header.
- [ ] `GET /health` reports the status of all dependencies (`neo4j`, `qdrant`, `postgres`).
- [ ] The API refuses to start if Neo4j or Qdrant is unreachable (fail-fast on startup).
- [ ] The VSCode extension streams responses — the first token appears in under 3 seconds.
- [ ] GitHub Actions CI passes automatically on every pull request.
- [ ] All API log output is in JSON format (via `structlog`).
- [ ] `GET /metrics` returns Prometheus-formatted metrics.

---

## 7. Out of Scope

- Kubernetes deployment (future Phase 22).
- Distributed tracing (Jaeger / Zipkin) — future.
- Multi-region deployment.
- Advanced node-level RBAC (per-user node permissions) — future.
- SLA monitoring / alerting (PagerDuty, etc.) — future.
