from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from .review import render_review_text, review_draft
from .session import prepare_session, render_session_text
from .workspace import WorkspaceError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="webnovel-cowriter-companion",
        description="Prepare chapter handoff briefs and review collaborative webnovel drafts.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser(
        "prepare-session",
        help="read a lightweight writing workspace and produce a co-writing session brief",
    )
    prepare.add_argument("project_root", help="小说协作工作区根目录")
    prepare.add_argument("--chapter", required=True, type=int, help="要准备的章节号")
    prepare.add_argument("--output-dir", help="可选：把简报落盘到指定目录")
    prepare.add_argument("--json", action="store_true", help="输出 JSON")

    review = subparsers.add_parser(
        "review-draft",
        help="run deterministic collaboration-drift checks against one draft",
    )
    review.add_argument("project_root", help="小说协作工作区根目录")
    review.add_argument("draft_file", help="要审看的草稿文件")
    review.add_argument("--json", action="store_true", help="输出 JSON")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "prepare-session":
            brief = prepare_session(args.project_root, chapter=args.chapter, output_dir=args.output_dir)
            if args.json:
                print(json.dumps(brief.to_dict(), ensure_ascii=False, indent=2))
            else:
                print(render_session_text(brief))
            return 0

        if args.command == "review-draft":
            report = review_draft(args.project_root, args.draft_file)
            if args.json:
                print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
            else:
                print(render_review_text(report))
            return 0 if report.ok else 1

        parser.error(f"unsupported command: {args.command}")
    except WorkspaceError as exc:
        print(f"输入错误：{exc}", file=sys.stderr)
        return 2

    return 2
