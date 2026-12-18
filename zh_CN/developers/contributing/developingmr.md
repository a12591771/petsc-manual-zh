(ch_developingmr)=

# 开发合并请求

(sec_integration_branches)=

## 选择集成分支

**集成分支**是仓库中开发者可以贡献的永久分支。PETSc 有两个集成分支：`release` 和 `main`。**功能分支**是开发者为了添加或修改功能而创建的临时分支。每个合并请求都以一个新的功能分支为基础。

(sec_release_branch)=

### `release`

`release` 分支包含最新的 PETSc 发行版，包括缺陷修复。

关键缺陷修复，以及旨在立即影响 CI 或网站的更改（例如新闻或会议信息），都应从 `release` 开始。

```console
$ git fetch
$ git checkout -b yourname/fix-component-name origin/release
```

缺陷修复更新大约每月一次（例如 3.17.1），会在 `release` 上打标签（例如 v3.17.1）。

(sec_main_branch)=

### `main`

`main` 分支包含发布分支中的所有内容，以及已通过所有测试并将进入下一版本（例如 3.18 版）的新功能。基于 PETSc 中最近新增功能开发软件的用户应跟踪 `main`。

新功能应从 `main` 开始。

```console
$ git fetch
$ git checkout -b yourname/fix-component-name origin/main
```

(sec_developing_a_new_feature)=

## 创建新的功能分支

- 确定要以合适的 {any}`integration branch <sec_integration_branches>` 作为起点，即 `main` 或 `release`（用于关键缺陷修复和 CI 或网站更改）。

- 创建并切换到新的功能分支：

  ```console
  $ git fetch
  $ git checkout -b <loginname>/<affected-package>-<short-description> origin/main  # or origin/release
  ```

  例如，Barry 关于在 `snes/` 中移除 CPP 的新功能分支将使用

  ```console
  $ git checkout -b barry/snes-removecpp origin/main
  ```

  分支名称全部使用小写字母，并且不要添加额外的下划线。

(sec_develop_your_code)=

## 开发你的代码

