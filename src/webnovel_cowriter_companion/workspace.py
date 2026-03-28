from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Iterable


class WorkspaceError(ValueError):
    """Raised when a project workspace cannot be loaded."""


@dataclass(frozen=True)
class WorkspaceSnapshot:
    project_root: Path
    chapter: int | None
    overview_path: Path
    cast_path: Path
    outline_path: Path
    prior_notes_path: Path | None
    overview: str
    cast: str
    outline: str
    chapter_outline: str | None
    prior_notes: str | None
    canon_facts: tuple[str, ...]
    open_questions: tuple[str, ...]
    promises: tuple[str, ...]
    expected_pov: str | None


_REQUIRED_CANDIDATES: dict[str, tuple[str, ...]] = {
    "overview": ("overview.md", "story-overview.md", "project-overview.md"),
    "cast": ("characters.md", "cast.md", "character-sheet.md"),
    "outline": ("outline.md", "story-outline.md", "chapter-outline.md"),
}


def load_workspace(project_root: str | Path, chapter: int | None = None) -> WorkspaceSnapshot:
    root = Path(project_root).expanduser().resolve()
    if not root.exists():
        raise WorkspaceError(f"项目目录不存在：{root}")
    if not root.is_dir():
        raise WorkspaceError(f"项目路径不是目录：{root}")

    required_paths = {
        name: _find_first_existing(root, candidates) for name, candidates in _REQUIRED_CANDIDATES.items()
    }
    missing = [name for name, path in required_paths.items() if path is None]
    if missing:
        joined = "、".join(missing)
        raise WorkspaceError(f"工作区不完整，缺少必需文档：{joined}")

    overview_path = required_paths["overview"]
    cast_path = required_paths["cast"]
    outline_path = required_paths["outline"]
    assert overview_path is not None
    assert cast_path is not None
    assert outline_path is not None

    overview = _read_text(overview_path)
    cast = _read_text(cast_path)
    outline = _read_text(outline_path)
    prior_notes_path = _find_prior_notes(root, chapter)
    prior_notes = _read_text(prior_notes_path) if prior_notes_path is not None else None
    chapter_outline = _extract_chapter_outline(outline, chapter)

    canon_facts = tuple(
        _unique_preserving_order(
            [
                *_collect_prefixed_items(overview, ("事实", "FACT")),
                *_collect_prefixed_items(cast, ("事实", "FACT")),
                *(_collect_prefixed_items(prior_notes, ("事实", "FACT")) if prior_notes else []),
            ]
        )
    )
    if not canon_facts:
        canon_facts = tuple(
            _unique_preserving_order(
                [
                    *_extract_bullets(overview, limit=3),
                    *_extract_bullets(cast, limit=3),
                    *(_extract_bullets(prior_notes, limit=2) if prior_notes else []),
                ]
            )[:6]
        )

    open_questions = tuple(
        _unique_preserving_order(
            [
                *_collect_question_like_lines(chapter_outline or outline),
                *(_collect_question_like_lines(prior_notes) if prior_notes else []),
            ]
        )
    )
    promises = tuple(
        _unique_preserving_order(
            [
                *_collect_prefixed_items(chapter_outline or outline, ("伏笔", "Promise")),
                *(_collect_prefixed_items(prior_notes, ("伏笔", "Promise")) if prior_notes else []),
            ]
        )
    )
    expected_pov = _first_or_none(
        [
            *_collect_prefixed_items(overview, ("视角", "POV")),
            *_collect_prefixed_items(cast, ("视角", "POV")),
            *_collect_prefixed_items(chapter_outline or outline, ("视角", "POV")),
        ]
    )

    return WorkspaceSnapshot(
        project_root=root,
        chapter=chapter,
        overview_path=overview_path,
        cast_path=cast_path,
        outline_path=outline_path,
        prior_notes_path=prior_notes_path,
        overview=overview,
        cast=cast,
        outline=outline,
        chapter_outline=chapter_outline,
        prior_notes=prior_notes,
        canon_facts=canon_facts,
        open_questions=open_questions,
        promises=promises,
        expected_pov=expected_pov,
    )


def _find_first_existing(root: Path, candidates: Iterable[str]) -> Path | None:
    for relative_path in candidates:
        path = root / relative_path
        if path.is_file():
            return path
    return None


def _find_prior_notes(root: Path, chapter: int | None) -> Path | None:
    if chapter is None or chapter <= 1:
        return None
    previous = chapter - 1
    labels = {str(previous), f"{previous:02d}"}
    candidates: list[Path] = []
    for label in labels:
        candidates.extend(
            [
                root / "notes" / f"chapter-{label}.md",
                root / "notes" / "chapters" / f"chapter-{label}.md",
                root / "chapter-notes" / f"chapter-{label}.md",
            ]
        )
    for path in candidates:
        if path.is_file():
            return path
    return None


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def _extract_chapter_outline(outline_text: str, chapter: int | None) -> str | None:
    if chapter is None:
        return None
    pattern = re.compile(
        rf"^##+\s*(?:第\s*0*{chapter}\s*章|chapter\s*0*{chapter})\b.*?(?=^##+\s|\Z)",
        re.IGNORECASE | re.MULTILINE | re.DOTALL,
    )
    match = pattern.search(outline_text)
    if match:
        return match.group(0).strip()
    return None


def _collect_prefixed_items(text: str | None, prefixes: tuple[str, ...]) -> list[str]:
    if not text:
        return []
    items: list[str] = []
    for line in text.splitlines():
        cleaned = _clean_line(line)
        for prefix in prefixes:
            for separator in (":", "："):
                token = f"{prefix}{separator}"
                if cleaned.startswith(token):
                    value = cleaned[len(token) :].strip()
                    if value:
                        items.append(value)
    return items


def _collect_question_like_lines(text: str | None) -> list[str]:
    if not text:
        return []
    results: list[str] = []
    markers = ("？", "?", "待定", "未定", "待确认", "开放问题", "open question")
    for line in text.splitlines():
        cleaned = _clean_line(line)
        lowered = cleaned.lower()
        if cleaned and any(marker in cleaned or marker in lowered for marker in markers):
            results.append(cleaned)
    return results


def _extract_bullets(text: str | None, limit: int) -> list[str]:
    if not text:
        return []
    results: list[str] = []
    for line in text.splitlines():
        cleaned = _clean_line(line)
        if not cleaned:
            continue
        if line.lstrip().startswith(("-", "*")) or re.match(r"^\d+[.)]\s+", line.strip()):
            results.append(cleaned)
        if len(results) >= limit:
            break
    return results


def _clean_line(line: str) -> str:
    stripped = line.strip()
    stripped = re.sub(r"^[-*]\s+", "", stripped)
    stripped = re.sub(r"^\d+[.)]\s+", "", stripped)
    return stripped.strip()


def _first_or_none(items: Iterable[str]) -> str | None:
    for item in items:
        if item:
            return item
    return None


def _unique_preserving_order(items: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        normalized = item.strip()
        if normalized and normalized not in seen:
            seen.add(normalized)
            ordered.append(normalized)
    return ordered
