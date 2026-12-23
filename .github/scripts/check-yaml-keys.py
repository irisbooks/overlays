#!/usr/bin/env python3
"""Refuse a package file whose text YAML cut at an unquoted comma.

In a flow map, `{name: x, doc: Pick a, b or c}` is not one doc: YAML ends it at
the comma and reads "b or c" as another key, with no value. Published packages
load with unknown keys ignored, so the golden tests pass and the text is lost.
A key with no value inside a flow map is that mistake: quote the text.

Needs PyYAML.
"""
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parents[2]


def cut_keys(text):
    """The (line, key) of every key with no value inside a flow map."""
    found, seen = [], set()

    def walk(node):
        if id(node) in seen:  # an alias
            return
        seen.add(id(node))
        if isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if node.flow_style and isinstance(value, yaml.ScalarNode) and value.style is None and value.value == "":
                    found.append((key.start_mark.line + 1, getattr(key, "value", "")))
                walk(key)
                walk(value)
        elif isinstance(node, yaml.SequenceNode):
            for item in node.value:
                walk(item)

    for document in yaml.compose_all(text, Loader=yaml.SafeLoader):
        if document is not None:
            walk(document)
    return found


def package_files(root):
    manifests = [*root.glob("*/overlay.yaml"), *root.glob("*/*/overlay.yaml")]
    return sorted(f for m in manifests for f in m.parent.rglob("*.yaml"))


def main():
    files = package_files(ROOT)
    if not files:
        raise SystemExit("::error::no package files found")
    failed = False
    for file in files:
        for line, key in cut_keys(file.read_text(encoding="utf-8")):
            failed = True
            print(f"::error file={file.relative_to(ROOT)},line={line}::"
                  f"{key!r} is read as a key of its own: quote the text it belongs to")
    if failed:
        raise SystemExit(1)
    print(f"{len(files)} package files: no text cut at a comma")


if __name__ == "__main__":
    sys.exit(main())
