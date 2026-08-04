# Phase 20: Graph Export & AI Agent Context API

> **Context**: Read `docs/project-context.md` before implementing. This phase transforms AIEKP from a **closed-loop platform** into an **open context provider** for the broader AI ecosystem.
> **Prerequisite**: Phase 19 (TypeScript Parser) ✅ Done
> **Vision**: *"AIEKP does not replace AI agents — AIEKP supplies Engineering Memory to them."*

---

## 1. Background & Motivation

The AIEKP project context states clearly:

> *"The LLM should reason over knowledge instead of raw source code whenever possible."*

Today, AIEKP is a **closed loop**: users must interact through the AIEKP chat interface. But most developers are already working inside **Cursor, Claude Code, Gemini CLI, or GitHub Copilot** — and they don't want to abandon those tools.

Phase 20 solves this by adding a **Graph Export & Context API**: AIEKP becomes a **context provider** that any AI coding assistant can consume.

```
Before Phase 20:
Developer → AIEKP Chat → Answer

After Phase 20:
Developer → Cursor / Claude → (paste AIEKP context) → Better Answer
Developer → Cursor / Claude → (API call to AIEKP) → Structured Context → Better Answer
```

---

## 2. Goals

1. **`GET /graph/export`** — Export the full graph or a subgraph in multiple AI-optimized formats.
2. **`GET /graph/prompt`** — Query-scoped context: retrieve the most relevant context for a specific question within a token budget.
3. **`aiekp export` CLI command** — Export context from the terminal and pipe it into any AI tool.
4. **VSCode "Copy Context for AI"** — Right-click in the extension to copy context to the clipboard.

---

## 3. Core Features

### 3.1. `GET /graph/export` — Full Graph Export

**Request:**
```http
GET /graph/export?format=prompt_context&scope=all&depth=3&max_nodes=500
Authorization: Bearer <token>
```

**Parameters:**

| Parameter | Values | Default | Description |
|---|---|---|---|
| `format` | `markdown`, `json`, `prompt_context`, `mermaid` | `prompt_context` | Output format |
| `scope` | `all`, `file:<path>`, `module:<name>`, `class:<id>` | `all` | Graph scope |
| `depth` | 1–5 | `3` | Relationship traversal depth |
| `max_nodes` | 10–2000 | `200` | Maximum number of nodes to include |
| `include_code` | `true/false` | `false` | Whether to include code snippets |

**`prompt_context` output format (Markdown, optimized for AI paste):**
```markdown
# AIEKP Codebase Context
> Generated: 2026-08-04 | Tenant: my-org | Nodes: 312 | Relationships: 1,847

## Architecture Summary
- **47 Files** | **23 Classes** | **312 Functions**
- Primary language: Python (78%), TypeScript (22%)
- Main entry point: `apps/api/src/main.py` (13 connections)

## Key Modules & Relationships
### context_engine → knowledge_graph
- Type: IMPORTS
- Via: `context_engine/adapters/context_fetcher.py`

### reasoning_engine → context_engine
- Type: DEPENDS_ON
- Critical path: orchestrator.py → context_service.py

## Top 10 Hotspot Functions
1. `fetch_context_node` (reasoning_engine/orchestrator.py) — 8 connections
2. `check_rules` (api/routers/rules.py) — 6 connections
...

## Cross-Module Dependencies
[Mermaid diagram or text tree]
```

**`json` output format:**
```json
{
  "meta": { "generated_at": "...", "node_count": 312, "edge_count": 1847 },
  "nodes": [...],
  "edges": [...],
  "statistics": { "nodes_by_type": {...}, "hotspots": [...] }
}
```

**`mermaid` output format:**
```markdown
```mermaid
graph TD
  A[context_engine] -->|IMPORTS| B[knowledge_graph]
  C[reasoning_engine] -->|DEPENDS_ON| A
  ...
```
```

---

### 3.2. `GET /graph/prompt` — Query-Scoped Context

Instead of exporting the entire graph, this endpoint retrieves the **most relevant context for a specific query** while staying within a token budget.

