#!/usr/bin/env python3
"""Check pdf2zh kernel / pdf2zh_next availability (dev machine or embedded runtime)."""

from __future__ import annotations

import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PDF2ZH_DIR = os.path.join(ROOT, "pdf2zh")
for path in (ROOT, PDF2ZH_DIR):
    if path not in sys.path:
        sys.path.insert(0, path)

os.environ.setdefault("PDF2ZH_EMBEDDED", "1")


def main() -> int:
    from pathlib import Path

    kernel_dir = Path(PDF2ZH_DIR) / "kernel"
    print("kernel_dir:", kernel_dir, "exists=", kernel_dir.is_dir())
    for name in (
        "kernel_bridge.py",
        "kernel/platform.py",
        "kernel/v2_runner.py",
        "kernel/precise.py",
    ):
        p = Path(PDF2ZH_DIR) / name
        print(f"  {name}:", "ok" if p.is_file() else "MISSING")

    next_root = os.environ.get("PDF2ZH_NEXT_ROOT", "").strip()
    if next_root:
        print("PDF2ZH_NEXT_ROOT:", next_root)
    else:
        for candidate in (
            kernel_dir / "PDFMathTranslate-next.git",
            Path(PDF2ZH_DIR).parent / "PDFMathTranslate-next",
            Path(ROOT).parent
            / "PDFMathTranslate"
            / "pdf2zh"
            / "kernel"
            / "PDFMathTranslate-next.git",
        ):
            if (candidate / "pyproject.toml").is_file():
                print("next candidate:", candidate)
                break

    babeldoc_format = None
    for prefix in sys.path:
        p = Path(prefix) / "babeldoc" / "format" / "pdf" / "high_level.py"
        if p.is_file():
            babeldoc_format = str(p)
            break
    print("babeldoc.format.pdf:", "ok" if babeldoc_format else "MISSING (Precise needs full babeldoc in site-packages)")

    try:
        import pdf2zh_next  # noqa: F401

        print("pdf2zh_next: import OK")
    except ImportError as exc:
        print("pdf2zh_next: not importable:", exc)
        print("precise runtime: unavailable until pdf2zh_next is bundled")
        return 1

    inprocess_ok = False
    try:
        from pdf2zh.kernel.platform import precise_inprocess_usable

        inprocess_ok = precise_inprocess_usable()
        print("precise_inprocess_usable():", inprocess_ok)
    except Exception as exc:
        print("precise_inprocess_usable: error:", exc)

    try:
        from pdf2zh.kernel_bridge import precise_is_available

        print("precise_is_available():", precise_is_available())
    except Exception as exc:
        print("precise_is_available: error:", exc)

    if not inprocess_ok:
        print("precise runtime: unavailable on embedded (use translate_stream / v1 path)")
        return 0

    print("precise runtime: likely available when embedded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
