"""Structural checks for generic feature artifacts, not engine verification."""

from __future__ import annotations

import json
from pathlib import Path

REQUIRED = ("spec.md", "clarifications.md", "plan.md", "contract.json", "quality.md",
            "tasks.md", "runbook.md", "validation.md")


def validate_feature(feature: Path, ready: bool = False) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    for name in REQUIRED:
        file = feature / name
        if not file.is_file():
            errors.append(f"Missing artifact: {name}")
        elif not file.read_text(encoding="utf-8").strip():
            errors.append(f"Empty artifact: {name}")
    contract_path = feature / "contract.json"
    if contract_path.is_file():
        try:
            contract = json.loads(contract_path.read_text(encoding="utf-8"))
            errors.extend(check_contract(contract))
        except (ValueError, TypeError) as exc:
            errors.append(f"Invalid contract.json: {exc}")
    for path in sorted(feature.rglob("*")) if feature.is_dir() else []:
        if path.is_symlink():
            errors.append(f"Symbolic link in feature: {path}")
            continue
        if path.is_file() and path.suffix in {".md", ".json", ".sql", ".py", ".yml", ".yaml"}:
            text = path.read_text(encoding="utf-8")
            if "TODO_CONFIRM" in text or "{{FEATURE}}" in text:
                message = f"Unresolved content: {path.relative_to(feature)}"
                (errors if ready else warnings).append(message)
    if ready:
        code = feature / "implementation"
        if not code.is_dir() or not any(p.is_file() for p in code.rglob("*")):
            errors.append("Missing implementation artifacts")
        tests = feature / "tests"
        if not tests.is_dir() or not any(p.is_file() for p in tests.rglob("*")):
            errors.append("Missing executable tests/fixtures")
    return errors, warnings


def check_contract(contract: object) -> list[str]:
    if not isinstance(contract, dict):
        return ["Contract must be an object"]
    errors = []
    if contract.get("schema_version") != 1:
        errors.append("Contract schema_version must be 1")
    if contract.get("mode") not in {"batch", "stream", "cdc"}:
        errors.append("Contract mode must be batch, stream, or cdc")
    sources = contract.get("sources")
    target = contract.get("target")
    if not isinstance(sources, list) or not sources:
        errors.append("Contract must declare source datasets")
        sources = []
    datasets = [*sources, target]
    for index, dataset in enumerate(datasets):
        label = f"dataset[{index}]"
        if not isinstance(dataset, dict):
            errors.append(f"{label} must be an object")
            continue
        if not isinstance(dataset.get("name"), str) or not dataset["name"].strip():
            errors.append(f"{label} must have a name")
        fields = dataset.get("fields")
        if not isinstance(fields, list) or not fields:
            errors.append(f"{label} must declare fields")
            continue
        seen = set()
        for field in fields:
            if not isinstance(field, dict) or not all(isinstance(field.get(k), str)
                    and field[k].strip() for k in ("name", "type")):
                errors.append(f"{label} field must have name and logical type")
                continue
            if field["name"] in seen:
                errors.append(f"{label} duplicate field: {field['name']}")
            seen.add(field["name"])
        grain = dataset.get("grain")
        if not isinstance(grain, list) or not grain or not all(isinstance(k, str) for k in grain):
            errors.append(f"{label} must declare its grain")
        elif set(grain) - seen:
            errors.append(f"{label} grain references undefined fields")
    return errors