**Request:**
```http
GET /graph/prompt?q=How+does+auth+work&max_tokens=4000&format=markdown
Authorization: Bearer <token>
```

**Algorithm:**
1. Use the Context Intelligence Engine to detect intent from query `q`.
2. Fetch the relevant subgraph (nodes related to auth: User, Token, middleware, etc.).
3. Rank nodes by relevance score.
4. Serialize to text, truncating at `max_tokens`.

**Response:**
```json
{
  "query": "How does auth work",
  "format": "markdown",
  "token_count": 3842,
  "context": "# Auth System Context\n\n## Key Components\n...",
  "nodes_used": ["auth/utils.py", "auth/models.py", "dependencies.py"],
  "coverage_score": 0.87
}
```

---

### 3.3. `aiekp export` — CLI Command

```bash
# Export the full codebase context as Markdown
aiekp export --format markdown --output context.md

# Export context for a specific query
aiekp export --query "How does auth work" --max-tokens 4000

# Export a subgraph for a single file
aiekp export --scope file:apps/api/src/routers/auth.py --format json

# Pipe into an AI tool via stdin
aiekp export --format prompt_context | claude --prompt -

# Export and open in editor
aiekp export --format mermaid | code -
```

---

### 3.4. VSCode Extension — "Copy Context for AI"

Add context menu commands to the VSCode extension:
- **Right-click on a file** → "AIEKP: Copy Context for This File"
- **Command Palette** → "AIEKP: Export Codebase Context"
- **Result**: A Markdown context block is copied to the clipboard, ready to paste into Cursor or Claude.

---

## 4. Architecture Design

### 4.1. Location in Monorepo

```
apps/
├── api/src/routers/
│   └── export.py          # [NEW] GET /graph/export, GET /graph/prompt
└── cli/src/aiekp_cli/
    └── main.py            # [MODIFY] Add `aiekp export` command

packages/
└── context-engine/        # [MODIFY] Add query-scoped context assembly

apps/vscode-extension/src/
├── ChatPanel.ts           # [MODIFY] Add "Copy Context for AI" button
└── ContextExporter.ts     # [NEW] Context export logic
```

### 4.2. Context Assembly Pipeline

```
Query (optional)
    ↓
Intent Detection (Context Engine)
    ↓
Subgraph Retrieval (Neo4j + Qdrant)
    ↓
Node Ranking (relevance score)
    ↓
Serializer (markdown / json / mermaid / prompt_context)
    ↓
Token Limiter (tiktoken or character count)
    ↓
Response
```

### 4.3. API Contract

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/graph/export` | GET | Bearer Token | Full or scoped graph export |
| `/graph/prompt` | GET | Bearer Token | Query-scoped context with token budget |

### 4.4. Serializer Module

```python
# apps/api/src/export/serializers.py
class GraphSerializer:
    def to_prompt_context(self, nodes, edges, meta) -> str: ...
    def to_markdown(self, nodes, edges, meta) -> str: ...
    def to_json(self, nodes, edges, meta) -> dict: ...
    def to_mermaid(self, nodes, edges, meta) -> str: ...
