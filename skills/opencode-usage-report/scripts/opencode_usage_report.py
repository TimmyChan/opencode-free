from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path
from typing import Any

ERROR_LEVEL_PATTERN = re.compile(
    r"(?:\blevel\s*[=:]\s*|[\"']level[\"']\s*:\s*)[\"']?(?:WARN|ERROR|FATAL)\b",
    re.IGNORECASE,
)
URL_PATTERN = re.compile(r"https?://\S+", re.IGNORECASE)
RATE_LIMIT_PATTERN = re.compile(
    r"rate[\s_-]?limits?|(?:quota.{0,30}(?:exceeded|reached)|(?:exceeded|reached).{0,30}quota)|"
    r"too many requests|\bHTTP\s*429\b|\bstatus(?:\s+code)?\s*[=:]?\s*429\b|"
    r"\b429\s+(?:too many requests|rate limit)|"
    r"(?:free\s+)?usage\s+limit\s+reached|insufficient\s+credits",
    re.IGNORECASE,
)
CONNECTION_FAILURE_PATTERN = re.compile(
    r"fail(?:ed|ure)?(?:\s+to)?\s+connect|(?:could not|unable to)\s+connect|"
    r"connection\s+(?:refused|failed|failure|error|timed out|timeout)|"
    r"\bECONN[A-Z]*\b|\bEHOSTUNREACH\b|\bENETUNREACH\b|\bETIMEDOUT\b|"
    r"\bUND_ERR_CONNECT_TIMEOUT\b|\bENOTFOUND\b|\bEAI_AGAIN\b|"
    r"network error|fetch failed|socket hang up|socket .*disconnected",
    re.IGNORECASE,
)
TOKEN_COLUMNS = [
    "provider_id",
    "model_id",
    "variants",
    "steps",
    "input_tokens",
    "output_tokens",
    "reasoning_tokens",
    "cache_read_tokens",
    "cache_write_tokens",
    "total_tokens",
    "cost",
    "project_filter",
]
LOG_COLUMNS = ["category", "matching_log_lines", "project_scope"]


def build_stats_command(args: argparse.Namespace) -> list[str]:
    command = ["opencode", "stats", "--full", "--json"]
    if args.all_time:
        command.append("--all")
    if args.days is not None:
        command.extend(["--days", str(args.days)])
    if args.year is not None:
        command.extend(["--year", str(args.year)])
    if args.project:
        command.extend(["--project", args.project])
    return command


def numeric_value(
    value: Any, field: str, model_index: int, *, integer: bool = False
) -> int | Decimal:
    if value is None:
        return 0
    if integer:
        if type(value) is not int:
            raise TypeError(f"stats.models[{model_index}].{field} must be an integer")
        if value < 0:
            raise ValueError(
                f"stats.models[{model_index}].{field} must be non-negative"
            )
        return value
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise TypeError(f"stats.models[{model_index}].{field} must be numeric")
    amount = value if isinstance(value, Decimal) else Decimal(str(value))
    if not amount.is_finite() or amount < 0:
        raise ValueError(
            f"stats.models[{model_index}].{field} must be finite and non-negative"
        )
    return amount


def extract_model_rows(
    stats: dict[str, Any], project_filter: str
) -> list[dict[str, Any]]:
    model_entries = stats.get("models")
    if not isinstance(model_entries, list):
        raise TypeError("stats.models must be a list")

    models: dict[tuple[str, str], dict[str, Any]] = {}
    token_fields = (
        "input_tokens",
        "output_tokens",
        "reasoning_tokens",
        "cache_read_tokens",
        "cache_write_tokens",
    )

    for index, item in enumerate(model_entries):
        if not isinstance(item, dict) or not isinstance(item.get("model"), dict):
            raise TypeError(f"stats.models[{index}].model must be an object")

        model = item["model"]
        provider_id = model.get("providerID")
        model_id = model.get("id")
        if not isinstance(provider_id, str):
            raise TypeError(f"stats.models[{index}].model.providerID must be a string")
        if not provider_id:
            raise ValueError(
                f"stats.models[{index}].model.providerID must not be empty"
            )
        if not isinstance(model_id, str):
            raise TypeError(f"stats.models[{index}].model.id must be a string")
        if not model_id:
            raise ValueError(f"stats.models[{index}].model.id must not be empty")

        tokens = item.get("tokens")
        if not isinstance(tokens, dict):
            raise TypeError(f"stats.models[{index}].tokens must be an object")
        cache = tokens.get("cache", {})
        if cache is None:
            cache = {}
        if not isinstance(cache, dict):
            raise TypeError(f"stats.models[{index}].tokens.cache must be an object")
        variant = model.get("variant")
        if variant is not None and not isinstance(variant, str):
            raise TypeError(f"stats.models[{index}].model.variant must be a string")

        key = (provider_id, model_id)
        if key not in models:
            models[key] = {
                "provider_id": provider_id,
                "model_id": model_id,
                "variants": set(),
                "steps": 0,
                **{field: 0 for field in token_fields},
                "cost": Decimal(0),
                "project_filter": project_filter,
            }

        row = models[key]
        if variant:
            row["variants"].add(variant)
        row["steps"] += numeric_value(item.get("steps"), "steps", index, integer=True)
        row["input_tokens"] += numeric_value(
            tokens.get("input"), "tokens.input", index, integer=True
        )
        row["output_tokens"] += numeric_value(
            tokens.get("output"), "tokens.output", index, integer=True
        )
        row["reasoning_tokens"] += numeric_value(
            tokens.get("reasoning"), "tokens.reasoning", index, integer=True
        )
        row["cache_read_tokens"] += numeric_value(
            cache.get("read"), "tokens.cache.read", index, integer=True
        )
        row["cache_write_tokens"] += numeric_value(
            cache.get("write"), "tokens.cache.write", index, integer=True
        )
        row["cost"] += numeric_value(item.get("cost"), "cost", index)

    rows = []
    for row in models.values():
        row["variants"] = ";".join(sorted(row["variants"]))
        row["total_tokens"] = sum(row[field] for field in token_fields)
        rows.append(row)
    return rows


