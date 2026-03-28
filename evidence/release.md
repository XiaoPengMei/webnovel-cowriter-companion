# release

## 本地发布状态

当前仓库已补齐为一个可本地发布的最小 Python CLI + 本地 skill wrapper：

- `src/webnovel_cowriter_companion/`：实现包体、CLI、workspace 读取、session brief、draft review
- `skills/webnovel-cowriter-companion/`：本地 wrapper + 4 份参考笔记
- `tests/`：CLI 与核心逻辑测试、好/坏工作区 fixtures
- `evidence/`：需求、选择、QA、release 说明

## 发布边界

- 这是 human-first co-writing room 工具，不是自动写作引擎
- 只包含 `prepare-session` 与 `review-draft`
- 不做网络访问、服务端、数据库或 UI

## release-ready 判定

以本地验证为准：

- `pytest` 通过
- 代表性 CLI 命令可运行（仓库内直跑用 `PYTHONPATH=src`，或先 editable install）
- `python -m build` 成功

若以上三项都为绿，说明这个 child repo 已达到“本地 release-ready，可独立演示/独立发布”的标准。