- 编写代码和测试。

  对于使用代理的开发者，PETSc 在 `AGENTS.md` 中为 LLM 编码工具提供特定于仓库的说明，并在 `.agents/skills` 中提供可复用的技能。Claude Code 加载 `AGENTS.md`（经由 `CLAUDE.md`），并通过 `.claude/skills` 符号链接找到相同的技能。这些写作规则适用于 PETSc 贡献材料及其草稿；它们不约束无关对话，也不规定你的对话风格。

  每项技能都有一个 `SKILL.md`，其中包含名称、有助于工具选择该技能的描述，以及在任务需要时加载的指令。这就是 [Agent Skills 格式](https://agentskills.io/specification)，由 [Codex](https://developers.openai.com/codex/skills/) 和 [Claude Code](https://code.claude.com/docs/en/skills) 支持。如果其他工具支持该格式并且已配置为发现此目录，或者被明确告知读取相关文件，则可以使用这些指令。技能选择遵循你的编码工具的发现和启用设置；`AGENTS.md` 不要求加载已禁用的技能。

  开发技能按任务组织；对于共享同一任务的 PETSc 和 petsc4py 流程，将其放在一起：

  | 技能 | 用途 |
  | --- | --- |
  | `petsc-configure` | 选择配置选项、配置或重新配置 PETSc。 |
  | `petsc-build` | 构建 PETSc 库、Fortran 绑定或 petsc4py。 |
  | `petsc-test` | 选择、运行和诊断测试，或更新预期输出。 |
  | `petsc-lint` | 格式化源代码并运行 PETSc 或 petsc4py 源代码检查。 |
  | `petsc-docs` | 审查或构建 PETSc 和 petsc4py 文档。 |
  | `petsc-search-docs` | 根据本地文档构建回答一个问题，并给出引用。 |
  | `codegraph` | 如果存在 CodeGraph 索引，则使用该索引浏览源代码。 |
  | `clean-commits` | 将分支重整为一系列干净的提交，并逐一验证每个提交。 |
  | `review-branch` | 审查本地分支；`make branch-review` 会执行此操作。 |
  | `review-mr` | 按 GitLab 上的现状审查 MR，并打印审查结果。 |
  | `review-mr-post` | 审查 MR，并将审查结果作为行内评论发布到 GitLab。 |

  例如，配置 PETSc 的请求可以直接选择 `petsc-configure`；构建并测试 petsc4py 的请求可以使用 `petsc-build` 和 `petsc-test`。共享仓库规则保留在 `AGENTS.md` 及其条件约定引用中；每个技能包含其任务流程。{any}`ch_llm_gitlab` 描述了如何利用最后四个技能以及 GitLab 中关于你的 MR 的信息来修复 CI 失败并响应审查意见。

  技能内部的可选 `agents/openai.yaml` 包含 OpenAI 专属元数据。PETSc 使用其 `interface` 字段来提供 Codex UI 中的显示名称、简短描述和建议调用提示。这些文件不定义或启动子代理、不选择模型，也不实现 PETSc 工作流；指令仍位于 `SKILL.md` 中。Claude Code 使用共享技能，无需此元数据。

  子代理定义位于 `.agents/agents`，Claude Code 通过 `.claude/agents` 符号链接找到它们；这些定义专用于 Claude Code，不过也可以让另一个工具读取其中一个并将其作为角色遵循。PETSc 定义了 `petsc-search-docs`，它在其自身的上下文中运行，并根据本地文档构建回答文档问题，因此它读取的页面永远不会进入主会话；`/petsc-search-docs` 技能会分派给它。

  其中一个技能将 [CodeGraph](https://colbymchenry.github.io/codegraph/) 与 PETSc 源代码导航和审查集成。CodeGraph 是第三方软件；它不由 PETSc 团队维护或审核。使用 `npx @colbymchenry/codegraph` 安装 CodeGraph CLI。安装程序是交互式的，会提示将 `codegraph` 添加到你的 PATH（必需），以及选择全局配置还是按项目配置。选择 **全局** 可避免修改受跟踪的文件；项目本地选项会写入 `AGENTS.md`，不应在未经审查的情况下提交。然后从 PETSc 仓库根目录运行 `codegraph init` 以创建本地 `.codegraph/` 索引，该索引会被 Git 忽略。CodeGraph 的安装程序默认启用匿名使用遥测；可通过 `codegraph telemetry off`、`CODEGRAPH_TELEMETRY=0` 或跨工具的 `DO_NOT_TRACK=1` 选择退出。安装完成后，重启你的 agent/LLM CLI 会话，以便加载 CodeGraph MCP 服务器。在你的编码工具中启用后，CodeGraph 技能会针对源代码导航和利用该索引进行审查提供 PETSc 专属指导。如果索引不存在，该技能会使用常规的仓库检查。

- 对于你引入的任何新功能或 API 变更，请将相关信息添加到 `doc/changes/dev.md`。

- 使用标准 Git 命令检查和暂存代码，例如

  ```console
  $ git status
  $ git add file1 file2
  $ git commit
  ```

- 使用良好的提交信息提交代码，例如

  ```console
  $ git commit
  ```

  ```none
  ComponentName: one-line explanation of commit

  After a blank line, write a more detailed explanation of the commit. Many tools do not auto-wrap this part, so wrap paragraph text at a reasonable length. Commit messages are meant for other people to read, possibly months or years later, so describe the rationale for the change in a manner that will make sense later, and which will provide helpful search terms.

  Use the imperative, e.g. "Fix bug", not "Fixed bug".

  If any interfaces have changed, the commit should fix occurrences in PETSc itself and the message should state its impact on users.

  We have defined several standard commit message tags you should use; this makes it easy to search for specific types of contributions. Multiple tags may be used in the same commit message.

  /spend 1h or 30m

  If other people contributed significantly to a commit, perhaps by reporting bugs or by writing an initial version of the patch, acknowledge them using tags at the end of the commit message.

  Reported-by: Helpful User <helpful@example.com>
  Based-on-patch-by: Original Idea <original@example.com>
  Thanks-to: Incremental Improver <improver@example.com>

  If work is done for a particular well defined funding source or project you should label the commit with one or more of the tags

  Funded-by: My funding source
  Project: My project name

  If an LLM tool helped with the commit, credit it with an Assisted-by trailer, never with Co-authored-by.

  Assisted-by: Claude Opus 5.5 <noreply@anthropic.com>
  ```

- 根据需要将功能分支推送到远程仓库：

  ```console
  $ git push -u origin barry/snes-removecpp
  ```

## 测试你的分支

- 包含 {doc}`tests </developers/testing>`，其中涵盖对源代码的任何更改。

- 在你的机器上运行 {any}`Run the full test suite <sec_runningtests>`。

  ```console
  $ make alltests TIMEOUT=600
  ```

- 测试生成文档。

  ```console
  $ make docs
  ```

- 在你的机器上运行源代码检查器。

  ```console
  $ make checkbadSource
  $ make clangformat
  $ make lint
  $ make checkbadCommitMessage
  ```

  在每个 CI 流水线开始时，`checksource` 作业会运行这些检查（`make lint` 除外）。它运行 `make checkclangformat`，该步骤像 `make clangformat` 那样重新格式化文件，然后若任何文件发生变化则失败。如果这些检查在此处失败，流水线的后续阶段不会启动。`linux-analyzer` 作业位于 `stage-2` 中，会运行 `make lint`。

- 运行针对你的分支的 LLM 审查

  ```console
  $ [PETSC_LLM_CLI=command] [PETSC_LLM_MODEL=modelname] make branch-review
  ```

  CLI 指代命令行界面工具，例如运行 Claude Code 的 `claude`。默认是 `claude`；设置 `PETSC_LLM_CLI` 可选择另一个工具。`claude`、`gemini`、`codex` 和 `opencode` 直接受支持。对于其他 LLM CLI，必须导出 `PETSC_LLM_CLI_OPTS` 并设置适当的值，让 CLI 运行该命令行请求；例如，`PETSC_LLM_CLI_OPTS=--prompt`。

  为保护未记录的工作免受 LLM CLI 影响，当受跟踪文件存在未提交更改时，审查会拒绝运行。请先提交更改，例如作为稍后再压缩的 WIP 提交。

  在可能的情况下（这取决于 LLM CLI 的能力），`make branch-review` 以交互方式运行，并在审查完成后将终端留在 LLM CLI 中。这允许用户向 LLM CLI 发出附加命令，例如请求它修复审查中可能检测到的某些问题。

  `make branch-review` 遵循特定于仓库的 `AGENTS.md` 指令。当在你的编码工具中启用时，它可以使用 {any}`Develop your code <sec_develop_your_code>` 中描述的可选 CodeGraph 技能。

(sec_clean_commit_history)=

## 保持干净的提交历史

如果你的贡献可以在逻辑上分解为 2 个或更多独立贡献，请使用不同的分支和合并请求依次提交，而不是一次性全部提交。

分支的提交历史往往并不呈现一系列逻辑上的更改。来自错误修复或微小改进的额外提交可能会累积。一个提交可能包含多个正交的更改。更改的顺序可能不正确。没有干净提交历史的分支往往会破坏 `git bisect`。理想情况下，MR 中的每个提交都应通过 PETSc CI 测试，同时呈现尽可能小的一组非常密切相关的更改。

以下各项应使用不同的提交：

- 修复格式和拼写错误，
- 修复错误，
- 添加新功能，
- 添加另一个新功能。

`clean-commits` 技能（在 {any}`ch_llm_gitlab` 中描述）会让 LLM harness 为你完成这种重构，并验证每个提交都能构建并通过源代码检查。要自行检查分支的每个提交，请运行 `lib/petsc/bin/maint/check-each-commit.sh`。它会检出每个提交、进行配置，并运行源代码检查、构建和少量测试。请仅在一个单独的克隆中运行它：在每个提交之前，它会运行 `git clean -f -d -x`，这会删除所有未跟踪和忽略的文件，包括你的 `PETSC_ARCH` 目录。

重写历史可以通过 [多种方式](https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History) 来完成；最简单的方法通常是使用交互式 `rebase` 命令，它允许合并（“squash”）、重新排列和编辑提交。

定期清理提交比等到积累了大量提交后再清理更好。

例如，如果你已经做了三个提交，而最近两个是对第一个提交的修复，你可以使用

```console
$ git rebase -i HEAD~3
```

如果分支已经被推送，重写后的分支与远程分支副本不兼容。你必须使用以下方式强制推送更改

```console
$ git push -f origin branch-name
```

来用你的副本更新远程分支。必须极其谨慎地执行此操作，并且只有在你知道其他人没有更改远程分支副本的情况下才能这样做，否则你将丢失那些更改。绝不要在变基后立即执行 `git pull`，因为那会将旧分支（来自 GitLab）合并到你的本地分支中并造成混乱 [^block-ugly-pull-merge]。

你可以使用 `git log` 查看分支的最近更改，并帮助确定哪些提交应重新排列、合并或拆分。你可能会发现使用额外工具也很有帮助，例如 [git-gui](https://git-scm.com/docs/git-gui/)、[lazygit](https://github.com/jesseduffield/lazygit) 或 [各种 GUI 工具](https://git-scm.com/downloads/guis)。

(sec_rebasing)=

## 将你的分支变基到集成分支上

你可能还需要偶尔 [变基](https://git-scm.com/book/en/v2/Git-Branching-Rebasing) 你的分支到你的 {any}`integration branch <sec_integration_branches>` 的最新版本上，前提是自你开始处理功能分支以来集成分支发生了相关更改 [^rebase-not-merge-upstream]。

```console
$ git fetch origin                              # assume origin --> PETSc upstream
$ git checkout myname/component-feature
$ git branch myname/component-feature-backup-1  # optional
$ git rebase origin/main                        # or origin/release
```

请注意，这种类型的变基不同于以连贯方式组织提交的 `rebase -i` 过程。

```{rubric} Footnotes
```

[^rebase-not-merge-upstream]: 通常，变基比 [合并上游分支](http://yarchive.net/comp/linux/git_merges_from_upstream.html) 更可取。

[^block-ugly-pull-merge]: 你可能希望 [禁止在执行拉取时进行这些通常不想要的“非快进”合并](https://git-scm.com/docs/git-config#Documentation/git-config.txt-pullff)，可通过 `git config --global pull.ff only` 实现。

