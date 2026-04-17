"""Parse raw YAML documents into strongly-typed domain objects."""

from __future__ import annotations

from typing import Any, List

from ..models.rule import Rule


def parse_rules(document: dict[str, Any]) -> List[Rule]:
    """Convert a loaded rules YAML document into :class:`Rule` objects.

    Args:
        document: The dict returned by :func:`utils.loader.load_rules`.

    Returns:
        A list of validated :class:`Rule` instances.

    Raises:
        ValueError: If the rules section is malformed.
    """
    raw_rules = document.get("rules")
    if raw_rules is None:
        raise ValueError("Rules document is missing a top-level 'rules' key.")
    if not isinstance(raw_rules, list):
        raise ValueError("'rules' must be a list of rule definitions.")

    parsed: List[Rule] = []
    seen_ids: set[str] = set()
    for idx, entry in enumerate(raw_rules):
        if not isinstance(entry, dict):
            raise ValueError(f"Rule at index {idx} is not a mapping.")
        rule = Rule.from_dict(entry)
        if rule.id in seen_ids:
            raise ValueError(f"Duplicate rule id detected: {rule.id}")
        seen_ids.add(rule.id)
        parsed.append(rule)
    return parsed
