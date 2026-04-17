"""Check-type evaluators.

Each check type is a small pure function: ``(rule, value) -> bool``. A single
dispatch function :func:`evaluate_rule` selects the right check based on
``rule.check_type``. This keeps it easy to add new check types without
touching the orchestration code.
"""

from __future__ import annotations

import re
from typing import Callable, Dict

from ..models.rule import Rule


class EvaluationError(Exception):
    """Raised when a rule cannot be evaluated (e.g. bad pattern)."""


def _check_contains(rule: Rule, value: str) -> bool:
    pattern = rule.pattern
    if not isinstance(pattern, str) or pattern == "":
        raise EvaluationError(
            f"Rule {rule.id}: 'contains' requires a non-empty string pattern."
        )
    return pattern in value


def _check_not_contains(rule: Rule, value: str) -> bool:
    pattern = rule.pattern
    if not isinstance(pattern, str) or pattern == "":
        raise EvaluationError(
            f"Rule {rule.id}: 'not_contains' requires a non-empty string pattern."
        )
    return pattern not in value


def _check_regex(rule: Rule, value: str) -> bool:
    pattern = rule.pattern
    if not isinstance(pattern, str) or pattern == "":
        raise EvaluationError(
            f"Rule {rule.id}: 'regex' requires a non-empty string pattern."
        )
    try:
        compiled = re.compile(pattern, re.MULTILINE)
    except re.error as exc:
        raise EvaluationError(
            f"Rule {rule.id}: invalid regex pattern: {exc}"
        ) from exc
    return compiled.search(value) is not None


def _check_equals(rule: Rule, value: str) -> bool:
    expected = rule.expected_value
    if expected is None:
        raise EvaluationError(
            f"Rule {rule.id}: 'equals' requires 'expected_value'."
        )
    return value.strip() == str(expected).strip()


def _check_one_of(rule: Rule, value: str) -> bool:
    patterns = rule.pattern
    if not isinstance(patterns, list) or not patterns:
        raise EvaluationError(
            f"Rule {rule.id}: 'one_of' requires a non-empty list pattern."
        )
    return any(isinstance(p, str) and p in value for p in patterns)


_DISPATCH: Dict[str, Callable[[Rule, str], bool]] = {
    "contains": _check_contains,
    "not_contains": _check_not_contains,
    "regex": _check_regex,
    "equals": _check_equals,
    "one_of": _check_one_of,
}


def evaluate_rule(rule: Rule, value: str) -> bool:
    """Run ``rule`` against ``value`` and return True if it passes.

    Raises:
        EvaluationError: If the rule's check type is unsupported or its
            pattern/expected value is malformed.
    """
    check = _DISPATCH.get(rule.check_type)
    if check is None:
        raise EvaluationError(
            f"Rule {rule.id}: unsupported check_type '{rule.check_type}'."
        )
    return check(rule, value)
