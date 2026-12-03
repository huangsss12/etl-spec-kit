"""Install packaged skills without overwriting unowned or edited files."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import uuid
from pathlib import Path

from . import __version__

RESOURCES = Path(__file__).parent / "resources"
SKILLS = RESOURCES / "skills"
MARKER = ".etlkit-managed.json"
AGENTS = {"codex": ".agents/skills", "claude": ".claude/skills", "generic": ".agents/skills"}


def skill_names() -> list[str]:
    return sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())


def hashes(directory: Path) -> dict[str, str]:
    result = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Refusing symbolic link: {path}")
        if path.is_file() and path.name != MARKER:
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def reject_symlinks(path: Path) -> None:
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ValueError(f"Refusing symbolic link in destination: {part}")


def skill_destination(project: Path, agent: str, global_scope: bool = False) -> Path:
    if global_scope:
        if agent == "codex" and os.environ.get("CODEX_HOME"):
            return Path(os.environ["CODEX_HOME"]).expanduser() / "skills"
        return Path.home() / AGENTS[agent]
    return project / AGENTS[agent]


def install_skills(destination: Path, selected: list[str] | None = None) -> list[str]:
    destination = destination.expanduser().absolute()
    reject_symlinks(destination)
    names = selected or skill_names()
    unknown = set(names) - set(skill_names())
    if unknown:
        raise ValueError("Unknown skills: " + ", ".join(sorted(unknown)))
    # Preflight the complete set before writing anything. Local edits always win.
    for name in names:
        target = destination / name
        reject_symlinks(target)
        if not target.exists():
            continue
        marker = target / MARKER
        if not marker.is_file() or marker.is_symlink():
            raise ValueError(f"Skill already exists and is not managed by ETL Spec-Kit: {target}")
        record = json.loads(marker.read_text(encoding="utf-8"))
        if record.get("name") != name or record.get("files") != hashes(target):
            raise ValueError(f"Skill has local changes; preserve or move it before updating: {target}")
    destination.mkdir(parents=True, exist_ok=True)
    # Windows Python 3.13 gives mkdtemp() an owner-only ACL. Keeping it on
    # directories renamed into an agent's skill path blocks sandbox readers.
    # A unique ordinary directory inherits the destination's access policy.
    stage = destination / (".etlkit-stage-" + uuid.uuid4().hex)
    stage.mkdir()
    try:
        for name in names:
            target = stage / name
            shutil.copytree(SKILLS / name, target)
            (target / MARKER).write_text(json.dumps({
                "name": name, "version": __version__, "files": hashes(target)
            }, indent=2) + "\n", encoding="utf-8")
        for name in names:
            target = destination / name
            backup = stage / (name + ".previous")
            if target.exists():
                target.rename(backup)
            try:
                (stage / name).rename(target)
            except OSError:
                if backup.exists():
                    backup.rename(target)
                raise
    finally:
        shutil.rmtree(stage)
    return names


def inspect_skills(destination: Path) -> list[str]:
    errors = []
    for name in skill_names():
        directory = destination / name
        marker = directory / MARKER
        if not marker.is_file():
            errors.append(f"Missing installed skill: {name}")
            continue
        try:
            record = json.loads(marker.read_text(encoding="utf-8"))
            if record.get("name") != name or record.get("files") != hashes(directory):
                errors.append(f"Installed skill has changed: {name}")
        except (ValueError, OSError) as exc:
            errors.append(f"Cannot inspect {name}: {exc}")
    return errors
