# 编写 PETSc 文档

```{toctree}
:maxdepth: 2
```

## 通用指南

- 好的文档应像盆景：富有生气、置于显眼之处、经常修剪打理，并尽可能精简（改编自[这些最佳实践](https://github.com/google/styleguide/blob/gh-pages/docguide/best_practices.md)）。
- 错误、无关或令人困惑的文档，比没有文档更糟糕。

(sphinx_documentation)=

## 使用 Sphinx 编写文档

我们使用 [Sphinx](https://www.sphinx-doc.org/en/master/) 构建网页和文档。大部分内容以 [Markdown](https://www.sphinx-doc.org/en/master/usage/markdown.html) 编写，这是一种简单的标记语言。

(sec_local_html_docs)=

### 在本地构建 HTML 文档

我们使用 [Python 3 虚拟环境](https://docs.python.org/3/tutorial/venv.html) 构建文档，因为并非所有开发者都能轻松地直接安装所需的 Python 模块。

```console
$ cd $PETSC_DIR
$ make docs
$ open ${PETSC_ARCH:-arch-docs}/doc/_build/html/index.html # in a browser
```

如果设置了 `PETSC_ARCH`，文档构建会使用其值；否则使用 `arch-docs`。源文件镜像、生成的手册页和图像位于 `$PETSC_ARCH/doc` 下，共享的 Python 环境位于 `$PETSC_DIR/petsc-doc-env` 下。`doc/` 中的原始文件不会被修改。

(sec_local_docs_latex)=

### 在本地通过 LaTeX 将手册构建为 PDF

::: {admonition} 注意
开始执行以下步骤前，请确保本地已安装并能正常使用 LaTeX；如需解决 LaTeX 错误，还应能够安装额外的软件包。
:::

```console
$ cd $PETSC_DIR
$ make docs
$ make docspdf
$ open ${PETSC_ARCH:-arch-docs}/doc/_build/latex/manual.pdf # in a PDF viewer
```

(sphinx_guidelines)=

### Sphinx 文档指南

有关 Sphinx 的一般用法，请参阅其[官方文档](https://www.sphinx-doc.org)，并遵循以下补充指南。

- 使用 [literalinclude 指令](https://www.sphinx-doc.org/en/master/usage/restructuredtext/directives.html#directive-literalinclude) 直接引入源代码片段。路径应以 `/` 开头，并相对于 Sphinx 文档根目录（即 `conf.py` 所在目录）。

  ````markdown
  ```{literalinclude} /../src/sys/error/err.c
  :start-at: PetscErrorCode PetscError(
  :end-at: return ierr;
  :append: }
  ```
  ````

  为了避免源文件变更导致文档失效，请尽可能使用 `:start-at:` 等选项来定位内容。也可以使用 `:lines:`，并指定相对于源文件的正行号。对于 C 以外的语言，请使用 `:language:` 选项设置相应的语法高亮。

- 可执行的命令行语句如果超过几个词，应放在代码块中；未放入代码块的此类语句必须用反引号括起来。例如，`make all` 可以直接写在行内，但

  ```console
  $ make PETSC_DIR=/my/path/to/petsc PETSC_ARCH=my-petsc-arch all
  ```

这样的命令应放在代码块中。

- 所有展示命令行调用的代码块都必须使用 `console` 语言。例如：

  ````markdown
  ```console
  $ cd $PETSC_DIR/src/snes/interface
  $ ./someprog
  output1
  output2
  ```
  ````

  唯一的例外是只展示原始输出、不含前置命令的代码块。此时应使用 `none` 语言，例如：

  ````markdown
  ```none
  output1
  output2
  ```
  ````

- 展示命令行调用的代码块中，每条命令前都必须加上 `$`，例如

  ````markdown
  ```console
  $ ./configure --some-args
  $ make libs
  $ make ./ex1
  $ ./ex1 --some-args
  ```
  ````

- 环境变量（如 `$PETSC_DIR` 或 `$PATH`）必须用反引号括起，并保留前面的 `$`，例如

  ```markdown
  Set `$PETSC_DIR` and `$PETSC_ARCH`
  ```

- 内部链接应使用显式标签，例如

  ```markdown
  (sec_short_name)=

  ## Section name
  ```

  在其他位置（包括其他文档中）引用该标签时，写作：

  ```markdown
  See {ref}`link text <sec_short_name>`
  ```

- 在手册中创建指向手册外部目标的内部链接时，务必提供替代文本，以便链接在 {ref}`独立版 PDF 手册 <sec_local_docs_latex>` 中正确显示。例如：

  ```markdown
  PETSc has {doc}`mailing lists </community/mailing>`.
  ```

- 我们使用 [sphinxcontrib-bibtex 扩展](https://sphinxcontrib-bibtex.readthedocs.io/en/latest/) 从 BibTeX 文件中插入引文。凡是包含引文的页面，都必须在页面底部添加 `{bibliography}` 指令（[示例](https://gitlab.com/petsc/petsc/-/raw/main/doc/manual/ksp.md)）。若要在多个页面引用同一文献，请在其中一个页面使用[此变通方法](https://sphinxcontrib-bibtex.readthedocs.io/en/latest/usage.html#key-prefixing)（[示例](https://gitlab.com/petsc/petsc/-/raw/main/doc/developers/articles.md)）[^bibtex-footnote]。

- 请参阅 {any}`docs_images` 中的特别说明。

- 优先采用便于修改和维护的格式。特别推荐使用 [list-table](https://myst-parser.readthedocs.io/en/latest/syntax/tables.html#list-tables)。

- 外部链接请使用 Markdown 行内链接，例如：

  ```markdown
  [link text](https://external.org)
  ```

- 谨慎添加新的 Sphinx 扩展，尤其是那些使用不广泛、支持不完善或具有隐藏系统依赖的扩展。

(petsc_repositories)=

## 其他 PETSc 仓库

除 [PETSc 仓库](https://gitlab.com/petsc/petsc) 外，PETSc 还有三个仓库专门存放大型数据文件。这些文件对大多数 PETSc 用途并非必需，因此不存放在主仓库中。

- [Images](https://gitlab.com/petsc/images) 存放 PETSc 文档所用的图像以及其他用途的图像。有关如何使用该仓库的详情，请参见 {any}`docs_images`。
- [Annual-Meetings](https://gitlab.com/petsc/annual-meetings) 存放 {any}`meetings` 中的各类文档。另请参见 {any}`docs_meetings`。
- [Datafiles](https://gitlab.com/petsc/datafiles) 存放大型矩阵、网格及其他数据文件，供 {any}`PETSc CI<test_harness_data>` 使用。
- [Tutorials](https://gitlab.com/petsc/annual-meetings) 存放 {any}`tutorials` 的幻灯片。另请参见 {any}`docs_tutorials`。

PETSc 所用软件的其他仓库托管在 [GitLab](https://gitlab.com/petsc/) 和 [BitBucket](https://bitbucket.org/petsc/workspace/repositories)。由于历史原因，这些仓库仍位于 BitBucket：网上有许多链接指向这些仓库，因此它们尚未迁移到 GitLab。

(docs_images)=

## 图像

PETSc 文档与源代码和测试紧密关联，并与它们一同纳入 PETSc 主 Git 仓库管理。然而，图像文件体积过大，不适合直接存放在该仓库中，尤其是因为图像会一直保留在集成分支的历史记录中。因此，图像不存放在 PETSc Git 仓库中。

因此，图像文件存储在单独的 Git 仓库 [Images](https://gitlab.com/petsc/images) 中。构建文档时，系统会自动克隆该仓库（如果本地尚无此仓库），并拉取最新更新。也可以在 `doc/` 目录中运行 `make images` 来克隆并更新仓库。新增的图像必须添加到该仓库当前使用的分支。

### 图像指南

- 尽可能使用 SVG 文件。SVG 是适用于 Web 的矢量格式，构建时会通过 `rsvg-convert` 自动转换为 PDF [^svg-footnote]
- 避免使用过大的文件或过多的图像。
- 不要添加视频或其他非图像文件。

### 添加新图像

- 确定新图像在 `doc/images` 中的存放位置，可参考 `doc/` 目录树的结构。
- 在上游图像仓库当前使用的分支上创建合并请求，并添加该图像 [^maintainer-fast-image-footnote]。
- 合并该请求后，即可在主 PETSc Git 仓库中创建依赖这些新图像的合并请求。

编写和修改文档时，可以先将新图像的副本放在本地 `doc/images` 中；但别忘了将图像添加到上游图像仓库。

### 删除、重命名、移动或更新图像

不要直接移动、重命名或更新图像仓库中的图像。应添加一个编号递增的新版本。

如果某个图像未用于任何 {any}`集成分支 <sec_integration_branches>`（`main` 或 `release`），请将其列入图像仓库顶层的待删除文件列表。

(docs_images_cleanup)=

### 清理图像仓库（仅限维护者）

如果图像仓库过大：

- 创建一个新分支 `main-X`，将 `X` 递增至下一个值。
- 创建一个新提交，删除待删除列表中的所有文件，并清空该列表。
- 将新分支 `main-X` 重置为仅包含这个清理后状态的单个提交。
- 在 GitLab 上将 `main-X` 设为默认分支。
- 更新主 PETSc 仓库中的 `release` 和 `main` 分支，使其克隆这个新分支。

(docs_meetings)=

## 年会网站

与 {any}`docs_images` 类似，PETSc 年会的材料（如幻灯片）体积较大，不适合存放在主 PETSc Git 仓库中。这些材料存放在 [Annual-Meetings](https://gitlab.com/petsc/annual-meetings) 仓库中，并从 {any}`meetings` 链接到该仓库。

该仓库的所有文件都位于 `public` 目录中，因此仓库的 `.gitlab-ci.yml` 文件会自动将它们发布到 https://petsc.gitlab.io/annual-meetings。只需将文件添加到 [Annual-Meetings](https://gitlab.com/petsc/annual-meetings)，再在该仓库中或主 PETSc Git 仓库的 {any}`meetings` 页面添加相应链接即可。

(docs_tutorials)=

## 教程网站

与 {any}`docs_meetings` 类似，PETSc 教程的材料（如幻灯片）体积较大，不适合存放在主 PETSc Git 仓库中。这些材料存放在 [Tutorials](https://gitlab.com/petsc/tutorials) 仓库中，并从 {any}`tutorials` 链接到该仓库。

该仓库的所有文件都位于 `public` 目录中，因此仓库的 `.gitlab-ci.yml` 文件会自动将它们发布到 https://petsc.gitlab.io/tutorials。只需将文件添加到 [Tutorials](https://gitlab.com/petsc/tutorials)，再在该仓库中或主 PETSc Git 仓库的 {any}`tutorials` 页面添加相应链接即可。

(manpages_c2html_build)=

## 构建手册页和 C2HTML 文件

手册页和 C2HTML 文件按照下文所述的流程，使用下列文档工具生成。构建 PETSc 文档时，如果这些工具尚未安装，构建过程会自动下载并安装它们。

- [Sowing](https://bitbucket.org/petsc/pkg-sowing)：由 Bill Gropp 开发，用于生成 PETSc 手册页；请参阅 [Sowing 文档](http://wgropp.cs.illinois.edu/projects/software/sowing/doctext/doctext.htm) 和 {ref}`manual_page_format`。
- [C2html](https://gitlab.com/petsc/pkg-c2html)：用于生成所有源代码的 HTML 版本。

Sowing 和 C2html 是构建工具，不使用 PETSc 配置时通过 `configure` 指定的编译器，因为它们必须能够在交叉编译环境中运行。因此，这些工具默认使用用户环境中的 `gcc`、`g++` 和 `flex`；也可以通过 `configure` 选项（如 `--download-sowing-cxx`）指定相关工具。Microsoft Windows 用户必须通过 Cygwin 安装 `gcc` 等工具，才能构建文档。

```{rubric} Footnotes
```

[^bibtex-footnote]: 该扩展的[开发分支](https://github.com/mcmtroffaes/sphinxcontrib-bibtex)对我们的用例（`:footcite:`）支持得更好，见[相关说明](https://github.com/mcmtroffaes/sphinxcontrib-bibtex/pull/185)。如果将来发布了相应版本，可以再行评估。相关内容现已进入主仓库，但从 .md 文件中使用时，实际效果并不如其说明。

[^svg-footnote]: `rsvg-convert` 可通过系统包管理器安装，例如 Debian/Ubuntu 系统中的 `librsvg2-bin`。

[^maintainer-fast-image-footnote]: 维护者可以直接推送提交。

