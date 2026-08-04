# Phase 18: Security Hotfix — Multi-Tenancy Isolation

> **Context**: Read `docs/project-context.md` and `tracks/phase-16-security/spec.md` before implementing.
> **Prerequisite**: Phase 17 (VSCode Release) ✅ Done
> **Priority**: 🔴 CRITICAL — This security bug must be fixed before any new features are added.

---

## 1. Problem Statement

A post-Phase 17 audit revealed **two critical security gaps** that violate the Multi-Tenancy isolation established in Phase 16.

### 1.1. `rules.py` — Missing `tenant_id` Filter

All Cypher queries in `POST /rules/check` run **against the entire graph** with no `tenant_id` filtering. This means:
- Tenant A can see architectural violations from Tenant B's data.
- Rule audits are not isolated per tenant.
- This directly violates the Zero-Trust principle defined in Phase 16.

**Current bug:**
```python
query = "MATCH (n)-[*2..10]->(n) RETURN ..."  # ❌ No tenant_id!
```

### 1.2. `docs.py` — Missing `tenant_id` Filter

`POST /docs/generate` calls `_assemble_context()` with Cypher queries that also lack `tenant_id`:
```python
driver.execute_query("MATCH (n) RETURN labels(n)[0] as label, count(*) as count")
# ❌ Returns stats of the ENTIRE graph, not the requesting tenant's graph
```

**Impact**: Generated documentation may contain codebase information from other tenants.

---

## 2. Goals

1. Patch all Cypher queries in `rules.py` and `docs.py` with proper `tenant_id` filtering.
2. Audit **all** remaining routers to confirm no other isolation gaps exist.
3. Add integration tests to verify tenant isolation for both endpoints.

---

## 3. Scope of Changes

### 3.1. `apps/api/src/routers/rules.py`

**Changes required:**
- Inject `current_user: CurrentUser = Depends(get_current_user)` into the `check_rules()` endpoint.
- Propagate `tenant_id` down into all `_run_*` helper functions.
- Add `{tenant_id: $tenant_id}` filter to every Cypher query:

| Rule Function | Cypher fix |
|---|---|
| `_run_no_circular_deps` | `MATCH (n {tenant_id: $tid})-[*2..10]->(n ...)` |
| `_run_max_fan_in` | `MATCH (m {tenant_id: $tid})<-[r]-(n {tenant_id: $tid})` |
| `_run_max_fan_out` | `MATCH (n {tenant_id: $tid})-[r]->(m {tenant_id: $tid})` |
| `_run_no_cross_layer` | `MATCH (n {tenant_id: $tid})-[r]->(m {tenant_id: $tid})` |
| `_run_max_complexity` | `MATCH (n {tenant_id: $tid})-[r:CONTAINS]->(m {tenant_id: $tid})` |

### 3.2. `apps/api/src/routers/docs.py`

**Changes required:**
- Inject `current_user: CurrentUser = Depends(get_current_user)` into the `generate_doc()` endpoint.
- Pass `tenant_id` into `_assemble_context()`.
- Add `{tenant_id: $tid}` filter to all Cypher queries inside `_assemble_context()`.

### 3.3. Full Router Audit

Review all 13 routers to confirm every Cypher query includes a `tenant_id` constraint:

| Router | Current Status |
|---|---|
| `graph.py` | ✅ Has tenant_id |
| `search.py` | Needs review |
| `stats.py` | Needs review |
| `ingest.py` | Needs review |
| `context.py` | Needs review |
| `reason.py` | Needs review |
| `rules.py` | ❌ Bug — needs fix |
| `docs.py` | ❌ Bug — needs fix |

---

## 4. Implementation Steps

- [ ] **4.1** Fix `rules.py`: inject `current_user`, propagate `tenant_id` through all `_run_*` functions.
- [ ] **4.2** Fix `docs.py`: inject `current_user`, propagate `tenant_id` into `_assemble_context()`.
- [ ] **4.3** Audit `search.py`, `stats.py`, `ingest.py`, `context.py`, `reason.py` — patch any gaps found.
- [ ] **4.4** Write integration test: create 2 tenants → scan 2 separate repos → verify `/rules/check` for each tenant only returns its own violations.
- [ ] **4.5** Write integration test equivalent for `/docs/generate`.
- [ ] **4.6** Run `pytest apps/api/tests/` — all tests must pass.

---

## 5. Acceptance Criteria

- [ ] Tenant A calling `POST /rules/check` only receives violations from Tenant A's nodes.
- [ ] Tenant B calling `POST /docs/generate` only receives context from Tenant B's codebase.
- [ ] No Cypher query anywhere in the API runs without a `tenant_id` filter (except `GET /health`).
- [ ] All pytest tests pass with exit code 0.

---

## 6. Out of Scope

- Migrating SQLite Auth to PostgreSQL (Phase 21).
- More granular node-level RBAC (future).
- Rate limiting (Phase 21).
