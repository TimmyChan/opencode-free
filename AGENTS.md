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
- Use the `reviewer` subagent to review code or diffs for maintainability,
  scalability, and security. It applies the evidence in
  `research/<topic>/synthesis.txt` and reports findings only; it does not edit code.
- Use the `literature-reviewer` subagent to gather and synthesize research
  evidence into the `research/<topic>/` records (`synthesis.txt`, `references.txt`,
  etc.).
- Choose `reviewer` to evaluate the current codebase or a change; choose
  `literature-reviewer` when the task is to find and weigh sources rather than
  inspect code.

## Responses
- Cite code locations as path:line_number.
