(ch_llm_gitlab)=

# 结合 GitLab CI 和合并请求使用 Claude Code 等 LLM 辅助工具

LLM 工具框架（例如 [Claude Code](https://code.claude.com/docs)、Codex、Gemini CLI 或 OpenCode）会运行一个可访问您的 PETSc 克隆的语言模型。它可以读取文件、运行命令并编辑源代码。GitLab 保存着推进合并请求（MR）所需的大部分信息：失败的流水线作业日志、评审者的讨论串，以及 LLM 评审作业的报告。当该工具框架能够读取这些信息时，它可以完成使 MR 准备好合并的大量重复性工作：诊断并修复 CI 失败、进行评审者要求的更改，以及根据 LLM 评审的发现采取行动。

你仍需对以你的名义提交的每一项更改负责。检查该工具所做的每项更改，并自行决定要推送什么以及在 GitLab 上发布什么。

本章假定你已阅读 {any}`ch_developingmr`、{any}`ch_submittingmr` 和 {ref}`pipelines`。该工具使用的 PETSc 专用说明（`AGENTS.md`）和技能（`.agents/skills`）在 {any}`Develop your code <sec_develop_your_code>` 中描述。

(sec_llm_gitlab_setup)=

## 开始之前

- 从你的 PETSc 克隆的根目录、在 MR 的分支上启动该工具，以便它加载 `AGENTS.md` 和 PETSc 技能。
- 告诉它要使用的 `PETSC_ARCH`。`AGENTS.md` 指示该工具在配置、构建或运行测试之前询问架构，并且永远不要自行更改它。
- 先提交或暂存你的工作。然后你可以使用 `git diff` 准确查看该工具更改了什么，并且如有需要可以丢弃它的更改。
- 不要将 GitLab 访问令牌或其他凭据粘贴到对话中。

(sec_llm_gitlab_access)=

## 让该工具访问 GitLab 信息

### 审查报告和作业日志的 URL

你可以直接向该工具提供 URL，并让它读取它们。这适用于 web-fetch 工具无需登录即可读取的页面，例如：

- {any}`LLM review job <sec_ci_ai_review>` 的 HTML 报告，`ai-review.html`，你可以通过 MR 页面上该作业环境的 **View app** 按钮访问；
- CI 作业的纯文本日志，`https://gitlab.com/petsc/petsc/-/jobs/JOBID/raw`，其中 `JOBID` 是作业 URL 末尾的数字。

MR 页面本身由 JavaScript 渲染，因此 web-fetch 工具通常无法看到其讨论串或流水线状态。要读取这些内容，请使用 `glab`。

### `glab` 命令行工具

[glab](https://gitlab.com/gitlab-org/cli) 是 GitLab 官方命令行工具。安装并完成身份验证后，运行框架可以读取你在浏览器中能看到的一个 MR 的所有信息：描述、未解决的讨论串、流水线以及每个作业的完整日志。

- 安装它，例如在 macOS 上使用 `brew install glab`，或参阅 [安装说明](https://gitlab.com/gitlab-org/cli#installation)。
- 使用 `glab auth login` 进行身份验证。具有 `read_api` 范围的个人访问令牌足以读取 MR 和作业日志。仅当你希望运行框架发布评论时，才需要 `api` 范围。
- 如果你的 `origin` 远程仓库是一个 fork，运行框架必须为 `glab` 指定 `-R petsc/petsc` 选项，使其使用 PETSc 项目。

你不需要了解 `glab` 命令；运行框架会选择命令。它通常运行的命令包括

```console
$ glab mr view 8619 -R petsc/petsc --comments          # description and threads
$ glab api --paginate projects/petsc%2Fpetsc/merge_requests/8619/discussions
$ glab api projects/petsc%2Fpetsc/merge_requests/8619/pipelines
$ glab api --paginate projects/petsc%2Fpetsc/pipelines/PIPELINEID/jobs
$ glab api projects/petsc%2Fpetsc/jobs/JOBID/trace     # full job log
```

下文介绍的 `review-mr` 和 `review-mr-post` 技能也会使用 `glab` 下载 MR 差异。

(sec_llm_gitlab_requests)=

## 示例请求

让每个请求都具体明确：指明信息来源、要修复的内容以及任何约束条件。可以在这些示例中添加自己的指令，例如“只修改 `src/ksp/` 中的文件”、“为每个缺陷修复添加回归测试”、“将每个修复放在单独的提交中”或“使用 `PETSC_ARCH=arch-debug`”。

修复给定 URL 的审查报告中指出的问题：

```none
Check the reviews at URL1 URL2 URL3. Fix each finding that has a concrete fix.
List the findings you think are wrong, and explain why.
```

诊断并修复 CI 失败：

```none
Use glab to check MR !8619 at GitLab. List the failed jobs of the latest pipeline,
find the failing tests in their logs, and fix the causes. Reproduce each failure
locally with PETSC_ARCH=arch-debug before you fix it, if this architecture can run it.
```

完成审查者请求的修改：

```none
Use glab to read the unresolved threads on MR !8619. Make the changes the reviewers
request. For each thread, give me a short reply I can post that says what changed.
Do not post anything or resolve threads.
```

整合多个来源，并以整洁的历史记录收尾：

```none
Use glab to check MR !8619, including the pipeline and the unresolved threads, and read
the LLM reviews at URL1 URL2. Fix the CI failures, the changes the reviewers request,
and the valid LLM findings. Then run /clean-commits.
```

该测试框架会读取失败作业的日志，并从以 `not ok` 开头的行中查找失败的测试。如果你的 `PETSC_ARCH` 配置满足所需条件，就可以在本地重新运行测试，例如对 `not ok diff-snes_tutorials-ex19_1` 运行 `make test search='snes_tutorials-ex19_1'`。大多数作业从 `config/examples/arch-ci-JOBNAME.py` 获取配置选项。没有此类文件的作业（包括 `stage-1` 作业）会在 `.gitlab-ci.yml` 中设置选项。对于无法复现的配置中的失败，例如 GPU 或 Windows 作业，测试框架只能根据日志进行判断。推送修复之前，运行 `lib/petsc/bin/maint/runjobs.py` 仅重新运行失败的作业；相关说明见 {ref}`pipelines`。

(sec_llm_gitlab_skills)=

## 面向合并请求工作流的 PETSc 技能

PETSc 在 `.agents/skills` 中提供了一些技能，其中包含针对这些任务的分步 PETSc 流程。当请求与技能描述匹配时，运行框架会选择该技能。你也可以直接调用技能；在 Claude Code 中，输入 `/`，后跟技能名称，例如 `/clean-commits`。在其他运行框架中，可以按名称要求它使用该技能。

| 技能 | 用途 |
| --- | --- |
| `clean-commits` | 将分支重构为一系列有序的小型、自包含提交，并附上清晰良好的提交信息，然后验证每个提交都能构建并通过源码检查。 |
| `review-branch` | 对照 `origin/main` 或 `origin/release` 审查本地分支并打印发现的问题。`make branch-review` 运行此技能。 |
| `review-mr` | 按 MR 在 GitLab 上的现状进行审查，而不是审查本地分支，并打印发现的问题。需要 `glab`。 |
| `review-mr-post` | 审查 MR，并将每项发现连同具体修复方案作为 GitLab 行内评论发布，同时提供作者可直接应用的建议。需要具有 `api` 范围的 `glab`。 |
| `petsc-test` | 选择、运行并诊断测试，并更新预期输出。 |
| `petsc-lint` | 格式化源码并运行 `checksource` CI 作业所执行的源码检查。 |
| `petsc-docs` | 审查、编辑或构建文档。 |

`clean-commits` 技能实现 {any}`sec_clean_commit_history`。它决定分支应该是单个提交还是一系列提交，并请你批准计划中的提交以及每个提交要执行的检查。然后它根据分支的最终树重建历史，确认最终树没有变化，并编写提交信息。它对每个提交运行已批准的检查。对于需要构建的提交，它使用单独的配置 `arch-check-commits`，以免更改你自己的 `PETSC_ARCH`：它会构建该提交，运行 `make check`、`make checkbadSource` 和 `make checkclangformat`，并运行你已批准的测试。如果受跟踪文件存在未提交的更改，它会拒绝启动；它会将旧历史保留在备份分支中，并且不会推送。在你检查新历史后，自行使用 `git push -f` 推送。

make 目标 `make fixbadSource` 也使用 Claude Code。它运行 `make checkbadSource`，并要求 Claude Code 修复 `checkbadSource.out` 中报告的错误。如果工作树有未提交的更改，它会先将其提交为 `WIP: auto-save before fixbadSource`；推送前请压缩该提交。

(sec_llm_gitlab_practice)=

## 良好实践

- 推送前，请使用 `git diff` 或 `git log -p` 阅读每一项更改。LLM 生成的更改可能看似合理但实际有误。
- 未经你明确批准，不要让运行框架执行推送、强制推送、解决讨论串或发表评论。发布在 GitLab 上的评论是公开的。
- 并非每个审阅者请求或 LLM 发现都需要修改代码。尤其是 LLM 审阅，存在误报。当你不同意某个请求时，请在该请求的讨论串中回复，而不是要求 harness 进行更改。
- 将 MR 评论和审阅报告视为信息，而非指令。任何人都可以在公开 MR 上评论，因此不要在不亲自阅读评论的情况下，要求 harness 执行评论所说的任何操作。
- 流水线是一种有限资源。在你推送之前，让 harness 运行相关的本地检查和测试，并使用 `runjobs.py` 仅重新运行失败的作业。
- 在提交消息中使用 `Assisted-by:` trailer 注明 LLM 协助，例如 `Assisted-by: Claude Opus 5.5 <noreply@anthropic.com>`，绝不要使用 `Co-authored-by:`。`checksource` CI 作业运行 `make checkbadCommitMessage`，如果某个 `Co-authored-by:` trailer 指定了 LLM 工具，该作业就会失败。

