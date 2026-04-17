"""Rule model.

Represents a single validation rule loaded from YAML. Keeping this as a
dataclass keeps the engine free of vendor-specific behaviour: rules drive
evaluation, the engine only orchestrates.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional


VALID_CATEGORIES = {"CONFIG", "DESIGN", "INTEGRATION", "SECURITY", "OPERATIONS"}
VALID_SEVERITIES = {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
VALID_CHECK_TYPES = {"contains", "not_contains", "regex", "equals", "one_of"}


@dataclass
class Rule:
    """A single validation rule.

    Attributes:
        id: Unique rule identifier (e.g. ``RULE_001``).
        title: Short human readable title.
        description: Longer description of the rule's intent.
        category: One of :data:`VALID_CATEGORIES`.
        severity: One of :data:`VALID_SEVERITIES`.
        check_type: One of :data:`VALID_CHECK_TYPES`.
        field: The input field the check targets (e.g. ``running_config``).
        pattern: Pattern(s) used by the check. For ``one_of`` this is a
            list of patterns; for others a single string.
        expected_value: Expected value, used by ``equals``.
        failure_message: Message shown when the rule fails.
        remediation: Suggested fix.
        tags: Free-form tags used for filtering (e.g. ``["snmp", "monitoring"]``).
    """

    id: str
    title: str
    description: str
    category: str
    severity: str
    check_type: str
    field: str
    pattern: Any = None
    expected_value: Optional[str] = None
    failure_message: str = ""
    remediation: str = ""
    tags: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Rule":
        """Build a :class:`Rule` from a raw YAML dictionary.

        Raises:
            ValueError: If required fields are missing or invalid.
        """
        required = ("id", "title", "category", "severity", "check_type")
        missing = [k for k in required if not data.get(k)]
        if missing:
            raise ValueError(
                f"Rule is missing required field(s): {', '.join(missing)}"
            )

        category = str(data["category"]).upper()
        if category not in VALID_CATEGORIES:
            raise ValueError(
                f"Rule {data['id']}: invalid category '{category}'. "
                f"Must be one of {sorted(VALID_CATEGORIES)}"
            )

        severity = str(data["severity"]).upper()
        if severity not in VALID_SEVERITIES:
            raise ValueError(
                f"Rule {data['id']}: invalid severity '{severity}'. "
                f"Must be one of {sorted(VALID_SEVERITIES)}"
            )

        check_type = str(data["check_type"]).lower()
        if check_type not in VALID_CHECK_TYPES:
            raise ValueError(
                f"Rule {data['id']}: invalid check_type '{check_type}'. "
                f"Must be one of {sorted(VALID_CHECK_TYPES)}"
            )

        check_logic = data.get("check_logic") or {}
        pattern = check_logic.get("pattern")
        field_name = check_logic.get("field", "running_config")

        return cls(
            id=str(data["id"]),
            title=str(data["title"]),
            description=str(data.get("description", "")),
            category=category,
            severity=severity,
            check_type=check_type,
            field=str(field_name),
            pattern=pattern,
            expected_value=data.get("expected_value"),
            failure_message=str(data.get("failure_message", "")),
            remediation=str(data.get("remediation", "")),
            tags=list(data.get("tags") or []),
        )
