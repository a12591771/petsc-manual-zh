(ch_contributing)=

# 为 PETSc 做贡献

随着你在构建、使用和调试 PETSc 方面积累经验，你将能够做出贡献！

在向 PETSc 贡献代码之前，请阅读 {any}`style`。您可能也有兴趣阅读关于 {any}`design` 的内容。

PETSc 使用 [Git](https://git-scm.com/)、[GitLab](https://gitlab.com/petsc/petsc) 及其测试系统进行源代码管理。PETSc 中的所有新代码都通过合并请求（MR）接受。通常的流程是：

1. 在功能分支上 {any}`Develop the change <ch_developingmr>`，附带测试，并在本地检查。
2. 在 GitLab 上 {any}`Submit a merge request <ch_submittingmr>`。
3. 运行 {ref}`CI pipeline <pipelines>`，并修复任何失败。
4. 回应评审意见，更新分支，并在 MR 获批后将其设置为 `workflow::Ready-For-Merge`。

诸如 Claude Code 之类的 LLM 工具框架可以协助完成上述每个步骤；请参阅 {any}`ch_llm_gitlab`。

提交代码即表示贡献者不可撤销地同意按照 [PETSc 开源许可证](https://gitlab.com/petsc/petsc/-/blob/main/CONTRIBUTING) 中所述，对贡献的源代码进行再分发和/或修改。

## 操作指南

部分源代码已有文档说明，为常见贡献提供直接示例/模板，即为求解器组件添加新实现：

- [添加新的 PC 类型](https://gitlab.com/petsc/petsc/-/blob/main/src/ksp/pc/impls/jacobi/jacobi.c)
- [添加新的 KSP 类型](https://gitlab.com/petsc/petsc/-/blob/main/src/ksp/ksp/impls/cg/cg.c)
- [添加矩阵类型的新子类（实现继承）](https://gitlab.com/petsc/petsc/-/blob/main/src/mat/impls/aij/seq/superlu/superlu.c)

## 从外部软件包贡献功能

除了直接向 PETSc 仓库贡献代码外，开发者还可以选择将其位于独立仓库中的软件（的部分）构建在 PETSc API 之上，例如提供自己的 `PCType`。一个例子是 [PFLARE](https://github.com/PFLAREProject/PFLARE)，它通过 `--download-pflare` 获取，并注册 `PCAIR` 和 `PCPFLAREINV` 预条件器。

此类软件包还可以提供自己的 PETSc 手册页，这些页面由其自身源代码中的文档字符串生成。软件包通过在其 `config/BuildSystem/config/packages/<package>.py` 中设置 `self.providesDocs = 1` 和 `self.docsDirs`（即包含文档化源代码的子目录，例如 `['src', 'include']`）来选择参与。构建文档时，系统会在固定的 `self.gitcommit` 版本处克隆每个此类软件包的源代码，并扫描常见的 PETSc 文档字符串块（`/*@ @*/`、`/*MC M*/`、`/*E E*/`），从而生成与 PETSc 手册页并列的页面。典型示例请参见 `config/BuildSystem/config/packages/PFLARE.py`。

(sec_git)=

(sec_setup_git)=

## 设置 Git

我们在此提供一些常见操作的信息；更多详情请参阅 `git help`、`man git` 或 [《Git 书》](https://git-scm.com/book/en/)。

- 如果您的机器上尚未安装 Git，请 [安装 Git](https://git-scm.com/downloads)，然后参阅下文获取 PETSc。
- [设置您的 Git 环境](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup) 以确立您的身份。
- 为了在处理分支时保持方向感，我们建议配置 [git-prompt](https://raw.github.com/git/git/master/contrib/completion/git-prompt.sh)。
- 要获得 Git 命令的制表符补全，可以下载并随后 source [git-completion.bash](https://raw.github.com/git/git/master/contrib/completion/git-completion.bash)。

## 获取 PETSc 开发版本

- 如果您对 PETSc 的 [GitLab 仓库](https://gitlab.com/petsc/petsc) 有写权限，请使用 `git clone git@gitlab.com/petsc/petsc`。
  （或使用您已有的克隆）。

- 否则，请 [创建 fork](https://gitlab.com/petsc/petsc/-/forks/new)（您自己的 PETSc 仓库副本）。

  - 系统将要求您“Select a namespace to fork the project”；点击绿色的“Select”按钮。

  - 如果您想复用机器上已有的 PETSc 仓库克隆

    ```console
    $ git remote set-url origin git@gitlab.com:YOURGITLABUSERNAME/petsc.git
    ```

  - 否则

    ```console
    $ git clone git@gitlab.com:YOURGITLABUSERNAME/petsc.git
    ```

现在可以按 [安装页面](https://petsc.org/release/install/) 所述配置 PETSc。

更新您的 PETSc 副本

```console
$ git pull
```

更新完成后，通常需要彻底重新构建它。

```console
$ make reconfigure all
```

这等价于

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

