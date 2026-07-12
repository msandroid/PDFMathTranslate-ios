#!/usr/bin/env python3
"""Smoke check: converter_core registers all on-device PDF translators; shims stay thin."""

from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONVERTER_CORE = ROOT / "pdf2zh" / "converter_core.py"
SYNC_SCRIPT = ROOT / "scripts" / "sync_converter_shims.py"

ON_DEVICE_TRANSLATOR_CLASSES = frozenset(
    {
        "MadladTranslator",
        "NLLBTranslator",
        "TranslategemmaTranslator",
        "Gemma3ItQatPdfTranslator",
        "Lfm25GgufPdfTranslator",
        "LiteRTLMPdfTranslator",
        "Gemma4LiteRTLMPdfTranslator",
        "AppleTranslator",
        "MLKitTranslator",
    }
)


def _translator_classes_in_init(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef) or node.name != "TranslateConverter":
            continue
        for item in node.body:
            if not isinstance(item, ast.FunctionDef) or item.name != "__init__":
                continue
            for stmt in ast.walk(item):
                if not isinstance(stmt, ast.For):
                    continue
                if not isinstance(stmt.iter, ast.List):
                    continue
                return {
                    elt.id
                    for elt in stmt.iter.elts
                    if isinstance(elt, ast.Name)
                }
    raise RuntimeError(f"TranslateConverter.__init__ translator loop not found in {path}")


def main() -> int:
    proc = subprocess.run(
        [sys.executable, str(SYNC_SCRIPT)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        return proc.returncode

    core = _translator_classes_in_init(CONVERTER_CORE)
    missing = ON_DEVICE_TRANSLATOR_CLASSES - core
    if missing:
        print(
            "converter_core.py missing on-device translators:",
            ", ".join(sorted(missing)),
            file=sys.stderr,
        )
        return 1
    print("ok: converter_core + thin shims")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
