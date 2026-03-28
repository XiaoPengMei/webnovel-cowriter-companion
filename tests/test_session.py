from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

review_draft = importlib.import_module("webnovel_cowriter_companion.review").review_draft
prepare_session = importlib.import_module("webnovel_cowriter_companion.session").prepare_session
WorkspaceError = importlib.import_module("webnovel_cowriter_companion.workspace").WorkspaceError


def test_prepare_session_writes_markdown_brief(good_project: Path, tmp_path: Path) -> None:
    brief = prepare_session(good_project, chapter=2, output_dir=tmp_path)
    output_path = brief.output_path

    assert brief.chapter == 2
    assert any("临港城" in item or "不会开车" in item for item in brief.locked_facts)
    assert any("开放问题" in item or "待确认" in item for item in brief.open_questions)
    assert output_path is not None
    assert output_path == tmp_path / "chapter-02-session-brief.md"
    assert output_path.exists()
    assert "第2章协作简报" in output_path.read_text(encoding="utf-8")


def test_review_draft_clean_fixture_passes(good_project: Path) -> None:
    report = review_draft(good_project, good_project / "drafts" / "chapter-02-clean.md")
    assert report.ok is True
    assert report.findings == ()


def test_prepare_session_rejects_bad_workspace(bad_project: Path) -> None:
    with pytest.raises(WorkspaceError):
        _ = prepare_session(bad_project, chapter=1)