def has_failure_level(line: str) -> bool:
    try:
        record = json.loads(line)
    except json.JSONDecodeError:
        record = None
    if isinstance(record, dict):
        level = record.get("level", record.get("severity"))
        if isinstance(level, str):
            return level.upper() in {"WARN", "ERROR", "FATAL"}
    return bool(ERROR_LEVEL_PATTERN.search(line))


def count_log_events(
    log_lines: Iterable[str], project_scope: str
) -> list[dict[str, Any]]:
    counts = {"rate_limit_or_quota": 0, "connection_failure": 0}
    for line in log_lines:
        if not has_failure_level(line):
            continue
        searchable_line = URL_PATTERN.sub(lambda match: " " * len(match.group()), line)
        if RATE_LIMIT_PATTERN.search(searchable_line):
            counts["rate_limit_or_quota"] += 1
        if CONNECTION_FAILURE_PATTERN.search(searchable_line):
            counts["connection_failure"] += 1
    return [
        {
            "category": category,
            "matching_log_lines": count,
            "project_scope": project_scope,
        }
        for category, count in counts.items()
    ]


def non_negative_days(value: str) -> int:
    days = int(value)
    if days < 0:
        raise argparse.ArgumentTypeError("days must be zero or greater")
    return days


def calendar_year(value: str) -> int:
    year = int(value)
    if not 1 <= year <= 9999:
        raise argparse.ArgumentTypeError("year must be between 1 and 9999")
    return year


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Export OpenCode token usage by model and count log failures."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path.cwd(),
        help="Directory for the generated CSV files (default: current directory).",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=Path.home() / ".local/share/opencode/log/opencode.log",
        help="OpenCode log file to scan.",
    )
    parser.add_argument(
        "--project",
        help="Optional project ID to pass to opencode stats (use . for the current project).",
    )
    period = parser.add_mutually_exclusive_group()
    period.add_argument(
        "--all-time", action="store_true", help="Include lifetime statistics."
    )
    period.add_argument(
        "--days",
        type=non_negative_days,
        help="Limit statistics to the last N days; 0 means today.",
    )
    period.add_argument(
        "--year", type=calendar_year, help="Limit statistics to a calendar year."
    )
    return parser.parse_args(argv)


def main() -> int:
    args = parse_args()
    try:
        with args.log_file.expanduser().open(
            encoding="utf-8", errors="replace"
        ) as log_file:
            log_rows = count_log_events(log_file, "all projects")
    except OSError as error:
        print(f"Cannot read OpenCode log {args.log_file}: {error}", file=sys.stderr)
        return 2

    command = build_stats_command(args)
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True)
    except FileNotFoundError:
        print("Could not find the opencode executable on PATH.", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as error:
        print(
            error.stderr.strip() or f"Command failed: {' '.join(command)}",
            file=sys.stderr,
        )
        return error.returncode or 1

    try:
        stats = json.loads(result.stdout, parse_float=Decimal)
        if not isinstance(stats, dict):
            raise TypeError("stats output must be a JSON object")
        project_filter = args.project or "all"
        token_rows = extract_model_rows(stats, project_filter)
    except (json.JSONDecodeError, TypeError, ValueError) as error:
        print(f"Could not parse OpenCode stats: {error}", file=sys.stderr)
        return 2

    try:
        import pandas as pd
    except ImportError:
        print(
            "pandas is required; install it with: python3 -m pip install -r "
            '"$HOME/.config/opencode/skills/opencode-usage-report/requirements.txt"',
            file=sys.stderr,
        )
        return 2

    try:
        output_dir = args.output_dir.expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)
        token_path = output_dir / "opencode_tokens_by_model.csv"
        log_path = output_dir / "opencode_log_event_counts.csv"
        pd.DataFrame(token_rows, columns=TOKEN_COLUMNS).to_csv(token_path, index=False)
        pd.DataFrame(log_rows, columns=LOG_COLUMNS).to_csv(log_path, index=False)
    except (OSError, TypeError, ValueError) as error:
        print(f"Could not write CSV output: {error}", file=sys.stderr)
        return 2

    print(f"Wrote {len(token_rows)} model rows to {token_path}")
    print(f"Wrote log event counts to {log_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