```

---

## 5. Implementation Steps

### Phase 1: Backend Export API (4–5 days)

- [ ] **1.1** Create `apps/api/src/routers/export.py` with `GET /graph/export`.
- [ ] **1.2** Implement `GraphSerializer` supporting all 4 formats: `prompt_context`, `markdown`, `json`, `mermaid`.
- [ ] **1.3** Implement scope filtering: `all`, `file:<path>`, `module:<name>`, `class:<id>`.
- [ ] **1.4** Implement `max_nodes` truncation with smart ranking (prioritize hotspot nodes).
- [ ] **1.5** Add `GET /graph/prompt` — integrate the Context Intelligence Engine to fetch query-relevant subgraph.
- [ ] **1.6** Add token counting using `tiktoken` or character-based estimates.
- [ ] **1.7** Unit tests for each serializer format.

### Phase 2: CLI Export Command (2–3 days)

- [ ] **2.1** Add `aiekp export` command to `apps/cli/src/aiekp_cli/main.py`.
- [ ] **2.2** Options: `--format`, `--scope`, `--query`, `--max-tokens`, `--output`, `--depth`.
- [ ] **2.3** Support piping to stdout (no `--output` flag → print to stdout).
- [ ] **2.4** Add `aiekp export --help` with usage examples.
- [ ] **2.5** Integration test: `aiekp export --format markdown --output /tmp/ctx.md` → file created correctly.

### Phase 3: VSCode Extension (2–3 days)

- [ ] **3.1** Create `ContextExporter.ts`: calls `/graph/export?format=prompt_context`.
- [ ] **3.2** Register `aiekp.copyContext` command in `package.json` contributes.commands.
- [ ] **3.3** Add Explorer view context menu item: right-click → "AIEKP: Copy Context for This File".
- [ ] **3.4** Show progress notification: "Fetching AIEKP context..." → "Context copied to clipboard!".
- [ ] **3.5** Repackage `.vsix` — bump version to `1.1.0`.

### Phase 4: Dashboard Integration (2 days)

- [ ] **4.1** Add "Export" button in the Dashboard header → dropdown: Markdown, JSON, Mermaid.
- [ ] **4.2** Trigger a direct browser file download.
- [ ] **4.3** "Share Context" link: generate a short URL or copy base64-encoded content.

### Phase 5: QA & Documentation (1–2 days)

- [ ] **5.1** Test export against 3 real codebases.
- [ ] **5.2** Verify that `prompt_context` output can be pasted directly into Claude or Cursor and generates a useful architectural answer.
- [ ] **5.3** Update `README.md` with a new "Using AIEKP as a Context Provider" section.
- [ ] **5.4** Write a quickstart guide: "How to use AIEKP with Cursor / Claude Code".

---

## 6. Technology Stack

| Library | Purpose |
|---|---|
| `tiktoken` | Token counting for OpenAI-compatible estimates |
| `pyperclip` (CLI) | Clipboard support for a future `--clipboard` flag |
| Existing Context Engine | Query-scoped context assembly |
| Existing Neo4j client | Graph data retrieval |

---

## 7. Use Cases & Examples

### Use Case 1: Developer using Claude Code

```bash
# 1. Export context for the auth module
aiekp export --scope module:auth --format markdown --output /tmp/auth-context.md

# 2. Copy and paste into Claude
cat /tmp/auth-context.md | pbcopy
# → Paste into Claude: "Based on this context, add OAuth2 Google login..."
```

### Use Case 2: Cursor IDE Integration (future)

AIEKP can become a **Cursor MCP Server**:
```json
// .cursor/mcp.json
{
  "mcpServers": {
    "aiekp": {
      "url": "http://localhost:8000/graph/prompt",
      "auth": "Bearer <token>"
    }
  }
}
```

### Use Case 3: CI/CD PR Review

```yaml
# .github/workflows/pr-review.yml
- name: Get codebase context
  run: aiekp export --scope file:$CHANGED_FILES --format json --output context.json
- name: AI Review
  run: claude-code review --context context.json
```

---

## 8. Acceptance Criteria

- [ ] `GET /graph/export?format=prompt_context` returns valid Markdown in under 5 seconds.
- [ ] `GET /graph/prompt?q=<query>` returns relevant context that does not exceed `max_tokens`.
- [ ] `aiekp export --format markdown` prints correct output to stdout or to a file.
- [ ] VSCode: right-click a file → "AIEKP: Copy Context for This File" → clipboard contains content.
- [ ] The `prompt_context` output can be pasted into Claude and produces a useful architectural answer.
- [ ] All exports are correctly filtered by `tenant_id`.

---

## 9. Out of Scope

- Native MCP server protocol (Cursor/Claude integration via MCP) — future Phase 22.
- PDF export.
- Real-time context streaming over WebSocket.
- Multi-file diff context (PR review mode) — future.
