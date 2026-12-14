---
name: OpenCode Usage Report
description: Export OpenCode token usage by model and count rate-limit and connection failures in the local log
---

# OpenCode Usage Report

Use this skill when asked to summarize OpenCode token usage or count rate-limit/quota and connection-failure log messages. It does not report general provider errors.

The script requires the `opencode` executable on `PATH`, a readable `~/.local/share/opencode/log/opencode.log`, and pandas. If pandas is missing, install the skill dependency with:

```sh
python3 -m pip install -r "$HOME/.config/opencode/skills/opencode-usage-report/requirements.txt"
```

Run the bundled script from the user's working directory so the CSV files are written there:

```sh
python3 "$HOME/.config/opencode/skills/opencode-usage-report/scripts/opencode_usage_report.py"
```

The script writes:

- `opencode_tokens_by_model.csv`, with one row per provider/model. Token totals combine variants, and the `variants` column lists observed variants separated by semicolons (blank if no variant is reported). Token columns distinguish input, output, reasoning, cache reads, and cache writes. `total_tokens` is the sum of those five token-count columns; the file also includes steps and cost, with cost values summed using decimal arithmetic.
- `opencode_log_event_counts.csv`, with counts of log lines marked WARN, ERROR, or FATAL (recognized in `level=...`, `level: ...`, or JSON `"level": "..."` form) and matching the `rate_limit_or_quota` or `connection_failure` category. These are line-match counts, not unique incidents or confirmed outages; retries may produce multiple lines, and one line may match both categories.

With no period flag, the script leaves range selection to the installed CLI's `opencode stats --full` default (the tested CLI reports the current calendar year to date). Use at most one of `--all-time`, `--days N`, or `--year YYYY`: `--all-time` includes lifetime usage, `--days N` selects the last N days (`--days 0` means today; negative values are rejected), and `--year YYYY` selects that calendar year (years outside 1–9999 are rejected). Use `--project ID` (or `--project .` for the current project) to filter token usage to one project.

The project filter applies only to token usage. The log scan always reads `~/.local/share/opencode/log/opencode.log` (unless `--log-file` is set) and reports global counts for all projects, so its counts cannot be correlated with the project-filtered token rows. OpenCode's stats JSON does not expose a per-project breakdown in the all-projects result.

Use `--output-dir PATH` to choose another output directory and `--log-file PATH` to scan a different log file.
