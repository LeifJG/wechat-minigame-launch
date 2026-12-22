"""Scan submission-facing docs for stale version numbers / known-old claims before review.

Reusable helper for launch-review cleanup. Historical changelogs (版本更新文案/发布日志)
are intentionally NOT in the default list because they keep old version numbers by design.

Usage (from project root):
    python check_stale_docs.py --version 2.3.0
    python check_stale_docs.py --version 2.3.0 --allow 2.1.0 --forbid "13 关" --forbid "无排行榜"
    python check_stale_docs.py --version 2.3.0 --docs docs/提审信息.md docs/小程序介绍.md ...

Exit code 0 = no stale versions/forbidden phrases found in the scanned docs.
Adjust DEFAULT_DOCS to the new project's submission docs. This is a reminder/audit helper,
not a substitute for reading the current version facts against the build.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_DOCS = [
    "docs/提审信息.md",
    "docs/提审/自审自查报告模板.md",
    "docs/小程序介绍.md",
    "上线计划.md",
    "docs/游戏主题与功能价值.md",
]

VERSION_RE = re.compile(r"(?<![\d.])v?(\d+\.\d+\.\d+)(?![\d.])")


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan submission docs for stale version numbers / old claims.")
    parser.add_argument("--version", required=True, help="current release version, e.g. 2.3.0")
    parser.add_argument("--docs", nargs="*", default=None, help="docs to scan (defaults to common submission docs)")
    parser.add_argument("--allow", nargs="*", default=[], help="older versions still legitimately referenced")
    parser.add_argument("--forbid", action="append", default=[], help="extra literal phrase that must not appear")
    args = parser.parse_args()

    root = Path.cwd()
    docs = [Path(d) for d in (args.docs if args.docs is not None else DEFAULT_DOCS)]
    allowed = {args.version, *args.allow}
    forbidden = [p for p in args.forbid if p]
    findings: list[str] = []

    for rel in docs:
        p = rel if rel.is_absolute() else root / rel
        if not p.exists():
            print(f"[skip] {rel} (not found)")
            continue
        text = p.read_text(encoding="utf-8")
        lines = text.splitlines()
        for lineno, line in enumerate(lines, 1):
            # Engine / platform versions (e.g. Cocos Creator 3.8.6, wx libVersion 1.0.0) are not release versions.
            if any(tag in line for tag in ("Cocos", "libVersion", "引擎版本", "engineVersion")):
                continue
            for m in VERSION_RE.finditer(line):
                ver = m.group(1)
                if ver not in allowed:
                    findings.append(f"{rel}:{lineno}: stale version {ver} (current {args.version}) :: {line.strip()[:160]}")
            for phrase in forbidden:
                if phrase in line:
                    findings.append(f"{rel}:{lineno}: forbidden/old phrase '{phrase}' :: {line.strip()[:160]}")
        print(f"[scan] {rel}: {len(lines)} lines")

    if findings:
        print(f"\nFAILED: {len(findings)} stale item(s) need review:")
        for f in findings:
            print("  -", f)
        print("\nRewrite these docs to the current version facts, or pass --allow for legitimate historical refs.")
        return 1
    print(f"\nOK: scanned {len(docs)} doc(s); no version other than {sorted(allowed)} and no forbidden phrases found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
