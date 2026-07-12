#!/usr/bin/env python3
"""Verify converter.py and converter_onnx.py are thin shims over converter_core.py."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHIMS = (
    ROOT / "pdf2zh" / "converter.py",
    ROOT / "pdf2zh" / "converter_onnx.py",
)
CORE = ROOT / "pdf2zh" / "converter_core.py"


def _is_shim_only(path: Path) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    imports_from_core = False
    other_defs = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "pdf2zh.converter_core":
            imports_from_core = True
            continue
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            if isinstance(node.value.value, str):
                continue
        other_defs.append(type(node).__name__)
    if not imports_from_core:
        return False
    return not other_defs


def main() -> int:
    if not CORE.is_file():
        print(f"missing {CORE}", file=sys.stderr)
        return 1
    for shim in SHIMS:
        if not _is_shim_only(shim):
            print(f"{shim.name} must only import from pdf2zh.converter_core", file=sys.stderr)
            return 1
    print("ok: converter shims reference converter_core only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
