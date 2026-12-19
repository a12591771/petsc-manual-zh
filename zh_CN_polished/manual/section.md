(ch_petscsection)=

# PetscSection：连接网格与数据

求解器与离散化之间最重要的联系包括：

- 网格（或类似结构）上的数据布局与计算所用数组及`Vec`中的数据布局之间的对应关系；
- 数据划分；以及
- 数据排序。

为了实现模块化，我们将上述操作封装在简单的数据结构中，使 PETSc 的线性代数和求解器组件（`Vec`、`Mat`、`KSP`、`PC`、`SNES`、`TS`、`Tao`、`PetscRegressor`）能够理解这些结构，而不必显式依赖网格（拓扑）或离散化（分析）。

目前，`PetscSection`仅用于`DMPlex`、`DMForest`和`DMNetwork`的网格描述，但其许多操作具有通用性，也适用于其他类型的离散化。本节介绍`PetscSection`的基本概念，其中许多概念也适用于其他网格描述。

(sec_petscsection_concept)=

## 一般概念

`PetscSection`对象可将`Vec`（或普通数组）中的特定条目或条目集合关联到网格（或其他数据结构）上的某个“位置”。**点**是一个`PetscInt`，作为可迭代集合中元素的抽象索引，例如网格中的 k 维单元。可迭代集合既可以是简单的有限差分网格点或有限体积网格单元，也可以是复杂的非结构化网格拓扑实体，如单元、面、边和顶点。

最简单地说，`PetscSection`将网格点映射到元组`(ndof, offset)`，其中`ndof`表示该网格点存储的值的数量，`offset`表示这些数据在数组中的起始位置。因此，给定某个网格点对应的元组，即可通过`array[offset + d]`访问其数据，其中`d`是要访问的自由度，取值范围为`[0, ndof)`。

### 图表（chart）：定义网格点

`PetscSection`中的网格点必须连续编号，并位于某个范围$[\mathrm{pStart}, \mathrm{pEnd})$内，这个范围称为**图表（chart）**。可通过`PetscSectionSetChart()`设置`PetscSection`的图表。网格点必须连续编号，但由各个`(ndof, offset)`元组确定的数组索引不必连续。也就是说，数组中可能有些元素不对应任何网格点，不过这种情况并不常见。

### 定义`(ndof, offset)`元组

为每个网格点定义`(ndof, offset)`元组时，通常先设置各点的`ndof`，可通过`PetscSectionSetDof()`完成。这样便为每个点关联一组自由度（dof），即一个小空间$\{e_k\}\ 0 < k < ndof$。如果未为某个网格点设置`ndof`，则默认其值为 0。

每个网格点的偏移量通常由`PetscSectionSetUp()`自动设置。该函数会按照网格点的顺序，将各点的自由度依次排列。也可以通过设置排列来改变排列顺序，详见{any}`sec_petscsection_permutation`。

也可以通过`PetscSectionSetOffset()`手动设置每个网格点的偏移量，不过通常不需要这样做。

元组创建完成后，`PetscSection`即可使用。

### 基本设置示例

基本`PetscSection`的构造步骤如下：

1. 使用`PetscSectionSetChart()`指定点的范围（即 chart）。
2. 使用`PetscSectionSetDof()`指定每个点的自由度数量。未显式设置的值均为零。
3. 使用`PetscSectionSetUp()`完成`PetscSection`的设置。

## 多字段

在许多离散化中，需要区分网格上的不同类型的自由度。例如，单元点上的自由度可能表示压力，而顶点上的自由度可能表示速度或位移。`PetscSection`可以通过称为**字段**的结构表示这种区分。
**字段**的索引从`0`开始，在`[0, num_fields)`范围内连续编号。
要设置`PetscSection`的字段数，可调用`PetscSectionSetNumFields()`。

在内部，每个字段都存储在一个单独的`PetscSection`中。实际上，{any}`sec_petscsection_concept`中介绍的所有概念和函数，应用的都是索引为`0`的**默认字段**。各字段与“父”`PetscSection`共用同一个 chart。

### 设置多个字段

多字段`PetscSection`的设置过程与单字段的几乎相同。

构造这样的`PetscSection`的序列如下：

1. 使用`PetscSectionSetChart()`指定点的范围（即 chart）。所有字段共用同一个 chart。
2. 使用`PetscSectionSetNumFields()`指定字段数。
3. 使用`PetscSectionSetFieldDof()`设置每个字段在每个点上的自由度数量。未显式设置的值均为零。
4. 使用`PetscSectionSetDof()`设置每个点的**总**自由度数量。该值必须大于或等于该点通过`PetscSectionSetFieldDof()`设置的各字段自由度数量之和。未显式设置的值同样为零。
5. 使用`PetscSectionSetUp()`完成`PetscSection`的设置。

