# [Phase 20] Graph Export & AI Agent Context API

## 🎯 Objective
AIEKP aims to provide Engineering Memory to external AI ecosystems, rather than just being a closed-loop platform. This phase adds export endpoints and CLI/VSCode tools to allow developers to easily pipe structured codebase context directly into tools like Cursor, Claude Code, and Gemini CLI.

## 📝 Prerequisites
- [x] Phase 19 (TypeScript Parser) Complete
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-20-graph-export/spec.md`

## 🛠️ Scope of Work

### 1. Backend Export API
- [ ] Create `GET /graph/export` endpoint in `routers/export.py`.
- [ ] Implement `GraphSerializer` for 4 formats: `prompt_context`, `markdown`, `json`, `mermaid`.
- [ ] Support scope filtering (`all`, `file`, `module`, `class`) and `max_nodes` truncation.
- [ ] Add `GET /graph/prompt` for query-scoped context generation using the Context Intelligence Engine.

### 2. CLI Export Command
- [ ] Add `aiekp export` command to `apps/cli/src/aiekp_cli/main.py`.
- [ ] Support options like `--format`, `--scope`, `--query`, `--max-tokens`.
- [ ] Support printing to stdout for easy piping to AI CLIs.

### 3. VSCode Extension Integration
- [ ] Create `ContextExporter.ts` logic.
- [ ] Add "AIEKP: Copy Context for This File" context menu command.
- [ ] Add "AIEKP: Export Codebase Context" command palette option.

### 4. Dashboard Integration
- [ ] Add "Export" button in the Dashboard header with format dropdown.
- [ ] Support direct browser file downloads and short-URL generation.

## ✅ Acceptance Criteria
- [ ] `GET /graph/export?format=prompt_context` returns valid Markdown in under 5 seconds.
- [ ] `GET /graph/prompt?q=<query>` returns relevant context without exceeding token budget.
- [ ] `aiekp export --format markdown` prints correct output to stdout.
- [ ] VSCode right-click menu successfully copies context to the clipboard.
- [ ] `prompt_context` format can be pasted into Claude/Cursor to generate a useful architectural answer.
- [ ] All exports are correctly filtered by `tenant_id`.

## 🚫 Out of Scope
- Native MCP server protocol integration (planned for Phase 22).
- Real-time context streaming over WebSocket.
- Multi-file diff context (PR review mode).
- PDF export format.

## 🔗 References
- **Project Context**: `docs/project-context.md`
- **Roadmap**: `docs/conductor/roadmap.md`
- **Detailed Spec**: `docs/conductor/tracks/phase-20-graph-export/spec.md`
