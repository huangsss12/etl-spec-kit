"""Local-only CLI; no database, scheduler, telemetry, or agent API calls."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .installer import AGENTS, inspect_skills, install_skills, skill_destination, skill_names
from .project import PROJECT_FILE, create_feature, init_project
from .validation import validate_feature


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="etl-spec-kit", description=__doc__)
    root.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = root.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Initialize a project and install its agent skills")
    location = init.add_mutually_exclusive_group(required=True)
    location.add_argument("path", nargs="?")
    location.add_argument("--here", action="store_true")
    init.add_argument("--agent", choices=AGENTS, default="codex")
    feature = sub.add_parser("feature", help="Create an ETL feature with editable templates")
    feature.add_argument("name")
    feature.add_argument("--title")
    feature.add_argument("--project", type=Path, default=Path.cwd())
    skills = sub.add_parser("skills", help="List or install the bundled skills")
    actions = skills.add_subparsers(dest="action", required=True)
    actions.add_parser("list")
    install = actions.add_parser("install")
    install.add_argument("--agent", choices=AGENTS, default="codex")
    scope = install.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="global_scope", action="store_true")
    scope.add_argument("--dest", type=Path, help="Explicit skills directory")
    install.add_argument("--project", type=Path, default=Path.cwd())
    doctor = sub.add_parser("doctor", help="Check project installation and skill integrity")
    doctor.add_argument("--project", type=Path, default=Path.cwd())
    doctor.add_argument("--agent", choices=AGENTS, default="codex")
    scope = doctor.add_mutually_exclusive_group()
    scope.add_argument("--global", dest="global_scope", action="store_true")
    scope.add_argument("--dest", type=Path)
    validate = sub.add_parser("validate", help="Check an ETL feature's structure and contract")
    validate.add_argument("feature", type=Path)
    validate.add_argument("--ready", action="store_true", help="Fail on unresolved content and missing code/tests")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "init":
            project = Path.cwd() if args.here else Path(args.path)
            names = init_project(project, args.agent)
            print(f"Initialized: {project.absolute()} ({args.agent}, {len(names)} skills)")
            prefix = "/" if args.agent == "claude" else "$"
            print(f"Next: {prefix}etlkit-constitution, then {prefix}etlkit-specify <business requirement>")
        elif args.command == "feature":
            print(create_feature(args.project.absolute(), args.name, args.title))
        elif args.command == "skills" and args.action == "list":
            print("\n".join(skill_names()))
        elif args.command == "skills":
            dest = args.dest or skill_destination(args.project, args.agent, args.global_scope)
            names = install_skills(dest)
            print(f"Installed {len(names)} skills into {dest.absolute()}")
            print("Agent discovery refreshes in a new turn/session; use $etlkit-specify in Codex or /etlkit-specify in Claude Code.")
        elif args.command == "doctor":
            dest = args.dest or skill_destination(args.project, args.agent, args.global_scope)
            errors = inspect_skills(dest)
            if not args.dest and not args.global_scope:
                config = args.project / PROJECT_FILE
                if not config.is_file():
                    errors.append("Project is not initialized")
                else:
                    record = json.loads(config.read_text(encoding="utf-8"))
                    if record.get("agent") != args.agent:
                        errors.append("Requested agent differs from project configuration")
            for error in errors:
                print("ERROR: " + error)
            if errors:
                return 1
            print(f"OK: {len(skill_names())} installed skills verified at {dest.absolute()}")
        elif args.command == "validate":
            errors, warnings = validate_feature(args.feature, args.ready)
            for warning in warnings:
                print("WARN: " + warning)
            for error in errors:
                print("ERROR: " + error)
            if errors:
                return 1
            print("OK: structural validation only; review validation.md for actual test evidence")
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
