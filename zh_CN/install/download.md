(doc_download)=

# 下载

## 推荐：使用 Git 获取发布版本

请使用 PETSc Git 仓库中的 `release` 分支——它提供最新发布版本，并包含额外的关键缺陷修复。

```console
$ git clone -b release https://gitlab.com/petsc/petsc.git petsc
$ git pull # obtain new release fixes (since a prior clone or pull)
```

如需固定到某个发布版本（不含中间修复），请使用：

```console
$ git checkout vMAJOR.MINOR.PATCH
```

我们建议用户加入官方 PETSc {ref}`mailing lists <doc_mail>`，以便直接向开发团队提交问题、接收新版本通知，或随时了解该库的最新状态。

## 备选方案：使用 Tarball 获取发布版本

仅包含源代码的 Tarball。文档可在[在线](https://petsc.org/release)获取。

- [petsc-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc-3.26.2.tar.gz)

包含全部文档的 Tarball，推荐用于离线使用。

- [petsc-with-docs-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc-with-docs-3.26.2.tar.gz)

用于单独安装 petsc4py 的 Tarball。

- [petsc4py-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc4py-3.26.2.tar.gz)

解压源代码请使用：

```console
$ tar xf petsc-<version number>.tar.gz
```

当前及较旧版本的发布 Tarball 可在以下地址获取：

- [主服务器](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/)

:::{Note}
较旧版本的 PETSc 发布 Tarball 仅应用于尚未更新到最新版本的应用程序。我们强烈建议您尽可能升级到最新版本的 PETSc。
:::

## 高级：使用 Git 获取 PETSc 开发版本

改进和新功能会添加到 PETSc Git 仓库的 `main` 分支。要获取开发源代码，请使用：

```console
$ git clone https://gitlab.com/petsc/petsc.git petsc
```

或者，如果你已在本地克隆了 PETSc Git 仓库

```console
$ git checkout main
$ git pull
```

有关为 PETSc 开发做贡献的更多详细信息，请参见 {any}`ch_contributing`。文档的开发版本与发布版本文档大致相同，[可在此处获取](https://petsc.org/main)。

(doc_releaseschedule)=

## 发布计划

我们每 6 个月发布一个新版本，并每月为当前版本提供补丁更新。

正式发布版本（例如：3.20.0、3.21.0 等，对应 Git 标签 v3.20.0、v3.21.0 等）：

- 3 月（月末）
- 9 月（月末）

补丁更新（例如：3.21.1、2.21.2 等，对应 Git 标签 v3.21.1、v3.21.2 等）包含最新发布版本以及该版本发布以来的关键缺陷修复：

- 每月最后一周（若延迟，则为下个月第一周）

每月更新不包含自该版本发布以来的新功能或任何开发工作，仅包含关键缺陷修复。

截至 2024 年 5 月，PETSc 分支和标签的排序如下（每一层也包含其下方的提交）：

- 5 月（自 v3.21.0 以来新增的功能）main 分支
- 5 月（自 v3.21.1 以来的缺陷修复）release 分支
- 4 月末（自 v3.21.0 以来的缺陷修复）v3.21.1 标签和压缩包
- 3 月末（v3.20.0 之后新增的功能）v3.21.0 标签和压缩包
- 3 月末（自 v3.20.5 以来的缺陷修复）v3.20.6 标签和压缩包
- 等等
- 10 月末（自 v3.20.0 以来的缺陷修复）v3.20.1 标签和压缩包
- 九月末（v3.19.0 之后新增的功能）v3.20.0 标签和压缩包

PETSc 发布新版本后，旧版本不再获得补丁更新。也就是说，当 3.22.0 发布时，错误修复将进入 3.22.x——而 petsc-3.21、petsc-3.20 等将不再获得任何额外的补丁更新。

PETSc 不遵循 **语义化版本控制**，{cite}`semver-webpage`，而是遵循：

- 主版本号，表示重大重组。在可预见的未来不太可能改变。
- 次版本号，包含新功能且可能有少量 API 变更；大多数变更向后兼容并带有弃用机制。周期为 6 个月。
- 补丁版本号，包含错误修复——以及保持当前 API 的小型功能更新。周期为一个月。

PETSc 提供工具，允许你在包的配置时、编译时或运行时规定其可与哪些 PETSc 版本配合使用，参见 {any}`ch_versionchecking`。

```{rubric} References
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```

