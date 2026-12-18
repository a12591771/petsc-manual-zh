# 开发 PETSc 文档

```{toctree}
:maxdepth: 2
```

## 通用指南

- 好的文档应当像盆景树一样：鲜活、展示在外、经常打理，并且尽可能精简（改编自 [这些最佳实践](https://github.com/google/styleguide/blob/gh-pages/docguide/best_practices.md)）。
- 错误、无关或令人困惑的文档比没有文档更糟糕。

(sphinx_documentation)=

## 使用 Sphinx 制作文档

我们使用 [Sphinx](https://www.sphinx-doc.org/en/master/) 来构建网页和文档。大部分内容使用 [Markdown](https://www.sphinx-doc.org/en/master/usage/markdown.html)（一种简单的标记语言）编写。

(sec_local_html_docs)=

### 在本地构建 HTML 文档

我们使用 [Python 3 虚拟环境](https://docs.python.org/3/tutorial/venv.html) 来构建文档，因为并非所有开发者都能直接轻松地安装所需的 Python 模块。

```console
$ cd $PETSC_DIR
$ make docs
$ open ${PETSC_ARCH:-arch-docs}/doc/_build/html/index.html # in a browser
```

文档在设置了 `PETSC_ARCH` 时使用它，否则使用 `arch-docs`。源镜像、生成的手册页和图像位于 `$PETSC_ARCH/doc` 下；共享的 Python 环境保留在 `$PETSC_DIR/petsc-doc-env` 下。`doc/` 中的原始文件不会被修改。

(sec_local_docs_latex)=

### 在本地通过 LaTeX 将手册构建为 PDF

::: {admonition} 注意
在执行这些说明之前，你需要有一个可正常工作的本地 LaTeX 安装，并且如有需要，能够安装额外的软件包以解决 LaTeX 错误。
:::

```console
$ cd $PETSC_DIR
$ make docs
$ make docspdf
$ open ${PETSC_ARCH:-arch-docs}/doc/_build/latex/manual.pdf # in a PDF viewer
```

(sphinx_guidelines)=

### Sphinx 文档指南

有关如何使用 Sphinx 的一般信息，请参阅 Sphinx 的 [自身文档](https://www.sphinx-doc.org)，并注意以下附加指南。

- 使用 [literalinclude 指令](https://www.sphinx-doc.org/en/master/usage/restructuredtext/directives.html#directive-literalinclude) 直接包含源代码片段。使用以 `/` 开头的路径，该路径相对于 Sphinx 文档的根目录（`conf.py` 所在位置）。

  ````markdown
  ```{literalinclude} /../src/sys/error/err.c
  :start-at: PetscErrorCode PetscError(
  :end-at: return ierr;
  :append: }
  ```
  ````

  为了在源文件发生变化时保持稳健，请尽可能使用 `:start-at:` 及相关选项，注意也可以使用相对于此的（正）`:lines:` 值。使用 `:language:` 选项来适当高亮 C 以外的语言。

- 任何长度超过几个词的可调用命令行语句都应放在代码块中。任何此类语句如果不在代码块中，必须用反引号括起来。例如 `make all` 是可以接受的，但

  ```console
  $ make PETSC_DIR=/my/path/to/petsc PETSC_ARCH=my-petsc-arch all
  ```

  应放在代码块中。

- 所有展示命令行调用的代码块都必须使用 `console` 语言。例如

  ````markdown
  ```console
  $ cd $PETSC_DIR/src/snes/interface
  $ ./someprog
  output1
  output2
  ```
  ````

  唯一的例外是显示原始输出时，即前面没有命令。此时使用 `none` 语言，例如，

  ````markdown
  ```none
  output1
  output2
  ```
  ````

- 任何展示命令行调用的代码块之前都必须有 `$`，例如

  ````markdown
  ```console
  $ ./configure --some-args
  $ make libs
  $ make ./ex1
  $ ./ex1 --some-args
  ```
  ````

- 诸如 `$PETSC_DIR` 或 `$PATH` 之类的环境变量必须前面带有 `$`，并用反引号括起来，例如

  ```markdown
  Set `$PETSC_DIR` and `$PETSC_ARCH`
  ```

- 对于内部链接，使用显式标签，例如

  ```markdown
  (sec_short_name)=

  ## Section name
  ```

  以及在其他位置（任何文档中），

  ```markdown
  See {ref}`link text <sec_short_name>`
  ```

- 对于手册中指向手册外目标的内部链接，始终提供替代文本，以便文本在 {ref}`standalone PDF manual <sec_local_docs_latex>` 中正确格式化，例如

  ```markdown
  PETSc has {doc}`mailing lists </community/mailing>`.
  ```

- 我们使用 [sphinxcontrib-bibtex 扩展](https://sphinxcontrib-bibtex.readthedocs.io/en/latest/) 来包含来自 BibTeX 文件的引用。你必须在页面底部包含一个 `{bibliography}` 指令，包括引用（[示例](https://gitlab.com/petsc/petsc/-/raw/main/doc/manual/ksp.md)）。要在多个页面上引用同一参考文献，请在其中一页上使用 [此变通方法](https://sphinxcontrib-bibtex.readthedocs.io/en/latest/usage.html#key-prefixing)（[示例](https://gitlab.com/petsc/petsc/-/raw/main/doc/developers/articles.md)）[^bibtex-footnote]。

- 请参见 {any}`docs_images` 上的特别说明。

- 优先采用易于修改和维护的格式样式。特别推荐使用 [list-table](https://myst-parser.readthedocs.io/en/latest/syntax/tables.html#list-tables)。

- 对于外部链接，请使用 Markdown 行内链接，例如

  ```markdown
  [link text](https://external.org)
  ```

- 谨慎添加新的 Sphinx 扩展，尤其是那些使用不广泛、支持不完善或具有隐藏系统依赖的扩展。

(petsc_repositories)=

## 其他 PETSc 仓库

除 [PETSc repository](https://gitlab.com/petsc/petsc) 外，还有三个其他 PETSc 仓库，其中包含大型数据文件；这些文件对大多数 PETSc 用途并非必需，因此未存储在主仓库中。

- [Images](https://gitlab.com/petsc/images) 包含用于 PETSc 文档或另有其他用途的图像。有关其使用的详细信息，请参见 {any}`docs_images`。
- [Annual-Meetings](https://gitlab.com/petsc/annual-meetings) 包含来自 {any}`meetings` 的各种文档。请参见 {any}`docs_meetings`。
- [Datafiles](https://gitlab.com/petsc/datafiles) 包含大型矩阵、网格以及用于 {any}`PETSc CI<test_harness_data>` 的各种其他数据文件。
- [Tutorials](https://gitlab.com/petsc/annual-meetings) 包含来自 {any}`tutorials` 的幻灯片。请参见 {any}`docs_tutorials`。

包含 PETSc 所用软件的其他仓库位于 [GitLab](https://gitlab.com/petsc/) 和 [BitBucket](https://bitbucket.org/petsc/workspace/repositories)。使用 BitBucket 位置是出于历史原因；网上有许多指向这些位置的链接，因此这些仓库尚未迁移到 GitLab。

(docs_images)=

## 图像

PETSc 的文档与源代码和测试紧密耦合，并在 PETSc 主 Git 仓库中进行跟踪。然而，图像文件太大，无法直接以这种方式跟踪（特别是因为它们会一直保留在集成分支的历史记录中）。因此，我们不将图像放入 PETSc Git 仓库。

因此，我们将图像文件存储在单独的 Git 仓库 [Images](https://gitlab.com/petsc/images) 中。该仓库会自动克隆
（如果尚不可用），并在构建文档时更新。也可以在 `doc/` 目录中运行 `make images` 来克隆。任何新增所需图像都必须添加到此仓库当前使用的分支中。

### 图像指南

- 尽可能使用 SVG 文件。SVG 是一种适合 Web 的矢量格式，将使用 `rsvg-convert` 自动转换为 PDF [^svg-footnote]
- 避免使用大文件和大量图像。
- 不要添加视频或其他非图像文件。

### 添加新图像

- 决定新图像应放在 `doc/images` 中的哪个位置。可参考 `doc/` 树的结构。
- 向上游图像仓库当前使用的分支创建一个合并请求，在其中添加此图像 [^maintainer-fast-image-footnote]。
- 此合并请求合并后，你可以基于新图像在主 PETSc Git 仓库上创建一个 MR。

在迭代文档时，将新图像的副本放在本地 `doc/images` 中可能会有所帮助；不要忘记更新上游图像仓库。

### 删除、重命名、移动或更新图像

不要直接移动、重命名或更新图像仓库中的图像。只需添加一个按逻辑编号的新版本图像即可。

如果某图像未在*任何* {any}`integration branch <sec_integration_branches>`（`main` 或 `release`）中使用，则将其添加到图像仓库顶层待删除文件列表中。

(docs_images_cleanup)=

### 清理图像仓库（仅限维护者）

如果图像仓库的大小增长过大，

- 创建一个新分支 `main-X`，其中 `X` 在当前值基础上递增
- 创建一个新提交，删除待删除列表中的所有文件并清空该列表
- 将新的 `main-X` 重置为仅包含此清理后状态的单个提交
- 在 GitLab 上将 `main-X` 设置为“default”分支。
- 更新主 PETSc 仓库中的 `release` 和 `main`，以克隆这个新分支

(docs_meetings)=

## 年会网站

与 {any}`docs_images` 类似，PETSc 年会的材料（幻灯片等）太大，无法存储在主 PETSc Git 仓库中。它存储在 [Annual-Meetings](https://gitlab.com/petsc/annual-meetings) 仓库中，并从 {any}`meetings` 链接。

所有文件都位于该仓库的公共目录中，因此仓库的 `.gitlab-ci.yml` 文件会自动在 https://petsc.gitlab.io/annual-meetings. 显示所有文件。因此，只需将文件添加到 [Annual-Meetings](https://gitlab.com/petsc/annual-meetings) 中，并在该仓库内或从主 PETSc Git 仓库中的 {any}`meetings` 提供适当的链接即可。

(docs_tutorials)=

## 教程网站

与 {any}`docs_meetings` 类似，PETSc 教程的材料（幻灯片等）过大，无法存储在主要 PETSc Git 仓库中。它存储在 [Tutorials](https://gitlab.com/petsc/tutorials) 仓库中，并从 {any}`tutorials` 链接。

所有文件都位于该仓库的公共目录中，因此仓库的 `.gitlab-ci.yml` 文件会自动在 https://petsc.gitlab.io/tutorials. 显示所有文件。因此，只需将文件添加到 [Tutorials](https://gitlab.com/petsc/tutorials) 中，并在该仓库内或从主 PETSc Git 仓库中的 {any}`tutorials` 提供适当的链接即可。

(manpages_c2html_build)=

## 构建手册页和 C2HTML 文件

The manual pages and C2HTML-generated file as built in a process described below using the documentation tools listed below, which are automatically downloaded and installed if needed while building the PETSc documentation./

- [Sowing](https://bitbucket.org/petsc/pkg-sowing)：由 Bill Gropp 开发，用于生成 PETSc 手册页；请参阅 [Sowing 文档](http://wgropp.cs.illinois.edu/projects/software/sowing/doctext/doctext.htm) 和 {ref}`manual_page_format`。
- [C2html](https://gitlab.com/petsc/pkg-c2html)：这会生成所有源代码的 HTML 版本。

Sowing 和 C2html 是构建工具，它们不使用指定给 PETSc 的 `configure` 的编译器，因为它们需要在交叉编译环境中工作。因此，它们默认使用用户环境中的 `gcc`、`g++` 和 `flex`（或 `configure` 选项，如 `--download-sowing-cxx`）。Microsoft Windows 用户必须从 Cygwin 安装 `gcc` 等，以便能够构建文档。

```{rubric} Footnotes
```

[^bibtex-footnote]: 该扩展的 [development branch](https://github.com/mcmtroffaes/sphinxcontrib-bibtex) [更好地支持我们的用例](https://github.com/mcmtroffaes/sphinxcontrib-bibtex/pull/185)（`:footcite:`），如果将来发布版本，可以对此进行研究。这些内容现在位于主仓库中，但从 .md 文件使用时并不能达到所宣称的效果。

[^svg-footnote]: `rsvg-convert` 可通过包管理器安装，例如在 Debian/Ubuntu 系统上使用 `librsvg2-bin`）。

[^maintainer-fast-image-footnote]: 维护者可以直接推送提交。

