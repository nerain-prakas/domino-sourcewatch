# Repository Working Instructions

## Sync before work

- Before making changes, inspect `git status --short --branch`.
- On a clean branch with an upstream, run `git pull --ff-only` before starting work.
- If the worktree is dirty, there is no upstream, or the pull cannot fast-forward, preserve all changes and stop to explain the situation. Never resolve this by resetting, stashing, rebasing, or force-pulling without the user's approval.

## Graphify after code changes

- For every source-code change, update the local Graphify knowledge graph before reviewing the change. Use `/graphify .` to create the graph if it does not exist; otherwise use `/graphify . --update` (or the equivalent installed Graphify CLI command).
- Use the updated graph to review the changed components and their callers/dependencies. Then review the actual diff and run the relevant tests; Graphify does not replace code review or testing.
- If Graphify is unavailable, state that the required graph update/review could not be completed. Do not claim it was done.
- Keep generated Graphify output in the change only when it is tracked or required by this repository; respect ignore rules.

The `graphify Docs` MCP server in `.vscode/mcp.json` provides Graphify documentation. It does not build or update the local project graph.
