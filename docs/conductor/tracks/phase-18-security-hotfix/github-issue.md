# [Phase 18] Security Hotfix: Multi-Tenancy Isolation

## 🎯 Objective
A post-Phase 17 audit revealed critical security gaps violating the Multi-Tenancy isolation established in Phase 16. The `rules.py` and `docs.py` endpoints run Cypher queries without `tenant_id` filters, potentially leaking architectural data between tenants. This phase ensures strict Zero-Trust isolation by patching all vulnerable Cypher queries across the API.

## 📝 Prerequisites
- [x] Phase 17 (VSCode Release) Complete
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-18-security-hotfix/spec.md`

## 🛠️ Scope of Work

### 1. `rules.py` Patch
- [ ] Inject `current_user` dependency into `check_rules()`.
- [ ] Propagate `tenant_id` into all `_run_*` helper functions.
- [ ] Add `{tenant_id: $tenant_id}` to all 5 Cypher queries.

### 2. `docs.py` Patch
- [ ] Inject `current_user` dependency into `generate_doc()`.
- [ ] Pass `tenant_id` into `_assemble_context()`.
- [ ] Add `{tenant_id: $tenant_id}` filter to all 5 Cypher queries.

### 3. Full Router Audit & Tests
- [ ] Audit remaining routers (`search.py`, `stats.py`, `ingest.py`, `context.py`, `reason.py`) to confirm no other isolation gaps exist.
- [ ] Write integration test verifying `/rules/check` isolates data per tenant.
- [ ] Write integration test verifying `/docs/generate` isolates data per tenant.

## ✅ Acceptance Criteria
- [ ] Tenant A calling `POST /rules/check` only receives violations from Tenant A's nodes.
- [ ] Tenant B calling `POST /docs/generate` only receives context from Tenant B's codebase.
- [ ] No Cypher query runs without a `tenant_id` filter anywhere in the API (except `GET /health`).
- [ ] All pytest tests pass with exit code 0.

## 🚫 Out of Scope
- Migrating SQLite Auth to PostgreSQL (Phase 21).
- Granular node-level RBAC (per-user node permissions).
- Rate limiting (Phase 21).

## 🔗 References
- **Project Context**: `docs/project-context.md`
- **Roadmap**: `docs/conductor/roadmap.md`
- **Detailed Spec**: `docs/conductor/tracks/phase-18-security-hotfix/spec.md`