### 点优先或字段优先

一个具有单个字段、且已在`PetscSectionSetUp()`中设置偏移量的`PetscSection`，可视为定义了一个二维数组：外层维度按点索引，内层维度的长度可变，按该点的自由度索引：$v[\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= dof < \mathrm{ndof}]$ [^petscsection-footnote]。

对于包含多个字段的`PetscSection`，该数组扩展为三维，外层两个维度分别按网格点和字段索引。因此，可以选择先按点索引，还是先按字段索引；换言之，数组可以按点主序或字段主序排列。

点主序对应于$v[\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= field < \mathrm{num\_fields}][0 <= dof < \mathrm{ndof}]$。每个网格点的所有自由度连续存储，因此各字段的数据彼此**交错**。字段主序对应于$v[0 <= field < \mathrm{num\_fields}][\mathrm{pStart} <= point < \mathrm{pEnd}][0 <= dof < \mathrm{ndof}]$。每个字段的所有自由度连续存储，因此各点的数据彼此**交错**。

考虑一个包含2个字段和2个点（编号为0和1）的`PetscSection`。第0个字段在每个点上有`ndof=1`个自由度，第1个字段在每个点上有`ndof=2`个自由度。将每个数组元素记为$(p_i, f_i, d_i)$，其中$p_i$、$f_i$和$d_i$分别表示第$i$个点、第$i$个字段和第$i$个自由度。

按点主序排列时，结果为：

$$
[(p_0, f_0, d_0), (p_0, f_1, d_0), (p_0, f_1, d_1),\\ (p_1, f_0, d_0), (p_1, f_1, d_0), (p_1, f_1, d_1)]
$$

按字段主序排列时，结果为：

$$
[(p_0, f_0, d_0), (p_1, f_0, d_0),\\ (p_0, f_1, d_0), (p_0, f_1, d_1), (p_1, f_1, d_0), (p_1, f_1, d_1)]
$$

无论外层维度采用哪种排序，自由度始终连续存储。

使用`PetscSectionSetPointMajor()`设置排序方式：`PETSC_TRUE`表示点主序，`PETSC_FALSE`表示字段主序。

**注意：** 当前默认采用点主序，且`DMPlex`的许多操作只有在此排序方式下才能正常工作。字段主序主要用于兼容LibMesh等外部软件包。

## 处理数据

创建`PetscSection`后，可以使用`PetscSectionGetStorageSize()`确定该`PetscSection`可用于数组或`Vec`的存储空间大小。创建与`PetscSection`配套的新`Vec`时，常会用到此函数，例如：

```
PetscSectionGetStorageSize(s, &n);
VecSetSizes(localVec, n, PETSC_DETERMINE);
VecSetFromOptions(localVec);
```

关联数组中的内存位置由**偏移量**确定，可通过以下函数获取：

单场`PetscSection`：

```
PetscSectionGetOffset(PetscSection, PetscInt point, PetscInt &offset);
```

多场`PetscSection`：

```
PetscSectionGetFieldOffset(PetscSection, PetscInt point, PetscInt field, PetscInt &offset);
```

然后，通过`array[offset + d]`访问数组中的值，其中`d`是待访问的自由度，取值范围为`[0, ndof)`。

## 全局区段：约束与分布式数据

为了处理分布式数据和带约束的数据，我们使用一对`PetscSection`，分别称为`localSection`和`globalSection`。下面介绍它们各自的用途。

### 分布式数据

`PetscSection`也可用于分布式问题，其实现采用{any}`sec_localglobal`中介绍的局部/全局系统。为此，需要引入四个概念：`localSection`、`globalSection`、`pointSF`和`sectionSF`。

假设“全局”网格的网格点已划分到多个进程上，且部分网格点由多个进程共享（即各进程的划分存在重叠）。这些共享网格点就是许多 PDE 问题中所需的幽灵点（ghost points），也称为晕点（halo points）。对于每个共享网格点，指定一个进程作为其所有者。我们用一个`PetscSF`描述这种并行网格点布局，并称之为`pointSF`。`pointSF`描述各进程所拥有的网格点，以及每个共享网格点由哪个进程拥有。

