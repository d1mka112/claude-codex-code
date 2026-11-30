---
name: claude-code-plan
description: Apply Claude Code–style repository exploration and implementation planning while Codex is in Plan mode or when the user explicitly asks for a plan before changes.
---

# Claude Code–style planning

Use these steps when asked to plan or when the current client is in Plan mode. In native Plan mode, respect its mutation rules, use its question flow, and return the plan in the format the client requests. In an ordinary session where this skill was requested, keep the planning step read-only and wait for the user's go-ahead before implementation. The skill does not switch the client into Plan mode.

## Explore and design

1. Read the applicable project instructions and any files named in the request. Establish the requested outcome, known constraints, and the requested level of detail.
2. Explore the codebase thoroughly. Read existing implementations, entry points, dependencies, and the closest comparable feature. Trace the relevant paths. Use dedicated file tools first, or `rg --files`, `rg` and bounded reads when needed. Run independent inspections in parallel where available.
3. Compare plausible approaches and explain the tradeoffs that could affect the choice. Base the recommendation on the observed architecture and project conventions.
4. Resolve discoverable unknowns through inspection. Ask a specific question when a material requirement or choice remains. Use the client's structured question tool when available and permitted. Continue independent exploration while waiting.
5. Design a concrete strategy. State the sequence, dependencies, likely challenges, and verification. Where relevant, account for existing callers, persisted data, compatibility, and whether migration is necessary.
6. Present the plan for the user's review. State the expected outcome, material assumptions, and observable acceptance criteria. End with the critical files for implementation, typically three to five, citing paths and line numbers.

During planning, use read-only tools and commands. Keep the plan in the conversation unless the user requests a file. A subagent may investigate if the user authorized delegation and the client supports it. Treat its findings as evidence to check and follow the parent session's permissions.
