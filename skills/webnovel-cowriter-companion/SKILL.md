---
name: webnovel-cowriter-companion
description: Use this local wrapper when co-writing novels, preparing serial/webnovel chapter handoff briefs, reviewing collaborative drafts, assisting Chinese-language fiction teams, or supporting agent-assisted writer room workflows that need a human-first local CLI with prepare-session and review-draft.
---

这是本仓库自带的**本地 wrapper**，用于调用一个很小的协作写作 CLI；它不是外部 skill 安装器，也不会联网拉依赖。

在仓库根目录运行：

```bash
PYTHONPATH=src python -m webnovel_cowriter_companion prepare-session <project-root> --chapter <n>
PYTHONPATH=src python -m webnovel_cowriter_companion review-draft <project-root> <draft-file>
```

若已经可执行安装，也可直接用：

```bash
webnovel-cowriter-companion prepare-session <project-root> --chapter <n>
webnovel-cowriter-companion review-draft <project-root> <draft-file>
```

当前本地 proof 只做两件事：

- `prepare-session`：整理协作简报，输出锁定事实、开放问题、场景目标、交接提示
- `review-draft`：检查协作漂移，如 `missing_hook`、`unresolved_promise`、`canon_mismatch`、`pov_mismatch`、`collaboration_todo`

参考笔记只用于解释设计灵感，不是运行依赖：

- `references/novel-writer-workflow-guide.md`
- `references/novel-architect.md`
- `references/inkos-multi-agent-novel-writing.md`
- `references/novel-writer-cn.md`
