(doc_creepycrawly)=

# 报告错误、提问和提出建议

可使用以下任一方式

- <mailto:petsc-users@mcs.anl.gov>（带公开存档的公开邮件列表）
- <mailto:petsc-maint@mcs.anl.gov>（不设存档的私有维护邮件列表）。安装问题通常需要发送文件 `configure.log` 和 `make.log`，即未压缩的大附件；<mailto:petsc-maint@mcs.anl.gov> 更可取。
- [Discord 上的 PETSc](https://discord.gg/Fqm8r6Gcyb)
- [PETSc GitLab 议题](https://gitlab.com/petsc/petsc/-/issues)

主题可以包括：

- 报告错误。
- 请求澄清。
- 寻求帮助以追踪错误。
- 请求在 PETSc 中新增功能。
- 向开发团队建议更改或新增内容。

:::{important}
请使用 `do not send email requests to the individual PETSc authors`；所有列表电子邮件都会自动分发给所有 PETSc 作者，因此在这里获得的响应最快。
:::

在发送错误报告之前，请查阅 {ref}`FAQ <doc_config_faq>`，以确定该问题是否已有修复方法或变通方案。此外，请参阅 PETSc 用户手册中关于 {ref}`performance tuning <ch_performance>` 的章节，了解在 PETSc 代码中实现良好效率的指南。

(sec_doc_fixes)=

## 文档的小型修正

我们欢迎直接通过点击页面右上角的“Edit this page”来更正文档，进行编辑，并按照说明提交合并请求。此类修复的合并请求应始终设置 GitLab `docs-only` 标签。

## 错误报告指南

您提供的关于错误的信息越多，我们就越容易定位问题。我们建议提供以下信息：

::: {admonition} 禁止事项
:class: yellow

- 请**不要**发送 winmail.dat 格式的 Microsoft 电子邮件附件。
- 请**不要**发送截图，请从终端窗口复制粘贴文本后再发送。
- 请**不要**将 `configure.log` 之类的大文件直接放入电子邮件正文中。请将其作为附件发送。
- 请**不要**将**整个**程序直接粘贴到电子邮件正文中。请将其作为附件发送。不过，邮件中提供少量代码片段是可以的。
:::

::: {admonition} 应做事项
- 如有可能，请提供重现问题的详细步骤。

- 如可行，请通过剪切粘贴提供**完整**错误信息的副本；否则请将完整错误信息作为**文本**附件附上，不要使用截图。

- 如果问题涉及安装，请将整个 `configure.log` 和 `make.log` 文件作为附件发送。

  - `configure.log` 可在 `$PETSC_DIR/configure.log`、`$PETSC_DIR/configure.log.bkp`（其中包含次新的 `configure.log`）或 `$PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/configure.log[.bkp]` 中找到。
  - `make.log` 可在上述相同位置找到，但请注意没有 `make.log.bkp`，因此请务必不要因额外的构建尝试而覆盖您的 `make.log`。

- 机器类型：HPC、笔记本电脑等。

- 操作系统版本和类型：运行 `uname -a` 获取版本号

- PETSc 版本：使用附加命令行选项 `-version` 运行任意 PETSc 程序，或查看 `$PETSC_DIR/include/petscversion.h`

- MPI 实现：MPICH、Open MPI、IBM、Intel 等。

- 编译器和版本：GNU、Clang、Intel 等。

- 可能的 PETSc 组件：`Mat`、`Vec`、`DM`、`KSP` 等。
:::

(doc_mail)=

# 邮件列表

以下邮件列表提供公开归档。

```{list-table}
:header-rows: 1

* - Name
  - 用途
  - 订阅
  - 归档
* - <petsc-announce@mcs.anl.gov>
  - 用于发布有关 PETSc {ref}`releases <doc_download>` 的公告
  - [subscribe/unsubscribe](https://mailman.cels.anl.gov/mailman3/lists/petsc-announce.lists.mcs.anl.gov/)
  - [archives](https://mailman.cels.anl.gov/archives/list/petsc-announce@lists.mcs.anl.gov/)
* - <petsc-users@mcs.anl.gov>
  - 面向 PETSc 用户
  - [subscribe/unsubscribe](https://mailman.cels.anl.gov/mailman3/lists/petsc-users.lists.mcs.anl.gov/)
  - [archives](https://mailman.cels.anl.gov/archives/list/petsc-users@lists.mcs.anl.gov/)
* - <petsc-dev@mcs.anl.gov>
  - 面向 PETSc 开发者及其他对开发过程感兴趣的人
  - [subscribe/unsubscribe](https://mailman.cels.anl.gov/mailman3/lists/petsc-dev.lists.mcs.anl.gov/)
  - [archives](https://mailman.cels.anl.gov/archives/list/petsc-dev@lists.mcs.anl.gov/)
```

:::{important}
<mailto:petsc-maint@mcs.anl.gov> - a private maintenance e-mail without public archives - is also available. Send issues requiring large attachments here, in particular uncompressed `configure.log` and `make.log` when encountering installation issues.

另请参阅 {ref}`doc_creepycrawly`。
:::

:::{note}
- petsc-announce 是仅用于公告的列表（用户不能发帖）。
- petsc-users 和 petsc-dev 是开放的；我们建议订阅并参与列表讨论。不过，也可以不订阅就向列表发帖（首次发帖会被暂存，直到列表管理员能够启用访问权限）
- 避免向多个列表交叉发帖。您可以在任何合适的列表上同样联系到PETSc开发者。
:::

