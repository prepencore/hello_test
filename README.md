# Pre-Production Network & Security Device Validation Tool

A small, extensible Python CLI that validates a network/security device's
running configuration against a set of YAML-defined rules and produces both a
human-readable summary and a machine-readable JSON report.

The engine is intentionally vendor-agnostic: rules drive behaviour, so you can
add new checks without touching the engine code.

## Features

- Pluggable rule engine with 5 check types (`contains`, `not_contains`,
  `regex`, `equals`, `one_of`)
- Clean separation of concerns: loaders, parsers, models, engine, reporter, CLI
- JSON output for CI/CD integration
- Category grouping and per-run scoring
- Skip rules by tag from the CLI (`--ignore-tag`)
- Friendly error handling for missing files and malformed YAML

## Project Structure

```
project/
  main.py               # CLI entrypoint (argparse)
  reporter.py           # Console rendering
  engine/
    rule_engine.py      # Orchestration
    evaluator.py        # Check-type dispatch
  models/
    rule.py             # Rule dataclass + validation
    result.py           # Finding + ValidationReport
  utils/
    loader.py           # YAML / config file loaders
    parser.py           # Raw dict -> Rule
  samples/
    sample_config.txt
    sample_rules.yaml
```

## Requirements

- Python 3.11+
- `PyYAML` (see `requirements.txt`)

## Install

```bash
python -m pip install -r requirements.txt
```

## Usage

Run from the repository root so that `project` is importable as a package:

```bash
python -m project.main validate \
    --config project/samples/sample_config.txt \
    --rules  project/samples/sample_rules.yaml
```

Write the JSON report to disk:

```bash
python -m project.main validate \
    --config project/samples/sample_config.txt \
    --rules  project/samples/sample_rules.yaml \
    --json-out report.json
```

Group failed findings by category and skip rules by tag:

```bash
python -m project.main validate \
    --config project/samples/sample_config.txt \
    --rules  project/samples/sample_rules.yaml \
    --group-by-category \
    --ignore-tag design \
    --ignore-tag ntp
```

Exit codes:
- `0` - all rules passed
- `1` - one or more rules failed or errored
- `2` - input error (missing file, invalid YAML, etc.)

## Rule Schema

```yaml
metadata:
  document_title: "..."
  version: "..."

rules:
  - id: "RULE_001"
    title: "SNMP_CONFIGURED"
    description: "..."
    category: "CONFIG | DESIGN | INTEGRATION | SECURITY | OPERATIONS"
    severity: "LOW | MEDIUM | HIGH | CRITICAL"
    check_type: "contains | not_contains | regex | equals | one_of"
    check_logic:
      field: "running_config"
      pattern: "snmp-server community"   # list[str] when check_type = one_of
    expected_value: ""                   # used by check_type = equals
    failure_message: "..."
    remediation: "..."
    tags: ["snmp", "monitoring"]
```

## Example Output

Console:

```
----------------------------------
Validation Summary
----------------------------------
Total Rules: 10
Passed: 9
Failed: 1
Score: 90.0%

FAILED:
[HIGH] RULE_001 - SNMP_CONFIGURED
Reason: SNMP missing - monitoring will fail
Remediation: Configure 'snmp-server community <string> RO' and restrict via ACL.

----------------------------------
```

JSON (`--json-out report.json`):

```json
{
  "summary": {
    "total": 10,
    "passed": 9,
    "failed": 1,
    "errored": 0,
    "score_percent": 90.0
  },
  "findings": [
    {
      "id": "RULE_001",
      "title": "SNMP_CONFIGURED",
      "status": "FAIL",
      "severity": "HIGH",
      "category": "INTEGRATION",
      "message": "SNMP missing - monitoring will fail",
      "remediation": "Configure 'snmp-server community <string> RO' and restrict via ACL.",
      "tags": ["snmp", "monitoring"]
    }
  ]
}
```

## Extending

- **New check type** -> add a pure function in `project/engine/evaluator.py`
  and register it in `_DISPATCH`. Also add it to `VALID_CHECK_TYPES` in
  `project/models/rule.py`.
- **New input field** -> pass it into `RuleEngine.evaluate(inputs=...)` as a
  `field_name -> text` mapping. Rules set `check_logic.field` to that name.
- **New output format** -> add a renderer alongside `project/reporter.py`.
