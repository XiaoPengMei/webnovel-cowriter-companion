# failure path

## 场景 1：工作区不完整

`tests/fixtures/workspaces/bad-project` 是一个空目录，没有概览、人物、总纲文件。

命令：

```bash
PYTHONPATH=src python3 -m webnovel_cowriter_companion prepare-session tests/fixtures/workspaces/bad-project --chapter 1
```

预期：

- 退出码 `2`
- stderr 明确提示工作区不完整

## 场景 2：草稿出现协作漂移

`tests/fixtures/workspaces/good-project/drafts/chapter-02-drift.md` 故意包含：

- 显式 POV 不匹配
- 显式 canon 事实冲突
- TODO 残留
- 没有兑现既有伏笔
- 结尾没有连载钩子

命令：

```bash
PYTHONPATH=src python3 -m webnovel_cowriter_companion review-draft tests/fixtures/workspaces/good-project tests/fixtures/workspaces/good-project/drafts/chapter-02-drift.md
```

预期：

- 退出码 `1`
- 输出出现 `pov_mismatch`、`canon_mismatch`、`collaboration_todo`、`unresolved_promise`、`missing_hook`

## 说明

failure path 的价值在于：它证明这个工具能把“需要人工复核的 handoff 风险”明确打出来，而不是默默通过。
