[![Works with OpenCode](https://opencode.ai/brand/badges/opencode-works-with-a-light-20.svg)](https://opencode.ai)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=flat&logo=google%20gemini&logoColor=white)](https://aistudio.google.com/)
[![DeepSeek](https://img.shields.io/badge/DeepSeek-%235786FE.svg?style=flat&logo=deepseek&logoColor=white)](https://deepseek.com/)

# opencode-free

I remember being a broke graduate student, so I'll make sure my setup is as close to free as possible.

This repository is my global [OpenCode](https://opencode.ai/docs/) configuration: the instructions, agents, and research records I use every day. I keep it versioned so the setup is reproducible and the reasoning behind each agent is inspectable.

## Quick Start

1. Install OpenCode (if not already):
   ```bash
   curl -fsSL https://opencode.ai/install.sh | bash
   ```
2. Authenticate any required providers (e.g., Cloudflare) with the interactive helper:
   ```bash
   opencode connect
   ```
3. Load this configuration:
   ```bash
   opencode init
   ```
4. Verify the setup:
   ```bash
   opencode status
   ```
5. Start a session and try a free model:
   ```bash
   opencode chat gemma-4b
   ```

The commands above use the free‑tier models listed in `opencode.jsonc`. Adjust the model name as desired.

> `README.md` is for humans. OpenCode loads `AGENTS.md`, not this file. Keeping this README here does not change agent behavior.

## Model citations

This setup was built with free-tier models. Credit where it is due:

| Model | Contribution | Durable evidence |
| --- | --- | --- |
| **Google Gemini 4 Hydrogen (free)** | Early configuration experiments, Git/SSH setup, literature-review methodology | `376501c`, `opencode.jsonc`, local sessions "Git SSH key authentication setup" and "Literature review methodology analysis" |
| **OpenRouter Free Models** | Added 7 new free models (Nemotron 3.5 Lightning, Gemma 4 variants, LFM3-1.7B) | `opencode.jsonc` |
| **DeepSeek V4.1 Flash Free** (OpenCode) | `AGENTS.md`, reviewer, software-engineering research, V2 migration, documentarian, this README | `f10d305`, `dc3c6fb`, `a0d722e`, `7d03167` |
## API documentation and limits

| Provider | API Docs | Rate Limit Information |
| --- | --- | --- |
| **Google Gemini** | [AI Studio Docs](https://aistudio.google.com/docs/) | [AI Studio Rate Limits](https://aistudio.google.com/docs/rate-limits) (Per-project) |
| **Groq** | [GroqDocs](https://console.groq.com/docs/) | [Groq Rate Limits](https://console.groq.com/docs/rate-limits) (Per-organization) |
| **Cloudflare Workers AI / AI Gateway** | [Cloudflare AI Docs](https://developers.cloudflare.com/workers-ai/) | [Cloudflare Rate Limits](https://developers.cloudflare.com/workers-ai/platform/pricing-and-limits/) |

*Note: Free-tier rate limits are subject to change and are evaluated at the project or organization level. The exact limits for your specific account are always available in the respective provider's console settings. Validated as of December 13, 2026.*
| **ChatGPT (free tier)** | General advising that is not agentic coding, outside OpenCode; no local transcript | [OpenAI free tier docs](https://openai.com/pricing) |

Local session IDs are not durable outside this machine, so the commit history and files above are the citations that matter.

## The Subagents

This repository defines specialized subagents to handle complex tasks:

- **`reviewer`**: Evaluates code and diffs for maintainability, scalability, and security. It draws from the software-engineering synthesis.
- **`documentarian`**: Examines documentation for accuracy and consistency. It uses the documentation-best-practices synthesis to review comments, docstrings, and README files.
- **`literature-reviewer`**: Acts as the research factory; it performs systematic searches, records evidence, and generates syntheses for other agents.
- **`free-api-scanner`**: Scans the web for free inference models and APIs, maintaining structured records of availability and rate limits.
- **`machine-spirit`**: A themed interface (Adeptus Mechanicus) for exploratory web research (`websearch`, `webfetch`) and local reading tasks.

Each agent is defined in the `agents/` directory with specific permissions, a concise description, and tool access limits.

## How the setup evolved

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

## The literature-reviewer to documentarian pipeline

The `literature-reviewer` is the factory; the `documentarian` is the product.

1. The literature-reviewer follows a fixed workflow: **Plan → Search → Record → Read → Synthesize.**
2. It creates a topic folder under `research/<topic>/`, writes a checklist before searching, logs every query, triages sources by access status, and cites only what it actually inspected.
3. The resulting synthesis separates evidence, interpretation, and uncertainty and ends with an integrated practice checklist.
4. The documentarian prompt encodes that checklist as review rules, with section references back to the synthesis.

The original design had `reviewer` launching `documentarian` as a nested subagent. That was changed to **primary agent → documentarian** for three reasons:

- `AGENTS.md` is an instruction file and cannot call tools; the primary agent is the actual caller.
- Direct orchestration gives the documentarian the full user task and change intent, not the reviewer's summary.
- Clarifying questions surface in the main session, and documentation review can run in parallel with code review.

For changes that touch both code and documentation, the primary agent launches `reviewer` and `documentarian` in parallel and synthesizes both reports. The reviewer's `subagent` permission is denied, so it cannot launch the documentarian itself. No `experimental.subagent_depth` setting is needed.

## Free-tier notes

- The free model list is maintained in `opencode.jsonc` (including Gemini, Gemma, and OpenRouter variants). Refer to that file as the single source of truth rather than relying on a static enumeration.
- **Adding Cloudflare API Keys / Gateways**:
  - The easiest way to add and manage authentication in OpenCode is using the interactive command:
    ```bash
    opencode connect
    ```
    or specific provider flows such as `opencode auth cloudflare-ai-gateway`.
  - Alternatively, configure via environment variables (e.g., `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_GATEWAY_ID`, and `CF_AIG_TOKEN` for Cloudflare AI Gateway, or `CLOUDFLARE_API_KEY` for Workers AI) or custom provider settings in `opencode.jsonc`.
- Free tiers still have quotas, rate limits, and availability changes. The failed `gemini-4-neon` session is a reminder that a model name in a session is not a guarantee it will work next time.
- The local OpenCode session database records under $1 of logged usage across this setup. That is metadata, not a bill.
- The planned local RAG layer deliberately avoids paid embedding and vector-database APIs.
- OpenRouter now includes 8 free text models: Flint 1.1, Muse Ember 1.1, Nemotron 3 Ultra, Nemotron 3.5 Lightning, Gemma 4 26B A4B, Gemma 4 31B, and LFM3-1.7B, with provider policies configured.

## Security notes

`service.json` belongs to the OpenCode background service. It contains the password that local clients use to authenticate to the service API. It is machine-local and must never be committed.

If it leaks:

```bash
opencode service set password "$(openssl rand -base64 32)"
opencode service start
```

Changing a service setting stops the background server and can cancel in-flight work. Changing the password also signs out web and pairing sessions. A standalone `opencode serve` process uses `OPENCODE_PASSWORD` instead.

## Known rough edges

- `literature-reviewer.md` has `steps: 10`. The documentation review repeatedly hit that ceiling and needed multiple resumes. Deep reviews need a larger step budget or smaller bounded passes.
- The research is evidence-weighted but not exhaustive. Paywalls, missing subscription databases, and abstract-only sources limit coverage.
- Free model names and availability drift. Re-check provider configuration before assuming a model still works.
- This README is documentation, not an instruction source. Agent behavior lives in `AGENTS.md` and the files under `agents/`.

## Future plans

The next project is a small, free, local MCP RAG service for agent context:

- **Scraper:** collect selected local docs and web pages with `httpx` and `trafilatura`, falling back to `BeautifulSoup` or Playwright only when needed.
- **Vectorization:** embed chunks locally with a small sentence-transformer model, so no paid embedding API is required.
- **Storage and search:** keep documents, chunks, metadata, and vectors in SQLite, with keyword search and vector search combined for retrieval.
- **MCP interface:** expose `search_context`, `get_chunk`, and `list_sources` over a local stdio MCP server, then register it in OpenCode under `mcp.servers`.

The sequence is deliberately incremental: start with keyword search over local files, add local embeddings, wrap the search in MCP, then evaluate retrieval quality and add prompt-injection hardening. This is a plan, not an implemented feature.

## Repository layout

```text
~/
├── AGENTS.md            # Global working preferences & routing
├── README.md            # Human-readable setup & docs
├── opencode.jsonc       # Native V2 configuration
├── service.json         # Local service auth (untracked)
├── agents/              # Custom subagent definitions
│   ├── documentarian.md
│   ├── free-api-scanner.md
│   ├── literature-reviewer.md
│   ├── machine-spirit.md
│   └── reviewer.md
├── docs/                # Project guides (e.g., style.md)
├── research/            # Evidence-based research records
│   ├── documentation-best-practices/
│   ├── free-apis/
│   └── software-engineering-best-practices/
└── skills/              # Specialized agent skills
```

## Reproducing the setup

1. Place this directory at `~/.config/opencode`.
2. Make sure a Google provider key is configured for the free model list.
3. Start OpenCode; `AGENTS.md` and the agents load from the global config directory.
4. Keep `service.json` local and untracked.
5. Treat the research records as evidence, not as runtime configuration.

The configuration is intentionally small. Most of the value is in the instructions, the agent prompts, and the research records that justify them.
