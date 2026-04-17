"""CLI entrypoint for the pre-production validation tool.

Example:
    python -m project.main validate \\
        --config samples/sample_config.txt \\
        --rules samples/sample_rules.yaml \\
        --json-out report.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

from .engine.rule_engine import RuleEngine
from .reporter import render_console
from .utils.loader import LoaderError, load_config, load_rules
from .utils.parser import parse_rules


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="preprod-validator",
        description=(
            "Validate a network/security device configuration against a "
            "set of YAML-defined rules."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate", help="Validate a config file against rules.")
    validate.add_argument(
        "--config", required=True, help="Path to the device configuration file."
    )
    validate.add_argument(
        "--rules", required=True, help="Path to the YAML rules file."
    )
    validate.add_argument(
        "--json-out",
        default=None,
        help="Optional path to write the JSON report to.",
    )
    validate.add_argument(
        "--ignore-tag",
        action="append",
        default=[],
        help="Skip rules carrying this tag. May be passed multiple times.",
    )
    validate.add_argument(
        "--group-by-category",
        action="store_true",
        help="Group failed findings by category in console output.",
    )
    validate.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress console output (useful with --json-out).",
    )
    return parser


def run_validate(
    config_path: str,
    rules_path: str,
    json_out: Optional[str] = None,
    ignore_tags: Optional[List[str]] = None,
    group_by_category: bool = False,
    quiet: bool = False,
) -> int:
    """Programmatic entrypoint. Returns a POSIX-style exit code."""
    try:
        config_text = load_config(config_path)
        rules_doc = load_rules(rules_path)
    except LoaderError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    try:
        rules = parse_rules(rules_doc)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    engine = RuleEngine(rules)
    report = engine.evaluate(
        {"running_config": config_text},
        ignore_tags=ignore_tags or [],
    )

    if not quiet:
        print(render_console(report, group_by_category=group_by_category))

    if json_out:
        try:
            Path(json_out).write_text(
                json.dumps(report.to_dict(), indent=2), encoding="utf-8"
            )
        except OSError as exc:
            print(f"error: could not write JSON report: {exc}", file=sys.stderr)
            return 2

    return 0 if report.failed == 0 and report.errored == 0 else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "validate":
        return run_validate(
            config_path=args.config,
            rules_path=args.rules,
            json_out=args.json_out,
            ignore_tags=args.ignore_tag,
            group_by_category=args.group_by_category,
            quiet=args.quiet,
        )
    parser.error(f"unknown command: {args.command}")
    return 2  # pragma: no cover


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
