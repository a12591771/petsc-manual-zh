(ch_contributing)=

# 为 PETSc 做贡献

随着你逐渐熟悉 PETSc 的构建、使用和调试，就可以开始为 PETSc 做贡献！

向 PETSc 贡献代码前，请先阅读 {any}`style`。你也可以了解 {any}`design`。

PETSc 使用 [Git](https://git-scm.com/)、[GitLab](https://gitlab.com/petsc/petsc) 和自身的测试系统管理源代码。所有新代码均通过合并请求（MR）纳入 PETSc。通常的流程如下：

1. 在功能分支上 {any}`开发更改 <ch_developingmr>`，编写测试并在本地检查。
2. 在 GitLab 上 {any}`提交合并请求 <ch_submittingmr>`。
3. 运行 {ref}`CI 流水线 <pipelines>`，并修复所有失败。
4. 回复评审意见并更新分支；获批后，将 MR 的状态设为 `workflow::Ready-For-Merge`。

Claude Code 等 LLM 工具可以协助完成上述各个步骤；详见 {any}`ch_llm_gitlab`。

提交代码即表示贡献者不可撤销地同意按照 [PETSc 开源许可证](https://gitlab.com/petsc/petsc/-/blob/main/CONTRIBUTING) 的规定，再分发和/或修改所贡献的源代码。

## 操作指南

部分源代码附有文档说明，可为常见的贡献工作提供示例或模板，例如为求解器组件添加新的实现：

- [添加新的 PC 类型](https://gitlab.com/petsc/petsc/-/blob/main/src/ksp/pc/impls/jacobi/jacobi.c)
- [添加新的 KSP 类型](https://gitlab.com/petsc/petsc/-/blob/main/src/ksp/ksp/impls/cg/cg.c)
- [添加矩阵类型的新子类（实现继承）](https://gitlab.com/petsc/petsc/-/blob/main/src/mat/impls/aij/seq/superlu/superlu.c)

## 从外部软件包贡献功能

除了直接向 PETSc 仓库贡献代码，开发者也可以将独立仓库中的软件（或其中一部分）构建在 PETSc API 之上，例如实现自己的 `PCType`。例如，[PFLARE](https://github.com/PFLAREProject/PFLARE) 可通过 `--download-pflare` 获取，并注册 `PCAIR` 和 `PCPFLAREINV` 预条件器。

此类软件包还可以根据自身源代码中的文档字符串生成 PETSc 手册页。若要参与此功能，需在 `config/BuildSystem/config/packages/<package>.py` 中设置 `self.providesDocs = 1` 和 `self.docsDirs`，后者指定包含文档源代码的子目录，例如 `['src', 'include']`。构建文档时，系统会检出每个此类软件包在 `self.gitcommit` 指定的提交版本，并扫描其中常见的 PETSc 文档字符串块（`/*@ @*/`、`/*MC M*/`、`/*E E*/`），生成与 PETSc 手册页并列的页面。典型示例请参见 `config/BuildSystem/config/packages/PFLARE.py`。

(sec_git)=

(sec_setup_git)=

## 设置 Git

此处介绍一些常见操作；更多详情请参阅 `git help`、`man git` 或 [Git 图书](https://git-scm.com/book/en/)。

- 如果您的机器上尚未安装 Git，请先[安装 Git](https://git-scm.com/downloads)，然后参阅下文获取 PETSc。
- [设置 Git 环境](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup)，配置您的身份信息。
- 为便于在使用分支时了解当前状态，建议配置 [git-prompt](https://raw.github.com/git/git/master/contrib/completion/git-prompt.sh)。
- 如需使用 Git 命令的制表符补全功能，可下载 [git-completion.bash](https://raw.github.com/git/git/master/contrib/completion/git-completion.bash)，再在 shell 中执行该脚本。

## 获取 PETSc 开发版本

- 如果您对 PETSc 的 [GitLab 仓库](https://gitlab.com/petsc/petsc) 有写入权限，请运行 `git clone git@gitlab.com:petsc/petsc`，也可以使用已有的克隆。

- 否则，请[创建一个 fork](https://gitlab.com/petsc/petsc/-/forks/new)，即您自己的 PETSc 仓库副本。

  - 系统会提示您“Select a namespace to fork the project”；点击绿色的“Select”按钮。

  - 如果要复用本机已有的 PETSc 仓库克隆

    ```console
    $ git remote set-url origin git@gitlab.com:YOURGITLABUSERNAME/petsc.git
    ```

  - 否则

    ```console
    $ git clone git@gitlab.com:YOURGITLABUSERNAME/petsc.git
    ```

现在可以按照 [安装页面](https://petsc.org/release/install/) 中的说明配置 PETSc。

要更新您的 PETSc 副本，请运行：

```console
$ git pull
```

更新完成后，通常需要重新完整构建 PETSc。

```console
$ make reconfigure all
```

这等价于运行：

```console
$ $PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/reconfigure-$PETSC_ARCH.py && make all
```

```{toctree}
:maxdepth: 1

developingmr
submittingmr
pipelines
llms
```

