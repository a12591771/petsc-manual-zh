(ch_petscsection)=

# PetscSection：将网格连接到数据

求解器与离散化之间最紧密的联系是

- 网格（或类似结构）上的数据布局与用于计算的数组及`Vec`中的数据布局之间的关系，
- 数据划分，以及
- 数据排序。

为了实现模块化，我们将上述操作编码在简单的数据结构中，PETSc 的线性代数与求解器组件（`Vec`、`Mat`、`KSP`、`PC`、`SNES`、`TS`、`Tao`、`PetscRegressor`）可以理解这些结构，而无需显式引用网格（拓扑）或离散化（分析）。

尽管`PetscSection`目前仅用于`DMPlex`、`DMForest`和`DMNetwork`网格描述，但其大部分操作足够通用，可用于其他类型的离散化。本节将解释`PetscSection`的基本概念，这些概念可推广到其他网格描述。

(sec_petscsection_concept)=

## 一般概念

`Vec`（或简单数组）中的特定条目（或条目集合）可以使用`PetscSection`对象与网格（或其他类型的数据结构）上的“位置”相关联。**点**是一个`PetscInt`，用作来自可迭代集合（如网格中的 k-cells）的数组的抽象“索引”。其他可迭代集合示例可以简单到有限差分网格的点，或有限体积网格的单元，也可以复杂到非结构化网格的拓扑实体（单元、面、边和顶点）。

最基本地，`PetscSection`是网格点与元组`(ndof, offset)`之间的映射，其中`ndof`是存储在该网格点处的值的数量，`offset`是该数据在数组中的位置。因此，给定某个网格点的元组，其数据可以通过`array[offset + d]`访问，其中`d`在`[0, ndof)`中是要访问的自由度。

### 图表：定义网格点

`PetscSection`的网格点必须连续编号，并定义在某个范围$[\mathrm{pStart}, \mathrm{pEnd})$内，该范围称为**图表**。`PetscSection`的图表通过`PetscSectionSetChart()`设置。注意，尽管网格点必须连续编号，由每个`(ndof, offset)`元组定义的、与`PetscSection`相关联的数组索引不必连续。换句话说，数组中可能存在不与任何网格点关联的元素，尽管这种情况并不常见。

### 定义 (ndof, offset) 元组

为每个网格点定义`(ndof, offset)`元组通常首先从设置每个点的`ndof`开始，这通过`PetscSectionSetDof()`完成。这将一组自由度（dof）（一个小空间$\{e_k\}\ 0 < k < ndof$）与每个点相关联。如果某个网格点未设置`ndof`，则假定其为 0。

每个网格点的偏移量通常由`PetscSectionSetUp()`自动设置。这将按照网格点的顺序将每个网格点的自由度连接在一起。通过设置排列可以以不同顺序进行这种连接，这在{any}`sec_petscsection_permutation`中描述。

或者，每个网格点的偏移量可以通过`PetscSectionSetOffset()`手动设置，尽管这通常不需要。

一旦元组创建完成，`PetscSection`即可使用。

### 基本设置示例

总结一下，构建基本`PetscSection`的序列如下：

1. 用`PetscSectionSetChart()`指定点的范围或图表。
2. 用`PetscSectionSetDof()`指定每个点的自由度数量。未设置的任何值将为零。
3. 设置`PetscSection`时使用`PetscSectionSetUp()`。

## 多字段

在许多离散化中，区分网格上存在的不同种类的自由度是有用的。例如，附加到单元点的自由度可能表示压力，而顶点上的自由度可能表示速度或位移。`PetscSection`可以用所谓的**字段**来表示这种额外结构。
**字段**从`[0, num_fields)`开始连续索引。
要为`PetscSection`设置字段数量，调用`PetscSectionSetNumFields()`。

在内部，每个字段存储在一个单独的`PetscSection`中。实际上，{any}`sec_petscsection_concept`中介绍的所有概念和函数实际上都应用于**默认字段**，其索引为`0`。字段继承与“父”`PetscSection`相同的图表。

### 设置多个字段

具有多个字段的`PetscSection`的设置与单个字段的设置几乎相同。

构造这样的`PetscSection`的序列如下：

1. 用`PetscSectionSetChart()`指定点的范围或图表。所有字段共享相同的图表。
2. 用`PetscSectionSetNumFields()`指定字段数量。
3. 用`PetscSectionSetFieldDof()`设置每个字段上每个点的自由度数量。未设置的任何值将为零。
4. 为每个点设置**总**自由度数量，使用`PetscSectionSetDof()`。该值必须大于或等于使用以下设置的值之和
   `PetscSectionSetFieldDof()`在该点。同样，未设置的值将为零。
