# Plan Step and Dependency Model (Step 45)

- **Step Kinds**: `analysis`, `information-gathering`, `content-generation`, `content-editing`, `code-generation`, `code-review`, `data-transformation`, `decision`, `human-review`, `configuration`, `validation`, `future-tool-operation`, `future-agent-operation`.
- **DAG Rules**: Kahn's algorithm rejects cycles, self-dependencies, duplicate edges, references to removed steps, and depth > 20.
