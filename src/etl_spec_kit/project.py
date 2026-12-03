"""Scaffold projects and features; preserve existing artifacts on repeated init."""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import __version__
from .installer import RESOURCES, install_skills, reject_symlinks, skill_destination

PROJECT_FILE = ".etlkit/project.json"


def write_new(path: Path, content: str) -> None:
    reject_symlinks(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)


def init_project(project: Path, agent: str) -> list[str]:
    project = project.expanduser().absolute()
    reject_symlinks(project)
    config = project / PROJECT_FILE
    if config.exists():
        record = json.loads(config.read_text(encoding="utf-8"))
        if record.get("schema_version") != 1 or record.get("agent") != agent:
            raise ValueError(f"Project already initialized with another configuration: {config}")
    names = install_skills(skill_destination(project, agent))
    for source in (RESOURCES / "templates").iterdir():
        target = project / ".etlkit/templates" / source.name
        if not target.exists():
            write_new(target, source.read_text(encoding="utf-8"))
    constitution = project / ".etlkit/constitution.md"
    if not constitution.exists():
        write_new(constitution, (RESOURCES / "constitution.md").read_text(encoding="utf-8"))
    if not config.exists():
        write_new(config, json.dumps({
            "schema_version": 1, "kit_version": __version__, "agent": agent,
            "features_dir": "specs", "active_feature": None
        }, ensure_ascii=False, indent=2) + "\n")
    return names


def create_feature(project: Path, slug: str, title: str | None = None) -> Path:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", slug) or len(slug) > 60:
        raise ValueError("Feature name must be a lowercase slug, e.g. daily-store-sales (max 60 chars)")
    config = project / PROJECT_FILE
    reject_symlinks(config)
    if not config.is_file():
        raise ValueError("Run etl-spec-kit init --here first")
    record = json.loads(config.read_text(encoding="utf-8"))
    # Deliberately use a fixed relative directory; never trust a config path for writes.
    specs = project / "specs"
    reject_symlinks(specs)
    specs.mkdir(exist_ok=True)
    if any(p.name.endswith("-" + slug) for p in specs.iterdir()):
        raise ValueError(f"Feature already exists: {slug}")
    numbers = [int(p.name.split("-", 1)[0]) for p in specs.iterdir()
               if re.match(r"^\d+-", p.name)]
    identifier = f"{max(numbers, default=0) + 1:03d}-{slug}"
    feature = specs / identifier
    feature.mkdir()
    for source in sorted((project / ".etlkit/templates").iterdir()):
        if not source.is_file():
            continue
        content = source.read_text(encoding="utf-8").replace("{{FEATURE}}", title or slug)
        write_new(feature / source.name, content)
    record["active_feature"] = identifier
    config.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return feature
