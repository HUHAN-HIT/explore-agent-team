#!/usr/bin/env python3
import argparse
import shutil
from pathlib import Path


RUNTIMES = {"claude-code", "opencode"}


def destination(runtime: str, target: str, repo: Path | None) -> Path:
    if target == "repo":
        if repo is None:
            raise SystemExit("--repo is required when --target repo")
        base = repo
        return base / (".claude" if runtime == "claude-code" else ".opencode") / "agents"
    if target == "user":
        home = Path.home()
        if runtime == "claude-code":
            return home / ".claude" / "agents"
        return home / ".config" / "opencode" / "agents"
    raise SystemExit(f"unknown target: {target}")


def install(skill_root: Path, runtime: str, dest: Path, force: bool):
    source = skill_root / "assets" / runtime / "agents"
    if not source.is_dir():
        raise SystemExit(f"agent source not found: {source}")
    dest.mkdir(parents=True, exist_ok=True)
    copied = []
    for agent in sorted(source.glob("*.md")):
        target = dest / agent.name
        if target.exists() and not force:
            raise SystemExit(f"already exists; refusing to overwrite without --force: {target}")
        shutil.copy2(agent, target)
        copied.append(target)
    return copied


def main():
    parser = argparse.ArgumentParser(description="Install explore-agent-team runtime agents.")
    parser.add_argument("--runtime", required=True, choices=sorted(RUNTIMES))
    parser.add_argument("--target", required=True, choices=["repo", "user"])
    parser.add_argument("--repo", type=Path)
    parser.add_argument("--skill-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    dest = destination(args.runtime, args.target, args.repo)
    copied = install(args.skill_root.resolve(), args.runtime, dest, args.force)
    for path in copied:
        print(path)


if __name__ == "__main__":
    main()

