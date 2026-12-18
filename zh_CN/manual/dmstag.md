(ch_stag)=

# DMSTAG：交错、结构化网格

对于具有交错数据的结构化（又称“规则”）网格（自由度可能位于单元、面、边和/或顶点上），`DMSTAG` 对象可用。这在许多领域的问题中很有用，包括流体流动、MHD 和地震学。

尽管极其繁琐，仍可以使用多个 `DMDA` 对象，或使用单个多分量 `DMDA` 对象（其中某些自由度未使用）来实现交错网格代码。
`DMSTAG` 的开发有两个主要目的：

1. 帮助分担（并行）选择和遵循交错网格所需复杂索引约定的一些负担
2. 提供统一的抽象，以便开发可扩展求解器和预条件器（特别是使用 `PCFIELDSPLIT` 和 `PCMG`）。

设计上，`DMSTAG` 的行为在很大程度上
类似于 {ref}`DMDA <sec_struct>`，但有几个重要区别，并借用了 {doc}`DMPLEX <dmplex>` 的一些术语。

## 术语

像 `DMPLEX` 对象一样，`DMSTAG` 表示一个 [胞腔复形](https://en.wikipedia.org/wiki/CW_complex)，并行分布在 `MPI_Comm` 的各个秩上。然而，它是一个非常规则的复形，由 $d$ 维胞腔的结构化网格组成，其中 $d \in \{1,2,3\}$ 称为 *元素*，$d-1$ 维胞腔定义这些元素之间的边界以及区域的边界，并且在二维或更高维中，还定义*这些*胞腔的边界，一直向下到称为 *顶点* 的 0 维胞腔。在二维中，1 维元素边界称为 *边* 或 *面*。在三维中，2 维元素边界称为 *面*，而面之间的 1 维边界称为 *边*。给定维度的胞腔集合称为 *层*（可以将其视为网格 DAG 表示中的一个层级）；一个 `DMSTAG` 对象，其维度为 $d$，表示具有 $d+1$ 个 *层*（层级）的完整胞腔复形。

在任何 `ch_unstructured` 的描述中，每个层级上的胞腔称为 *点*。因此，我们在 PETSc 中统一采用该术语，并且在本文档中也如此，点将指代胞腔。

每个层都有一个常数数量的未知量（可能为零）与每个点（胞腔）相关联。与每个点关联的不同未知量称为 *分量*。对于 `DMPLEX`，同一层级上的每个点可能有不同数量的未知量。

该结构化网格与 `DMDA` 类似，通过各维度分解的笛卡尔积进行分解，在每个秩上给出一个矩形局部子域。再通过以单元为单位的 *幽灵* 单元模板宽度进行扩展，以创建重叠补丁的图集。

## 使用向量和算子（矩阵）

`DMSTAG` 允许用户几乎完全基于元素的全局索引进行思考。
元素索引就是 1 至 3 个 `PetscInt` 值，从 $0$ 开始，位于区域的后、下、左角。例如，在三维中，元素 $(1,2,3)$ 是从左数第二个、从下数第三个、从后数第四个的元素
（无论使用多少个 MPI 进程）。

为了指代点（元素、面、边和顶点），使用一个
`DMStagStencilLocation` 值，相对于元素索引。元素
本身用 `DMSTAG_ELEMENT` 表示，右上顶点（二维中）或右上边（三维中）用 `DMSTAG_UP_RIGHT` 表示，三维中的后下左角用 `DMSTAG_BACK_DOWN_LEFT` 表示，依此类推。

{numref}`figure_dmstag_indexing` 给出了二维中的几个示例。

:::{figure} /images/manual/dmstag_indexing.svg
:name: figure_dmstag_indexing

在 `DMSTAG` 中，位置根据全局元素索引（此处为二维中的两个）和位置名称进行索引。元素具有唯一名称，但其他位置可以用不止一种方式指代。元素颜色对应于并行分解，但网格上的位置具有对此不变的名称。注意，右上方的面可以称为位于物理区域外的“虚拟”元素 $(3,3)$ 的左侧。
:::

关键在于，这种全局索引方案不包括物理区域外的任何“幽灵”或“填充”未知量。这对于更高级别的操作很有用，例如计算范数或开发基于物理的求解器。然而
（与 `DMDA` 不同），这意味着全局 `Vec` 没有自然的块结构，因为不同的
层具有不同数量的点（例如，在一维中右侧有一个“额外”顶点）。然而，这种规则块结构对于数据的 *局部* 表示非常有用，因此在这种情况下包含 *虚拟* DOF，在 {numref}`figure_dmstag_local_global` 中绘制为灰色。

:::{figure} /images/manual/dmstag_local_global.svg
:name: figure_dmstag_local_global

二维 `DMSTAG` 对象的局部和全局表示，3×4 个元素，三个层（元素（方形）、面（三角形）和顶点（圆形））中的每一层都有一个自由度。胞腔复形在 4 个 MPI 进程上并行化。在全局表示中，颜色对应于哪个秩持有该未知量的原生表示。图中显示了 4 个局部表示，其（按元素计的）模板“盒”模板宽度为 1。未知量按其原生秩着色。不对应任何全局自由度的虚拟未知量着色为灰色。注意，局部表示具有自然的块大小 4，而全局表示没有自然的块大小。
:::

为了处理`Vec`数据，此方法用于允许直接访问多维规则块数组。为了避免用户必须了解{ref}`internal numbering conventions used <sec_dmstag_numbering>`，使用辅助函数为给定位置和分量（称为“槽”）生成适当的最终整数索引。与`DMDAVecGetArrayDOF()`类似，这使用一个$d+1$维数组，在$d$维中。以下代码片段给出了此用法的示例。

```{literalinclude} /../src/dm/impls/stag/tests/ex51.c
:end-at: PetscCall(DMStagVecRestoreArray
:start-at: /* Set
```

`DMSTAG`提供了一种基于模板的方法来获取和设置`Mat`和`Vec`对象的条目。
以下摘自<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/stag/tutorials/ex1.c.html">DMSTAG教程ex1</a>的摘录演示了这一想法。更多信息，请参见`DMStagMatSetValuesStencil()`的手册页。

```{literalinclude} /../src/dm/impls/stag/tutorials/ex1.c
:end-at: PetscCall(DMStagMatSetValuesStencil
:start-at: /* Velocity is either a BC
```

用于`Vec`的基于数组的方法可能比上面刚刚介绍的基于模板的方法更高效。

## 坐标

`DMSTAG`与`DMDA`不同，支持两种定义坐标的方法。这由使用哪种类型的`DM`来体现
来表示坐标。没有强加默认值，因此用户必须直接或间接调用
`DMStagSetCoordinateDMType()`.

如果使用第二个`DMSTAG`对象以“显式”形式表示坐标，行为与`DMDA`非常相似——坐标`DM`在每个层上有$d$个自由度，对应于与每个点关联的坐标。

如果改用`DMPRODUCT`，坐标由`DMPRODUCT`对象表示，该对象指向一维`DMSTAG`对象的笛卡尔积，每个对象都具有刚才提到的显式坐标。

处理这些嵌套的`DM`（位于`DMPRODUCT`中）可能很繁琐，但请注意存在如下辅助函数
`DMStagSetUniformCoordinatesProduct()`和`DMStagGetProductCoordinateArrays()`。

(sec_dmstag_numbering)=

## 编号和内部数据布局

虽然`DMSTAG`旨在隐藏其内部数据布局的细节，但出于调试、优化和定制目的，了解`DMSTAG`如何在内部对未知量编号可能很重要。

在内部，每个点规范地关联到一个元素（顶层点（单元））。为了局部规则块存储的目的，一个元素与其左侧、下方（“下”）和后方（“后”）的低维点分组在一起。这意味着`DMStagStencilLocation`的“规范”值是`DMSTAG_ELEMENT`，加上所有仅由“LEFT”、“DOWN”和“BACK”组成的条目。一般来说，除非方便性另有要求，否则这些是最有效的使用值，因为它们是内部使用的值。

当创建域到局部秩的分解，并扩展这些局部域以处理重叠的晕区域和边界鬼未知量时，使用相同的逐元素关联。这具有保持规则分块的优点，但在某些情况下在数据移动方面可能不是最优的。

编号与`DMDA`一样，基于元素的局部“x最快、z最慢”或“PETSc”排序（见{ref}`sec_ao`），与每个元素规范关联的位置排序通过将每个点上的未知量视为位于其点的中心，并使用相同风格的嵌套排序来决定。因此，在三维中，与一个元素关联的8个规范`DMStagStencilLocation`值的排序是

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

与给定点关联的多个DOF按顺序存储（与`DMDA`一样）。

对于局部`Vec`，这给出了规则块编号，每个元素关联相同数量的未知量，包括一些“虚拟”未知量，它们在全局表示中不对应任何（局部或全局）未知量。示例见{numref}`figure_dmstag_numbering_local`。

在全局表示中，只对物理未知量编号（对存在的未知量使用相同的“Z”排序），给出不规则的未知量数量，取决于是否存在域边界。示例见{numref}`figure_dmstag_numbering_global`。

:::{figure} /images/manual/dmstag_numbering_global.svg
:name: figure_dmstag_numbering_global

每个层一个DOF的二维`DMSTAG`对象的全局编号方案。注意编号取决于并行分解（此处为4个秩）。
:::

:::{figure} /images/manual/dmstag_numbering_local.svg
:name: figure_dmstag_numbering_local

秩1上的局部编号方案（参见{numref}`figure_dmstag_local_global`），用于每个层一个DOF的二维`DMSTAG`对象。注意虚拟位置（灰色）用于给出规则块大小（此处为4）。
:::

应注意，这是*交错*（AoS）表示。如果需要分离（SoA）表示，应使用`DMCOMPOSITE`收集多个`DMSTAG`对象，或许使用`DMStagCreateCompatibleDMStag()`从初始对象快速创建额外的`DMSTAG`对象。
