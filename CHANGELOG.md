# Changelog

## Unreleased

### Added

- Added the `opencode-usage-report` skill for exporting token usage and counting rate-limit/quota and connection-failure log messages.

## Historical milestones

| Commit | Change |
| --- | --- |
| [376501c](https://github.com/TimmyChan/opencode-free/commit/376501c) | `feat: initial setup with hydrogen` — global `AGENTS.md` and first `opencode.jsonc` |
| [f10d305](https://github.com/TimmyChan/opencode-free/commit/f10d305) | `feat: first subagents, using deepseek/gemini` — `reviewer`, `literature-reviewer`, first research synthesis |
| [891d14f](https://github.com/TimmyChan/opencode-free/commit/891d14f) | `fix: research will go into subfolders by topic` — research records split per topic |
| [dc3c6fb](https://github.com/TimmyChan/opencode-free/commit/dc3c6fb) | `feat: literature review for documentarian` — documentation evidence review and records |
| [a0d722e](https://github.com/TimmyChan/opencode-free/commit/a0d722e) | `chore(config): migrate settings to native V2 format` — config and agent frontmatter migration |
| [7d03167](https://github.com/TimmyChan/opencode-free/commit/7d03167) | `feat(agents): add documentarian subagent` — documentation-review agent and orchestration rules |

### 1. Start with instructions

The first useful piece was `AGENTS.md`, not a plugin or a model setting. It encodes the working style that has held up:

- plan before non-trivial state changes;
- ask when requirements are ambiguous;
- verify before claiming done;
- follow the repository's existing conventions;
- never commit secrets or bypass hooks;
- cite code locations as `path:line_number`.

The first session also exposed a useful failure: the agent searched broadly through personal folders before asking what the setup was for. The fix was not a technical one. The instructions now emphasize scope, asking, and reading the surrounding project instead of guessing.

### 2. Keep the model layer free

`opencode.jsonc` configures a set of Google models labeled free, with Gemini 4 Hydrogen as the default and Gemini 3.5 Flash-Lite as the cheap title model. The file also limits tool output and controls context compaction so long sessions stay manageable.

"Free" is a quota, not a guarantee. Model availability changes, rate limits exist, and the free tier still needs a provider key. The point is to keep the marginal cost near zero, not to pretend the resources are unlimited.

### 3. Fix Git authentication

The repository originally used an HTTPS remote with a username and password. GitHub rejects account passwords for Git operations, so the session validated the existing RSA key, switched `origin` to SSH, added a global `insteadOf` rule for GitHub HTTPS URLs, pushed `main`, and set the upstream branch. The old HTTPS workflow was replaced without generating a new key.

### 4. Research before writing agents

Two literature reviews supply the evidence behind the agents:

| Review | Scope | Record |
| --- | --- | --- |
| Software engineering best practices | Maintainability, scalability, security, delivery practices | 20 search batches, ~70 sources, 470-line synthesis, graded practice set |
| Documentation best practices | Identifier names, comments, docstrings, broader documentation strategy | 10+ searches, 36 sources, 309-line synthesis, four thematic notes files |

Both reviews use the same record structure: `checklist.txt`, `searched.txt`, `to_read.txt`, `synthesis.txt`, and `references.txt`. Both include integrity checks so every cited source appears in the bibliography and inaccessible sources are not presented as read.

These are rapid literature reviews, not systematic reviews or meta-analyses. Many sources are abstract- or excerpt-level, and the evidence skews toward Java, open-source projects, students, and short tasks. The syntheses say so explicitly.

### 5. Build the reviewer from evidence

The `reviewer` subagent was created from the software-engineering synthesis. It reviews for maintainability, scalability, and security, separates evidence from interpretation and uncertainty, and cites synthesis sections rather than asserting generic "best practices."

The same pass found and fixed invalid YAML in `literature-reviewer.md`. That is a recurring lesson in this repo: configuration errors are cheap to catch with the parser and expensive to discover in a live session.

### 6. Migrate to native V2

The V2 migration was deliberately minimal:

- `small_model` became `agents.title.model`;
- `provider` became `providers`;
- `permission` maps became ordered `permissions` arrays;
- `bash` became `shell`;
- `task` became `subagent`;
- the obsolete `list` action was dropped;
- `external_directory: ask` was preserved from V1 behavior;
- todos remained disabled at the V2 default.

The migration was verified by reloading and checking the server log for config and agent warnings.

### 7. Turn research into the documentarian

The `documentarian` subagent is the clearest example of research becoming tooling. Its prompt is grounded in `research/documentation-best-practices/synthesis.txt`:

- comments should explain why, contracts, invariants, side effects, and warnings;
- docstrings should let a caller use a public API without reading the body;
- documentation should match audience and task;
- generated or LLM-assisted documentation needs accuracy review;
- stale or contradictory documentation is a defect.

The agent is read-only. It can ask clarifying questions when the repository cannot answer them, and it can run documentation tooling only with approval. It cannot edit files or launch other subagents.
