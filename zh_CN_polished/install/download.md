(doc_download)=

# 下载

## 推荐方式：通过 Git 获取发布版

使用 PETSc Git 仓库的 `release` 分支。该分支提供最新发布版，并包含重要的额外缺陷修复。

```console
$ git clone -b release https://gitlab.com/petsc/petsc.git petsc
$ git pull # obtain new release fixes (since a prior clone or pull)
```

如需固定到某个发布版（不包含后续的中间修复），请运行：

```console
$ git checkout vMAJOR.MINOR.PATCH
```

建议加入 PETSc 官方 {ref}`邮件列表 <doc_mail>`，以便直接向开发团队提问、接收新版本发布通知，或及时了解 PETSc 的最新动态。

## 备选方式：通过压缩包获取发布版

此压缩包仅包含源代码。文档可在[网上](https://petsc.org/release)查阅。

- [petsc-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc-3.26.2.tar.gz)

此压缩包包含全部文档，适合离线使用。

- [petsc-with-docs-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc-with-docs-3.26.2.tar.gz)

此压缩包用于单独安装 petsc4py。

- [petsc4py-3.26.2.tar.gz](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/petsc4py-3.26.2.tar.gz)

解压源代码可使用：

```console
$ tar xf petsc-<version number>.tar.gz
```

当前及较早版本的发布压缩包可在以下地址获取：

- [主服务器](https://web.cels.anl.gov/projects/petsc/download/release-snapshots/)

:::{Note}
较早版本的 PETSc 发布压缩包仅适用于尚未更新到最新版本的应用程序。我们强烈建议您尽可能升级到最新版本的 PETSc。
:::

## 高级：使用 Git 获取 PETSc 开发版本

PETSc Git 仓库的 `main` 分支会持续加入改进和新功能。要获取开发版源代码，请使用：

```console
$ git clone https://gitlab.com/petsc/petsc.git petsc
```

或者，如果您已在本地克隆 PETSc Git 仓库：

```console
$ git checkout main
$ git pull
```

有关如何参与 PETSc 开发的更多信息，请参见 {any}`ch_contributing`。开发版文档与发布版文档大致相同，可[在此处查阅](https://petsc.org/main)。

(doc_releaseschedule)=

## 发布计划

我们每 6 个月发布一个新版本，并每月为当前版本发布补丁更新。

正式版本（例如 3.20.0、3.21.0 等，对应的 Git 标签为 v3.20.0、v3.21.0 等）：

- 3 月（月末）
- 9 月（月末）

补丁版本（例如 3.21.1、3.21.2 等，对应的 Git 标签为 v3.21.1、v3.21.2 等）包含最新正式版本，以及自该版本发布以来的关键缺陷修复：

- 每月最后一周（若延迟，则为下个月第一周）

每月更新只包含关键缺陷修复，不包含新功能，也不包含自正式版本发布以来的其他开发成果。

截至 2024 年 5 月，PETSc 分支和标签的排序如下（每一层也包含其下方的提交）：

- 5 月（包含自 v3.21.0 以来新增的功能）main 分支
- 5 月（包含自 v3.21.1 以来的缺陷修复）release 分支
- 4 月末（包含自 v3.21.0 以来的缺陷修复）v3.21.1 标签和压缩包
- 3 月末（包含 v3.20.0 之后新增的功能）v3.21.0 标签和压缩包
- 3 月末（包含自 v3.20.5 以来的缺陷修复）v3.20.6 标签和压缩包
- 等等
- 10 月末（包含自 v3.20.0 以来的缺陷修复）v3.20.1 标签和压缩包
- 9 月末（包含 v3.19.0 之后新增的功能）v3.20.0 标签和压缩包

PETSc 发布新版本后，旧版本不再获得补丁更新。也就是说，发布 3.22.0 后，缺陷修复将进入 3.22.x 分支；petsc-3.21、petsc-3.20 等旧版本将不再获得补丁更新。

PETSc 不采用**语义化版本控制**（{cite}`semver-webpage`），而采用以下版本号规则：

- 主版本号表示重大重组。在可预见的未来，主版本号不太可能变更。
- 次版本号引入新功能，也可能带来少量 API 变更。大多数变更向后兼容；不再推荐使用的 API 会标记为弃用。每 6 个月发布一次。
- 补丁版本号包含缺陷修复，以及不改变现有 API 的小型功能更新。每月发布一次。

PETSc 提供相关工具，可在软件包配置时、编译时或运行时指定其兼容的 PETSc 版本，参见 {any}`ch_versionchecking`。

```{rubric} References
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```

