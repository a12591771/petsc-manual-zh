(pipelines)=

# GitLab CI 流水线

PETSc 使用 [GitLab Pipelines](https://docs.gitlab.com/ee/ci/pipelines/) 在持续集成过程中运行测试。

请勿过度请求测试，因为测试资源有限。如果发现某条正在运行的流水线已不再需要，请将其取消。启动流水线前，请先在本机运行相关测试和源代码检查；参见 {any}`ch_developingmr`。

(sec_pipeline_structure)=

## 流水线结构

流水线由多个“阶段”（Stages）组成，每个阶段包含多个“作业”（Jobs）。每个作业对应一台机器上的一种配置。只有前一阶段的所有作业都成功后，GitLab 才会启动下一阶段。允许失败的作业（例如 `check-each-commit` 和 `ai-review` 作业）不会阻止流水线进入下一阶段。

- `.pre` 阶段包含：
  - `checksource`：运行源代码、格式和提交消息检查，例如 `make checkbadSource`、`make checkclangformat` 和 `make checkbadCommitMessage`；
  - `check-ci-settings`：如果该分支的 CI 设置早于目标分支上的设置，该作业就会失败；将该分支变基即可修复；
  - `pause-for-approval`：手动作业，会暂停流水线的其余部分，直到有人启动该作业；
  - `ai-review`：一组手动作业，用于对 MR 运行 {any}`LLM reviews <sec_ci_ai_review>`。
- `stage-1` 至 `stage-3` 阶段会构建 PETSc，并在多种配置下运行测试套件；`stage-4` 阶段则分析测试覆盖率。大多数作业从 `config/examples/arch-ci-JOBNAME.py` 获取配置选项，其中 `JOBNAME` 是作业名称。没有对应配置文件的作业（包括 `stage-1` 中的作业）会在 `.gitlab-ci.yml` 中设置选项。

标签 `docs-only` 和 `petsc4py-only` 用于选择精简版流水线；参见 {any}`ch_submittingmr`。

## 运行流水线并查找失败

合并请求（MR）页面顶部附近以及“流水线”选项卡中都会显示该 MR 的流水线状态。

（下图为高分辨率图像，如有需要请放大查看）

:::{figure} /images/developers/pipeline-from-MR.png
:align: center
:width: 90%

合并请求（MR）的流水线状态
:::

要恢复已暂停的流水线，请点击“播放”按钮；如有必要，也可以点击“运行流水线”启动新的流水线。

:::{figure} /images/developers/run-paused-pipeline.png
:align: center
:width: 90%

恢复已暂停的流水线。
:::

:::{figure} /images/developers/show-failure.png
:align: center
:width: 90%

查看失败的流水线阶段。
:::

点击 X，即可查看失败的作业。

:::{figure} /images/developers/find-exact-bad-job.png
:align: center
:width: 90%

在流水线阶段中找到具体失败的作业。
:::

一个作业会运行 {any}`PETSc 测试框架<test_harness>`，其中包含许多“示例”。每个测试都会使用一组特定的命令行选项运行一个示例。

如果作业中的测试运行失败，输出中会显示 `FAILED` 和失败测试列表。

:::{figure} /images/developers/failed-examples.png
:align: center
:width: 90%

流水线作业中失败的示例。
:::

在作业输出中搜索 `not ok`，即可找到具体失败项。

:::{figure} /images/developers/unfreed-memory.png
:align: center
:width: 90%

因内存未释放而失败的测试。
:::

修复某个或某组作业中出现的问题后，你可能只想在这些作业上验证修复。可以使用以下命令：

```console
$ ./lib/petsc/bin/maint/runjobs.py [job_1 job_2 ... job_N]
```

其中，`job_1` 可以是 `linux-intel`。脚本随后会提示你推送 MR 分支。推送后，所列作业便会自动运行，无需访问 GitLab 网站手动取消暂停流水线。

(sec_pipeline_reproduce)=

## 在你的机器上复现失败

每行 `not ok` 都会指出失败的测试，例如 `not ok snes_tutorials-ex19_1`。如果测试已运行，但输出与预期不符，测试名称前会带有 `diff-` 前缀，例如 `not ok diff-snes_tutorials-ex19_1`。将名称中的 `diff-` 或 `cmd-` 前缀以及末尾的 `+` 去掉，再将其用于 `search`。如果你的配置包含该测试所需的软件包，可以在本地运行：

```console
$ make test search='snes_tutorials-ex19_1'
```

{any}`test_harness` 介绍了如何调试测试。如果失败与作业配置有关，请使用该作业的选项配置一个单独的 `PETSC_ARCH`，并省略你的机器不支持的选项。

作业的纯文本日志位于 `https://gitlab.com/petsc/petsc/-/jobs/JOBID/raw`，其中 `JOBID` 是该作业 URL 末尾的数字。使用 [glab](https://gitlab.com/gitlab-org/cli) 命令行工具，也可以不打开浏览器，直接列出流水线中的作业并查看其日志。Claude Code 等 LLM 工具框架可以利用这些日志诊断并修复失败；参见 {any}`ch_llm_gitlab`。

(more_test_failures)=

## 流水线失败示例

如果源代码格式不符合要求，就会出现 `make checkbadSource` 错误。提交流水线前，请务必先在本地运行 `make checkbadSource`。

:::{figure} /images/developers/badsource.png
:align: center
:width: 90%

`checkbadSource` 检查失败。
:::

:::{figure} /images/developers/another-failure.png
:align: center
:width: 90%

测试因 PETSc 错误而失败。
:::

:::{figure} /images/developers/error-compiling-source.png
:align: center
:width: 90%

源代码编译出错。
:::

点击“浏览”按钮，沿目录路径找到 `configure.log` 文件并下载，以便排查问题。

:::{figure} /images/developers/pipeline-configure.png
:align: center
:width: 90%

运行 configure 失败。
:::

:::{figure} /images/developers/pipeline-configure-browse.png
:align: center
:width: 90%

从失败的流水线作业中下载 `configure.log`。
:::

先前流水线或作业页面顶部的“重试”按钮**不会**使用你在该流水线启动后推送到分支的新更改，而是重新运行之前使用同一个 Git 提交的作业。只有在怀疑测试系统出现了与你的分支无关的间歇性错误时，才应使用作业的“重试”按钮。

如果测试中出现看似与你的分支无关的异常，请在 PETSc Discord 的 `testing-ci-forum` 频道中报告。

先查看论坛帖子，确认是否已有帖子提到该错误；如果有，请在帖子中补充说明，并附上你的 MR 链接（例如 `!1234`）。否则，请新建一个帖子。

(sec_ci_ai_review)=

## LLM 审查任务

`.pre` 阶段提供手动启动的 `ai-review` 任务，使用多个 LLM 审查 MR，每个模型对应一个任务。每个任务都会针对 MR 在 GitLab 上的状态，运行 `.agents/skills` 中的 `review-mr` 技能。点击任务旁的“play”按钮即可启动；这些任务不会影响流水线是否通过。

每个任务的报告都保存在该任务的产物 `ai-review.html` 中。要查看报告，可在 MR 页面上找到该任务的 `AI-Review/...` 环境并点击 **View app**，也可以浏览该任务的产物。产物会在一周后过期。

如果 MR 带有 `Post AI review` 标签，这些任务会改为运行 `review-mr-post` 技能；该技能还会将每条有明确修复方案的审查意见作为行内评论发布到 MR 上。行内评论通常会附带建议，你可以点击“Apply suggestion”按钮应用。

LLM 审查可能产生误报，请逐条判断审查意见是否成立。推送之前，你也可以在本机运行 `make branch-review` 执行同样的审查；参见 {any}`ch_llm_gitlab`。`review-mr` 技能只审查 MR 在 GitLab 上已推送的版本。

