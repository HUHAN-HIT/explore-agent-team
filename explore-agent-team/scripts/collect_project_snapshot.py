#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


IGNORED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "dist",
    "build",
    "target",
    ".venv",
    "venv",
    "coverage",
}

BUILD_FILES = {
    "package.json",
    "pnpm-workspace.yaml",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "requirements.txt",
    "pom.xml",
    "build.gradle",
    "settings.gradle",
    "go.mod",
    "Cargo.toml",
    "Gemfile",
}

CONFIG_SUFFIXES = {".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env", ".json"}
LANGUAGE_BY_SUFFIX = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".kt": "kotlin",
    ".go": "go",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
}


def rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def within_depth(path: Path, root: Path, max_depth: int) -> bool:
    depth = len(path.relative_to(root).parts)
    return depth <= max_depth


def iter_files(root: Path, max_depth: int):
    ignored_paths = []
    files = []
    for current, dirs, names in sorted_walk(root):
        current_path = Path(current)
        kept_dirs = []
        for dirname in sorted(dirs):
            child = current_path / dirname
            if dirname in IGNORED_DIRS or not within_depth(child, root, max_depth):
                ignored_paths.append(rel(child, root))
            else:
                kept_dirs.append(dirname)
        dirs[:] = kept_dirs
        for name in sorted(names):
            file_path = current_path / name
            if within_depth(file_path, root, max_depth):
                files.append(file_path)
    return files, ignored_paths


def sorted_walk(root: Path):
    import os

    for current, dirs, files in os.walk(root):
        dirs.sort()
        files.sort()
        yield current, dirs, files


def detect_entry_points(root: Path, files):
    entries = []
    for file_path in files:
        name = file_path.name
        relative = rel(file_path, root)
        if name in {"main.py", "app.py", "__main__.py", "manage.py"}:
            entries.append({"path": relative, "type": "python-main-candidate"})
            continue
        if file_path.suffix == ".py":
            try:
                text = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if 'if __name__ == "__main__"' in text or "if __name__ == '__main__'" in text:
                entries.append({"path": relative, "type": "python-main-guard"})
        if name in {"server.js", "server.ts", "main.go", "main.rs"}:
            entries.append({"path": relative, "type": "runtime-main-candidate"})
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="ignore")
        if "[project.scripts]" in text:
            entries.append({"path": "pyproject.toml", "type": "python-project-scripts"})
    return entries


def classify(languages, build_files, entry_points, tests, docs):
    app_type = "unknown"
    build_set = set(build_files)
    if any(item["type"].endswith("scripts") or "main" in item["type"] for item in entry_points):
        app_type = "cli"
    if "package.json" in build_set:
        app_type = "javascript-or-typescript-app"
    if "pom.xml" in build_set or "build.gradle" in build_set:
        app_type = "jvm-app"
    if not languages and not build_files and not entry_points:
        app_type = "unknown"
    evidence_quality = "sparse"
    if docs and (build_files or languages):
        evidence_quality = "medium"
    if docs and tests and entry_points:
        evidence_quality = "high"
    return {
        "languages": sorted(languages),
        "application_type": app_type,
        "evidence_quality": evidence_quality,
    }


def collect(root: Path, max_depth: int):
    root = root.resolve()
    files, ignored_paths = iter_files(root, max_depth)
    relative_files = [rel(path, root) for path in files]
    languages = {
        LANGUAGE_BY_SUFFIX[path.suffix]
        for path in files
        if path.suffix in LANGUAGE_BY_SUFFIX
    }
    build_files = [path for path in relative_files if Path(path).name in BUILD_FILES]
    docs = [
        path
        for path in relative_files
        if Path(path).name.lower() in {"readme.md", "readme.txt", "readme.rst"}
        or path.lower().startswith("docs/")
    ]
    tests = [
        path
        for path in relative_files
        if "/test" in f"/{path.lower()}" or Path(path).name.lower().startswith("test_")
    ]
    configs = [
        path
        for path in relative_files
        if Path(path).suffix.lower() in CONFIG_SUFFIXES and path not in docs
    ]
    entry_points = detect_entry_points(root, files)
    return {
        "schema_version": "explore-agent-team.snapshot.v1",
        "root": str(root),
        "max_depth": max_depth,
        "files": relative_files,
        "build_files": build_files,
        "docs": docs,
        "tests": tests,
        "config_files": configs,
        "entry_points": entry_points,
        "ignored_paths": sorted(ignored_paths),
        "classification": classify(languages, build_files, entry_points, tests, docs),
    }


def main():
    parser = argparse.ArgumentParser(description="Collect an explore-agent-team project snapshot.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-depth", type=int, default=4)
    args = parser.parse_args()

    if not args.root.exists() or not args.root.is_dir():
        raise SystemExit(f"root is not a directory: {args.root}")
    snapshot = collect(args.root, args.max_depth)
    text = json.dumps(snapshot, indent=2, sort_keys=True, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()

