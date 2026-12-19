(ch_developingmr)=

# 开发合并请求

(sec_integration_branches)=

## 选择集成分支

**集成分支**是仓库中长期保留、供开发者提交更改的分支。PETSc 有两个集成分支：`release` 和 `main`。**功能分支**是开发者为添加或修改功能而创建的临时分支。每个合并请求都基于一个新的功能分支。

(sec_release_branch)=

### `release`

`release` 分支包含最新的 PETSc 发行版，包括缺陷修复。

关键缺陷修复，以及需要立即影响 CI 或网站的更改（例如新闻或会议信息），都应从 `release` 分支开始。

```console
$ git fetch
$ git checkout -b yourname/fix-component-name origin/release
```

缺陷修复更新大约每月发布一次（例如 3.17.1），并在 `release` 分支上打标签（例如 v3.17.1）。

(sec_main_branch)=

### `main`

`main` 分支包含 `release` 分支中的所有内容，以及已通过全部测试、计划纳入下一版本（例如 3.18 版）的新功能。基于 PETSc 新近添加的功能开发软件的用户应使用 `main` 分支。

新功能应从 `main` 开始。

```console
$ git fetch
$ git checkout -b yourname/fix-component-name origin/main
```

(sec_developing_a_new_feature)=

## 新建功能分支

- 确定应从哪个 {any}`集成分支 <sec_integration_branches>` 开始：`main` 或 `release`（关键缺陷修复以及 CI 或网站更改应从 `release` 开始）。

- 创建并切换到新的功能分支：

  ```console
  $ git fetch
  $ git checkout -b <loginname>/<affected-package>-<short-description> origin/main  # or origin/release
  ```

  例如，Barry 要在 `snes/` 中移除 CPP，他的新功能分支命令如下：

  ```console
  $ git checkout -b barry/snes-removecpp origin/main
  ```

  分支名称全部使用小写字母，且不要额外添加下划线。

(sec_develop_your_code)=

## 开发代码

