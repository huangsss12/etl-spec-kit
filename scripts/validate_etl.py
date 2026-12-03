"""Static checks for the four-file ETL delivery contract.

This script intentionally does not connect to a data platform, runtime, or
scheduler. It checks that a design package is internally consistent before
human review.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


REQUIRED = (
    "01_requirement_understanding.md",
    "02_target_table_ddl.sql",
    "03_pseudocode.md",
    "04_etl.sql",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}")


def validate(package: Path) -> int:
    errors: list[str] = []
    files = {name: package / name for name in REQUIRED}

    for name, path in files.items():
        if not path.is_file():
            errors.append(f"missing required file: {name}")

    if errors:
        for error in errors:
            fail(error)
        return 1

    requirement = files[REQUIRED[0]].read_text(encoding="utf-8")
    structure = files[REQUIRED[1]].read_text(encoding="utf-8")
    pseudocode = files[REQUIRED[2]].read_text(encoding="utf-8")
    etl = files[REQUIRED[3]].read_text(encoding="utf-8")

    if "不可直接投产" not in requirement:
        errors.append("requirement file must state that the package is not production-ready")
    if "待映射、不可运行" not in etl:
        errors.append("ETL header must contain the pending-mapping warning")
    if re.search(r"(?i)SELECT\s+\*", etl):
        errors.append("ETL must not contain SELECT *")
    if not re.search(r"(?i)INSERT\s+INTO\s+\S+\s*\(", etl):
        errors.append("ETL must use an explicit INSERT column list")
    if "${start_date}" not in etl or "${end_date}" not in etl:
        errors.append("ETL must expose start_date and end_date parameters")
    if "TODO_CONFIRM" not in requirement:
        errors.append("requirement file must record unresolved assumptions")
    for step in ("读取", "范围过滤", "字段标准化", "去重", "预聚合", "关联", "派生", "装载", "质量"):
        if step not in pseudocode:
            errors.append(f"pseudocode is missing step or quality check: {step}")

    declared_tables = set(
        re.findall(r"`([A-Za-z][A-Za-z0-9_]*\.[A-Za-z][A-Za-z0-9_]*)`", requirement)
    )
    referenced_tables = set(
        re.findall(
            r"\b(?:FROM|JOIN|INTO)\s+([A-Za-z][A-Za-z0-9_]*\.[A-Za-z][A-Za-z0-9_]*)",
            etl,
            re.I,
        )
    )
    undeclared = sorted(referenced_tables - declared_tables)
    if undeclared:
        errors.append("ETL references undeclared tables: " + ", ".join(undeclared))

    structure_upper = structure.upper()
    if "CREATE TABLE" not in structure_upper and "SCHEMA CONTRACT" not in structure_upper:
        errors.append("target structure file must contain CREATE TABLE or a schema contract")

    if errors:
        for error in errors:
            fail(error)
        return 1

    print(f"OK: validated {package}")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python scripts/validate_etl.py <delivery-package>")
        return 2
    return validate(Path(argv[1]))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
