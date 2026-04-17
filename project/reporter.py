"""Console reporting helpers."""

from __future__ import annotations

from typing import List

from .models.result import Finding, ValidationReport


_SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


def _sort_findings(findings: List[Finding]) -> List[Finding]:
    return sorted(
        findings,
        key=lambda f: (_SEVERITY_ORDER.get(f.severity, 99), f.id),
    )


def render_console(report: ValidationReport, *, group_by_category: bool = False) -> str:
    """Render a :class:`ValidationReport` as a human-readable string."""
    lines: List[str] = []
    bar = "-" * 34
    lines.append(bar)
    lines.append("Validation Summary")
    lines.append(bar)
    lines.append(f"Total Rules: {report.total}")
    lines.append(f"Passed: {report.passed}")
    lines.append(f"Failed: {report.failed}")
    if report.errored:
        lines.append(f"Errored: {report.errored}")
    lines.append(f"Score: {report.score}%")
    lines.append("")

    failed = [f for f in report.findings if f.status == "FAIL"]
    errored = [f for f in report.findings if f.status == "ERROR"]

    if failed:
        lines.append("FAILED:")
        if group_by_category:
            grouped: dict[str, List[Finding]] = {}
            for f in failed:
                grouped.setdefault(f.category, []).append(f)
            for category in sorted(grouped):
                lines.append(f"\n[{category}]")
                for f in _sort_findings(grouped[category]):
                    lines.extend(_format_finding(f))
        else:
            for f in _sort_findings(failed):
                lines.extend(_format_finding(f))
        lines.append("")

    if errored:
        lines.append("ERRORS:")
        for f in _sort_findings(errored):
            lines.extend(_format_finding(f))
        lines.append("")

    lines.append(bar)
    return "\n".join(lines)


def _format_finding(f: Finding) -> List[str]:
    return [
        f"[{f.severity}] {f.id} - {f.title}",
        f"Reason: {f.message}" if f.message else "Reason: (no message)",
        f"Remediation: {f.remediation}" if f.remediation else "Remediation: (none provided)",
        "",
    ]
