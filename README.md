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

## Agents

This repository defines specialized subagents for complex tasks:

- [`reviewer`](agents/reviewer.md): Evaluates code and diffs for maintainability, scalability, and security.
- [`documentarian`](agents/documentarian.md): Reviews documentation against the documentation-best-practices synthesis.
- [`literature-reviewer`](agents/literature-reviewer.md): Searches, records, reads, and synthesizes research evidence.
- [`free-api-scanner`](agents/free-api-scanner.md): Finds free inference models and APIs and maintains structured availability and rate-limit records.
- [`machine-spirit`](agents/machine-spirit.md): Provides a themed interface for exploratory web research and local reading tasks.

Agent definitions live under `agents/`; runtime behavior is driven by `AGENTS.md` and the agent files, not this README.

## Skills

- [`opencode-usage-report`](skills/opencode-usage-report/SKILL.md): Summarizes OpenCode token usage by provider/model and counts rate-limit/quota and connection-failure log messages. It writes `opencode_tokens_by_model.csv` and `opencode_log_event_counts.csv`.

  The bundled script requires `opencode` on `PATH`, a readable `~/.local/share/opencode/log/opencode.log`, and pandas. It reports log-message counts, not unique incidents or confirmed outages.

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

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for configuration history and migration milestones.
