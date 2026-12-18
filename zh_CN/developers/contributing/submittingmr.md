(ch_submittingmr)=

# 提交合并请求

`git push` 会在终端中打印一个 URL，你可以用它来发起合并请求。或者，使用 [GitLab 的 Web 界面](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)。

- 默认的**目标**分支是 `main`；如果你的分支是从 `release` 开始的，请选择它作为目标分支。
- 如果该合并请求解决了某个未关闭的 [issue](https://gitlab.com/petsc/petsc/issues)，请在 MR 描述中包含 [closing pattern](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#default-closing-pattern)（例如 `Closes #123`），以便在 MR 合并时自动关闭该 issue [^closing-patterns-release] 。

如果你不是从 fork 贡献：

- 选择适当的 [labels](https://gitlab.com/petsc/petsc/-/labels)，其中包括一个 {any}`workflow label <sec_workflow_labels>`。
- 将你自己指派给该 MR。
- 为该 MR 选择审查者；点击 `> Approval Rules` 会列出合适的审查者。
- 如果分支从 `release` 开始，请选择 `milestone`，也就是 `Vxx.yy-release-fixes` 的对应项。
- 对于仅涉及文档的更改，添加 `docs-only` 标签，这会触发修改后的流水线自动构建文档预览。Sphinx 的任何警告都会导致流水线失败。完成后，在 MR 页面中部右侧点击“View App”。
- 对于仅限于 petsc4py 的更改，添加 `petsc4py-only` 标签以运行 petsc4py 构建/测试配置、安装和 pip 检查以及文档预览，同时运行源码和 CI 检查。如果两个标签都存在，`docs-only` 标签优先。移除 `petsc4py-only` 以恢复完整流水线。
- 提交 MR 后，刷新浏览器并选择 Pipelines 以查看和运行测试；参见 {ref}`pipelines`。

对于来自 fork 的 MR：

- 确保该 fork 是公开的——因为 GitLab 合并请求流程对私有 fork 支持不佳。
- 选择正确的目标仓库 `petsc/petsc` 以及目标分支。
- 选择“Allow commits from members who can merge to the target branch”选项。
- 来自 fork 的 MR 的流水线只有在开发者启动后才会运行，因为它们使用 PETSc 的测试机器。
- GitLab 不允许你设置标签，因此请在评论中 `@` 提及一位开发者，以便他们可以指派某人负责该 MR，添加标签、运行流水线并总体协助处理该 MR。指派人（assignee）和提交者应列在右上角，作为该 MR 的指派人。

(sec_workflow_labels)=

## 工作流标签

MR 流程（包括测试和审查）由 [工作流标签](https://gitlab.com/petsc/petsc/-/labels?subscribed=&search=workflow%3A%3A) 管理，这些标签表示 MR 的状态。每个 MR 都应恰好具有其中一个标签。

标准工作流包含三个步骤。

- `workflow::Pipeline-Testing` 用户正在测试其分支。通常，除非被要求，否则其他人没有理由查看此类 MR。
- `workflow::Review` 用户希望其分支得到审查。
- `workflow::Ready-For-Merge` 该 MR 已通过所有测试和审查，没有未解决的讨论串，并且具有 {any}`clean commit history <sec_clean_commit_history>`。

MR 的提交者/指派人负责在 MR 流程中适时更改 `workflow` 标签。

一些 MR 可能从以下任一 `workflow` 状态开始。

- `workflow::Request-For-Comment` 分支并未请求合并，但用户希望获得关于该分支的反馈。在此状态下你不需要测试代码。
- `workflow::In-Development` 开发者正在处理该分支。未参与该分支的其他开发者通常没有理由查看这些 MR。

这些也应在 MR 页面上标记为“Draft”。开发者通常最终会将这两种状态转换为 `workflow::Review`。

你可以在任何工作流状态下对 MR 运行流水线。

(sec_mr_reviewing)=

## MR 审查

一旦 MR 通过流水线，即可进行审查。提交者/指派人必须将 {any}`workflow label <sec_workflow_labels>` 改为 `workflow::Review`。

**提交者/指派人**有责任跟踪 MR 的进展并确保其被合并。

如果流水线检测到问题，**提交者/指派人**有责任修复这些错误。

审查者对 MR 发表评论，可以

- 通过点击 `Changes` 窗口中特定行左端进行评论。一个有用的功能是评论框中的 [“插入建议”](https://docs.gitlab.com/ee/user/project/merge_requests/reviews/suggestions.html) 按钮，用于建议对一行或相邻多行进行精确替换。
- 或者如果是总体性评论，则在概览中评论。在审查 MR 时引入新话题（线程）时，应使用“Start Review”提交，而不是“Comment”。

GitLab MR 使用“线程”来跟踪讨论。回复线程时，请务必使用该线程的“Reply”框；不要引入新线程或评论。

除了人工审查者外，开发者还可以从流水线启动对 MR 的 LLM 审查；参见 {any}`sec_ci_ai_review`。将其发现视为任何其他审查者的发现，但预期会有一些误报。

{any}`sec_mr_updating` 描述了如何回应审查意见和流水线失败。

如果**提交者/指派人**认为 MR 未能及时得到审查，他们可以为 MR 指派额外的审查者，并在 MR 讨论中通过 @ 提及这些人来请求他们审查。

当审查者认为 MR 可以合并时，他们会批准它。你可以通过点击“Overview”页面顶部的“View eligible reviewers”来确定谁必须批准你的 MR。

当足够数量的审查者批准合并、流水线通过、如有需要新提交已 {any}`properly rearranged <sec_clean_commit_history>`，且所有线程均已解决时，**提交者/指派人**必须将标签设置为 {any}`workflow::Ready-For-Merge <sec_workflow_labels>`。

(sec_mr_updating)=

## 根据 CI 失败和审查意见更新 MR

大多数 MR 在合并前会经历多轮修改。在每一轮中，**提交者/指派人**：

1. 阅读失败的流水线作业（{ref}`pipelines`）和未解决的线程。
2. 在本地分支上修复问题，并使用 {any}`ch_developingmr` 中描述的测试和源代码检查在本地验证修复。
3. 推送分支。如果分支历史已被重写，例如为了 {any}`keep the history clean <sec_clean_commit_history>`，请使用 `git push -f`。若只运行失败的作业，请在推送前运行 `lib/petsc/bin/maint/runjobs.py`，并在流水线完成后删除其临时提交。
4. 在每个线程中回复更改了什么，或为什么不需要更改，并在问题修复后将线程标记为已解决。如果审查者建议了精确替换，“Apply suggestion”按钮会将其直接提交到分支；在本地修改分支之前，请使用 `git pull --ff-only` 获取该提交。
5. 再次运行流水线，除非 `runjobs.py` 已经启动了失败的作业。

推送后，MR 的“Changes”选项卡可以比较分支的任意两个版本，这让审查者只能看到自上次审查以来的更改。

诸如 Claude Code 之类的 LLM 工具链可以读取失败的作业日志、线程和 LLM 审查报告，然后为你完成其中许多修复；参见 {any}`ch_llm_gitlab`。

```{rubric} Footnotes
```

[^closing-patterns-release]: 遗憾的是，这些关闭模式 [仅对指向单个默认分支的 MR 有效](https://gitlab.com/gitlab-org/gitlab/-/issues/14289)（`main`），因此对于指向 `release` 的 MR，你必须手动关闭相关 issue。

