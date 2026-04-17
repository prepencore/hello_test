"""High-level rule engine orchestration."""

from __future__ import annotations

from typing import Iterable, List, Optional

from ..models.rule import Rule
from ..models.result import Finding, ValidationReport
from .evaluator import EvaluationError, evaluate_rule


class RuleEngine:
    """Evaluate a list of :class:`Rule` objects against input fields.

    The engine is intentionally vendor-agnostic: inputs are supplied as a
    mapping of ``field_name -> string`` so future field types (e.g. parsed
    JSON config, API responses) can slot in without engine changes.
    """

    def __init__(self, rules: Iterable[Rule]) -> None:
        self._rules: List[Rule] = list(rules)

    @property
    def rules(self) -> List[Rule]:
        return list(self._rules)

    def evaluate(
        self,
        inputs: dict[str, str],
        *,
        ignore_tags: Optional[Iterable[str]] = None,
    ) -> ValidationReport:
        """Evaluate all rules against ``inputs``.

        Args:
            inputs: Mapping of field name -> field value. Typically
                ``{"running_config": "<text>"}``.
            ignore_tags: Iterable of tag names; rules carrying any of these
                tags are skipped entirely.

        Returns:
            A :class:`ValidationReport` with one :class:`Finding` per evaluated
            rule.
        """
        ignore_set = {t.lower() for t in (ignore_tags or [])}
        report = ValidationReport()
        for rule in self._rules:
            if ignore_set and any(t.lower() in ignore_set for t in rule.tags):
                continue

            value = inputs.get(rule.field, "")
            try:
                passed = evaluate_rule(rule, value)
            except EvaluationError as exc:
                report.findings.append(
                    Finding(
                        id=rule.id,
                        title=rule.title,
                        status="ERROR",
                        severity=rule.severity,
                        category=rule.category,
                        message=str(exc),
                        remediation=rule.remediation,
                        tags=list(rule.tags),
                    )
                )
                continue

            if passed:
                report.findings.append(
                    Finding(
                        id=rule.id,
                        title=rule.title,
                        status="PASS",
                        severity=rule.severity,
                        category=rule.category,
                        message="",
                        remediation="",
                        tags=list(rule.tags),
                    )
                )
            else:
                report.findings.append(
                    Finding(
                        id=rule.id,
                        title=rule.title,
                        status="FAIL",
                        severity=rule.severity,
                        category=rule.category,
                        message=rule.failure_message or rule.description,
                        remediation=rule.remediation,
                        tags=list(rule.tags),
                    )
                )
        return report
