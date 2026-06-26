#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path


ROLES = [
    "explore-coordinator",
    "explore-architecture-mapper",
    "explore-module-analyst",
    "explore-business-flow-tracer",
    "explore-data-contract-analyst",
    "explore-runtime-test-analyst",
    "explore-report-editor",
]


def parse_frontmatter(path: Path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    front = text[4:end]
    body = text[end + 5 :]
    return frontmatter_map(front), body


def frontmatter_map(front: str):
    result = {}
    current_key = None
    for line in front.splitlines():
        if not line.strip():
            continue
        if not line.startswith(" ") and ":" in line:
            key, value = line.split(":", 1)
            current_key = key.strip()
            result[current_key] = value.strip()
        elif current_key:
            result[current_key] += "\n" + line
    return result


def validate_skill_root(skill_root: Path):
    errors = []
    warnings = []
    skill_md = skill_root / "SKILL.md"
    if not skill_md.exists():
        errors.append("missing SKILL.md")
    else:
        meta, _ = parse_frontmatter(skill_md)
        if meta.get("name") != "explore-agent-team":
            errors.append("SKILL.md frontmatter must set name: explore-agent-team")
        if not meta.get("description"):
            errors.append("SKILL.md frontmatter must include description")
    required = [
        "references/runtime-adapters.md",
        "references/evidence-schema.md",
        "references/report-template.md",
        "scripts/collect_project_snapshot.py",
        "scripts/install_runtime_agents.py",
        "scripts/merge_findings.py",
        "scripts/validate_run_artifacts.py",
    ]
    for relative in required:
        if not (skill_root / relative).exists():
            errors.append(f"missing required file: {relative}")
    return errors, warnings


def validate_claude_agents(skill_root: Path):
    errors = []
    root = skill_root / "assets" / "claude-code" / "agents"
    names = set()
    for role in ROLES:
        path = root / f"{role}.md"
        if not path.exists():
            errors.append(f"missing Claude Code agent: {path.name}")
            continue
        meta, body = parse_frontmatter(path)
        names.add(meta.get("name", ""))
        if meta.get("name") != role:
            errors.append(f"{path.name} must declare name: {role}")
        if not meta.get("description"):
            errors.append(f"{path.name} missing description")
        tools = meta.get("tools", "")
        if not tools or "\n" in tools or not re.search(r"\w", tools):
            errors.append(f"{path.name} must declare tools as a comma-separated list")
        if "explore-agent-team.artifact.v1" not in body:
            errors.append(f"{path.name} must reference explore-agent-team.artifact.v1")
    missing = set(ROLES) - names
    for role in sorted(missing):
        errors.append(f"Claude Code role missing from frontmatter names: {role}")
    return errors


def validate_opencode_agents(skill_root: Path):
    errors = []
    root = skill_root / "assets" / "opencode" / "agents"
    filenames = set()
    for role in ROLES:
        path = root / f"{role}.md"
        if not path.exists():
            errors.append(f"missing OpenCode agent: {path.name}")
            continue
        filenames.add(path.stem)
        meta, body = parse_frontmatter(path)
        if "name" in meta:
            errors.append(f"{path.name} must not depend on name: frontmatter")
        if not meta.get("description"):
            errors.append(f"{path.name} missing description")
        if meta.get("mode") != "subagent":
            errors.append(f"{path.name} must include mode: subagent")
        tools = meta.get("tools", "")
        if "write:" not in tools or "edit:" not in tools or "bash:" not in tools:
            errors.append(f"{path.name} must declare tools as a map with write/edit/bash")
        if "explore-agent-team.artifact.v1" not in body:
            errors.append(f"{path.name} must reference explore-agent-team.artifact.v1")
    missing = set(ROLES) - filenames
    for role in sorted(missing):
        errors.append(f"OpenCode role file missing: {role}")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate explore-agent-team artifacts.")
    parser.add_argument("--skill-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    skill_root = args.skill_root.resolve()
    errors, warnings = validate_skill_root(skill_root)
    errors.extend(validate_claude_agents(skill_root))
    errors.extend(validate_opencode_agents(skill_root))
    payload = {
        "schema_version": "explore-agent-team.validation.v1",
        "status": "error" if errors else "ok",
        "checked_roles": len(ROLES),
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()



