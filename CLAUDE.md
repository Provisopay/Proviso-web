# CLAUDE.md

@AGENTS.md
@docs/Constraints.md
@docs/ARCHITECTURE_ESSENTIALS.md

The files above are the project rules. This file only adds notes for Claude Code. Put shared rules in `AGENTS.md`, not here.

## Working style

- Use plan mode for anything locked in `Constraints.md`, and for changes across more than three files.
- Do not load all of `ARCHITECTURE.md`, `PRD.md`, `FLOW.md` or `Decision.md`. Search for the section or requirement ID you need.
- Keep a task list for work with three or more steps.
- After a long session or a context summary, reread `docs/ARCHITECTURE_ESSENTIALS.md` before touching money code.

## Subagents

- Good uses: searching the code, reviewing a diff, and looking up library docs.
- Do not split one contract change across several agents.
- For money code, ask a fresh subagent to attack the diff before you report. Give it the diff and `AGENTS.md`, not your reasoning. Ask it to find double payment, missing authorization, wrong state, stuck funds and stale roles.

## Permissions

- Do not work around a blocked command or a failed hook. Report it.
- Never read `.env` files or key folders. Use `.env.example` to learn variable names.

## Before you finish

1. Run the repo's check command in this session.
2. Review `git diff` for unrelated changes and secrets.
3. Update `ROADMAP.md` and run `python3 scripts/roadmap.py --write`. Do this before reporting, without being asked.
4. Use the final report format from `AGENTS.md`.
