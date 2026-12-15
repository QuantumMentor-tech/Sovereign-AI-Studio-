# Extension Permission Model

- Deny by default; every permission is scope-bounded and revocable.
- Allowlisted permissions: `extension.metadata.read`, `extension.invoke`, `mcp.connect.local`, `mcp.connect.remote`, `mcp.tools.discover`, `mcp.resources.discover`, `mcp.prompts.discover`, `mcp.tool.invoke`, `mcp.resource.read`, `mcp.prompt.use`, `plugin.runtime.start`, `plugin.workspace.read`, `plugin.workspace.write-proposal`, `plugin.network.public`, `plugin.credential.use`, `plugin.audit.read-own`.
- Prohibited permissions (`plugin.database.direct`, `plugin.renderer.inject`, `plugin.main-process.execute`, `plugin.backend.import`, `plugin.credential.export`, `plugin.all-workspaces`, `plugin.private-network`, `plugin.system.modify`) are rejected immediately.
