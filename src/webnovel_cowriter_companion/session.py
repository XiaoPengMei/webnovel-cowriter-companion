from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .workspace import WorkspaceSnapshot, load_workspace


@dataclass(frozen=True)
class PreparedSession:
    project_root: Path
    chapter: int
    scene_goal: str
    locked_facts: tuple[str, ...]
    open_questions: tuple[str, ...]
    handoff_guidance: tuple[str, ...]
    sources: tuple[str, ...]
    output_path: Path | None = None

    def to_dict(self) -> dict[str, object]:
        return {
            "command": "prepare-session",
            "projectRoot": str(self.project_root),
            "chapter": self.chapter,
            "sceneGoal": self.scene_goal,
            "lockedFacts": list(self.locked_facts),
            "openQuestions": list(self.open_questions),
            "handoffGuidance": list(self.handoff_guidance),
            "sources": list(self.sources),
            "outputPath": str(self.output_path) if self.output_path else None,
        }


def prepare_session(project_root: str | Path, chapter: int, output_dir: str | Path | None = None) -> PreparedSession:
    snapshot = load_workspace(project_root, chapter=chapter)
    scene_goal = _derive_scene_goal(snapshot)
    locked_facts = _derive_locked_facts(snapshot)
    open_questions = _derive_open_questions(snapshot, chapter)
    handoff_guidance = _derive_handoff_guidance(snapshot, scene_goal)
    sources = tuple(
        source
        for source in (
            snapshot.overview_path.name,
            snapshot.cast_path.name,
            snapshot.outline_path.name,
            snapshot.prior_notes_path.name if snapshot.prior_notes_path else None,
        )
        if source is not None
    )

    brief = PreparedSession(
        project_root=snapshot.project_root,
        chapter=chapter,
        scene_goal=scene_goal,
        locked_facts=locked_facts,
        open_questions=open_questions,
        handoff_guidance=handoff_guidance,
        sources=sources,
        output_path=None,
    )
    if output_dir is None:
        return brief

    target_dir = Path(output_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    output_path = target_dir / f"chapter-{chapter:02d}-session-brief.md"
    _ = output_path.write_text(render_session_markdown(brief), encoding="utf-8")
    return PreparedSession(
        project_root=brief.project_root,
        chapter=brief.chapter,
        scene_goal=brief.scene_goal,
        locked_facts=brief.locked_facts,
        open_questions=brief.open_questions,
        handoff_guidance=brief.handoff_guidance,
        sources=brief.sources,
        output_path=output_path,
    )


def render_session_text(brief: PreparedSession) -> str:
    lines = [
        f"协作简报 · 第{brief.chapter}章",
        f"项目：{brief.project_root}",
        f"场景目标：{brief.scene_goal}",
        "",
        "锁定事实：",
        *_numbered(brief.locked_facts),
        "",
        "开放问题：",
        *_numbered(brief.open_questions),
        "",
        "交接提示：",
        *_numbered(brief.handoff_guidance),
        "",
        f"来源：{', '.join(brief.sources)}",
    ]
    if brief.output_path:
        lines.append(f"已写出简报：{brief.output_path}")
    return "\n".join(lines)


def render_session_markdown(brief: PreparedSession) -> str:
    lines = [
        f"# 第{brief.chapter}章协作简报",
        "",
        f"- 项目：`{brief.project_root}`",
        f"- 场景目标：{brief.scene_goal}",
        f"- 来源：{', '.join(brief.sources)}",
        "",
        "## 锁定事实",
        *[f"- {item}" for item in brief.locked_facts],
        "",
        "## 开放问题",
        *[f"- {item}" for item in brief.open_questions],
        "",
        "## 交接提示",
        *[f"- {item}" for item in brief.handoff_guidance],
    ]
    return "\n".join(lines).strip() + "\n"


def _derive_scene_goal(snapshot: WorkspaceSnapshot) -> str:
    search_text = snapshot.chapter_outline or snapshot.outline
    for prefix in ("场景目标", "scene goal"):
        for line in search_text.splitlines():
            stripped = line.strip()
            if stripped.lower().startswith(prefix.lower() + ":") or stripped.startswith(prefix + "："):
                return stripped.split(":", 1)[-1].split("：", 1)[-1].strip()
    for line in search_text.splitlines():
        cleaned = line.strip().lstrip("-*").strip()
        if cleaned and not cleaned.startswith("#"):
            for prefix in ("场景目标", "scene goal"):
                if cleaned.lower().startswith(prefix.lower() + ":") or cleaned.startswith(prefix + "："):
                    return cleaned.split(":", 1)[-1].split("：", 1)[-1].strip()
            return cleaned
    return f"根据现有总纲推进第{snapshot.chapter}章，并为下一章留下明确的接力钩子。"


def _derive_locked_facts(snapshot: WorkspaceSnapshot) -> tuple[str, ...]:
    facts = list(snapshot.canon_facts)
    if not facts:
        facts = [
            "工作区没有显式事实标记，先人工确认核心设定后再续写。",
        ]
    return tuple(facts[:6])


def _derive_open_questions(snapshot: WorkspaceSnapshot, chapter: int) -> tuple[str, ...]:
    questions = list(snapshot.open_questions)
    if not questions and snapshot.promises:
        questions.extend([f"本章要不要明确兑现：{item}" for item in snapshot.promises[:2]])
    if snapshot.prior_notes_path is None:
        questions.append("没有发现上一章收尾备注，开场节奏与接续点需要人工确认。")
    if snapshot.chapter_outline is None:
        questions.append(f"总纲里没有单独标出第{chapter}章，请人工确认本章主冲突与结尾钩子。")
    if not questions:
        questions.append("本章结尾的连载钩子是否足够明确？")
    return tuple(questions[:5])


def _derive_handoff_guidance(snapshot: WorkspaceSnapshot, scene_goal: str) -> tuple[str, ...]:
    guidance = [
        f"先围绕“{scene_goal}”写一版，不要在首稿里主动改动已锁定设定。",
        "写作时优先保留人物关系、信息差与上一章已埋下的情绪延续。",
        "完稿后再跑一遍 review-draft，先清掉 TODO、POV 漂移与设定冲突。",
    ]
    if snapshot.promises:
        promise = snapshot.promises[0].rstrip("。！？!? ")
        guidance.insert(1, f"本章至少要回应一个既有伏笔：{promise}。")
    return tuple(guidance[:4])


def _numbered(items: tuple[str, ...]) -> list[str]:
    return [f"{index}. {item}" for index, item in enumerate(items, start=1)]
