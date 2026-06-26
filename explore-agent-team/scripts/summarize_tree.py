#!/usr/bin/env python3
import argparse
from pathlib import Path


IGNORED = {".git", "node_modules", "dist", "build", "target", "__pycache__", ".venv", "venv"}


def tree(root: Path, max_depth: int) -> str:
    root = root.resolve()
    lines = [f"# Directory Tree: {root.name}", ""]

    def walk(path: Path, prefix: str, depth: int):
        if depth > max_depth:
            return
        children = sorted(
            [child for child in path.iterdir() if child.name not in IGNORED],
            key=lambda item: (item.is_file(), item.name.lower()),
        )
        for index, child in enumerate(children):
            connector = "`-- " if index == len(children) - 1 else "|-- "
            lines.append(f"{prefix}{connector}{child.name}")
            if child.is_dir():
                extension = "    " if index == len(children) - 1 else "|   "
                walk(child, prefix + extension, depth + 1)

    walk(root, "", 1)
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Render a compact Markdown directory tree.")
    parser.add_argument("root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-depth", type=int, default=3)
    args = parser.parse_args()
    if not args.root.is_dir():
        raise SystemExit(f"root is not a directory: {args.root}")
    result = tree(args.root, args.max_depth)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
