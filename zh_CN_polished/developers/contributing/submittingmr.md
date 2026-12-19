(ch_submittingmr)=

# 提交合并请求

`git push` 会在终端中打印一个 URL，可通过该链接发起合并请求。也可以使用 [GitLab 的 Web 界面](https://docs.gitlab.com/ee/user/project/merge_requests/creating_merge_requests.html)。

- 默认的**目标**分支是 `main`；如果你的分支基于 `release` 创建，请将目标分支设为 `release`。
- 如果该合并请求解决了一个尚未关闭的 [issue](https://gitlab.com/petsc/petsc/issues)，请在 MR 描述中加入 [关闭模式](https://docs.gitlab.com/ee/user/project/issues/managing_issues.html#default-closing-pattern)，例如 `Closes #123`，以便在 MR 合并时自动关闭该 issue [^closing-patterns-release] 。

如果你不是通过 fork 贡献代码：

- 选择适当的 [labels](https://gitlab.com/petsc/petsc/-/labels)，其中必须包括一个 {any}`workflow label <sec_workflow_labels>`。
- 将自己设为该 MR 的指派人。
- 为该 MR 选择审查者；点击 `> Approval Rules` 可查看合适的审查者。
- 如果分支基于 `release` 创建，请选择 `Vxx.yy-release-fixes` 里程碑。
- 如果更改仅涉及文档，请添加 `docs-only` 标签。该标签会触发专用流水线，自动构建文档预览。Sphinx 产生的任何警告都会导致流水线失败。构建完成后，点击 MR 页面中部右侧的“View App”。
- 如果更改仅涉及 petsc4py，请添加 `petsc4py-only` 标签。流水线会运行 petsc4py 构建和测试配置、安装与 pip 检查、文档预览，以及源码和 CI 检查。如果两个标签同时存在，`docs-only` 优先。移除 `petsc4py-only` 标签即可恢复完整流水线。
- 提交 MR 后，刷新浏览器并打开 Pipelines，以查看并运行测试；参见 {ref}`pipelines`。

对于来自 fork 的 MR：

- 确保 fork 为公开仓库，因为 GitLab 的合并请求流程对私有 fork 支持不佳。
- 选择正确的目标仓库 `petsc/petsc` 和目标分支。
- 选择“Allow commits from members who can merge to the target branch”选项。
- 来自 fork 的 MR 的流水线只有在开发者手动启动后才会运行，因为这些流水线使用 PETSc 的测试机器。
- GitLab 不允许你设置标签，因此请在评论中 `@` 提及一位开发者，请其安排人员为 MR 添加标签、运行流水线并提供其他协助。MR 的右上角应将指派人和提交者都列为指派人。

(sec_workflow_labels)=

## 工作流标签

MR 流程（包括测试和审查）由 [工作流标签](https://gitlab.com/petsc/petsc/-/labels?subscribed=&search=workflow%3A%3A) 管理，这些标签表示 MR 的状态。每个 MR 都应恰好具有其中一个标签。

标准工作流包含三个步骤。

- `workflow::Pipeline-Testing` 用户正在测试其分支。通常，除非有人提出请求，否则其他人没有必要查看此类 MR。
- `workflow::Review` 用户希望有人审查其分支。
- `workflow::Ready-For-Merge` 该 MR 已通过所有测试和审查，没有尚未解决的讨论串，并且具有 {any}`clean commit history <sec_clean_commit_history>`。

MR 的提交者/指派人负责在 MR 流程中适时调整 `workflow` 标签。

一些 MR 可能从以下任一 `workflow` 状态开始。

- `workflow::Request-For-Comment` 用户并未请求合并该分支，但希望获得反馈。在此状态下，无需测试代码。
- `workflow::In-Development` 开发者仍在开发该分支。通常，未参与该分支开发的其他开发者没有必要查看此类 MR。

处于这两种状态的 MR 也应在页面上标记为“Draft”。开发者通常会在之后将其状态改为 `workflow::Review`。

你可以在任何工作流状态下对 MR 运行流水线。

(sec_mr_reviewing)=

## MR 审查

MR 通过流水线后，即可进入审查阶段。提交者/指派人必须将 {any}`workflow label <sec_workflow_labels>` 改为 `workflow::Review`。

**提交者/指派人**负责跟踪 MR 的进展，并确保 MR 最终合并。

如果流水线发现问题，**提交者/指派人**负责修复。

审查者可以通过以下方式对 MR 发表评论：

- 在 `Changes` 窗口中点击某一行左端，对该行发表评论。评论框中的[“插入建议”](https://docs.gitlab.com/ee/user/project/merge_requests/reviews/suggestions.html)按钮很有用，可用于建议将一行或相邻多行精确替换为指定内容。
- 如果是总体性意见，则在概览页面发表评论。审查 MR 时若要发起新话题（线程），应选择“Start Review”，而不是“Comment”。

GitLab 使用“线程”跟踪 MR 中的讨论。回复时，请使用对应线程中的“Reply”框；不要另开线程或单独发表评论。

除了人工审查，开发者还可以从流水线启动 LLM 对 MR 的审查；参见 {any}`sec_ci_ai_review`。请像对待其他审查者的意见一样处理 LLM 提出的发现，但要注意其中可能存在误报。

{any}`sec_mr_updating` 介绍了如何回应审查意见和处理流水线失败。

如果**提交者/指派人**认为 MR 未能及时得到审查，可以为 MR 指派其他审查者，并在 MR 讨论中通过 @ 提及他们，请他们进行审查。

审查者认为 MR 可以合并时，会批准该 MR。要查看哪些人必须批准你的 MR，请点击“Overview”页面顶部的“View eligible reviewers”。

当 MR 获得足够数量的审查者批准、流水线通过、如有需要已 {any}`properly rearranged <sec_clean_commit_history>` 新提交，并且所有线程均已解决后，**提交者/指派人**必须将标签设为 {any}`workflow::Ready-For-Merge <sec_workflow_labels>`。

(sec_mr_updating)=

## 根据 CI 失败和审查意见更新 MR

大多数 MR 在合并前都要经过多轮修改。每一轮中，**提交者/指派人**都需要：

1. 查看失败的流水线作业（{ref}`pipelines`）和未解决的线程。
2. 在本地分支上修复问题，并按照 {any}`ch_developingmr` 中的说明，在本地运行测试和源代码检查来验证修复。
3. 推送分支。如果重写了分支历史（例如为了 {any}`keep the history clean <sec_clean_commit_history>`），请使用 `git push -f`。如果只想运行失败的作业，请在推送前运行 `lib/petsc/bin/maint/runjobs.py`，并在流水线完成后删除它创建的临时提交。
4. 在每个线程中回复，说明做了哪些修改，或解释为何无需修改；问题修复后，将线程标记为已解决。如果审查者提出了精确的替换建议，点击“Apply suggestion”即可将其直接提交到分支；在本地修改分支之前，请先运行 `git pull --ff-only` 获取该提交。
5. 再次运行流水线，除非 `runjobs.py` 已经启动了失败的作业。

推送后，审查者可以在 MR 的“Changes”选项卡中比较分支的任意两个版本，从而只查看自上次审查以来的更改。

诸如 Claude Code 之类的 LLM 自动化工具可以读取失败作业的日志、各个讨论线程和 LLM 审查报告，并替你完成其中许多修复；参见 {any}`ch_llm_gitlab`。

```{rubric} Footnotes
```

[^closing-patterns-release]: 遗憾的是，这些关闭语句[仅适用于目标为单个默认分支](https://gitlab.com/gitlab-org/gitlab/-/issues/14289)（`main`）的 MR；因此，对于目标为 `release` 的 MR，你必须手动关闭相关 issue。

