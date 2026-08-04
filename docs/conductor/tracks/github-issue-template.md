# GitHub Issue Template for Project Phases

> **Context**: This spec defines the standardized GitHub Issue template and workflow to be used when creating tickets for each Phase defined in the `roadmap.md`. Use this to ensure consistency, clear acceptance criteria, and proper tracking across the project lifecycle.

---

## 1. Issue Title Format

All phase-related issues must follow this naming convention:

```text
[Phase <Number>] <Short Summary>
```
**Examples:**
- `[Phase 18] Security Hotfix: Multi-Tenancy Isolation`
- `[Phase 19] TypeScript Parser Plugin`
- `[Phase 20] Graph Export & AI Agent Context API`

---

## 2. GitHub Issue Body Template

Copy and paste the markdown below when creating a new issue for a Phase. Replace the bracketed placeholders (`[...]`) with the specific details from the Phase's `spec.md` file.

```markdown
## 🎯 Objective
[Provide a 2-3 sentence summary of the phase. Why are we doing this? What is the main goal? You can extract this from the "Background & Motivation" section of the phase spec.]

## 📝 Prerequisites
- [ ] Ensure previous blocking phases are complete (e.g., Phase X).
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-XX-[name]/spec.md`

## 🛠️ Scope of Work
[List the high-level technical tasks or sub-phases. Group them logically.]

### 1. [Sub-task 1 Title]
- [ ] Item 1
- [ ] Item 2

### 2. [Sub-task 2 Title]
- [ ] Item 1
- [ ] Item 2

## ✅ Acceptance Criteria
[Extract these directly from the "Acceptance Criteria" section of the phase spec.]
- [ ] Criteria 1
- [ ] Criteria 2
- [ ] Criteria 3

## 🚫 Out of Scope
[List items explicitly mentioned as out of scope in the spec so the assignee doesn't get sidetracked.]
- [ ] Feature X
- [ ] Feature Y

## 🔗 References
- **Project Context**: `docs/project-context.md`
- **Roadmap**: `docs/conductor/roadmap.md`
- **Detailed Spec**: [Link to the specific spec.md in the repo]
```

---

## 3. GitHub Issue Workflow

When creating the issue on GitHub, ensure the following metadata fields are set:

1. **Assignees**: Assign the primary developer(s) responsible for the phase.
2. **Labels**: 
   - `phase` (Required)
   - `enhancement`, `bug`, or `security` (Depending on the phase nature, e.g., Phase 18 is `security`, Phase 19 is `enhancement`).
   - `backend`, `frontend`, or `fullstack`.
3. **Milestone**: Assign to the relevant Project Milestone (e.g., `v1.0.0`, `Post-MVP Evolution`).
4. **Projects**: Add to the AIEKP GitHub Project Board and set status to `Todo` or `In Progress`.

---

## 4. Example: Generating Issue for Phase 18

**Title:** `[Phase 18] Security Hotfix: Multi-Tenancy Isolation`

**Body:**
```markdown
## 🎯 Objective
A critical security gap allows tenants to query data and architectural violations from other tenants. This phase ensures strict Zero-Trust multi-tenancy isolation by injecting `tenant_id` filters into all Cypher queries across the API.

## 📝 Prerequisites
- [x] Phase 17 (VSCode Release)
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-18-security-hotfix/spec.md`

## 🛠️ Scope of Work
### 1. `rules.py` Patch
- [ ] Inject `current_user` dependency.
- [ ] Propagate `tenant_id` to all `_run_*` helper functions.
- [ ] Add `{tenant_id: $tenant_id}` to 5 Cypher queries.

### 2. `docs.py` Patch
- [ ] Inject `current_user` dependency.
- [ ] Propagate `tenant_id` to `_assemble_context()`.
- [ ] Add `{tenant_id: $tenant_id}` to all 5 Cypher queries.

### 3. API Audit & Tests
- [ ] Audit remaining routers (`search.py`, `stats.py`, etc.).
- [ ] Add integration tests verifying cross-tenant isolation.

## ✅ Acceptance Criteria
- [ ] Tenant A calling `POST /rules/check` only receives violations from Tenant A's nodes.
- [ ] Tenant B calling `POST /docs/generate` only receives context from Tenant B's codebase.
- [ ] No Cypher query runs without a `tenant_id` filter (except `GET /health`).
- [ ] All pytest tests pass with exit code 0.

## 🚫 Out of Scope
- Migrating SQLite Auth to PostgreSQL (Phase 21).
- Granular node-level RBAC.
```
