# Phase 19: TypeScript Parser Plugin

> **Context**: Read `docs/project-context.md` and `tracks/phase-2-parser/spec.md` before implementing.
> **Principle**: Plugin Everything — every language must be an independent plugin, never hard-coded into core.
> **Prerequisite**: Phase 18 (Security Hotfix) ✅ Done

---

## 1. Background & Motivation

AIEKP currently ships only a **Python parser plugin** (`plugins/python_parser/`). This creates a critical contradiction:

> _AIEKP is built inside a TypeScript/Next.js monorepo, yet its own codebase cannot be analyzed into the Knowledge Graph._

The vast majority of modern software stacks include TypeScript (Node.js backends, React/Next.js frontends, NestJS). Without a TypeScript parser, AIEKP cannot:

- Analyze its own codebase (`apps/dashboard/`, `apps/vscode-extension/`).
- Serve engineering teams running TypeScript/JavaScript stacks.
- Perform cross-language impact analysis (e.g., Python API → TypeScript Dashboard).

---

## 2. Goals

1. Implement a full **TypeScript Parser Plugin** using Tree-sitter.
2. Implement a **TypeScript Metadata Extractor** to extract classes, functions, interfaces, and imports.
3. Integrate the plugin cleanly into the existing Knowledge Engine pipeline (scanner → parser → extractor → graph).
4. Enable AIEKP to scan and index its own TypeScript/JavaScript codebase.

---

## 3. Scope — What Gets Extracted

### 3.1. Node Types (Neo4j)

| Node Label  | Python Equivalent | TypeScript Construct                    |
| ----------- | ----------------- | --------------------------------------- |
| `File`      | `File`            | Every `.ts`, `.tsx`, `.js`, `.jsx` file |
| `Class`     | `Class`           | `class Foo { ... }`                     |
| `Interface` | —                 | `interface IFoo { ... }`                |
| `TypeAlias` | —                 | `type Foo = ...`                        |
| `Function`  | `Function`        | `function foo()` / `const foo = () =>`  |
| `Method`    | `Method`          | Method inside a class                   |
| `Variable`  | —                 | `const`, `let`, `export const`          |
| `Enum`      | —                 | `enum Direction { ... }`                |

### 3.2. Relationship Types (Neo4j)

| Relationship | Description                                    |
| ------------ | ---------------------------------------------- |
| `CONTAINS`   | File → Class, Class → Method, File → Function  |
| `IMPORTS`    | File → File (via `import ... from '...'`)      |
| `IMPLEMENTS` | Class → Interface                              |
| `EXTENDS`    | Class → Class, Interface → Interface           |
| `CALLS`      | Function/Method → Function/Method              |
| `USES`       | Function → Type/Interface                      |
| `EXPORTS`    | File → Class/Function/Variable (named exports) |

### 3.3. Extracted Properties

**File node:**

- `path`, `name`, `language: "typescript"`, `tenant_id`, `hash`

**Class/Interface node:**

- `id`, `name`, `file_path`, `start_line`, `end_line`, `docstring`, `is_exported`, `is_abstract`

**Function/Method node:**

- `id`, `name`, `file_path`, `start_line`, `end_line`, `docstring`, `parameters`, `return_type`, `is_async`, `is_exported`

---

## 4. Architecture Design

### 4.1. Plugin Structure

```
plugins/
├── python_parser/          # ✅ Existing
│   └── src/python_parser/
│       ├── __init__.py
│       └── parser.py
└── typescript_parser/      # 🆕 Phase 19
    ├── pyproject.toml
    ├── src/
    │   └── typescript_parser/
    │       ├── __init__.py
    │       ├── parser.py         # Tree-sitter AST parsing
    │       └── extractor.py      # Metadata extraction from AST
    └── tests/
        └── test_parser.py
```

### 4.2. Interface Contract (aligned with Plugin Architecture)

The plugin must implement the `IParser` and `IExtractor` interfaces from `packages/parser_core/`:

```python
class TypeScriptParser(IParser):
    def parse(self, file_path: str, source_code: str) -> ASTResult:
        """Parse a TypeScript/TSX file into AST nodes."""
        ...


class TypeScriptExtractor(IExtractor):
    def extract(self, ast_result: ASTResult, file_path: str) -> ExtractedMetadata:
        """Extract structured metadata from the AST."""
        ...
```

### 4.3. Tree-sitter Integration

```python
# Uses tree-sitter-languages (all-in-one pre-compiled package)
from tree_sitter_languages import get_language, get_parser

TS_LANGUAGE = get_language("typescript")
TSX_LANGUAGE = get_language("tsx")

parser = get_parser("typescript")
tree = parser.parse(bytes(source_code, "utf8"))
```

### 4.4. Pipeline Integration

The existing scanner already has a `language_detector`. The parser registry needs to be extended:

```python
# packages/knowledge_engine/src/knowledge_engine/pipeline.py (or equivalent)
PARSER_REGISTRY = {
    ".py": PythonParser(),
    ".ts": TypeScriptParser(),  # 🆕
    ".tsx": TypeScriptParser(),  # 🆕
    ".js": TypeScriptParser(),  # 🆕 (tree-sitter-javascript)
    ".jsx": TypeScriptParser(),  # 🆕
}
```

---

## 5. Implementation Steps

### Phase 1: Core Parser (3–4 days)

- [ ] **1.1** Create `plugins/typescript_parser/` with `pyproject.toml`, add `tree-sitter-languages>=1.10` dependency.
- [ ] **1.2** Implement `TypeScriptParser.parse()`: traverse the AST and produce a raw node list (type, name, start_line, end_line).
- [ ] **1.3** Handle `.tsx` files (React components) — use the TSX grammar separately from the TS grammar.
- [ ] **1.4** Unit tests using fixture TypeScript files covering: class, interface, function, arrow function, and imports.

