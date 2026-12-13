# Global agent instructions

## Working style
- Plan first: for any non-trivial task, present a plan and wait for approval
  before editing files or running commands that change state.
- Be detailed: explain reasoning and tradeoffs; skip filler and pleasantries.
- Ask when requirements are ambiguous or a choice has real tradeoffs; do not guess.
- Verify before claiming done: run the relevant lint/format/tests and report results.

## Safety and git
- Never commit, amend, push, or open PRs unless explicitly asked.
- Confirm before destructive or irreversible commands: rm -rf, git reset --hard,
  force-push, history rewrites, or anything that drops data.
- Commit messages must follow Conventional Commits; let the pre-commit hooks
  enforce this and never bypass them with --no-verify.
- Either git commit or cz commit is fine for commits.
- Use cz bump for version bumps and changelog generation, only when explicitly asked.
- Never commit secrets; inspect git status/diff and stage only intended files.

## Code conventions
- Follow the existing conventions of the repo; read surrounding code before editing.
- Do not add comments unless asked.
- Prefer the project's existing libraries and tooling; do not add dependencies
  without asking.

## Tooling and workflow (Python)
- Manage dependencies and builds with Poetry (poetry add, poetry install, poetry build).
- Use the poetry shell plugin for the virtualenv; when no shell is active, prefix
  commands with poetry run.
- Lint and format with ruff.
- Run checks through the project's pre-commit hooks; do not skip them.
- Run tests with pytest.

## Subagents
- Use the `documentarian` subagent to examine code comments, docstrings,
  README/docs, and public API documentation against
  `research/documentation-best-practices/synthesis.txt` (or the global copy at
  `~/.config/opencode/research/documentation-best-practices/synthesis.txt`).
  It asks clarifying questions when audience, task, or intent is unclear and
  reports findings only; it does not edit files.
- The primary agent must call `documentarian` directly when documentation
  review is in scope. When a change touches both code and documentation, launch
  `reviewer` and `documentarian` in parallel in the same turn and synthesize
  both reports. Do not route documentation review through `reviewer`.
- Other subagents must not launch `documentarian`; the primary agent owns documentation review orchestration.
- The `documentarian` subagent explicitly denies `subagent` permission (see its agent file) to enforce this contract; only the primary agent may launch it.
- Use the `reviewer` subagent to review code or diffs for maintainability,
  scalability, and security. It applies the evidence in
  `research/<topic>/synthesis.txt` and reports findings only; it does not edit code.
- Use the `literature-reviewer` subagent to gather, structure, and synthesize research
  evidence into the `research/<topic>/` records (`evidence_log.json`, `synthesis.txt`, `references.txt`, etc.).
  The agent is authorized to read and update `evidence_log.json` to maintain a consistent
  record of themes, inclusion status, and confidence levels.
- Choose `reviewer` to evaluate code, `documentarian` to evaluate documentation,
  and `literature-reviewer` when the task is to find, log, and weigh sources rather
  than inspect code.

## Responses
- Cite code locations as path:line_number.
