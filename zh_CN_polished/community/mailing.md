(doc_creepycrawly)=

# 报告错误、提问和提出建议

可使用以下任一方式

- <mailto:petsc-users@mcs.anl.gov>（公开邮件列表，邮件内容可公开查阅）
- <mailto:petsc-maint@mcs.anl.gov>（私有维护邮件列表，不设邮件存档）。安装问题通常需要附上 `configure.log` 和 `make.log`；这两个文件较大，且应以未压缩形式作为附件发送，因此建议联系 <mailto:petsc-maint@mcs.anl.gov>。
- [PETSc Discord](https://discord.gg/Fqm8r6Gcyb)
- [PETSc GitLab 议题](https://gitlab.com/petsc/petsc/-/issues)

主题可以包括：

- 报告错误。
- 请求澄清。
- 寻求帮助以追踪错误。
- 请求在 PETSc 中新增功能。
- 向开发团队建议更改或新增内容。

:::{important}
请勿直接向 PETSc 作者个人发送邮件；发送到邮件列表的邮件会自动转发给所有 PETSc 作者，因此通过邮件列表联系，通常能更快得到回复。
:::

发送错误报告前，请先查阅 {ref}`FAQ <doc_config_faq>`，确认是否已有针对该问题的修复或变通方案。此外，请参阅 PETSc 用户手册中关于 {ref}`性能调优 <ch_performance>` 的章节，了解如何提高 PETSc 代码的运行效率。

(sec_doc_fixes)=

## 文档勘误

欢迎直接参与文档修订：点击页面右上角的“Edit this page”，进行修改，并按照页面说明提交合并请求。此类合并请求应始终添加 GitLab `docs-only` 标签。

## 错误报告指南

您提供的关于错误的信息越多，我们就越容易定位问题。我们建议提供以下信息：

:::{admonition} 请勿
:class: yellow

- 请**不要**发送 winmail.dat 格式的 Microsoft 邮件附件。
- 请**不要**发送截图；请直接从终端窗口复制并粘贴文本。
- 请**不要**将 `configure.log` 等大文件直接放入邮件正文，请将其作为附件发送。
- 请**不要**将**整个**程序直接粘贴到邮件正文中，请将其作为附件发送。不过，可以在邮件中粘贴少量代码片段。
:::

::: {admonition} 应做事项
- 如有可能，请详细说明重现问题的步骤。

- 如可行，请通过复制粘贴提供**完整**的错误信息；否则，请将完整错误信息作为**文本**附件发送，不要使用截图。

- 如果问题涉及安装，请将整个 `configure.log` 和 `make.log` 文件作为附件发送。

  - `configure.log` 可在以下位置找到：`$PETSC_DIR/configure.log`、`$PETSC_DIR/configure.log.bkp`（其中保存的是次新的 `configure.log`），或 `$PETSC_DIR/$PETSC_ARCH/lib/petsc/conf/configure.log[.bkp]`。
  - `make.log` 可在上述相同位置找到。请注意，系统不会生成 `make.log.bkp`，因此请勿因再次尝试构建而覆盖现有的 `make.log`。

- 机器类型：HPC、笔记本电脑等。

- 操作系统类型和版本：运行 `uname -a` 查看相关信息。

- PETSc 版本：在运行任意 PETSc 程序时添加命令行选项 `-version`，或查看 `$PETSC_DIR/include/petscversion.h`。

- MPI 实现：MPICH、Open MPI、IBM、Intel 等。

- 编译器和版本：GNU、Clang、Intel 等。

- 可能的 PETSc 组件：`Mat`、`Vec`、`DM`、`KSP` 等。
:::

(doc_mail)=

# 邮件列表

以下邮件列表提供公开归档。

```{list-table}
:header-rows: 1

* - 名称
  - 用途
  - 订阅
  - 归档
* - <petsc-announce@mcs.anl.gov>
  - 发布 PETSc {ref}`版本 <doc_download>` 相关公告
  - [订阅/退订](https://mailman.cels.anl.gov/mailman3/lists/petsc-announce.lists.mcs.anl.gov/)
  - [邮件归档](https://mailman.cels.anl.gov/archives/list/petsc-announce@lists.mcs.anl.gov/)
* - <petsc-users@mcs.anl.gov>
  - 面向 PETSc 用户
  - [订阅/退订](https://mailman.cels.anl.gov/mailman3/lists/petsc-users.lists.mcs.anl.gov/)
  - [邮件归档](https://mailman.cels.anl.gov/archives/list/petsc-users@lists.mcs.anl.gov/)
* - <petsc-dev@mcs.anl.gov>
  - 面向 PETSc 开发者及其他关注 PETSc 开发过程的人士
  - [订阅/退订](https://mailman.cels.anl.gov/mailman3/lists/petsc-dev.lists.mcs.anl.gov/)
  - [邮件归档](https://mailman.cels.anl.gov/archives/list/petsc-dev@lists.mcs.anl.gov/)
```

:::{important}
也可以联系 <mailto:petsc-maint@mcs.anl.gov>，这是一个不公开归档的私人维护邮箱。遇到安装问题时，如需发送较大的附件（尤其是未压缩的 `configure.log` 和 `make.log`），请发送至此邮箱。

另请参阅 {ref}`doc_creepycrawly`。
:::

:::{note}
- petsc-announce 仅用于发布公告，用户不能向该列表发帖。
- petsc-users 和 petsc-dev 均为开放列表。我们建议订阅并参与讨论；也可以不订阅直接发帖，但首次发帖会暂存，须由列表管理员启用发帖权限后才能送达。
- 请勿同时向多个列表交叉发帖。在任何合适的列表上，您都可以联系到 PETSc 开发者。
:::

