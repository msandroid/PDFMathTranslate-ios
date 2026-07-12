#!/usr/bin/env python3
"""Smoke check: Apple PDF batch bridge performance and MainActor safety."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = (
    ROOT
    / "TranslateBluePackage"
    / "Sources"
    / "TranslateBlueFeature"
    / "Services"
    / "Translation"
    / "AppleTranslationBridge.swift"
)


def _function_body(source: str, name: str) -> str:
    match = re.search(rf"private func {re.escape(name)}\b", source)
    if not match:
        raise RuntimeError(f"{name} not found in {BRIDGE}")
    brace = source.find("{", match.end())
    if brace < 0:
        raise RuntimeError(f"{name} body not found in {BRIDGE}")
    depth = 0
    for offset, char in enumerate(source[brace:], start=brace):
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return source[brace : offset + 1]
    raise RuntimeError(f"{name} body is not balanced in {BRIDGE}")


def main() -> int:
    source = BRIDGE.read_text(encoding="utf-8")
    blocking = _function_body(source, "performApplePDFTranslateBatchBlocking")
    work = _function_body(source, "performApplePDFTranslateBatchWork")
    if re.search(r"\bTask\s*\{\s*@MainActor\b", blocking):
        print(
            "Apple PDF batch bridge enqueues batch work on MainActor; "
            "this can starve while Python ctypes blocks the main thread.",
            file=sys.stderr,
        )
        return 1
    if "Task.detached(priority: .userInitiated)" not in blocking:
        print("Apple PDF batch must use Task.detached for ctypes-safe execution.", file=sys.stderr)
        return 1
    if "waitForApplePDFBatchOnMainThread" not in blocking:
        print("Apple PDF batch main-thread wait helper missing.", file=sys.stderr)
        return 1
    if "withThrowingTaskGroup" not in work:
        print("Apple PDF batch work body does not use task groups for segments.", file=sys.stderr)
        return 1
    if "applePDFMaxConcurrentSegments" not in source:
        print("Apple PDF batch concurrency constant missing.", file=sys.stderr)
        return 1
    if "detached batch + run loop pump" not in source:
        print("Apple PDF batch main-thread path must document detached batch + run loop pump.", file=sys.stderr)
        return 1
    if "PDF batch prewarm skipped (already warm)" not in source:
        print("Apple PDF batch must skip redundant prewarm when already warm.", file=sys.stderr)
        return 1
    if "isPrewarmed" not in source:
        print("Apple PDF batch must consult session pool isPrewarmed.", file=sys.stderr)
        return 1
    print("ok: Apple PDF batch uses detached work + run loop pump on main")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
