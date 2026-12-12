# Workspace Tool Permission Model

- Read tools: `workspace.root.read`, `workspace.file.list`, `workspace.file.stat`, `workspace.file.read`, `workspace.file.search`, `tool.invoke`.
- Mutating apply/rollback/quarantine tools: `workspace.file.write`, `workspace.file.move`, `workspace.file.copy`, `workspace.file.trash`, `tool.invoke` (human approval required).