- 编写代码和测试。

  使用智能体的开发者可以在 `AGENTS.md` 中找到 PETSc 为本仓库的 LLM 编码工具提供的专用说明，并在 `.agents/skills` 中找到可复用的技能。Claude Code 会通过 `CLAUDE.md` 加载 `AGENTS.md`，并通过 `.claude/skills` 符号链接找到同一组技能。这些写作规则适用于 PETSc 贡献材料及其草稿，不适用于无关对话，也不规定你在对话中的表达风格。

  每项技能都包含一个 `SKILL.md`，其中列有技能名称、帮助工具判断何时选择该技能的描述，以及在任务需要时加载的指令。这种格式称为 [Agent Skills 格式](https://agentskills.io/specification)，[Codex](https://developers.openai.com/codex/skills/) 和 [Claude Code](https://code.claude.com/docs/en/skills) 均支持该格式。其他工具只要支持该格式，并配置为发现此目录，或被明确告知读取相关文件，也可以使用这些指令。技能的选择取决于编码工具的发现和启用设置；`AGENTS.md` 不会要求工具加载已禁用的技能。

  开发技能按任务组织；对于 PETSc 和 petsc4py 共用的任务，其流程归在一起：

  | 技能 | 用途 |
  | --- | --- |
  | `petsc-configure` | 选择配置选项、配置或重新配置 PETSc。 |
  | `petsc-build` | 构建 PETSc 库、Fortran 绑定或 petsc4py。 |
  | `petsc-test` | 选择、运行和诊断测试，或更新预期输出。 |
  | `petsc-lint` | 格式化源代码，并运行 PETSc 或 petsc4py 的源代码检查。 |
  | `petsc-docs` | 检查或构建 PETSc 和 petsc4py 文档。 |
  | `petsc-search-docs` | 根据本地构建的文档回答问题，并提供引用。 |
  | `codegraph` | 如果存在 CodeGraph 索引，则使用它浏览源代码。 |
  | `clean-commits` | 将分支整理为一组清晰的提交，并逐一验证。 |
  | `review-branch` | 审查本地分支；运行 `make branch-review` 即可执行。 |
  | `review-mr` | 根据 GitLab 上的 MR 审查内容，并打印审查结果。 |
  | `review-mr-post` | 审查 MR，并将审查结果作为行内评论发布到 GitLab。 |

  例如，配置 PETSc 的请求可以直接使用 `petsc-configure`；构建并测试 petsc4py 的请求可以使用 `petsc-build` 和 `petsc-test`。通用仓库规则保存在 `AGENTS.md` 及其按条件引用的规范中；每项技能则说明对应任务的流程。{any}`ch_llm_gitlab` 介绍了如何结合最后四项技能和 GitLab 中的 MR 信息，修复 CI 失败并回应审查意见。

  技能目录中的可选文件 `agents/openai.yaml` 包含 OpenAI 专属元数据。PETSc 使用其中的 `interface` 字段设置 Codex UI 中显示的名称、简短描述和建议的调用提示语。这些文件不定义或启动子代理、不选择模型，也不实现 PETSc 工作流；相关指令仍在 `SKILL.md` 中。Claude Code 使用共享技能时不需要此元数据。

  子代理定义位于 `.agents/agents`，Claude Code 通过 `.claude/agents` 符号链接找到这些定义。它们专用于 Claude Code，不过也可以让其他工具读取其中的定义并按相应角色行事。PETSc 定义了 `petsc-search-docs`，它在独立上下文中运行，根据本地文档构建回答文档问题，因此它读取的页面不会进入主会话；`/petsc-search-docs` 技能会将任务分派给它。

  其中一个技能将 [CodeGraph](https://colbymchenry.github.io/codegraph/) 集成到 PETSc 源代码导航和审查流程中。CodeGraph 是第三方软件，不由 PETSc 团队维护，PETSc 团队也未对其进行审核。使用 `npx @colbymchenry/codegraph` 安装 CodeGraph CLI。安装程序采用交互方式，会提示你将 `codegraph` 添加到 PATH（必需），并询问要全局配置还是按项目配置。选择 **全局** 可避免修改受 Git 跟踪的文件；项目本地配置会写入 `AGENTS.md`，未经审查不应提交。然后在 PETSc 仓库根目录运行 `codegraph init`，创建本地 `.codegraph/` 索引；该目录会被 Git 忽略。CodeGraph 安装程序默认启用匿名使用遥测；运行 `codegraph telemetry off`、设置 `CODEGRAPH_TELEMETRY=0` 或设置跨工具通用的 `DO_NOT_TRACK=1` 均可选择退出。安装完成后，重启 agent/LLM CLI 会话，以加载 CodeGraph MCP 服务器。在编码工具中启用后，CodeGraph 技能会利用该索引，为 PETSc 源代码导航和审查提供专门指导。如果索引不存在，该技能会改用常规的仓库检查方式。

- 对于你引入的任何新功能或 API 变更，请将相关信息添加到 `doc/changes/dev.md`。

- 使用标准 Git 命令检查更改并暂存代码，例如：

  ```console
  $ git status
  $ git add file1 file2
  $ git commit
  ```

- 使用规范的提交说明提交代码，例如：

  ```console
  $ git commit
  ```

  ```none
  ComponentName: 一句话概述提交内容

  空一行后，详细说明此次提交。许多工具不会自动换行，因此请将段落控制在合适的长度。提交信息是写给他人看的，他们可能在数月甚至数年后才会阅读。因此，应说明修改的原因，让读者日后仍能理解，并使用便于搜索的关键词。

  使用祈使语气，例如写“Fix bug”，不要写“Fixed bug”。

  如果接口有变更，应修复 PETSc 内部受影响的用法，并在提交信息中说明变更对用户的影响。

  我们规定了几种标准的提交信息标签，使用这些标签便于搜索特定类型的贡献。同一条提交信息中可以使用多个标签。

  /spend 1h or 30m

  如果其他人对提交有重要贡献，例如报告了错误或编写了补丁的初始版本，请在提交信息末尾使用标签致谢。

  Reported-by: Helpful User <helpful@example.com>
  Based-on-patch-by: Original Idea <original@example.com>
  Thanks-to: Incremental Improver <improver@example.com>

  如果这项工作由某个明确界定的资金来源资助，或属于某个特定项目，请在提交说明中添加一个或多个以下标签：

  Funded-by: My funding source
  Project: My project name

  如果提交借助了 LLM 工具，请在提交说明末尾使用 `Assisted-by` 标注；不要使用 `Co-authored-by`。

  Assisted-by: Claude Opus 5.5 <noreply@anthropic.com>
  ```

- 根据需要将功能分支推送到远程仓库：

  ```console
  $ git push -u origin barry/snes-removecpp
  ```

## 测试分支

- 为源代码的任何更改编写相应的 {doc}`测试 </developers/testing>`。

- 在本机{any}`运行完整测试套件 <sec_runningtests>`。

  ```console
  $ make alltests TIMEOUT=600
  ```

- 测试文档生成过程。

  ```console
  $ make docs
  ```

- 在本机运行源代码检查工具。

  ```console
  $ make checkbadSource
  $ make clangformat
  $ make lint
  $ make checkbadCommitMessage
  ```

在每条 CI 流水线启动时，`checksource` 作业都会运行这些检查，但不包括 `make lint`。该作业运行 `make checkclangformat`：它会像 `make clangformat` 一样重新格式化文件；如果有任何文件因此发生变化，检查就会失败。检查失败后，流水线的后续阶段不会启动。`stage-2` 阶段的 `linux-analyzer` 作业会运行 `make lint`。

- 使用 LLM 审查你的分支

  ```console
  $ [PETSC_LLM_CLI=command] [PETSC_LLM_MODEL=modelname] make branch-review
  ```

  CLI 指命令行界面工具，例如运行 Claude Code 的 `claude`。默认使用 `claude`；设置 `PETSC_LLM_CLI` 可选择其他工具。`claude`、`gemini`、`codex` 和 `opencode` 均可直接使用。若使用其他 LLM CLI，必须导出 `PETSC_LLM_CLI_OPTS` 并设置适当的值，以便该 CLI 执行命令行请求；例如 `PETSC_LLM_CLI_OPTS=--prompt`。

  为避免 LLM CLI 影响尚未记录的工作，只要受跟踪的文件存在未提交更改，审查就不会运行。请先提交更改，例如先创建一个 WIP 提交，之后再将其压缩合并。

  如果 LLM CLI 支持交互模式，`make branch-review` 会以交互方式运行，并在审查完成后将终端留在 LLM CLI 中。这样，用户便可继续向 LLM CLI 发出命令，例如要求它修复审查中发现的问题。

  `make branch-review` 会遵循仓库专属的 `AGENTS.md` 指令。如果你的编码工具启用了 CodeGraph 技能，该命令也可以使用它；此技能为可选功能，详见 {any}`Develop your code <sec_develop_your_code>`。

(sec_clean_commit_history)=

## 保持提交历史整洁

如果你的贡献在逻辑上可以拆分为两个或更多独立部分，请使用不同的分支和合并请求，依次提交这些部分，而不要一次性提交所有更改。

分支的提交历史往往不够连贯：错误修复或细小改进可能导致额外提交不断累积，单个提交也可能包含多个彼此无关的更改，提交顺序也可能不合理。提交历史不整洁的分支往往会使 `git bisect` 无法正常工作。理想情况下，MR 中的每个提交都应通过 PETSc CI 测试，并且只包含尽可能少的一组紧密相关的更改。

以下类型的更改应分别提交：

- 修正格式和拼写错误；
- 修复错误；
- 添加新功能；
- 添加其他新功能。

{any}`ch_llm_gitlab` 中介绍的 `clean-commits` 技能会借助 LLM 工具链重组提交，并验证每个提交都能成功构建且通过源码检查。若要自行检查分支中的每个提交，请运行 `lib/petsc/bin/maint/check-each-commit.sh`。该脚本会依次检出每个提交、执行配置，然后运行源码检查、构建和若干测试。请只在单独的克隆中运行该脚本：它会在检查每个提交之前运行 `git clean -f -d -x`，删除所有未跟踪文件和被忽略的文件，包括 `PETSC_ARCH` 目录。

重写历史有[多种方法](https://git-scm.com/book/en/v2/Git-Tools-Rewriting-History)；通常最简单的是使用交互式 `rebase` 命令，它可以合并（“squash”）、重新排列和编辑提交。

最好定期整理提交，不要等积累了很多提交后才处理。

例如，如果你已经创建了三个提交，且最近两个提交是对第一个提交的修复，可以运行：

```console
$ git rebase -i HEAD~3
```

如果分支已经推送到远程，重写后的分支历史将与远程分支不一致。要用重写后的分支更新远程分支，必须强制推送：

```console
$ git push -f origin branch-name
```

执行此操作时务必格外谨慎：只有确认没有其他人修改远程分支后，才能强制推送，否则会丢失他人的更改。变基后切勿立即运行 `git pull`，否则会把 GitLab 上的旧分支合并到本地分支，造成混乱 [^block-ugly-pull-merge]。

你可以用 `git log` 查看分支近期的提交，以判断哪些提交需要重新排列、合并或拆分。也可以借助其他工具，例如 [git-gui](https://git-scm.com/docs/git-gui/)、[lazygit](https://github.com/jesseduffield/lazygit) 或[各种图形界面工具](https://git-scm.com/downloads/guis)。

(sec_rebasing)=

## 将分支变基到集成分支之上

如果你开始开发功能分支后，集成分支有了与你的工作相关的更新，可能还需要偶尔将你的分支[变基](https://git-scm.com/book/en/v2/Git-Branching-Rebasing)到最新的 {any}`集成分支 <sec_integration_branches>` 之上 [^rebase-not-merge-upstream]。

```console
$ git fetch origin                              # assume origin --> PETSc upstream
$ git checkout myname/component-feature
$ git branch myname/component-feature-backup-1  # optional
$ git rebase origin/main                        # or origin/release
```

请注意，这种变基与用于整理提交、使提交历史更连贯的 `rebase -i` 不同。

```{rubric} Footnotes
```

[^rebase-not-merge-upstream]: 通常，变基比[合并上游分支](http://yarchive.net/comp/linux/git_merges_from_upstream.html)更可取。

[^block-ugly-pull-merge]: 你可以设置 Git，[禁止 `git pull` 执行这类通常不需要的“非快进”合并](https://git-scm.com/docs/git-config#Documentation/git-config.txt-pullff)。设置命令为 `git config --global pull.ff only`。

