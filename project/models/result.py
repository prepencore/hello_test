"""Result models produced by the rule engine."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Dict, List


@dataclass
class Finding:
    """Outcome of evaluating one rule against one input."""

    id: str
    title: str
    status: str  # "PASS" | "FAIL" | "ERROR"
    severity: str
    category: str
    message: str = ""
    remediation: str = ""
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ValidationReport:
    """Aggregated report for an entire validation run."""

    findings: List[Finding] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.findings)

    @property
    def passed(self) -> int:
        return sum(1 for f in self.findings if f.status == "PASS")

    @property
    def failed(self) -> int:
        return sum(1 for f in self.findings if f.status == "FAIL")

    @property
    def errored(self) -> int:
        return sum(1 for f in self.findings if f.status == "ERROR")

    @property
    def score(self) -> float:
        """Percentage of rules that passed (0-100, two decimals)."""
        if self.total == 0:
            return 0.0
        return round((self.passed / self.total) * 100, 2)

    def by_category(self) -> Dict[str, List[Finding]]:
        grouped: Dict[str, List[Finding]] = {}
        for finding in self.findings:
            grouped.setdefault(finding.category, []).append(finding)
        return grouped

    def to_dict(self) -> dict:
        return {
            "summary": {
                "total": self.total,
                "passed": self.passed,
                "failed": self.failed,
                "errored": self.errored,
                "score_percent": self.score,
            },
            "findings": [f.to_dict() for f in self.findings],
        }