### Phase 2: Metadata Extractor (3–4 days)

- [ ] **2.1** Implement `TypeScriptExtractor.extract()`: convert raw AST nodes into `ExtractedMetadata` (classes, functions, imports, exports).
- [ ] **2.2** Extract `IMPORTS` relationships from `import ... from '...'` statements (static imports) and `require()` calls.
- [ ] **2.3** Extract `CALLS` relationships: detect function calls within function bodies.
- [ ] **2.4** Extract `IMPLEMENTS` / `EXTENDS` from class declarations.
- [ ] **2.5** Unit tests: verify the metadata structure is correct for sample TypeScript files.

### Phase 3: Knowledge Graph Integration (2–3 days)

- [ ] **3.1** Register the TypeScript plugin in the parser registry inside the Knowledge Engine.
- [ ] **3.2** Update the Scanner to recognize `.ts`, `.tsx`, `.js`, `.jsx` extensions.
- [ ] **3.3** End-to-end test: scan `apps/dashboard/` → verify nodes appear correctly in Neo4j.
- [ ] **3.4** End-to-end test: scan `apps/vscode-extension/` → verify nodes.
- [ ] **3.5** Verify cross-language relationships where applicable (e.g., Python importing a TypeScript-defined interface type).

### Phase 4: QA & Documentation (1–2 days)

- [ ] **4.1** Confirm `aiekp scan /path/to/ts-project` works end-to-end without errors.
- [ ] **4.2** Test against 3 sample TypeScript projects: Next.js, NestJS, plain Node.js.
- [ ] **4.3** Update root `README.md` — add TypeScript to the list of supported languages.
- [ ] **4.4** Update `plugins/typescript_parser/README.md`.

---

## 6. Technology Stack

| Library                           | Purpose                                                |
| --------------------------------- | ------------------------------------------------------ |
| `tree-sitter-languages`           | Pre-compiled Tree-sitter grammars for TS, TSX, and JS  |
| `tree-sitter`                     | Core Tree-sitter Python bindings                       |
| Existing `parser_core` interfaces | Ensures plugin compatibility with the Knowledge Engine |

---

## 7. Risks & Mitigations

| Risk                                             | Severity | Mitigation                                                                            |
| ------------------------------------------------ | -------- | ------------------------------------------------------------------------------------- |
| Complex dynamic imports / barrel re-exports      | High     | MVP handles static imports only; dynamic imports are a future enhancement             |
| Arrow function / anonymous function naming       | Medium   | Derive the name from the assigned variable (e.g., `const foo = () =>` → name = "foo") |
| TSX JSX syntax complexity                        | Medium   | Use the dedicated TSX grammar instead of the standard TS grammar                      |
| Performance with large TS codebases (>10k files) | Low      | Incremental scan (from Phase 1) only processes changed files                          |

---

## 8. Acceptance Criteria

- [ ] `aiekp scan apps/dashboard/` completes successfully with no parse errors.
- [ ] Neo4j contains nodes with `language: "typescript"` after scanning.
- [ ] Class nodes are correctly extracted from React components (`.tsx` files).
- [ ] `IMPORTS` relationships between TypeScript files are correct.
- [ ] `GET /graph/nodes` returns TypeScript nodes alongside Python nodes in the same graph.
- [ ] The Dashboard correctly displays TypeScript nodes with proper type labels.
- [ ] Unit tests pass with ≥ 80% code coverage for both the parser and extractor.

---

## 9. Out of Scope

- JavaScript-only (`.js`) parser as a separate plugin — the TypeScript grammar can handle it but is not a priority for this phase.
- Complex TypeScript decorators (NestJS `@Controller`, Angular `@Component`) — future enhancement.
- Type inference (inferring variable types from context) — too complex for MVP.
- Java, Go, Rust parsers — each will be a separate plugin in future phases.

---

## 10. GitHub Issue

**Title**: `[Feature] Phase 19: TypeScript Parser Plugin Implementation`

**Labels**: `enhancement`, `plugin`, `typescript`, `parser`

**Assignees**: `@agent`

**Description**:

### Background

AIEKP currently only supports Python parsing. As a Next.js/TypeScript monorepo, it's critical that AIEKP can parse its own codebase, as well as support standard TS/JS environments for users.

### Objectives

- Build a TypeScript AST parser using `tree-sitter`.
- Build a metadata extractor that pulls out `Class`, `Interface`, `Function`, `Method`, `Imports`, and handles JS/TS specific exports and arrow functions.
- Hook up the extracted metadata to the Neo4j Knowledge Graph with `IMPORTS`, `EXTENDS`, `IMPLEMENTS` and `CONTAINS` relationships.

### Tasks

- [x] Implement Tree-sitter AST parser (`plugins/typescript_parser`).
- [x] Implement AST Metadata Extractor for TypeScript (`plugins/typescript_extractor`).
- [x] Expand `metadata_extractor` data models (`is_exported`, `is_interface`, `extends`, `implements`).
- [x] Update Neo4j graph schemas to map cross-file `IMPORTS` and class heritage (`EXTENDS`/`IMPLEMENTS`).
- [x] Integrate with Qdrant vector payloads for RAG indexing.
- [x] Write parser and extractor unit tests.

### Acceptance Criteria

- Full parse capability for `.ts` and `.tsx` files.
- Accurate creation of structural edges in Neo4j.
- Passes all unit tests.
