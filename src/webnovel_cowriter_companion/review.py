from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .workspace import WorkspaceError, load_workspace


@dataclass(frozen=True)
class ReviewFinding:
    code: str
    message: str
    evidence: str

    def to_dict(self) -> dict[str, str]:
        return {"code": self.code, "message": self.message, "evidence": self.evidence}


@dataclass(frozen=True)
class ReviewReport:
    project_root: Path
    draft_file: Path
    chapter: int | None
    findings: tuple[ReviewFinding, ...]

    @property
    def ok(self) -> bool:
        return not self.findings

    def to_dict(self) -> dict[str, object]:
        return {
            "command": "review-draft",
            "projectRoot": str(self.project_root),
            "draftFile": str(self.draft_file),
            "chapter": self.chapter,
            "ok": self.ok,
            "findings": [finding.to_dict() for finding in self.findings],
        }


def review_draft(project_root: str | Path, draft_file: str | Path) -> ReviewReport:
    draft_path = Path(draft_file).expanduser().resolve()
    if not draft_path.exists():
        raise WorkspaceError(f"草稿文件不存在：{draft_path}")
    if not draft_path.is_file():
        raise WorkspaceError(f"草稿路径不是文件：{draft_path}")

    chapter = _infer_chapter(draft_path)
    snapshot = load_workspace(project_root, chapter=chapter)
    draft_text = draft_path.read_text(encoding="utf-8").strip()
    findings: list[ReviewFinding] = []

    findings.extend(_check_collaboration_todos(draft_text))
    findings.extend(_check_pov(snapshot.expected_pov, draft_text))
    findings.extend(_check_canon(snapshot.canon_facts, draft_text))
    findings.extend(_check_promises(snapshot.promises, draft_text))
    findings.extend(_check_hook(draft_text))

    return ReviewReport(
        project_root=snapshot.project_root,
        draft_file=draft_path,
        chapter=chapter,
        findings=tuple(findings),
    )


def render_review_text(report: ReviewReport) -> str:
    title = f"协作审稿 · {report.draft_file.name}"
    status = "通过：没有发现明显协作漂移" if report.ok else f"发现 {len(report.findings)} 项协作漂移"
    lines = [
        title,
        f"项目：{report.project_root}",
        f"结果：{status}",
    ]
    if report.findings:
        lines.append("")
        for finding in report.findings:
            lines.append(f"- {finding.code}：{finding.message}")
            lines.append(f"  证据：{finding.evidence}")
    return "\n".join(lines)


def _infer_chapter(path: Path) -> int | None:
    match = re.search(r"(\d+)", path.stem)
    return int(match.group(1)) if match else None


def _check_collaboration_todos(draft_text: str) -> list[ReviewFinding]:
    markers = ("TODO", "TK", "待补", "待确认", "[待定]", "待定")
    findings: list[ReviewFinding] = []
    for line in draft_text.splitlines():
        cleaned = line.strip()
        if cleaned and any(marker in cleaned for marker in markers):
            findings.append(
                ReviewFinding(
                    code="collaboration_todo",
                    message="草稿里仍然留着协作 TODO / 待补提示，说明交接尚未闭环。",
                    evidence=cleaned,
                )
            )
            break
    return findings


def _check_pov(expected_pov: str | None, draft_text: str) -> list[ReviewFinding]:
    if not expected_pov:
        return []
    explicit = _extract_prefixed_value(draft_text, ("视角", "POV"))
    if explicit and _normalize_text(explicit) != _normalize_text(expected_pov):
        return [
            ReviewFinding(
                code="pov_mismatch",
                message=f"工作区锁定视角是“{expected_pov}”，但草稿显式写成了“{explicit}”。",
                evidence=f"expected={expected_pov}; actual={explicit}",
            )
        ]

    if "第一人称" in expected_pov:
        first_person = draft_text.count("我")
        third_person = draft_text.count("他") + draft_text.count("她")
        if third_person >= max(8, first_person * 2):
            finding = ReviewFinding(
                code="pov_mismatch",
                message="工作区要求第一人称，但草稿更像第三人称叙述。",
                evidence=f"我={first_person}, 他/她={third_person}",
            )
            return [finding]

    if "第三人称" in expected_pov:
        first_person = draft_text.count("我")
        if first_person >= 8:
            finding = ReviewFinding(
                code="pov_mismatch",
                message="工作区要求第三人称，但草稿里第一人称痕迹过重。",
                evidence=f"expected={expected_pov}; 我={first_person}",
            )
            return [finding]

    return []


