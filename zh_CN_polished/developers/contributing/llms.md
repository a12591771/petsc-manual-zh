(ch_llm_gitlab)=

# 在 GitLab CI 和合并请求中使用 Claude Code 等 LLM 工具

LLM 工具（例如 [Claude Code](https://code.claude.com/docs)、Codex、Gemini CLI 或 OpenCode）可以运行语言模型，并让模型访问你的 PETSc 克隆。模型可以读取文件、运行命令和编辑源代码。

GitLab 保存着推进合并请求（MR）所需的大部分信息，包括失败的流水线作业日志、评审者的讨论串，以及 LLM 评审作业的报告。工具能够读取这些信息后，便可以承担许多准备 MR 合并时的重复性工作，例如诊断并修复 CI 失败、落实评审者要求的修改，以及处理 LLM 评审发现的问题。

你仍须对以你的名义提交的每项更改负责。请检查工具所做的每项更改，并自行决定要推送哪些更改、要在 GitLab 上发布哪些内容。

本章假定你已阅读 {any}`ch_developingmr`、{any}`ch_submittingmr` 和 {ref}`pipelines`。工具使用的 PETSc 专用说明（`AGENTS.md`）和技能（`.agents/skills`）见 {any}`Develop your code <sec_develop_your_code>`。

(sec_llm_gitlab_setup)=

## 开始之前

- 从 PETSc 克隆的根目录启动工具，并切换到 MR 所在的分支，以便工具加载 `AGENTS.md` 和 PETSc 技能。
- 告诉工具要使用的 `PETSC_ARCH`。`AGENTS.md` 要求工具在配置、构建或运行测试之前先询问所用架构，并且不得自行更改它。
- 先提交或暂存你的工作。之后，你可以用 `git diff` 准确查看工具所做的更改；如有需要，也可以丢弃这些更改。
- 不要在对话中粘贴 GitLab 访问令牌或其他凭据。

(sec_llm_gitlab_access)=

## 向工具提供 GitLab 信息

### 评审报告和作业日志的 URL

你可以直接向工具提供 URL，让它读取相应内容。对于无需登录、可由网页抓取工具读取的页面，这种方式很有效，例如：

- {any}`LLM 评审作业 <sec_ci_ai_review>` 的 HTML 报告 `ai-review.html`。在 MR 页面上，点击该作业环境对应的 **View app** 按钮即可访问；
- CI 作业的纯文本日志：`https://gitlab.com/petsc/petsc/-/jobs/JOBID/raw`，其中 `JOBID` 是作业 URL 末尾的数字。

MR 页面本身由 JavaScript 渲染，因此网页抓取工具通常无法读取其中的讨论串或流水线状态。要查看这些内容，请使用 `glab`。

### `glab` 命令行工具

[glab](https://gitlab.com/gitlab-org/cli) 是 GitLab 官方命令行工具。安装并完成身份验证后，智能体就能读取你在浏览器中查看 MR 时可见的全部信息，包括 MR 描述、未解决的讨论串、流水线状态以及每个作业的完整日志。

- 安装 `glab`。例如，在 macOS 上运行 `brew install glab`；其他系统的安装方法请参阅[安装说明](https://gitlab.com/gitlab-org/cli#installation)。
- 运行 `glab auth login` 完成身份验证。具有 `read_api` 权限范围的个人访问令牌足以读取 MR 和作业日志。只有在需要智能体发布评论时，才需要 `api` 权限范围。
- 如果 `origin` 远程仓库指向的是 fork，必须为 `glab` 指定 `-R petsc/petsc`，以便访问 PETSc 项目。

你不需要了解 `glab` 的命令；智能体会自行选择。它通常会运行以下命令：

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

请在每个请求中明确说明信息来源、需要处理的问题和约束条件。你也可以在以下示例中加入自己的要求，例如：“只修改 `src/ksp/` 中的文件”、“为每个缺陷修复添加回归测试”、“每个修复单独提交”或“使用 `PETSC_ARCH=arch-debug`”。

根据指定 URL 上的审查报告修复问题：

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

按审查意见修改：

```none
Use glab to read the unresolved threads on MR !8619. Make the changes the reviewers
request. For each thread, give me a short reply I can post that says what changed.
Do not post anything or resolve threads.
```

整合多方信息并整理提交历史：

```none
Use glab to check MR !8619, including the pipeline and the unresolved threads, and read
the LLM reviews at URL1 URL2. Fix the CI failures, the changes the reviewers request,
and the valid LLM findings. Then run /clean-commits.
```

测试框架会读取失败作业的日志，并根据以 `not ok` 开头的行找出失败的测试。如果当前 `PETSC_ARCH` 配置支持运行该测试，就可以在本地重现失败；例如，对应日志中的 `not ok diff-snes_tutorials-ex19_1`，可运行 `make test search='snes_tutorials-ex19_1'`。大多数作业的配置选项来自 `config/examples/arch-ci-JOBNAME.py`；没有此类文件的作业（包括 `stage-1` 作业）则在 `.gitlab-ci.yml` 中设置这些选项。对于无法在本地重现的配置（例如 GPU 或 Windows 配置）中的失败，测试框架只能根据日志进行分析。推送修复前，可运行 `lib/petsc/bin/maint/runjobs.py`，仅重新运行失败的作业；相关说明见 {ref}`pipelines`。

(sec_llm_gitlab_skills)=

## 合并请求工作流中的 PETSc 技能

PETSc 在 `.agents/skills` 目录中提供了一些技能，介绍了完成这些任务的分步流程。请求与某项技能的描述匹配时，运行框架会选择该技能。你也可以直接调用技能：在 Claude Code 中，输入 `/` 后接技能名称，例如 `/clean-commits`；在其他运行框架中，按名称要求它使用相应技能即可。

| 技能 | 用途 |
| --- | --- |
| `clean-commits` | 将分支整理为一系列有序、小型且各自完整的提交，并附上清晰的提交信息；随后验证每个提交都能构建并通过源码检查。 |
| `review-branch` | 对照 `origin/main` 或 `origin/release` 审查本地分支，并打印审查结果。运行 `make branch-review` 即可使用此技能。 |
| `review-mr` | 审查 GitLab 上的 MR，而非本地分支，并打印审查结果。需要 `glab`。 |
| `review-mr-post` | 审查 MR，并将每项问题及其具体修复方案作为 GitLab 行内评论发布，同时提供作者可直接应用的建议。需要具有 `api` 权限范围的 `glab`。 |
| `petsc-test` | 选择、运行和诊断测试，并更新预期输出。 |
| `petsc-lint` | 格式化源码，并运行 `checksource` CI 作业中的源码检查。 |
| `petsc-docs` | 检查、编辑或构建文档。 |

`clean-commits` 技能实现了 {any}`sec_clean_commit_history`。它会判断分支应整理为单个提交还是一系列提交，并请你批准提交计划及每个提交要执行的检查。随后，它根据分支的最终树重建提交历史，确认最终树未发生变化，并编写提交信息；然后对每个提交运行已批准的检查。对于需要构建的提交，它会使用独立配置 `arch-check-commits`，以免更改你自己的 `PETSC_ARCH`。它会构建该提交，运行 `make check`、`make checkbadSource` 和 `make checkclangformat`，并运行你批准的测试。如果有已跟踪文件存在未提交的更改，它会拒绝启动；它会将原有历史保存在备份分支中，也不会推送。检查新历史后，请自行运行 `git push -f` 推送。

make 目标 `make fixbadSource` 也会使用 Claude Code。它运行 `make checkbadSource`，并要求 Claude Code 修复 `checkbadSource.out` 中报告的问题。如果工作树存在未提交的更改，它会先将这些更改提交为 `WIP: auto-save before fixbadSource`；推送前请先压缩该提交。

(sec_llm_gitlab_practice)=

## 良好实践

- 推送前，务必用 `git diff` 或 `git log -p` 检查所有更改。LLM 生成的更改可能看起来合理，实际上却有误。
- 未经你明确批准，不要让 harness 推送、强制推送、解决讨论串或发表评论。发布在 GitLab 上的评论是公开的。
- 并非每条审阅意见或 LLM 发现的问题都需要修改代码；LLM 审阅尤其容易误报。如果你不同意某条意见，请直接在相应讨论串中回复，不要让 harness 按该意见修改代码。
- 请将 MR 评论和审阅报告视为信息，而非指令。任何人都可以在公开 MR 上发表评论，因此，务必先亲自阅读评论，再决定是否让 harness 按其内容采取行动。
- 流水线资源有限。推送前，让 harness 在本地运行相关检查和测试；对于失败的作业，使用 `runjobs.py` 只重新运行这些作业。
- 在提交消息中用 `Assisted-by:` trailer 注明 LLM 协助，例如 `Assisted-by: Claude Opus 5.5 <noreply@anthropic.com>`；切勿使用 `Co-authored-by:`。`checksource` CI 作业会运行 `make checkbadCommitMessage`；如果 `Co-authored-by:` trailer 中注明了 LLM 工具，该作业就会失败。