5. 设置`PetscSection`时使用`PetscSectionSetUp()`。

### 点主序或字段主序

一个`PetscSection`，具有一个字段并在`PetscSectionSetUp()`中设置偏移量，可以被视为定义了一个二维数组，其外层维度按点索引，内层维度为可变长度，按该点的自由度索引：$v[\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= dof < \mathrm{ndof}]$ [^petscsection-footnote]。

对于多个场，此数组现在是三维的，外部维度同时由网格点和场点索引。因此，可以选择先按点索引还是先按场索引。换句话说，数组将以点主序还是场主序方式布局。

点主序对应于$v[\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= field < \mathrm{num\_fields}][0 <= dof < \mathrm{ndof}]$。每个网格点的所有自由度连续存储，这意味着场是**交错**的。场主序对应于$v[0 <= field < \mathrm{num\_fields}][\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= dof < \mathrm{ndof}]$。每个场的所有自由度连续存储，这意味着点是**交错**的。

考虑一个具有2个场和2个点（从0到2）的`PetscSection`。令第0个场在每个点上具有`ndof=1`，第1个场在每个点上具有`ndof=2`。将每个数组条目记为$(p_i, f_i, d_i)$，其中$p_i$是第i个点，$f_i$是第i个场，$d_i$是第i个自由度。

点主序将得到：

$$
[(p_0, f_0, d_0), (p_0, f_1, d_0), (p_0, f_1, d_1),\\ (p_1, f_0, d_0), (p_1, f_1, d_0), (p_1, f_1, d_1)]
$$

相反，场主序将得到：

$$
[(p_0, f_0, d_0), (p_1, f_0, d_0),\\ (p_0, f_1, d_0), (p_0, f_1, d_1), (p_1, f_1, d_0), (p_1, f_1, d_1)]
$$

注意，无论外部维度排序如何，自由度始终是连续的。

设置采用哪种排序通过`PetscSectionSetPointMajor()`完成，其中`PETSC_TRUE`设置点主序，`PETSC_FALSE`设置场主序。

**注意：** 当前默认是点主序，并且对`DMPlex`的许多操作仅在此排序下有效。场主序主要是为了与外部包（如LibMesh）兼容而提供。

## 处理数据

一旦创建了`PetscSection`，就可以使用`PetscSectionGetStorageSize()`来确定数组中可存储的条目总数，或`Vec`可由`PetscSection`访问的条目总数。这最常用于创建新的`Vec`以用于`PetscSection`时，例如：

```
PetscSectionGetStorageSize(s, &n);
VecSetSizes(localVec, n, PETSC_DETERMINE);
VecSetFromOptions(localVec);
```

关联数组中的内存位置通过**偏移**找到，该偏移可通过以下方式获得：

单场`PetscSection`：

```
PetscSectionGetOffset(PetscSection, PetscInt point, PetscInt &offset);
```

多场`PetscSection`：

```
PetscSectionGetFieldOffset(PetscSection, PetscInt point, PetscInt field, PetscInt &offset);
```

然后使用`array[offset + d]`访问数组中的值，其中`d`是要访问的自由度，位于`[0, ndof)`中。

## 全局区段：约束与分布式数据

为了处理分布式数据和带约束的数据，我们使用一对`PetscSections`，称为`localSection`和`globalSection`。它们各自的使用如下所述。

### 分布式数据

`PetscSection`也可以应用于分布式问题。
这是使用{any}`sec_localglobal`中描述的相同局部/全局系统完成的。为此，我们引入三个新概念；一个`localSection`、`globalSection`、`pointSF`和`sectionSF`。

假设“全局”网格的网格点已在进程间划分，并且某些网格点在多个进程之间共享（即划分中存在重叠）。共享网格点定义了在许多PDE问题中所需的幽灵/晕点。对于每个共享网格点，指定一个进程作为该网格点的所有者。为了描述这种并行网格点布局，我们使用一个`PetscSF`并将其称为`pointSF`。`pointSF`描述了哪些进程“拥有”哪些网格点，以及每个共享网格点的所有者是哪个进程。