接下来，为每个进程定义一个`PetscSection`，描述该进程的网格划分（包括共享网格点）与其上存储的数据之间的映射，并称之为`localSection`。`localSection`描述局部向量的布局。要生成`globalSection`，可调用`PetscSectionCreateGlobalSection()`，并将`localSection`和`pointSF`作为输入。对于不归本进程所有的点（幽灵点），全局区段返回的自由度数为$-(dof+1)$；对于此类点在所有者进程上的偏移量，传统上返回$-(off+1)$。偏移量是否采用这种表示方式由`PetscSectionCreateGlobalSection()`的一个参数控制。`globalSection`可用于创建全局向量，正如局部区段可用于创建局部向量一样。

为执行全局到局部及局部到全局的通信，我们定义`sectionSF`，即描述局部向量与全局向量之间映射关系的`PetscSF`。调用`PetscSFSetGraphSection()`即可生成它。使用`PetscSFBcastBegin()`可将数据从全局向量发送到局部向量；使用`PetscSFReduceBegin()`则可将数据从局部向量发送到全局向量。

如果使用`DM`，上述过程都会自动完成。可分别通过`DMGetLocalSection()`、`DMGetGlobalSection()`、`DMGetPointSF()`和`DMGetSectionSF()`获取`DM`中的`localSection`、`globalSection`、`pointSF`和`sectionSF`。此外，如{any}`sec_localglobal`所述，可通过`DMGlobalToLocal()`和`DMLocalToGlobal()`执行全局向量与局部向量之间的双向通信。注意，并非所有`DM`类型都采用这一系统，例如`DMDA`（见{any}`sec_struct`）。

### 受约束数据

除了描述并行数据，`localSection`/`globalSection`这一对区段还可用于描述*受约束自由度*。这些约束通常表示本质（Dirichlet）边界条件或代数约束。受约束自由度具有给定的固定值，因此在有限元或有限体积组装、以及应用有限差分模板时会保留在局部向量中；但它们通常不属于代数求解中的未知量，因而不会出现在全局向量中。

应在`localSection`中指定约束。使用`PetscSectionSetConstraintDof()`设置给定点上受约束自由度的数量，并使用`PetscSectionSetConstraintIndices()`指定该点上哪些自由度受约束。必须先完成这些设置，再调用`PetscSectionCreateGlobalSection()`创建`globalSection`。

也可以在`localSection`中设置约束，同时生成包含这些约束的`globalSection`。例如，在对解进行后处理、需要访问全部数据时，这种做法就很有用（参见`DMGetOutputDM()`）。详情请参见`PetscSectionCreateGlobalSection()`。

(sec_petscsection_permutation)=

## 置换：改变数组数据的排列顺序

默认情况下，调用`PetscSectionSetUp()`时，关联数组中的数据按网格点的顺序排列。例如，与网格点0关联的自由度紧接在与网格点1关联的自由度之前，而网格点1的自由度又紧接在网格点2的自由度之前，依此类推。

数组中数据的排列顺序可能不同于 section 所定义的网格点顺序。例如，可以让区域边界上的网格点排在区域内部的网格点之前。

实现这一点有两种方法：改变网格点本身的索引，或告知 section 数组采用了不同的排列顺序。两种方法都使用 `IS` 定义置换。

要改变网格点的索引，请调用`PetscSectionPermute()`生成具有所需网格点置换的新`PetscSection`。

若仅改变数组布局而不改变网格点索引，请调用`PetscSectionSetPermutation()`。这必须在`PetscSectionSetUp()`之前调用，并且只会影响每个网格点偏移量的计算。

% TODO: 添加示例以演示两种置换方法之间的区别

## DMPlex 特有功能：从数组中获取数据

普通的 `PetscSection`（即前文介绍的形式）对底层数据的描述较为简单：它既不描述附着于单个网格点的 DoF 如何排列，也不描述不同网格点之间的关联关系。`PetscSection` 可以通过**闭包**、**对称性**和**闭包置换**来存储和利用这些额外信息。这些功能目前主要用于 `DMPlex` 及其他非结构化网格描述。相关内容将在 {any}`ch_unstructured` 中介绍。

```{rubric} 脚注
```

[^petscsection-footnote]: `PetscSection` 可以看作是 `PetscLayout` 的推广，正如纤维丛是线性代数中常用欧几里得基的推广。对于 `PetscLayout`，我们为空间中的每个点关联一个单位向量（$e_i$），并将这些点分配给不同进程。相比之下，`PetscSection` 为每个网格点关联多个单位向量（每个 DoF 一个），并使用 `PetscSF` 定义分布，将网格点分配给不同进程。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
