# selection scorecard

## 为什么值得做

- **问题清晰**：章节交接失真是具体且高频的小痛点
- **实现可控**：纯本地 Markdown + Python CLI 足够验证价值
- **差异化明确**：强调协作 room 的 handoff / drift review，而不是 generic AI 写作助手

## 为什么现在只做这么小

- 目标是先把“release-ready 的最小 proof”做扎实
- 当前用户更需要一个能本地验证的 child repo，而不是大而空的写作平台
- 小 CLI 更适合后续独立发布、独立维护、独立演示

## 本轮选择结论

保留：

- `prepare-session`
- `review-draft`
- 本地 skill wrapper
- 诚实的 evidence / QA 文档

不做：

- Web UI
- 远程协同
- 模型调用
- 多 agent orchestration
- 数据库存档
