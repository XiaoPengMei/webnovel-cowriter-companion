from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GOOD_PROJECT = PROJECT_ROOT / "tests" / "fixtures" / "workspaces" / "good-project"
BAD_PROJECT = PROJECT_ROOT / "tests" / "fixtures" / "workspaces" / "bad-project"


def _env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PROJECT_ROOT / "src")
    return env


def test_prepare_session_cli_outputs_json() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "webnovel_cowriter_companion",
            "prepare-session",
            str(GOOD_PROJECT),
            "--chapter",
            "2",
            "--json",
        ],
        capture_output=True,
        text=True,
        env=_env(),
        check=False,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["command"] == "prepare-session"
    assert payload["chapter"] == 2
    assert any("不会开车" in item for item in payload["lockedFacts"])


def test_review_draft_cli_reports_findings() -> None:
    draft = GOOD_PROJECT / "drafts" / "chapter-02-drift.md"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "webnovel_cowriter_companion",
            "review-draft",
            str(GOOD_PROJECT),
            str(draft),
            "--json",
        ],
        capture_output=True,
        text=True,
        env=_env(),
        check=False,
    )

    assert result.returncode == 1
    payload = json.loads(result.stdout)
    codes = {item["code"] for item in payload["findings"]}
    assert {"collaboration_todo", "pov_mismatch", "canon_mismatch", "unresolved_promise", "missing_hook"} <= codes


def test_prepare_session_cli_rejects_incomplete_workspace() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "webnovel_cowriter_companion",
            "prepare-session",
            str(BAD_PROJECT),
            "--chapter",
            "1",
        ],
        capture_output=True,
        text=True,
        env=_env(),
        check=False,
    )

    assert result.returncode == 2
    assert "工作区不完整" in result.stderr
