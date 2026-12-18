(pipelines)=

# GitLab CI 流水线

PETSc 在持续集成期间使用 [GitLab Pipelines](https://docs.gitlab.com/ee/ci/pipelines/) 进行测试。

不要过度请求测试；测试是一种有限资源，因此如果你意识到当前正在运行的流水线不再需要，请取消它。在启动流水线之前，请在你的机器上运行相关测试和源代码检查；参见 {any}`ch_developingmr`。

(sec_pipeline_structure)=

## 流水线结构

流水线由“阶段”（Stages）组成，每个阶段包含多个“作业”（Jobs）。每个作业是在一台机器上的一种配置。只有前一阶段的所有作业都成功后，GitLab 才会启动下一阶段。允许失败的作业（例如 `check-each-commit` 和 `ai-review` 作业）不会阻塞下一阶段。

- `.pre` 阶段包含
  - `checksource`，它运行源代码、格式和提交消息检查，例如 `make checkbadSource`、`make checkclangformat` 和 `make checkbadCommitMessage`；
  - `check-ci-settings`，如果该分支的 CI 设置比其目标分支旧，则该作业会失败；你可以通过变基该分支来修复；
  - `pause-for-approval`，一个手动作业，会使流水线的其余部分暂停，直到有人启动它；
  - `ai-review`，一组手动作业，用于运行 MR 的 {any}`LLM reviews <sec_ci_ai_review>`。
- 阶段 `stage-1` 到 `stage-3` 会构建 PETSc 并在多种配置下运行测试套件，`stage-4` 则分析测试覆盖率。大多数作业从 `config/examples/arch-ci-JOBNAME.py` 获取配置选项，其中 `JOBNAME` 是作业名称。没有此类文件的作业（包括 `stage-1` 作业）在 `.gitlab-ci.yml` 中设置其选项。

标签 `docs-only` 和 `petsc4py-only` 用于选择精简流水线；参见 {any}`ch_submittingmr`。

## 运行流水线并查找失败

合并请求（MR）的流水线状态显示在 MR 页面顶部附近以及“流水线”选项卡中。

（下图均为高分辨率图像，如有需要请放大查看）

:::{figure} /images/developers/pipeline-from-MR.png
:align: center
:width: 90%

合并请求（MR）的流水线状态
:::

要取消暂停流水线，请点击“播放”按钮（如有必要，也可通过“运行流水线”启动一个新的流水线）。

:::{figure} /images/developers/run-paused-pipeline.png
:align: center
:width: 90%

取消暂停流水线。
:::

:::{figure} /images/developers/show-failure.png
:align: center
:width: 90%

检查失败的流水线阶段。
:::

点击 X 即可看到失败的作业。

:::{figure} /images/developers/find-exact-bad-job.png
:align: center
:width: 90%

在流水线阶段中定位确切失败的作业。
:::

一个作业是一次 {any}`PETSc test harness<test_harness>` 的运行，由许多“示例”组成。每个测试都是使用一组特定命令行选项运行一个示例。

运行作业的测试时若失败，将显示 `FAILED` 和失败测试列表

:::{figure} /images/developers/failed-examples.png
:align: center
:width: 90%

流水线作业中失败的示例。
:::

在作业输出中搜索 `not ok` 以找到确切的失败。

:::{figure} /images/developers/unfreed-memory.png
:align: center
:width: 90%

因未释放内存而失败的测试。
:::

修复某个（或某组）作业中出现的问题后，你可能只想在这些作业上测试修复。为此，请使用

```console
$ ./lib/petsc/bin/maint/runjobs.py [job_1 job_2 ... job_N]
```

其中 `job_1` 例如为 `linux-intel`。随后脚本会提示你推送该 MR 的分支；推送后，所列作业将自动运行，无需访问 GitLab 网站取消暂停流水线。

(sec_pipeline_reproduce)=

## 在你的机器上复现失败

每个 `not ok` 行都会列出失败的测试，例如 `not ok snes_tutorials-ex19_1`。如果测试已运行但输出不一致，测试名称前会带有前缀 `diff-`，例如 `not ok diff-snes_tutorials-ex19_1`。将名称中的 `diff-` 或 `cmd-` 前缀以及 `+` 后缀去掉，再用于 `search`。如果你的配置包含该测试所需的软件包，可以在本地运行：

```console
$ make test search='snes_tutorials-ex19_1'
```

{any}`test_harness` 描述了如何调试该测试。如果失败取决于作业的配置，请使用该作业的选项配置一个单独的 `PETSC_ARCH`，并省略你的机器不支持的选项。

作业的纯文本日志位于 `https://gitlab.com/petsc/petsc/-/jobs/JOBID/raw`，其中 `JOBID` 是该作业 URL 末尾的数字。使用 [glab](https://gitlab.com/gitlab-org/cli) 命令行工具，你还可以在不打开浏览器的情况下列出流水线的作业并读取其日志。诸如 Claude Code 之类的 LLM 工具框架可以使用这些日志来诊断并修复失败；参见 {any}`ch_llm_gitlab`。

(more_test_failures)=

## 流水线失败示例

如果你的源代码格式不正确，你会看到 `make checkbadSource` 报错。提交流水线前，请务必在你的机器上运行 `make checkbadSource`。

:::{figure} /images/developers/badsource.png
:align: center
:width: 90%

`checkbadSource` 失败。
:::

:::{figure} /images/developers/another-failure.png
:align: center
:width: 90%

测试因 PETSc 错误而失败。
:::

:::{figure} /images/developers/error-compiling-source.png
:align: center
:width: 90%

编译源代码时出错。
:::

你可以使用“浏览”按钮并沿路径找到配置文件，以下载 `configure.log` 文件来查找问题。

:::{figure} /images/developers/pipeline-configure.png
:align: center
:width: 90%

运行 configure 时出错。
:::

:::{figure} /images/developers/pipeline-configure-browse.png
:align: center
:width: 90%

从失败的流水线作业中下载 `configure.log`。
:::

先前流水线或作业顶部的“重试”按钮**不会**使用自该流水线启动以来你已推送到分支的任何新更改——它会重试之前尝试过的同一个 Git 提交。仅当你怀疑测试系统存在与你的分支无关的间歇性错误时，才应这样使用作业的“重试”。

如果测试中出现任何看似与你的分支无关的“异常”错误，请在 PETSc Discord 频道 `testing-ci-forum` 中报告。

请查看论坛中的帖子，确认该错误是否已被列出，并在那里补充说明，附上你的 MR 链接（例如 `!1234`）。否则，请创建一个新帖子。

(sec_ci_ai_review)=

## LLM 审查任务

手动 `ai-review` 任务在 `.pre` 阶段使用多个 LLM 审查 MR，每个模型一个任务。每个任务都会按 MR 在 GitLab 上的当前状态，运行 `review-mr` 技能（在 `.agents/skills` 中）。使用其“play”按钮启动任务；这些任务不会影响流水线是否通过。

每个任务的报告位于该任务的产物 `ai-review.html` 中。要打开报告，可在 MR 页面上点击该任务 `AI-Review/...` 环境的 **View app**，或浏览该任务的产物。产物在一周后过期。

如果 MR 带有标签 `Post AI review`，这些任务会改为运行 `review-mr-post` 技能，该技能还会将每个有具体修复方案的发现作为行内评论发布到 MR 上。行内评论通常包含一条建议，你可以使用“Apply suggestion”按钮应用该建议。

LLM 审查会产生误报；请对每条发现判断其是否正确。你也可以在推送之前使用 `make branch-review` 在本机运行同样的审查；参见 {any}`ch_llm_gitlab`。`review-mr` 技能只审查 MR 在 GitLab 上已推送的状态。

