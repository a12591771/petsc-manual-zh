(ch_stag)=

# DMSTAG：交错结构网格

对于具有交错数据的结构化（又称“规则”）网格（自由度可能位于单元、面、边和/或顶点上），`DMSTAG` 对象可用。这在许多领域的问题中很有用，包括流体流动、MHD 和地震学。

尽管极其繁琐，仍可以使用多个 `DMDA` 对象，或使用单个多分量 `DMDA` 对象（其中某些自由度未使用）来实现交错网格代码。
`DMSTAG` 的开发有两个主要目的：

1. 帮助用户应对并行交错网格中复杂索引约定的选择与遵循问题
2. 提供统一的抽象，便于开发可扩展的求解器和预条件器（尤其是使用 `PCFIELDSPLIT` 和 `PCMG`）。

设计上，`DMSTAG` 的行为在很大程度上
类似于 {ref}`DMDA <sec_struct>`，但有几个重要区别，并借用了 {doc}`DMPLEX <dmplex>` 的一些术语。

## 术语

像 `DMPLEX` 对象一样，`DMSTAG` 表示一个 [胞腔复形](https://en.wikipedia.org/wiki/CW_complex)，并行分布在 `MPI_Comm` 的各个秩上。不过，它是一个非常规则的复形，由结构化网格组成：网格包含 $d$ 维胞腔，其中 $d \in \{1,2,3\}$；这些胞腔称为 *元素*。$d-1$ 维胞腔构成元素之间以及区域边界的界面；在二维或更高维中，这些胞腔自身也有边界，如此逐层延伸，直至 0 维胞腔，即 *顶点*。在二维中，元素之间的 1 维边界称为 *边* 或 *面*；在三维中，元素之间的 2 维边界称为 *面*，面之间的 1 维边界称为 *边*。同一维度的胞腔集合称为一个 *层*（可将其理解为网格 DAG 表示中的一个层级）。维度为 $d$ 的 `DMSTAG` 对象表示一个完整的胞腔复形，共有 $d+1$ 个 *层*（层级）。

在对任何 `ch_unstructured` 的描述中，各层级上的胞腔都称为 *点*。因此，PETSc 统一采用这一术语，本文档也沿用此惯例：这里的“点”指胞腔。

每个层都有一个常数数量的未知量（可能为零）与每个点（胞腔）相关联。与每个点关联的不同未知量称为 *分量*。对于 `DMPLEX`，同一层级上的每个点可能有不同数量的未知量。

与 `DMDA` 一样，该结构化网格通过各维度分解的笛卡尔积进行划分，因此每个秩上都有一个矩形局部子域。随后，沿元素方向按模板宽度扩展幽灵元素，形成一组相互重叠的局部区域。

## 使用向量和算子（矩阵）

`DMSTAG` 允许用户几乎完全基于元素的全局索引进行操作。
元素索引由 1 至 3 个 `PetscInt` 值组成，从 $0$ 开始，以区域的后下左角为起点。例如，在三维中，元素 $(1,2,3)$ 是从左数第二个、从下数第三个、从后数第四个元素
（无论使用多少个 MPI 进程）。

为了指代点（元素、面、边和顶点），使用 `DMStagStencilLocation` 类型的值，并相对于元素索引指定位置。元素本身用 `DMSTAG_ELEMENT` 表示；二维中的右上顶点或三维中的右上边用 `DMSTAG_UP_RIGHT` 表示；三维中的后下左角用 `DMSTAG_BACK_DOWN_LEFT` 表示，依此类推。

{numref}`figure_dmstag_indexing` 展示了二维中的几个示例。

:::{figure} /images/manual/dmstag_indexing.svg
:name: figure_dmstag_indexing

在 `DMSTAG` 中，位置由全局元素索引（本例为二维索引）和位置名称共同标识。每个元素都有唯一的名称，而其他位置可能有多种表示方式。元素的颜色表示并行分解方式，但网格上各位置的名称不随分解方式改变。注意，右上方的面也可以表示为物理区域外“虚拟”元素 $(3,3)$ 的左侧。
:::

关键在于，这种全局索引方案不包含物理区域外的“幽灵”或“填充”未知量。这对于计算范数或开发基于物理的求解器等高层操作很有用。不过，与 `DMDA` 不同，这也意味着全局 `Vec` 没有自然的块结构，因为不同层上的点数可能不同（例如，一维中右侧会多出一个顶点）。这种规则的块结构对数据的*局部*表示很有用，因此局部表示中会包含*虚拟*自由度（DOF），如 {numref}`figure_dmstag_local_global` 中的灰色部分所示。

:::{figure} /images/manual/dmstag_local_global.svg
:name: figure_dmstag_local_global

二维 `DMSTAG` 对象的局部表示和全局表示。该对象包含 3×4 个元素，三个层——元素（方形）、面（三角形）和顶点（圆形）——各有一个自由度。这个胞腔复形分布在 4 个 MPI 进程上。在全局表示中，颜色表示哪个进程持有相应未知量的原生表示。图中还展示了 4 个局部表示，每个表示都带有宽度为 1 的逐元素模板范围。未知量按其原生表示所在的进程着色；不对应任何全局自由度的虚拟未知量以灰色表示。注意，局部表示具有自然块大小 4，而全局表示没有自然块大小。
:::

处理 `Vec` 数据时，这种方法可以直接访问多维、规则分块的数组。为避免用户必须了解{ref}`内部编号约定 <sec_dmstag_numbering>`，可以使用辅助函数，根据给定的位置和分量生成相应的整数索引（称为“槽位”）。与 `DMDAVecGetArrayDOF()` 类似，在 $d$ 维空间中，这种方法使用 $d+1$ 维数组。下面的代码片段展示了这种用法。

```{literalinclude} /../src/dm/impls/stag/tests/ex51.c
:end-at: PetscCall(DMStagVecRestoreArray
:start-at: /* Set
```

`DMSTAG`提供基于模板的方式，用于设置和获取`Mat`、`Vec`对象中的条目。
以下摘录自<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/stag/tutorials/ex1.c.html">DMSTAG教程ex1</a>，展示了这种用法。更多信息请参阅`DMStagMatSetValuesStencil()`手册页。

```{literalinclude} /../src/dm/impls/stag/tutorials/ex1.c
:end-at: PetscCall(DMStagMatSetValuesStencil
:start-at: /* Velocity is either a BC
```

与刚才介绍的基于模板的方法相比，用数组访问`Vec`数据通常效率更高。

## 坐标

`DMSTAG`与`DMDA`不同，支持两种坐标表示方式，具体取决于用于表示坐标的`DM`类型。`DMSTAG`不设默认类型，因此用户必须直接或间接调用`DMStagSetCoordinateDMType()`。

如果使用另一个`DMSTAG`对象显式表示坐标，其行为与`DMDA`类似：坐标`DM`在每个层上都有$d$个自由度，分别表示与该层各点关联的坐标。

如果使用`DMPRODUCT`，则坐标由一个`DMPRODUCT`对象表示，该对象是若干一维`DMSTAG`对象的笛卡尔积；这些一维对象都采用前述显式坐标表示方式。

遍历`DMPRODUCT`中的嵌套`DM`可能比较繁琐。可使用`DMStagSetUniformCoordinatesProduct()`和`DMStagGetProductCoordinateArrays()`等辅助函数。

(sec_dmstag_numbering)=

## 编号和内部数据布局

`DMSTAG`旨在隐藏内部数据布局的细节。不过，为了调试、优化或定制，有时需要了解它在内部如何为未知量编号。

在内部，每个点都归属于一个元素（即顶层点或单元）。为实现局部规则块存储，每个元素会与其左侧、下方（“DOWN”）和后方（“BACK”）的低维点编为一组。因此，`DMStagStencilLocation`的规范取值包括`DMSTAG_ELEMENT`，以及所有只由“LEFT”、“DOWN”和“BACK”组成的取值。通常，除非出于方便而选择其他取值，否则应优先使用这些规范取值，因为它们正是内部采用的取值。

将域分解到各个局部秩，并扩展局部子域以容纳重叠的晕区和边界鬼影未知量时，也采用这种逐元素关联方式。这样可以保持规则分块，但在某些情况下，数据移动效率可能不是最优的。

与`DMDA`一样，编号采用元素的局部“x方向最快、z方向最慢”顺序，也称“PETSc”顺序（见{ref}`sec_ao`）。每个元素关联的位置则按嵌套顺序排列：将每个点上的未知量视为位于该点中心，再按同样的顺序规则排列。因此，在三维中，与一个元素关联的8个规范`DMStagStencilLocation`值依次为：

```
DMSTAG_BACK_DOWN_LEFT
DMSTAG_BACK_DOWN
DMSTAG_BACK_LEFT
DMSTAG_BACK
DMSTAG_DOWN_LEFT
DMSTAG_DOWN
DMSTAG_LEFT
DMSTAG_ELEMENT
```

与同一点关联的多个自由度按顺序存储（与`DMDA`相同）。

对于局部`Vec`，这种方式会产生规则分块的编号：每个元素关联的未知量数量相同，其中包括一些“虚拟”未知量。这些虚拟未知量在全局表示中并不对应任何局部或全局未知量。示例见{numref}`figure_dmstag_numbering_local`。

全局表示只为物理未知量编号；对实际存在的未知量，仍采用相同的“Z”形顺序。因此，各元素关联的未知量数量可能不同，具体取决于元素是否位于域边界。示例见{numref}`figure_dmstag_numbering_global`。

:::{figure} /images/manual/dmstag_numbering_global.svg
:name: figure_dmstag_numbering_global

每个层次配置一个自由度的二维`DMSTAG`对象的全局编号方案。注意，编号取决于并行分解（此处划分为4个秩）。
:::

:::{figure} /images/manual/dmstag_numbering_local.svg
:name: figure_dmstag_numbering_local

秩1上的局部编号方案（参见{numref}`figure_dmstag_local_global`），对应每个层次配置一个自由度的二维`DMSTAG`对象。灰色的虚拟位置用于保持规则的块大小（此处为4）。
:::

需要注意的是，这种表示采用*交错*（AoS）布局。如果需要分离式（SoA）布局，可使用`DMCOMPOSITE`组合多个`DMSTAG`对象；也可以通过`DMStagCreateCompatibleDMStag()`，根据初始对象快速创建其他`DMSTAG`对象。