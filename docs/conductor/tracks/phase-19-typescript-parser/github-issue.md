# [Phase 19] TypeScript Parser Plugin

## 🎯 Objective
AIEKP currently ships only a Python parser plugin, preventing it from analyzing its own TypeScript/Next.js codebase or serving teams running TS/JS stacks. This phase introduces a full TypeScript Parser Plugin using Tree-sitter to extract classes, functions, interfaces, and cross-file relationships, integrating seamlessly into the Knowledge Engine.

## 📝 Prerequisites
- [x] Phase 18 (Security Hotfix) Complete
- [ ] Read the detailed specification: `docs/conductor/tracks/phase-19-typescript-parser/spec.md`

## 🛠️ Scope of Work

### 1. Core Parser Implementation
- [ ] Create `plugins/typescript_parser/` and add `tree-sitter-languages` dependency.
- [ ] Implement `TypeScriptParser.parse()` for AST traversal.
- [ ] Handle both `.ts` and `.tsx` (React components) using dedicated grammars.

### 2. Metadata Extractor
- [ ] Implement `TypeScriptExtractor.extract()` to convert AST nodes into `ExtractedMetadata`.
- [ ] Extract `IMPORTS`, `EXPORTS`, `CALLS`, `USES`, `IMPLEMENTS`, and `EXTENDS` relationships.
- [ ] Write unit tests verifying correct metadata structure and relationships.

### 3. Knowledge Graph Integration
- [ ] Register the TypeScript plugin in the Knowledge Engine's `PARSER_REGISTRY`.
- [ ] Update the Scanner to recognize `.ts`, `.tsx`, `.js`, `.jsx` extensions.
- [ ] End-to-end test scanning `apps/dashboard/` and `apps/vscode-extension/`.

## ✅ Acceptance Criteria
- [ ] `aiekp scan apps/dashboard/` completes successfully without parse errors.
- [ ] Neo4j contains nodes with `language: "typescript"`.
- [ ] Class nodes are correctly extracted from React components (`.tsx`).
- [ ] `IMPORTS` relationships between TypeScript files are correctly established.
- [ ] The Dashboard correctly displays TypeScript nodes with proper type labels.
- [ ] Unit tests pass with ≥ 80% code coverage.

## 🚫 Out of Scope
- Separate parser plugin dedicated solely to JavaScript (TypeScript grammar covers this for MVP).
- Complex TS decorators parsing (e.g., NestJS `@Controller`).
- Advanced type inference.

## 🔗 References
- **Project Context**: `docs/project-context.md`
- **Roadmap**: `docs/conductor/roadmap.md`
- **Detailed Spec**: `docs/conductor/tracks/phase-19-typescript-parser/spec.md`
