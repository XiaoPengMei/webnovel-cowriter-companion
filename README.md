# webnovel-cowriter-companion

`webnovel-cowriter-companion` 是一个很小的本地 Python CLI + 本地 skill wrapper，用来服务**人类主导的网文协作写作室**：上一位作者先准备章节交接简报，下一位作者再用固定规则自查草稿有没有跑偏。

它**不是自动写小说器**，也不做联网、多 agent 编排、数据库或 Web UI。当前范围只保留两个命令：

```bash
webnovel-cowriter-companion prepare-session <project-root> --chapter <n>
webnovel-cowriter-companion review-draft <project-root> <draft-file>

python -m webnovel_cowriter_companion prepare-session <project-root> --chapter <n>
python -m webnovel_cowriter_companion review-draft <project-root> <draft-file>
```

如果你还没有安装包、只是直接在仓库根目录临时运行，请改用：

```bash
PYTHONPATH=src python3 -m webnovel_cowriter_companion prepare-session <project-root> --chapter <n>
PYTHONPATH=src python3 -m webnovel_cowriter_companion review-draft <project-root> <draft-file>
```

## 这个小工具解决什么问题

在连载/网文协作里，最容易出错的不是“写不出来”，而是：

- 上一章锁死的人设和事实没人整理
- 本章目标、悬念、未兑现伏笔交接不清
- 接棒作者写完后，草稿里混入 POV 漂移、设定冲突、协作 TODO、尾章没有钩子

这个仓库把这两段动作缩成两个可本地复跑的命令：

- `prepare-session`：从轻量工作区读出概览、人物、总纲、上一章备注，整理成**协作写作简报**
- `review-draft`：对草稿跑一组**确定性启发式检查**，提示常见协作漂移

## 轻量工作区约定

项目根目录至少需要这三份 Markdown：

- `overview.md`（或 `story-overview.md` / `project-overview.md`）
- `characters.md`（或 `cast.md` / `character-sheet.md`）
- `outline.md`（或 `story-outline.md` / `chapter-outline.md`）

可选：

- `notes/chapter-<n-1>.md` 或 `notes/chapters/chapter-<n-1>.md`：上一章收尾备注

为了让检查更稳，建议在普通 Markdown 里偶尔加这些轻量标记：

- `事实：...` / `FACT: ...`
- `视角：...` / `POV: ...`
- `伏笔：...` / `Promise: ...`
- `开放问题：...`

它们只是增强信号，不是复杂 schema。

## 本地安装

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install --no-build-isolation -e .
```

## 用法

### 1) 生成协作写作简报

```bash
.venv/bin/python -m webnovel_cowriter_companion prepare-session tests/fixtures/workspaces/good-project --chapter 2
```

可选输出 JSON：

```bash
.venv/bin/webnovel-cowriter-companion prepare-session tests/fixtures/workspaces/good-project --chapter 2 --json
```

也可以把简报写入目录：

```bash
.venv/bin/webnovel-cowriter-companion prepare-session tests/fixtures/workspaces/good-project --chapter 2 --output-dir /tmp/session-briefs
```

### 2) 审查章节草稿

```bash
.venv/bin/python -m webnovel_cowriter_companion review-draft \
  tests/fixtures/workspaces/good-project \
  tests/fixtures/workspaces/good-project/drafts/chapter-02-drift.md
```

当工具发现协作漂移时，退出码为 `1`，并输出类似：

- `missing_hook`
- `unresolved_promise`
- `canon_mismatch`
- `pov_mismatch`
- `collaboration_todo`

## 退出码

- `0`：成功，且没有发现问题
- `1`：命令执行成功，但发现协作问题
- `2`：输入不合法（目录缺失、文件缺失、工作区不完整等）

## 本地验证

```bash
python3 -m pytest
PYTHONPATH=src python3 -m webnovel_cowriter_companion prepare-session tests/fixtures/workspaces/good-project --chapter 2
PYTHONPATH=src python3 -m webnovel_cowriter_companion review-draft tests/fixtures/workspaces/good-project tests/fixtures/workspaces/good-project/drafts/chapter-02-drift.md
python3 -m build
```

## 当前范围

- 只支持 `prepare-session` 与 `review-draft`
- 只支持本地 Markdown 工作区
- 只做确定性规则与轻量启发式，不做“自动续写”
- 不调用外部 skill，不联网，不做 agent orchestration

本仓库更像一个**协作写作室的交接辅助件**，不是代替作者判断的写作引擎。
