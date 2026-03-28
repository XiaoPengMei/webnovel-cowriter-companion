# happy path

## 场景

使用 `tests/fixtures/workspaces/good-project` 作为健康工作区：

- 有 `overview.md`
- 有 `characters.md`
- 有 `outline.md`
- 有上一章备注 `notes/chapter-01.md`
- 有一份健康草稿 `drafts/chapter-02-clean.md`

## 验证命令

```bash
PYTHONPATH=src python3 -m webnovel_cowriter_companion prepare-session tests/fixtures/workspaces/good-project --chapter 2
PYTHONPATH=src python3 -m webnovel_cowriter_companion review-draft tests/fixtures/workspaces/good-project tests/fixtures/workspaces/good-project/drafts/chapter-02-clean.md
```

## 预期

- `prepare-session` 退出码为 `0`
- 输出包含场景目标、锁定事实、开放问题、交接提示
- `review-draft` 退出码为 `0`
- 输出明确说明没有发现明显协作漂移

## 说明

这个 happy path 证明的不是“小说写得多好”，而是：给定一个最小而规范的 writer-room 工作区，CLI 能稳定产出 handoff brief，并能把健康草稿判为 clean。
