#!/usr/bin/env python3
"""Validate a wiki/issues/*.md page against the schema in wiki/CLAUDE.md §6.

Usage:
    uv run python tools/lint_issue_page.py <path-to-issue-md>

Exits 0 (silent) if the page passes. Exits 1 and prints problems to stderr
if something required is missing, so a hook can surface it back to the model.
Only handles the fixed frontmatter shape this project uses — not a general
YAML parser.
"""
import re
import sys
from pathlib import Path

REQUIRED_FRONTMATTER_KEYS = ["type", "id", "status", "updated", "related", "source"]
ISSUE_ID_RE = re.compile(r"^\d{6}-\d{4}$")


def parse_frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return {}
    fm_text = m.group(1)
    result: dict[str, object] = {}
    current_key = None
    for line in fm_text.splitlines():
        list_item = re.match(r"^\s*-\s+(.*)$", line)
        if list_item and current_key:
            result.setdefault(current_key, [])
            if isinstance(result[current_key], list):
                result[current_key].append(list_item.group(1).strip())
            continue
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            current_key = key
            if val.startswith("[") and val.endswith("]"):
                items = [v.strip() for v in val[1:-1].split(",") if v.strip()]
                result[key] = items
            elif val:
                result[key] = val
            else:
                result[key] = []  # populated by following list items, if any
    return result


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists() or path.suffix != ".md" or "issues" not in path.parts:
        sys.exit(0)  # not an issue page, nothing to check

    text = path.read_text(encoding="utf-8")
    problems = []

    fm = parse_frontmatter(text)
    if not fm:
        problems.append("frontmatter(---로 감싼 블록)가 없음")
    else:
        for key in REQUIRED_FRONTMATTER_KEYS:
            if key not in fm or fm[key] in ("", [], None):
                problems.append(f"frontmatter에 `{key}` 필드가 없거나 비어있음")
        if isinstance(fm.get("related"), list) and len(fm["related"]) == 0:
            problems.append("`related`가 비어있음 — 최소 product 1개는 있어야 함")
        if isinstance(fm.get("source"), list) and len(fm["source"]) == 0:
            problems.append("`source`가 비어있음 — raw 파일 경로를 최소 1개 적어야 함")
        issue_id = fm.get("id")
        if isinstance(issue_id, str) and not ISSUE_ID_RE.match(issue_id):
            problems.append(f"`id`가 YYMMDD-NNNN 형식이 아님: `{issue_id}`")

    if not ISSUE_ID_RE.match(path.stem):
        problems.append(f"파일명이 YYMMDD-NNNN 형식이 아님: `{path.stem}`")

    # 8D 단계 섹션(팀 구성~유효성 검증)은 진행 단계에 따라 있을 수도 없을 수도 있으므로
    # 구조 검증 대상이 아니다 — frontmatter와 파일명 형식만 검증한다.

    if problems:
        print(f"[lint] {path} 검증 실패:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        print(
            "wiki/CLAUDE.md §6 체크리스트를 다시 확인하고 위 항목을 채운 뒤 다시 저장하라.",
            file=sys.stderr,
        )
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
