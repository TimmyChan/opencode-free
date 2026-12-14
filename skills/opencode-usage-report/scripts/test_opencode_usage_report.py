import contextlib
import csv
import io
import json
import subprocess
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import opencode_usage_report
from opencode_usage_report import (
    build_stats_command,
    count_log_events,
    extract_model_rows,
    parse_args,
)


class CsvDataFrame:
    def __init__(self, rows: list[dict[str, object]], columns: list[str]) -> None:
        self.rows = rows
        self.columns = columns

    def to_csv(self, path: Path, index: bool) -> None:
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.columns)
            writer.writeheader()
            writer.writerows(self.rows)


class FailingDataFrame:
    def __init__(self, rows: list[dict[str, object]], columns: list[str]) -> None:
        pass

    def to_csv(self, path: Path, index: bool) -> None:
        raise ValueError("CSV serialization failed")


class UsageReportTests(unittest.TestCase):
    def test_usage_limit_lines_are_counted_but_info_and_url_text_are_ignored(
        self,
    ) -> None:
        lines = [
            'timestamp=1 level=ERROR cause="Free usage limit reached"',
            'timestamp=2 level=WARN error="usage limit reached"',
            'timestamp=3 level=ERROR error="insufficient credits"',
            'timestamp=4 level=ERROR error="Rate limit exceeded"',
            'timestamp=5 level=ERROR error="Request failed with status code 429"',
            'timestamp=6 level=INFO message="quota exceeded"',
            'timestamp=7 level=ERROR message="See https://docs.test/errors/429"',
            'timestamp=8 level=ERROR message="unrelated failure mentions 429"',
        ]

        rows = count_log_events(iter(lines), "all projects")

        self.assertEqual(rows[0]["category"], "rate_limit_or_quota")
        self.assertEqual(rows[0]["matching_log_lines"], 5)

    def test_json_and_colon_log_levels_and_url_adjacent_status_are_supported(
        self,
    ) -> None:
        lines = [
            '{"timestamp":"1","level":"ERROR","message":"rate limit exceeded"}',
            "timestamp=2 level:WARN error='too many requests'",
            "timestamp=3 level=ERROR error=HTTPhttps://docs.test/api 429",
        ]

        rows = count_log_events(iter(lines), "all projects")

        self.assertEqual(rows[0]["matching_log_lines"], 3)

    def test_common_connection_failure_forms_are_counted(self) -> None:
        lines = [
            "timestamp=1 level=ERROR error=ECONNREFUSED",
            "timestamp=2 level=ERROR error=ECONNRESET",
            "timestamp=3 level=ERROR error=ENETUNREACH",
            "timestamp=4 level=ERROR error=UND_ERR_CONNECT_TIMEOUT",
            "timestamp=5 level=ERROR error='TypeError: fetch failed'",
            'timestamp=6 level=ERROR error="socket disconnected unexpectedly"',
            "timestamp=7 level=ERROR error='getaddrinfo ENOTFOUND example.test'",
            "timestamp=8 level=ERROR error='failed to connect'",
            "timestamp=9 level=ERROR message='See https://docs.test/failed-to-connect'",
            "timestamp=10 level=INFO message='event stream disconnected'",
        ]

        rows = count_log_events(iter(lines), "all projects")

        self.assertEqual(rows[1]["category"], "connection_failure")
        self.assertEqual(rows[1]["matching_log_lines"], 8)

    def test_models_with_variants_are_aggregated(self) -> None:
        stats = {
            "models": [
                {
                    "model": {"providerID": "p", "id": "m", "variant": "default"},
                    "steps": 2,
                    "tokens": {
                        "input": 1,
                        "output": 2,
                        "reasoning": 3,
                        "cache": {"read": 4, "write": 5},
                    },
                    "cost": 0.25,
                },
                {
                    "model": {"providerID": "p", "id": "m", "variant": "max"},
                    "steps": 3,
                    "tokens": {
                        "input": 10,
                        "output": 20,
                        "reasoning": 30,
                        "cache": {"read": 40, "write": 50},
                    },
                    "cost": 0.75,
                },
            ]
        }

        rows = extract_model_rows(stats, "fixture")

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["variants"], "default;max")
        self.assertEqual(rows[0]["total_tokens"], 165)
        self.assertEqual(rows[0]["steps"], 5)
        self.assertEqual(rows[0]["cost"], Decimal("1.00"))

    def test_costs_are_summed_as_decimal_values(self) -> None:
        stats = {
            "models": [
                {"model": {"providerID": "p", "id": "m"}, "tokens": {}, "cost": 0.1},
                {"model": {"providerID": "p", "id": "m"}, "tokens": {}, "cost": 0.2},
            ]
        }

        row = extract_model_rows(stats, "fixture")[0]

        self.assertEqual(row["cost"], Decimal("0.3"))

    def test_malformed_model_data_is_rejected(self) -> None:
        with self.assertRaisesRegex(TypeError, "stats.models must be a list"):
            extract_model_rows({}, "fixture")

        stats = {
            "models": [
                {
                    "model": {"providerID": "p", "id": "m"},
                    "steps": "2",
                    "tokens": {},
                }
            ]
        }
        with self.assertRaisesRegex(TypeError, r"stats\.models\[0\]\.steps"):
            extract_model_rows(stats, "fixture")

    def test_period_options_are_mutually_exclusive_and_validated(self) -> None:
        stderr = io.StringIO()
        for args in (
            ["--all-time", "--days", "7"],
            ["--days", "-1"],
            ["--year", "0"],
        ):
            with (
                self.subTest(args=args),
                contextlib.redirect_stderr(stderr),
                self.assertRaises(SystemExit),
            ):
                parse_args(args)

    def test_stats_command_preserves_selected_project_and_period(self) -> None:
        args = parse_args(["--year", "2026", "--project", "."])

        self.assertEqual(
            build_stats_command(args),
            [
                "opencode",
                "stats",
                "--full",
                "--json",
                "--year",
                "2026",
                "--project",
                ".",
            ],
        )

    def test_main_writes_both_csvs_from_log_stream_and_stats(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            output_dir = root / "out"
            log_path.write_text(
                'timestamp=1 level=ERROR error="Free usage limit reached"\n',
                encoding="utf-8",
            )
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=output_dir,
                all_time=False,
                days=None,
                year=None,
                project=".",
            )
            stats = {
                "models": [
                    {
                        "model": {"providerID": "p", "id": "m"},
                        "steps": 1,
                        "tokens": {
                            "input": 2,
                            "output": 3,
                            "reasoning": 0,
                            "cache": {"read": 4, "write": 0},
                        },
                        "cost": 0.5,
                    }
                ]
            }
            command_result = SimpleNamespace(stdout=json.dumps(stats))
            stdout = io.StringIO()
            with (
                mock.patch.dict(
                    "sys.modules", {"pandas": SimpleNamespace(DataFrame=CsvDataFrame)}
                ),
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess,
                    "run",
                    return_value=command_result,
                ) as run_mock,
                mock.patch.object(
                    opencode_usage_report,
                    "count_log_events",
                    wraps=opencode_usage_report.count_log_events,
                ) as log_mock,
                contextlib.redirect_stdout(stdout),
            ):
                exit_code = opencode_usage_report.main()

            run_mock.assert_called_once_with(
                ["opencode", "stats", "--full", "--json", "--project", "."],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertTrue(hasattr(log_mock.call_args.args[0], "readline"))
            self.assertEqual(exit_code, 0)
            with (output_dir / "opencode_tokens_by_model.csv").open(
                encoding="utf-8", newline=""
            ) as file:
                token_rows = list(csv.DictReader(file))
            with (output_dir / "opencode_log_event_counts.csv").open(
                encoding="utf-8", newline=""
            ) as file:
                log_rows = list(csv.DictReader(file))
            self.assertEqual(len(token_rows), 1)
            self.assertEqual(token_rows[0]["project_filter"], ".")
            self.assertEqual(token_rows[0]["cost"], "0.5")
            self.assertEqual(log_rows[0]["project_scope"], "all projects")
            self.assertEqual(log_rows[0]["matching_log_lines"], "1")

    def test_main_reports_missing_log_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            args = SimpleNamespace(
                log_file=Path(temp_dir) / "missing.log",
                output_dir=Path(temp_dir),
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 2)
            self.assertIn("Cannot read OpenCode log", stderr.getvalue())

    def test_main_rejects_malformed_stats_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            log_path.write_text("", encoding="utf-8")
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=root,
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            command_result = SimpleNamespace(stdout='{"unexpected": []}')
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess,
                    "run",
                    return_value=command_result,
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 2)
            self.assertIn("stats.models must be a list", stderr.getvalue())

    def test_main_handles_failed_stats_command(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            log_path.write_text("", encoding="utf-8")
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=root,
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            error = subprocess.CalledProcessError(
                1, ["opencode", "stats"], stderr="stats failed"
            )
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess, "run", side_effect=error
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 1)
            self.assertIn("stats failed", stderr.getvalue())

    def test_main_handles_missing_opencode_executable(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            log_path.write_text("", encoding="utf-8")
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=root,
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess,
                    "run",
                    side_effect=FileNotFoundError,
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 2)
            self.assertIn("Could not find the opencode executable", stderr.getvalue())

    def test_main_handles_invalid_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            log_path.write_text("", encoding="utf-8")
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=root,
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            command_result = SimpleNamespace(stdout="not json")
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess,
                    "run",
                    return_value=command_result,
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 2)
            self.assertIn("Could not parse OpenCode stats", stderr.getvalue())

    def test_main_handles_csv_serialization_failure(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            log_path = root / "opencode.log"
            log_path.write_text("", encoding="utf-8")
            args = SimpleNamespace(
                log_file=log_path,
                output_dir=root,
                all_time=False,
                days=None,
                year=None,
                project=None,
            )
            command_result = SimpleNamespace(stdout='{"models": []}')
            stderr = io.StringIO()
            with (
                mock.patch.dict(
                    "sys.modules",
                    {"pandas": SimpleNamespace(DataFrame=FailingDataFrame)},
                ),
                mock.patch.object(
                    opencode_usage_report, "parse_args", return_value=args
                ),
                mock.patch.object(
                    opencode_usage_report.subprocess,
                    "run",
                    return_value=command_result,
                ),
                contextlib.redirect_stderr(stderr),
            ):
                exit_code = opencode_usage_report.main()

            self.assertEqual(exit_code, 2)
            self.assertIn("CSV serialization failed", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