接下来，对于每个进程，定义一个`PetscSection`，它描述该进程的划分（包括共享网格点）与其上存储的数据之间的映射，并将其称为`localSection`。`localSection`描述局部向量的布局。为了生成`globalSection`，我们使用`PetscSectionCreateGlobalSection()`，它以`localSection`和`pointSF`作为输入。全局区段对未拥有（幽灵）点的自由度数量返回$-(dof+1)$，并传统上对其在拥有进程上的偏移返回$-(off+1)$。偏移的这种行为通过`PetscSectionCreateGlobalSection()`的一个参数控制。`globalSection`可用于创建全局向量，就像局部区段用于创建局部向量一样。

为了执行全局到局部和局部到全局的通信，我们将`sectionSF`定义为描述局部向量与全局向量之间映射的`PetscSF`。这通过`PetscSFSetGraphSection()`生成。使用`PetscSFBcastBegin()`会将数据从全局向量发送到局部向量，而`PetscSFReduceBegin()`会将数据从局部向量发送到全局向量。

如果使用`DM`，整个过程会自动完成。`localSection`、`globalSection`、`pointSF`和`sectionSF`（位于`DM`上）可分别通过`DMGetLocalSection()`、`DMGetGlobalSection()`、`DMGetPointSF()`和`DMGetSectionSF()`获得。此外，从全局向量到局部向量以及反向的通信可以通过`DMGlobalToLocal()`和`DMLocalToGlobal()`完成，如{any}`sec_localglobal`中所述。注意，并非所有`DM`类型都使用此系统，例如`DMDA`（见{any}`sec_struct`）。

### 约束数据

除了描述并行数据外，`localSection`/`globalSection`对还可用于描述*约束*自由度。这些约束通常表示本质（Dirichlet）边界条件或代数约束。它们是具有给定固定值的自由度，因此出于有限元/有限体积组装或有限差分模板应用的目的，它们存在于局部向量中，但通常不存在于全局向量中，因为它们在代数求解中不是未知量。

约束应在 `localSection` 中指明。使用 `PetscSectionSetConstraintDof()` 为给定点设置受约束自由度的数量，并使用 `PetscSectionSetConstraintIndices()` 指明给定点上哪些自由度受到约束。这必须在调用 `PetscSectionCreateGlobalSection()` 创建 `globalSection` 之前完成。

注意，可以在`localSection`中设置约束，但生成的`globalSection`包含这些约束。这在需要对解进行某种后处理并希望访问所有数据时很有用（例如参见`DMGetOutputDM()`）。有关此内容的更多细节，请参见`PetscSectionCreateGlobalSection()`。

(sec_petscsection_permutation)=

## 置换：改变数组数据的顺序

默认情况下，调用`PetscSectionSetUp()`时，假定关联数组中布置的数据与网格点的顺序相同。例如，与网格点0关联的DoFs直接出现在网格点1之前，而网格点1出现在网格点2之前，依此类推。

可能希望数组中的数据顺序不同于由section定义的网格点顺序。例如，可能希望与区域边界关联的网格点出现在与区域内部关联的点之前。

这可以通过改变网格点本身的索引，或通知section数组顺序的变化来实现。两种方法都使用`IS`来定义置换。

要改变网格点的索引，请调用`PetscSectionPermute()`生成具有所需网格点置换的新`PetscSection`。

若仅改变数组布局而不改变网格点索引，请调用`PetscSectionSetPermutation()`。这必须在`PetscSectionSetUp()`之前调用，并且只会影响每个网格点偏移量的计算。

% TODO: 添加示例以演示两种置换方法之间的区别

## DMPlex特定功能：从数组获取数据

普通的`PetscSection`（即到目前为止所描述的内容）对底层数据给出了相对朴素的视角；它不描述附加到单个网格点的DoFs如何排序，也不描述不同网格点之间如何关联。`PetscSection`可以以**闭包**、**对称性**和**闭包置换**的形式存储和使用这些额外信息。这些功能目前针对`DMPlex`和其他非结构化网格描述。这些功能的描述将留待{any}`ch_unstructured`。

```{rubric} 脚注
```

[^petscsection-footnote]: `PetscSection` 可以看作是 `PetscLayout` 的推广，就像纤维丛是线性代数中使用的通常欧几里得基的推广一样。对于 `PetscLayout`，我们将一个单位向量（$e_i$）与空间中的每个点相关联，并且只需在进程之间划分点。相反，`PetscSection` 将多个单位向量与每个网格点相关联（每个 dof 一个），并使用 `PetscSF` 定义分布来在进程之间划分网格点。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