def _check_canon(canon_facts: tuple[str, ...], draft_text: str) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    draft_fact = _extract_prefixed_value(draft_text, ("事实", "FACT"))
    normalized_facts = {_normalize_text(item): item for item in canon_facts}
    if draft_fact and _normalize_text(draft_fact) not in normalized_facts:
        findings.append(
            ReviewFinding(
                code="canon_mismatch",
                message="草稿显式声明了一个不在当前 canon 里的事实，请人工确认是否改设定。",
                evidence=draft_fact,
            )
        )

    positive_driving = re.search(r"(?<!不)(?<!没)(?<!没有)(?<!未)(开车|驾驶|发动车|发动汽车|踩下油门)", draft_text)
    if any("不会开车" in fact for fact in canon_facts) and positive_driving:
        findings.append(
            ReviewFinding(
                code="canon_mismatch",
                message="工作区锁定人物不会开车，但草稿出现了驾驶相关描写。",
                evidence=f"canon=不会开车; draft contains {positive_driving.group(1)}",
            )
        )
    return findings


def _check_promises(promises: tuple[str, ...], draft_text: str) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    searchable_lines = [line for line in draft_text.splitlines() if "TODO" not in line and "待补" not in line and "待定" not in line]
    searchable_text = "\n".join(searchable_lines)
    for promise in promises:
        keywords = _promise_keywords(promise)
        if keywords and not any(keyword in searchable_text for keyword in keywords):
            findings.append(
                ReviewFinding(
                    code="unresolved_promise",
                    message="工作区里有要求本章回应的伏笔，但草稿里没有看到明确承接。",
                    evidence=promise,
                )
            )
            break
    return findings


def _check_hook(draft_text: str) -> list[ReviewFinding]:
    ending = "\n".join([line.strip() for line in draft_text.splitlines() if line.strip()][-3:])
    hook_markers = ("？", "?", "！", "!", "忽然", "却", "然而", "门外", "下一刻", "下一秒", "未完", "还不知道")
    if ending and any(marker in ending for marker in hook_markers):
        return []
    return [
        ReviewFinding(
            code="missing_hook",
            message="结尾没有明显的连载钩子，下一位协作者接棒空间较弱。",
            evidence=ending or "<empty draft>",
        )
    ]


def _extract_prefixed_value(text: str, prefixes: tuple[str, ...]) -> str | None:
    for line in text.splitlines():
        cleaned = line.strip()
        for prefix in prefixes:
            for separator in (":", "："):
                token = f"{prefix}{separator}"
                if cleaned.startswith(token):
                    value = cleaned[len(token) :].strip()
                    if value:
                        return value
    return None


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", "", value).lower()


def _promise_keywords(promise: str) -> list[str]:
    normalized = re.sub(r"[，。、“”‘’：:；;,.!?！？]", " ", promise)
    normalized = re.sub(r"第\d+章", " ", normalized)
    normalized = re.sub(r"需要|再次|提及|本章|下一章|回应|明确|要在|要把|应该|继续|重新|的", " ", normalized)
    parts = [part for part in normalized.split() if len(part) >= 2]
    stopwords = {"需要", "再次", "提及", "本章", "下一章", "回应", "明确"}
    keywords = [part for part in parts if part not in stopwords]
    return keywords[:3] or ([promise] if promise else [])
