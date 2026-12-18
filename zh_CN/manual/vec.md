(ch_vectors)=

# 向量与并行数据

向量（由`Vec`表示）用于存储离散PDE解、线性方程组的右端项等。用户可以直接使用基本低级接口创建和操作向量中的条目，也可以使用PETSc `DM`对象将向量上的操作与他们所处理的离散化和网格类型连接起来。这些高级接口处理了与向量交互的大部分细节，因此在大多数情况下更受青睐。本章组织如下：

- {any}`sec_veccreate`

  - 用户管理
  - {any}`sec_struct`
  - {any}`sec_stag`
  - {any}`sec_unstruct`
  - {any}`sec_network`

- 设置向量值

  - 用于通用向量
  - {any}`sec_struct_set`
  - {any}`sec_stag_set`
  - {any}`sec_unstruct_set`
  - {any}`sec_network_set`

- {any}`sec_vecbasic`

- {any}`sec_localglobal`

- {any}`sec_scatter`

  - {any}`sec_islocaltoglobalmap`
  - {any}`sec_vecghost`

- {any}`sec_ao`

(sec_veccreate)=

## 创建向量

PETSc提供了多种创建向量的方法。最基本的方法由用户负责管理向量条目的并行分布，以及基于`DM`的各种高级方法，用于结构化网格、交错网格、非结构化网格、网络和粒子等问题类别。

创建局部大小为`m`、全局大小为`M`的向量的最基本方法是使用

```
VecCreate(MPI_Comm comm, Vec *v);
VecSetSizes(Vec v, PetscInt m, PetscInt M);
VecSetFromOptions(Vec v);
```

它会在`comm`中的所有进程上自动生成适当的向量类型（串行或并行）。选项`-vec_type type`可以与
`VecSetFromOptions()`结合使用以指定使用特定类型的向量。例如，对于NVIDIA GPU CUDA，使用`cuda`。
基于GPU的向量允许在CPU或GPU上设置值，但在GPU上进行计算。

我们强调，`comm`中的所有进程*必须*调用向量创建例程，因为这些例程在通信器中的所有进程上是集合式的。如果您不熟悉MPI通信器，请参阅{any}`sec_writing`中的讨论。此外，如果使用一系列创建例程，则通信器中的每个进程必须以相同顺序调用它们。

可以代替调用 `VecSetFromOptions()`，或在调用它之前调用

```
VecSetType(Vec v, VecType type);
```

并指定类型，例如`VECCUDA`、`VECHIP`或`VECKOKKOS`。

可以使用便捷例程创建条目存储在GPU上的向量，

```
VecCreateMPICUDA(MPI_Comm comm, PetscInt m, PetscInt M, Vec *x);
```

几乎所有向量类型都有便捷创建例程；我们建议使用更冗长的形式，因为它允许在运行时选择CPU或GPU模拟。

对于涉及多维结构化网格、非结构化网格、网络等的并行应用，用户显式管理所需的向量局部和全局大小很繁琐。因此，PETSc提供了两个强大的抽象对象（较低层）`PetscSection`（见{any}`ch_petscsection`）以及（较高层）`DM`（见{any}`ch_dmbase`），以帮助管理此类应用所需的向量和矩阵。使用`DM`，可以轻松创建并行向量，通过

```
DMCreateGlobalVector(DM dm, Vec *v)
```

`DM` 对象，参见 {any}`sec_struct`、{any}`sec_stag` 和 {any}`ch_unstructured`，以获取关于 `DM` 在结构网格、交错结构网格和非结构网格方面的更多细节，负责高效地创建大小正确的并行向量。通过调用，可以控制 `DM` 创建的向量类型

```
DMSetVecType(DM dm, VecType vt)
```

或通过调用`DMSetFromOptions(DM dm)`并使用选项`-dm_vec_type (standard|cuda|kokkos|hip)`。

可以从 `Mat` 使用 `MatCreateVecs()` 创建大小合适的向量。也可以使用
`KSPCreateVecs()`.

无论PETSc向量如何创建，在调用诸如`VecSet()`、`VecSetRandom()`等例程之前，其所有条目最初均为零，
`VecSetValues()`或类似例程被调用以更改条目。因此，调用`VecZeroEntries()`是浪费且不必要的
对新创建的`Vec`执行此操作。

(sec_struct)=

### DMDA - 为结构化网格创建向量

每种`DM`类型适用于一类问题。其中第一种`DMDA`旨在用于*逻辑结构化的矩形网格*，当某些局部计算发生之前需要非局部数据的通信时。`DMDA`仅设计用于数据可视为存储在标准多维数组中的情况；因此，`DMDA`*不*适用于并行化交错数组/网格、`DMSTAG` -- {any}`ch_stag`或非结构化网格问题、`DMPLEX` -- {any}`ch_unstructured`等。

例如，在并行求解PDE时遇到的一个典型情况是，为了计算局部函数`f(x)`，每个进程需要向量`x`的局部部分以及其幽灵点（由相邻进程拥有的向量边界部分）。图{any}`fig_ghosts`说明了二维结构化并行网格第七个进程的幽灵点。每个框代表一个进程；第七个进程的并行数组局部部分的幽灵点以灰色显示。

:::{figure} /images/manual/ghost.*
:alt: Ghost Points for Two Stencil Types on the Seventh Process
:name: fig_ghosts

第七个进程上两种模板类型的幽灵点
:::

`DMDA`对象包含并行数据布局信息和通信信息，用于创建具有适当布局的向量和矩阵。

使用便捷例程创建一个二维`DMDA`

```
DMDACreate2d(MPI_Comm comm, DMBoundaryType xperiod, DMBoundaryType yperiod, DMDAStencilType st, PetscInt M, PetscInt N, PetscInt m, PetscInt n, PetscInt dof, PetscInt s, PetscInt *lx, PetscInt *ly, DM *da);
```

参数 `M` 和 `N` 表示每个方向上的全局网格点数，而 `m` 和 `n` 表示每个方向上的进程划分；`m*n` 必须等于 MPI 通信器中的进程数，`comm`。可以不用指定进程布局，而使用 `PETSC_DECIDE` 作为 `m` 和 `n`，以便 PETSc 选择划分。数组的周期性类型由 `xperiod` 和 `yperiod` 指定，其可以是
`DM_BOUNDARY_NONE`（无周期性），`DM_BOUNDARY_PERIODIC`
（在该方向上周期性），`DM_BOUNDARY_TWIST`（在该方向上周期性，
方向，但按逆序标识），`DM_BOUNDARY_GHOSTED`，或 `DM_BOUNDARY_MIRROR`。参数 `dof` 表示每个数组点处的自由度数量，而 `s` 是模板宽度
（即幽灵点区域的宽度）。可选数组 `lx`
和 `ly` 可以包含每个单元沿 x 轴和 y 轴的节点数，即 `lx` 的维度是 `m`，并且
`ly` 的维度是 `n`；或者，可以传入 `NULL`。

可以创建两种类型的 `DMDA` 通信数据结构，由 `st` 指定。仅在坐标方向上向外辐射的星型模板由
`DMDA_STENCIL_STAR` 表示，而盒型模板由
`DMDA_STENCIL_BOX` 指定。例如，对于二维情况，
宽度为 1 的 `DMDA_STENCIL_STAR` 对应于标准 5 点
模板，而宽度为 1 的 `DMDA_STENCIL_BOX` 表示标准 9 点模板。在两种情况下，幽灵点相同，唯一区别在于星型模板会忽略某些幽灵点，从而显著减少发送的消息数量。注意 `DMDA_STENCIL_STAR` 模板可以在二维和三维中节省进程间通信。

这些 `DMDA` 模板与可能选择用于离散化的特定有限差分模板没有直接关系；它们只确保正确的值就位，以便应用用户定义的有限差分模板（或任何其他离散化技术）。

在一维和三维中创建 `DMDA` 的命令类似：

```
DMDACreate1d(MPI_Comm comm, DMBoundaryType xperiod, PetscInt M, PetscInt w, PetscInt s, PetscInt *lc, DM *inra);
```

```
DMDACreate3d(MPI_Comm comm, DMBoundaryType xperiod, DMBoundaryType yperiod, DMBoundaryType zperiod, DMDAStencilType stencil_type, PetscInt M, PetscInt N, PetscInt P, PetscInt m, PetscInt n, PetscInt p, PetscInt w, PetscInt s, PetscInt *lx, PetscInt *ly, PetscInt *lz, DM *inra);
```

创建 `DM` 的例程是集合性的，因此通信器 `comm` 中的所有进程必须按相同顺序调用相同的创建例程。

可以创建 `DM`，并设置其类型，使用

```
DMCreate(comm,&dm);
DMSetType(dm,"Typename");  // for example, "DMDA"
```

然后可以执行 `DMType` 特定操作以提供信息，从中获得
`DM` 的具体内容将被提供。例如，

```
DMSetDimension(dm, 1);
DMDASetSizes(dm, M, 1, 1));
DMDASetDof(dm, 1));
DMSetUp(dm);
```

我们现在非常简要地介绍另外几个 `DMType`。

(sec_stag)=

### DMSTAG - 为交错网格创建向量

对于具有交错数据（位于单元、面、边和/或顶点上）的结构化网格，可以使用 `DMSTAG` 对象。它的行为很像 `DMDA`。请参见 {any}`ch_stag` 以了解使用 `DMSTAG` 创建向量的讨论。

(sec_unstruct)=

### DMPLEX - 为非结构化网格创建向量

请参见 {any}`ch_unstructured` 以了解使用 `DMPLEX` 创建向量的讨论。

(sec_network)=

### DMNETWORK - 为网络创建向量

请参见 {any}`ch_network` 以了解使用 `DMNETWORK` 创建向量的讨论。

## 常用向量函数和操作

可以使用以下命令检查（打印）向量

```
VecView(Vec x, PetscViewer v);
```

要将向量打印到屏幕，可以使用查看器
`PETSC_VIEWER_STDOUT_WORLD`，它确保并行向量
正确打印到 `stdout`。要在 X 窗口中显示向量，可以使用默认的 X 窗口查看器 `PETSC_VIEWER_DRAW_WORLD`，或者使用例程 `PetscViewerDrawOpen()` 创建查看器。各种查看器在 {any}`sec_viewers` 中进一步讨论。

要创建与现有向量具有相同格式和并行布局的新向量，请使用

```
VecDuplicate(Vec old, Vec *new);
```

要创建与现有向量格式相同的几个新向量，请使用

```
VecDuplicateVecs(Vec old, PetscInt n, Vec **new);
```

此例程创建指向向量的指针数组。这两个例程很有用，因为它们允许编写不依赖于所使用向量特定格式的库代码。相反，子例程可以根据指定的现有向量自动创建工作向量。

当不再需要向量时，应使用以下命令销毁它

```
VecDestroy(Vec *x);
```

要销毁向量数组，请使用以下命令

```
VecDestroyVecs(PetscInt n,Vec **vecs);
```

也可以创建使用用户提供的数组而不是由 PETSc 内部分配数组空间的向量。此类向量可以使用如下例程创建

```
VecCreateSeqWithArray(PETSC_COMM_SELF, PetscInt bs, PetscInt n, PetscScalar *array, Vec *V);
```

```
VecCreateMPIWithArray(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt N, PetscScalar *array, Vec *V);
```

```
VecCreateMPICUDAWithArray(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt N, PetscScalar *array, Vec *V);
```

对于 GPU 向量，`array` 指针应为 GPU 内存位置。

注意，这里必须提供值 `n`；它不能是
`PETSC_DECIDE`，并且用户负责提供足够空间
在数组中；`n*sizeof(PetscScalar)`。

## 组装（将值放入）向量

可以使用以下方式为向量的所有分量赋予单个值

```
VecSet(Vec x, PetscScalar value);
```

为单个向量分量赋值更为复杂，以便能够编写高效的并行代码。在 CPU 上为一组分量赋值是一个两步过程：首先调用

```
VecSetValues(Vec x, PetscInt n, PetscInt *indices, PetscScalar *values, INSERT_VALUES);
```

任意次数，在任何或所有进程上。参数 `n` 给出此次插入中设置的分量数量。整数数组 `indices` 包含*全局分量索引*，并且
`values` 是要插入到那些全局分量索引位置的值数组。任何进程都可以设置
任意向量分量；PETSc 确保它们自动存储到正确位置。一旦所有值都已用 `VecSetValues()` 插入，就必须调用

```
VecAssemblyBegin(Vec x);
```

随后调用

```
VecAssemblyEnd(Vec x);
```

以执行非本地分量所需的任何消息传递。为了允许通信和计算重叠，用户代码可以在这两个调用之间执行任意一系列其他操作，此时消息正在传输中。

`VecSetValues()` 的使用示例可在
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex2.c.html">src/vec/vec/tutorials/ex2.c</a>
或 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex2f.F90.html">src/vec/vec/tutorials/exf.F90</a> 中找到。

与其在向量中插入元素，可能更希望添加值。此过程也通过命令完成

```
VecSetValues(Vec x, PetscInt n, PetscInt *indices, PetscScalar *values, ADD_VALUES);
```

同样，必须调用组装例程 `VecAssemblyBegin()` 和
`VecAssemblyEnd()`，在所有值都已添加之后。注意
对 `VecSetValues()` 的添加和插入调用*不能*混用。相反，必须分阶段添加和插入向量元素，并在其间调用组装例程。这种分阶段组装过程克服了如果两个不同进程为同一位置生成值（一个进程添加而另一个进程插入其值）时会出现的不确定性行为。（在这种情况下，添加和插入操作可以以任意顺序执行，从而导致该特定位置的值不同。由于 PETSc 不允许同时使用 `INSERT_VALUES` 和
`ADD_VALUES`，这种不确定性行为不会在 PETSc 中发生。）

可以调用 `VecGetValues()` 从向量中提取本地值（但不能提取进程外值）。

对于用 `DMCreateGlobalVector()` 获得的向量，可以使用 `VecSetValuesLocal()` 将值设置到全局向量中，但使用向量条目的本地（带幽灵）向量索引。另请参见 {any}`sec_islocaltoglobalmap`，它允许在不使用 `DM` 时提供任意本地到全局映射。

也可以直接与存储向量值的数组交互。例程 `VecGetArray()` 返回指向进程本地元素的指针：

```
VecGetArray(Vec v, PetscScalar **array);
```

当不再需要访问该数组时，用户应调用

```
VecRestoreArray(Vec v, PetscScalar **array);
```

对于可能还在 GPU 内存中拥有数组数据的向量，例如 `VECCUDA`，此调用会确保 CPU 数组具有最新的数组值，如有需要则从 GPU 内存复制数据。

如果不需要修改这些值，则应使用例程

```
VecGetArrayRead(Vec v, const PetscScalar **array);
VecRestoreArrayRead(Vec v, const PetscScalar **array);
```

代替。

:::{admonition} 清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex1.c.html">SNES 教程 src/snes/tutorials/ex1.c</a>
```{literalinclude} /../src/snes/tutorials/ex1.c
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:name: snesex1
:start-at: PetscErrorCode FormFunction1(SNES snes, Vec x, Vec f, PetscCtx ctx)
```
:::

`VecGetArray()` 和 `VecRestoreArray()` 的 Fortran 接口存在细微差异，如 {any}`sec_fortranarrays` 中所述。对于具有连续存储的标准 CPU 向量，这些例程提供无需复制的直接访问。对于 GPU 向量，主机访问可能需要传输和同步。有关流排序和主机访问的当前限制，请参见 {any}`ch_device`。

对于 GPU 向量，可以如上所述访问 CPU 上的值，也可以调用例如

```
VecCUDAGetArray(Vec v, PetscScalar **array);
```

:::{admonition} 清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex47cu.cu.html">SNES 教程 src/snes/tutorials/ex47cu.cu</a>
```{literalinclude} /../src/snes/tutorials/ex47cu.cu
:end-at: '}'
:name: snesex47
:start-at: PetscCall(VecCUDAGetArrayRead(xlocal, &xarray));
```
:::

或

```
VecGetArrayAndMemType(Vec v, PetscScalar **array, PetscMemType *mtype);
```

在第一种情况下返回 GPU 内存地址，在第二种情况下根据向量类型返回 CPU 或 GPU 内存地址。然后可以启动访问向量内存的 GPU 内核函数。将获取器与其对应的恢复例程配对，并遵守 {any}`ch_device` 中的排序要求。
`VecSetValues()` 仍可用于 GPU 向量，但会在 CPU 上插入值。
要在 GPU 上填充向量，请使用写入设备数组的内核，或
使用支持该功能的向量类型调用 `VecSetPreallocationCOO()` 和 `VecSetValuesCOO()`。

将向量条目视为 Kokkos 视图也可能很方便。首先创建 Kokkos 向量，然后调用

```
VecGetKokkosView(Vec v, Kokkos::View<const PetscScalar*, MemorySpace> *kv)
```

来设置或访问向量条目。

当然，要向向量提供正确的值，必须知道向量的哪些部分由每个 MPI 进程拥有。对于并行向量，无论是基于 CPU 还是 GPU，都可以使用例程确定进程的本地范围

```
VecGetOwnershipRange(Vec vec, PetscInt *start, PetscInt *end);
```

参数 `start` 表示本地进程拥有的第一个分量，而 `end` 指定本地进程拥有的最后一个分量*加一*。例如，此命令在组装并行向量时很有用。

如果 `Vec` 是通过 `DMCreateGlobalVector()` 从 `DM` 获得的，则其索引范围由具体的 `DM` 决定。如果直接创建 `Vec`，则由传给 `VecSetSizes()` 或 `VecCreateMPI()` 的局部大小决定。若局部大小指定为 `PETSC_DECIDE`，向量会使用 `PetscSplitOwnership()` 确定默认范围。对于某些 `DM`（如 `DMDA`），最好使用该 `DM` 专用的例程（如 `DMDAGetGhostCorners()`）确定向量的局部取值范围。

极少数情况下，所有 MPI 进程都需要知道所有范围值，这些值可通过以下方式获得

```
VecGetOwnershipRanges(Vec vec, PetscInt range[]);
```

本地存储的元素数量可通过以下方式访问

```
VecGetLocalSize(Vec v, PetscInt *size);
```

全局向量长度可通过以下方式确定

```
VecGetSize(Vec v, PetscInt *size);
```

(sec_struct_set)=

### DMDA - 设置向量值

PETSc 提供了一种简便方法，可将值设置到 `DMDA` 向量中，并使用自然的网格索引访问它们。这通过以下例程完成

```
DMDAVecGetArray(DM dm, Vec l, void *array);
... use the array indexing it with 1, 2, or 3 dimensions ...
... depending on the dimension of the DMDA ...
DMDAVecRestoreArray(DM dm, Vec l, void *array);
DMDAVecGetArrayRead(DM dm, Vec l, void *array);
... use the array indexing it with 1, 2, or 3 dimensions ...
... depending on the dimension of the DMDA ...
DMDAVecRestoreArrayRead(DM dm, Vec l, void *array);
```

其中 `array` 是一个多维 C 数组，其维数与 `da` 相同，并且

```
DMDAVecGetArrayDOF(DM dm, Vec l, void *array);
... use the array indexing it with 2, 3, or 4 dimensions ...
... depending on the dimension of the DMDA ...
DMDAVecRestoreArrayDOF(DM dm, Vec l, void *array);
DMDAVecGetArrayDOFRead(DM dm, Vec l, void *array);
... use the array indexing it with 2, 3, or 4 dimensions ...
... depending on the dimension of the DMDA ...
DMDAVecRestoreArrayDOFRead(DM dm, Vec l, void *array);
```

其中 `array` 是一个多维 C 数组，其维数比
`da`。向量 `l` 可以是全局向量或局部
向量。`array` 使用整个网格上的通常 *全局* 索引进行访问，但用户*只能*引用该数组的局部和幽灵条目，因为所有其他条目均未定义。例如，对于二维标量问题，可以使用

```
PetscScalar **f, **u;
...
DMDAVecGetArrayRead(DM dm, Vec local, &u);
DMDAVecGetArray(DM dm, Vec global, &f);
...
  f[i][j] = u[i][j] - ...
...
DMDAVecRestoreArrayRead(DM dm, Vec local, &u);
DMDAVecRestoreArray(DM dm, Vec global, &f);
```

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex3.c.html">SNES 教程 src/snes/tutorials/ex3.c</a>
```{literalinclude} /../src/snes/tutorials/ex3.c
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:name: snesex3
:start-at: PetscErrorCode FormFunction(SNES snes, Vec x, Vec f, PetscCtx ctx)
```
:::

对于多分量 PDE，推荐的方法是声明一个
`struct`，表示网格每个节点处定义的场，
e.g.

```
typedef struct {
  PetscScalar u, v, omega, temperature;
} Node;
```

并使用以下内容编写残差计算

```
Node **f, **u;
DMDAVecGetArray(DM dm, Vec local, &u);
DMDAVecGetArray(DM dm, Vec global, &f);
 ...
    f[i][j].omega = ...
 ...
DMDAVecRestoreArray(DM dm, Vec local, &u);
DMDAVecRestoreArray(DM dm, Vec global, &f);
```

还提供了 `DMDAVecGetArray` 例程，用于通过 CUDA、HIP 和 Kokkos 进行 GPU 访问。例如，

```
DMDAVecGetKokkosOffsetView(DM dm, Vec vec, Kokkos::View<const PetscScalar*XX*, MemorySpace> *ov)
```

其中 `*XX*` 可包含任意数量的 `*`。这允许编写非常自然的 Kokkos 多维并行 for 内核，这些内核作用于 `DMDA` 向量的局部部分。

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex3k.kokkos.cxx.html">SNES 教程 src/snes/tutorials/ex3k.kokkos.cxx</a>
:name: snes-ex3-kokkos

```{literalinclude} /../src/snes/tutorials/ex3k.kokkos.cxx
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:start-at: PetscErrorCode KokkosFunction(SNES snes, Vec x, Vec r, PetscCtx ctx)
```
:::

从 `DMDA` 获得的向量局部部分的左下角的全局索引以及局部数组大小，可通过以下命令获得

```
DMDAGetCorners(DM dm, PetscInt *x, PetscInt *y, PetscInt *z, PetscInt *m, PetscInt *n, PetscInt *p);
DMDAGetGhostCorners(DM dm, PetscInt *x, PetscInt *y, PetscInt *z, PetscInt *m, PetscInt *n, PetscInt *p);
```

然后，这些值可用作局部函数计算的循环边界，如上述函数示例所示。

第一个版本不包括幽灵点，而第二个版本包括它们。例程 `DMDAGetGhostCorners()` 处理这样一个事实：沿问题域边界的子数组仅在其内部边缘上具有幽灵点，而在其边界边缘上没有。

当使用任一类型的模板时，`DMDA_STENCIL_STAR` 或
`DMDA_STENCIL_BOX`，局部向量（带有幽灵点）
表示矩形数组，包括额外的角元素，在
`DMDA_STENCIL_STAR` 情况下。这种配置提供了简单访问
通过采用二维（或三维）索引访问元素。两种情况之间的唯一区别在于，当使用 `DMDA_STENCIL_STAR` 时，额外的角分量*不会*在各进程之间散布，因此包含未定义值，这些值*不应*被使用。

(sec_stag_set)=

### DMSTAG - 设置向量值

对于具有交错数据（位于单元、面、边和/或顶点上）的结构化网格，可使用 `DMStag` 对象。它的行为类似于 `DMDA`；更多信息请参见 `DMSTAG` 手册页。

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/stag/tutorials/ex6.c.html">SNES 教程 src/dm/impls/stag/tutorials/ex6.c</a>
```{literalinclude} /../src/dm/impls/stag/tutorials/ex6.c
:end-at: /* Update x-velocity */
:name: stagex6
:start-at: static PetscErrorCode UpdateVelocity_2d(const Ctx *ctx, Vec velocity, Vec
:  stress, Vec buoyancy)
```
:::

(sec_unstruct_set)=

### DMPLEX - 设置向量值

请参见 {any}`ch_unstructured`，了解有关使用 `DMPLEX` 设置向量值的讨论。

(sec_network_set)=

### DMNETWORK - 设置向量值

请参见 {any}`ch_network`，了解有关使用 `DMNETWORK` 设置向量值的讨论。

(sec_vecbasic)=

## 基本向量操作

% 应通过使用例如 cloud_sptheme.ext.table_styling 以及以下行来使表格更具吸引力 % :column-alignment: left left % :widths: 72 28

:::{container}
:name: fig_vectorops

```{list-table} PETSc 向量操作
:header-rows: 1

* - 函数名
  - 操作
* - `VecAXPY(Vec y, PetscScalar a, Vec x);`
  - $y = y + a*x$
* - `VecAYPX(Vec y, PetscScalar a, Vec x);`
  - $y = x + a*y$
* - `VecWAXPY(Vec w, PetscScalar a, Vec x, Vec y);`
  - $w = a*x + y$
* - `VecAXPBY(Vec y, PetscScalar a, PetscScalar b, Vec x);`
  - $y = a*x + b*y$
* - `VecAXPBYPCZ(Vec z, PetscScalar a, PetscScalar b, PetscScalar c, Vec x, Vec y);`
  - $z = a*x + b*y + c*z$
* - `VecScale(Vec x, PetscScalar a);`
  - $x = a*x$
* - `VecDot(Vec x, Vec y, PetscScalar *r);`
  - $r = \bar{x}^T*y$
* - `VecTDot(Vec x, Vec y, PetscScalar *r);`
  - $r = x'*y$
* - `VecNorm(Vec x, NormType type, PetscReal *r);`
  - $r = \|x\|_{type}$
* - `VecSum(Vec x, PetscScalar *r);`
  - $r = \sum x_{i}$
* - `VecCopy(Vec x, Vec y);`
  - $y = x$
* - `VecSwap(Vec x, Vec y);`
  - $y = x$ 而 $x = y$
* - `VecPointwiseMult(Vec w, Vec x, Vec y);`
  - $w_{i} = x_{i}*y_{i}$
* - `VecPointwiseDivide(Vec w, Vec x, Vec y);`
  - $w_{i} = x_{i}/y_{i}$
* - `VecMDot(Vec x, PetscInt n, Vec y[], PetscScalar *r);`
  - $r[i] = \bar{x}^T*y[i]$
* - `VecMTDot(Vec x, PetscInt n, Vec y[], PetscScalar *r);`
  - $r[i] = x^T*y[i]$
* - `VecMAXPY(Vec y, PetscInt n, PetscScalar *a, Vec x[]);`
  - $y = y + \sum_i a_{i}*x[i]$
* - `VecMax(Vec x, PetscInt *idx, PetscReal *r);`
  - $r = \max x_{i}$
* - `VecMin(Vec x, PetscInt *idx, PetscReal *r);`
  - $r = \min x_{i}$
* - `VecAbs(Vec x);`
  - $x_i = |x_{i}|$
* - `VecReciprocal(Vec x);`
  - $x_i = 1/x_{i}$
* - `VecShift(Vec x, PetscScalar s);`
  - $x_i = s + x_{i}$
* - `VecSet(Vec x, PetscScalar alpha);`
  - $x_i = \alpha$
```
:::

如表中所列，我们选择了某些基本向量操作以在 PETSc 向量库中提供支持。选择这些操作是因为它们经常出现在应用程序代码中。`NormType` 是 `VecNorm()` 的参数，并且是 `NORM_1` 之一，
`NORM_2` 或 `NORM_INFINITY`。1-范数是 $\sum_i |x_{i}|$，
2-范数是 $( \sum_{i} x_{i}^{2})^{1/2}$，无穷范数是 $\max_{i} |x_{i}|$。

除了 `VecDot()`、`VecMDot()` 和 `VecNorm()` 之外，PETSc 还提供了此功能的分离阶段版本，允许若干独立的内积和/或范数共享同一次通信（从而提高并行效率）。例如，可能有如下代码：

```
VecDot(Vec x, Vec y, PetscScalar *dot);
VecMDot(Vec x, PetscInt nv, Vec y[], PetscScalar *dot);
VecNorm(Vec x, NormType NORM_2, PetscReal *norm2);
VecNorm(Vec x, NormType NORM_1, PetscReal *norm1);
```

这段代码可以正常工作，但它执行了四次独立的并行通信操作。相反，可以编写

```
VecDotBegin(Vec x, Vec y, PetscScalar *dot);
VecMDotBegin(Vec x, PetscInt nv, Vec y[], PetscScalar *dot);
VecNormBegin(Vec x, NormType NORM_2, PetscReal *norm2);
VecNormBegin(Vec x, NormType NORM_1, PetscReal *norm1);
VecDotEnd(Vec x, Vec y, PetscScalar *dot);
VecMDotEnd(Vec x,  PetscInt nv, Vec y[], PetscScalar *dot);
VecNormEnd(Vec x, NormType NORM_2, PetscReal *norm2);
VecNormEnd(Vec x, NormType NORM_1, PetscReal *norm1);
```

使用这段代码，通信会延迟到第一次调用
`VecxxxEnd()`，此时使用单次 MPI 归约来通信
所有值。要求对
`VecxxxEnd()` 的调用按照与对
`VecxxxBegin()` 的调用相同的顺序执行；然而，如果错误地以
错误的顺序进行调用，PETSc 将生成错误并告知您这一点。还有额外的例程 `VecTDotBegin()` 和 `VecTDotEnd()`，
`VecMTDotBegin()`, `VecMTDotEnd()`.

对于 GPU 向量（如 CUDA），数值计算默认将在 GPU 上运行。任何标量输出（例如 `VecDot()` 的结果）都放置在 CPU 内存中。

(sec_localglobal)=

## 局部/全局向量及向量间通信

许多PDE问题需要在每个MPI进程中具有幽灵（或晕）值，甚至需要更一般的向量值并行通信。这些值是在该MPI进程上执行函数求值所需的。所需幽灵值的精确结构取决于所用网格的类型。`DM` 为通信所需值提供了统一的API。我们针对 `DMDA` 详细介绍这一概念。

每个 `DM` 对象定义两个向量的布局：一个分布式全局向量和一个包含适当幽灵点空间的局部向量。`DM` 对象提供有关这些向量的大小和布局的信息。用户可以使用例程创建使用 `DM` 布局信息的向量对象

```
DMCreateGlobalVector(DM dm, Vec *g);
DMCreateLocalVector(DM dm, Vec *l);
```

这些向量通常将作为局部和全局PDE解等的构建块。如果代码中需要具有此类布局信息的额外向量，则可以通过复制获得
`l` 或 `g`，通过 `VecDuplicate()` 或 `VecDuplicateVecs()`。

我们强调，`DM` 提供在进程之间通信幽灵值信息所需的信息。在大多数情况下，多个不同向量可以共享相同的通信信息（或者换句话说，可以共享给定的 `DM`）。`DM` 对象的设计使这变得容易，因为每个 `DM` 操作可以作用于适当大小的向量，这些向量可通过以下方式获得
`DMCreateLocalVector()` 和 `DMCreateGlobalVector()`，或由以下方式产生
由 `VecDuplicate()` 产生。

在许多应用的某些阶段，需要处理向量中包含幽灵点的局部部分。这可以通过使用两阶段命令将全局向量散射到其局部部分来完成

```
DMGlobalToLocalBegin(DM dm, Vec g, InsertMode iora, Vec l);
DMGlobalToLocalEnd(DM dm, Vec g, InsertMode iora, Vec l);
```

这允许通信与计算重叠。由于分别由 `g` 和 `l` 给出的全局向量和局部向量必须与 `DM`、`da` 兼容，它们应由 `DMCreateGlobalVector()` 和 `DMCreateLocalVector()` 生成
（或是通过 `VecDuplicate()` 获得的此类向量的副本）。该
`InsertMode` 可以是 `ADD_VALUES` 或 `INSERT_VALUES` 以及其他可能值。

可以使用以下命令将局部向量散射到分布式全局向量中

```
DMLocalToGlobal(DM dm, Vec l, InsertMode mode, Vec g);
```

或以下命令

```
DMLocalToGlobalBegin(DM dm, Vec l, InsertMode mode, Vec g);
/* (Computation to overlap with communication) */
DMLocalToGlobalEnd(DM dm, Vec l, InsertMode mode, Vec g);
```

通常这与 `InsertMode` 为 `ADD_VALUES` 一起使用，因为如果希望将值插入全局向量，应直接访问全局向量并放入值。

第三种类型的 `DM` 散射是从局部向量
（包括包含无关值的幽灵点）到局部
具有正确幽灵点值的向量。此散射可通过以下命令完成

```
DMLocalToLocalBegin(DM dm, Vec l1, InsertMode iora, Vec l2);
DMLocalToLocalEnd(DM dm, Vec l1, InsertMode iora, Vec l2);
```

由于两个局部向量 `l1` 和 `l2` 都必须与 `da` 兼容，它们应由以下方式生成
`DMCreateLocalVector()`（或是通过以下方式获得的此类向量的副本
`VecDuplicate()`）。`InsertMode` 可以是 `ADD_VALUES` 或
`INSERT_VALUES`.

在大多数应用中，局部带幽灵向量仅在用户“函数求值”期间临时需要。PETSc 提供了一种简单、轻量级的
（几乎不需要 CPU 时间）方法来临时获得这些工作向量，并
在不再需要时返回它们。这通过以下例程完成

```
DMGetLocalVector(DM dm, Vec *l);
... use the local vector l ...
DMRestoreLocalVector(DM dm, Vec *l);
```

(sec_scatter)=

## 底层向量通信

大多数能够使用 `DM` 的 PETSc 用户将不需要使用本节其余部分讨论的底层例程，而应跳到 {any}`ch_matrices`。

为了便于创建通用的向量散射和收集（例如用于为当前不存在 `DM` 的问题更新幽灵点），PETSc 通过 `IS` 类采用了 *索引集* 的概念。索引集是整数索引集合的推广，用于定义向量和矩阵上的散射、收集及类似操作。实现 `DMGlobalToLocal` 通信的许多底层代码都建立在下面讨论的基础设施之上。

以下命令基于整数列表创建索引集：

```
ISCreateGeneral(MPI_Comm comm, PetscInt n, PetscInt *indices, PetscCopyMode mode, IS *is);
```

当 `mode` 为 `PETSC_COPY_VALUES` 时，此例程复制传递给它的 `n` 个索引，这些索引由整数数组 `indices` 传入。因此，用户应确保在不再需要整数数组 `indices` 时释放它，也许直接在调用 `ISCreateGeneral()` 之后。通信器 `comm` 应包含所有使用 `IS` 的进程。

另一个标准索引集由起始点（`first`）和步长（`step`）定义，并可使用以下命令创建

```
ISCreateStride(MPI_Comm comm, PetscInt n, PetscInt first, PetscInt step, IS *is);
```

`n`、`first` 和 `step` 的含义对应于 MATLAB 表示法
`first:step:first+n*step`.

可以使用以下命令销毁索引集

```
ISDestroy(IS &is);
```

在少数情况下，用户可能需要直接从索引集访问信息。有几个命令可在此过程中提供帮助：

```
ISGetSize(IS is, PetscInt *size);
ISStrideGetInfo(IS is, PetscInt *first, PetscInt *stride);
ISGetIndices(IS is, PetscInt **indices);
```

函数 `ISGetIndices()` 返回指向索引集中索引列表的指针。对于某些索引集，这可能是指定为该调用创建的临时索引数组。因此，一旦用户完成使用索引数组，该例程

```
ISRestoreIndices(IS is, PetscInt **indices);
```

应调用以确保系统能够释放其可能已用于生成索引列表的空间。

可以使用以下命令创建索引集的块版本

```
ISCreateBlock(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt *indices, PetscCopyMode mode, IS *is);
```

此版本用于定义这样的操作：索引集的每个元素指向由 `bs` 个向量条目组成的块。也存在与上述类似的相关例程，包括
`ISBlockGetIndices()`, `ISBlockGetSize()`,
`ISBlockGetLocalSize()`, `ISGetBlockSize()`.

大多数 PETSc 应用程序使用特定的 `DM` 对象来管理其网格所需的通信细节。然而，在少数情况下，代码需要直接设置其所需的通信模式。这通过 PETSc 的 `VecScatter` 和 `PetscSF`（用于比向量更通用的数据）来完成。可以选择一个向量的任意分量子集，并将其插入或添加到另一个向量的任意分量子集。我们将这些操作称为*广义散射*，尽管它们是散射与收集的组合。

要将选定的分量从一个向量复制到另一个向量，可使用以下命令集：

```
VecScatterCreate(Vec x, IS ix, Vec y, IS iy, VecScatter *ctx);
VecScatterBegin(VecScatter ctx, Vec x, Vec y, INSERT_VALUES, SCATTER_FORWARD);
VecScatterEnd(VecScatter ctx, Vec x, Vec y, INSERT_VALUES, SCATTER_FORWARD);
VecScatterDestroy(VecScatter *ctx);
```

这里 `ix` 表示第一个向量的索引集，而 `iy` 表示目标向量的索引集。这些向量可以是并行的或串行的。唯一的要求是第一个向量的索引集中的条目数 `ix` 等于目标索引集中的条目数 `iy`，并且向量足够长以包含索引集中引用的所有索引。如果两个
`x` 和 `y` 都是并行的，则它们的通信器必须具有相同的
进程集合，但其进程顺序可以不同。参数
`INSERT_VALUES` 指定向量元素将被插入
到目标向量的指定位置，并覆盖任何现有值。要添加分量而不是插入分量，用户应选择选项 `ADD_VALUES`，而不是
`INSERT_VALUES`。还可以使用 `MAX_VALUES` 或 `MIN_VALUES` 来
将目标值替换为其当前值与散射值中的最大值或最小值。

要执行常规的收集操作，用户将目标索引集 `iy` 设置为步长为 1 的步长索引集。类似地，常规散射可以通过一个初始
（发送）由步长组成的索引集来完成。散射例程是
集合操作（即所有拥有并行向量的进程
*必须*调用散射例程）。当从并行
向量散射到串行向量时，每个进程都有自己的串行向量，该向量接收其自身索引集中所指示位置的值。类似地，在从串行向量散射到并行向量时，每个进程都有自己的串行向量，该向量为并行向量提供值。

*注意*：使用 `INSERT_VALUES` 时，如果两个不同的进程
向并行向量中的同一分量贡献不同的值，则可能插入其中任意一个值。当使用 `ADD_VALUES` 时，正确的和会被添加到正确的位置。

在某些情况下，可能希望“撤销”一次散射，即反向执行散射，交换发送方和接收方的角色。这通过使用

```
VecScatterBegin(VecScatter ctx, Vec y, Vec x, INSERT_VALUES, SCATTER_REVERSE);
VecScatterEnd(VecScatter ctx, Vec y, Vec x, INSERT_VALUES, SCATTER_REVERSE);
```

请注意，每当使用 `SCATTER_REVERSE` 选项时，必须交换这些例程前两个参数的角色。

一旦创建了 `VecScatter` 对象，它就可以与具有相同并行数据布局的任何向量一起使用。也就是说，只要它们具有相同的并行布局（每个进程上的元素数相同），就可以用不同的向量调用 `VecScatterBegin()` 和 `VecScatterEnd()`，这些向量不同于调用 `VecScatterCreate()` 时使用的向量。通常，这些“不同”的向量可通过调用 `VecDuplicate()` 从原始向量获得，而这些原始向量用于调用 `VecScatterCreate()`。

`VecGetValues()` 只能访问
向量中的本地值。要获取进程外的值，用户应创建一个新向量来存储这些分量，然后执行适当的向量散射。例如，如果希望获取一个并行向量的第 100 和第 200 个条目的值，
`p`，则可以使用如下代码。在此示例中，
第 100 和第 200 个分量的值被放入数组 values。在此示例中，每个进程现在都有第 100 和第 200 个分量，但显然，每个进程可以收集它所需的任何元素，或者通过创建没有条目的索引集而不收集任何元素。

```
Vec         p, x;         /* initial vector, destination vector */
VecScatter  scatter;      /* scatter context */
IS          from, to;     /* index sets that define the scatter */
PetscScalar *values;
PetscInt    idx_from[] = {100, 200}, idx_to[] = {0, 1};

VecCreateSeq(PETSC_COMM_SELF, 2, &x);
ISCreateGeneral(PETSC_COMM_SELF, 2, idx_from, PETSC_COPY_VALUES, &from);
ISCreateGeneral(PETSC_COMM_SELF, 2, idx_to, PETSC_COPY_VALUES, &to);
VecScatterCreate(p, from, x, to, &scatter);
VecScatterBegin(scatter, p, x, INSERT_VALUES, SCATTER_FORWARD);
VecScatterEnd(scatter, p, x, INSERT_VALUES, SCATTER_FORWARD);
VecGetArray(x, &values);
ISDestroy(&from);
ISDestroy(&to);
VecScatterDestroy(&scatter);
```

散射包含两个阶段，以允许通信和计算重叠。引入 `VecScatter` 上下文允许散射的通信模式只计算一次并重复使用。通常，即使为散射设置通信也需要通信；因此，最好尽可能重用此类信息。

散射提供了一种非常通用的方法，用于管理非结构化网格计算所需幽灵值的通信。将全局向量散射到本地“带幽灵”的工作向量中，在本地工作向量上执行计算，然后散射回全局解向量。在最简单的情况下，这可以写为

```
VecScatterBegin(VecScatter scatter, Vec globalin, Vec localin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
VecScatterEnd(VecScatter scatter, Vec globalin, Vec localin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
/* For example, do local calculations from localin to localout */
...
VecScatterBegin(VecScatter scatter, Vec localout, Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
VecScatterEnd(VecScatter scatter, Vec localout, Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
```

在这种情况下，scatter 的使用方式类似于上文讨论的 `DMGlobalToLocal()` 和 `DMLocalToGlobal()` 的使用方式。

(sec_islocaltoglobalmap)=

### 局部到全局映射

当处理向量的全局表示时
（通常是在通过 `DMCreateGlobalVector()` 获得的向量上）以及一个局部
同一向量的表示，该表示包含局部计算所需的 ghost 点（通过 `DMCreateLocalVector()` 获得）。PETSc 提供例程来帮助将索引从局部编号方案映射到 PETSc 全局编号方案，回想上文对上面介绍的例程 `VecSetValuesLocal()` 的使用。这通过以下例程完成

```
ISLocalToGlobalMappingCreate(MPI_Comm comm, PetscInt bs, PetscInt N, PetscInt* globalnum, PetscCopyMode mode, ISLocalToGlobalMapping* ctx);
ISLocalToGlobalMappingApply(ISLocalToGlobalMapping ctx, PetscInt n, PetscInt *in, PetscInt *out);
ISLocalToGlobalMappingApplyIS(ISLocalToGlobalMapping ctx, IS isin, IS* isout);
ISLocalToGlobalMappingDestroy(ISLocalToGlobalMapping *ctx);
```

这里 `N` 表示局部索引的数量，`globalnum` 包含每个局部编号的全局编号，`ISLocalToGlobalMapping` 是所得的 PETSc 对象，包含使用 `ISLocalToGlobalMappingApply()` 或
`ISLocalToGlobalMappingApplyIS()`.

注意 `ISLocalToGlobalMapping` 例程的用途与 `AO` 例程不同。在前一种情况下，它们提供从局部编号方案（包括 ghost 点）到全局编号方案的映射；而在后一种情况下，它们提供两个全局编号方案之间的映射。许多应用程序可能同时使用 `AO` 和 `ISLocalToGlobalMapping` 例程。`AO` 例程首先用于从应用程序全局排序（与并行处理等无关）映射到 PETSc 排序方案
（其中每个进程在编号中拥有一组连续的索引）。
然后，为了在每个进程上局部执行函数或雅可比矩阵计算，使用包含 ghost 点的局部编号方案。从该局部编号方案回到全局 PETSc 编号的映射可以通过
`ISLocalToGlobalMapping` 例程处理。

如果给定一个采用全局编号的块索引列表，则该例程

```
ISGlobalToLocalMappingApplyBlock(ISLocalToGlobalMapping ctx, ISGlobalToLocalMappingMode type, PetscInt nin, PetscInt idxin[], PetscInt *nout, PetscInt idxout[]);
```

将提供局部编号下的新索引列表。同样，`idxin` 中的负值保持未映射。但此外，如果
`type` 被设置为 `IS_GTOLM_MASK`，则 `nout` 被设置为 `nin`
并且 `idxin` 中所有未在局部到全局映射中表示的全局值都被替换为 -1。当 `type` 被设置为
`IS_GTOLM_DROP` 时，`idxin` 中未表示的
在映射中局部表示的值不会包含在 `idxout` 中，因此 `nout` 可能小于 `nin`。必须传入一个足够长以容纳所有索引的数组。可以调用
`ISGlobalToLocalMappingApplyBlock()`，其中 `idxout` 等于 `NULL`
以确定所需长度（在 `nout` 中返回），然后分配所需空间并调用
`ISGlobalToLocalMappingApplyBlock()` 第二次以设置这些值。

通常，使用局部节点编号而不是全局节点编号向向量中设置元素很方便（例如，每个进程可以维护自己的顶点和元素子列表并在局部编号）。要使用局部编号向向量中设置值，必须首先调用

```
VecSetLocalToGlobalMapping(Vec v, ISLocalToGlobalMapping ctx);
```

然后调用

```
VecSetValuesLocal(Vec x, PetscInt n, const PetscInt indices[], const PetscScalar values[], INSERT_VALUES);
```

现在 `indices` 使用局部编号而不是全局编号，这意味着条目位于 $[0,n)$ 中，其中 $n$ 是向量的局部大小。从 `DM` 获得的全局向量已经具有由 `DM` 提供的全局到局部映射。

可以使用全局索引配合 `MatSetValues()` 或 `MatSetValuesStencil()` 来组装全局刚度矩阵。或者，每个局部节点（包括 ghost 节点）的全局节点编号可以通过调用以下例程获得

```
DMGetLocalToGlobalMapping(DM dm, ISLocalToGlobalMapping *map);
```

随后调用

```
VecSetLocalToGlobalMapping(Vec v, ISLocalToGlobalMapping map);
MatSetLocalToGlobalMapping(Mat A, ISLocalToGlobalMapping rmapping, ISLocalToGlobalMapping cmapping);
```

现在，可以使用局部编号以及 `VecSetValuesLocal()` 和 `MatSetValuesLocal()` 向向量和矩阵添加条目。

示例
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES Tutorial ex5</a>
说明了 `DMDA` 在非线性问题求解中的使用。类似的 Fortran 程序是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">SNES Tutorial ex5f90</a>;
关于非线性求解器的讨论见 {any}`ch_snes`。

(sec_vecghost)=

### 带有 ghost 值位置的全局向量

上述用于非结构化网格的基本方法有两个小缺点：

- 局部工作向量 `localin` 的额外内存需求，
  它会在内存中复制 `globalin` 中的局部值，以及
- 将局部值从 `localin` 复制到
  `globalin`.

另一种方法是分配为 ghost 值预分配空间的全局向量。

```
VecCreateGhost(MPI_Comm comm, PetscInt n, PetscInt N, PetscInt nghost, PetscInt *ghosts, Vec *vv)
```

或

```
VecCreateGhostWithArray(MPI_Comm comm, PetscInt n, PetscInt N, PetscInt nghost, PetscInt *ghosts, PetscScalar *array, Vec *vv)
```

这里 `n` 是局部向量条目数，`N` 是全局条目数（或 `NULL`），`nghost` 是 ghost 条目数。数组 `ghosts` 的大小为 `nghost`，包含每个局部 ghost 位置对应的全局向量位置。使用
对带 ghost 的向量使用 `VecDuplicate()` 或 `VecDuplicateVecs()` 将
生成额外的带 ghost 的向量。

在许多方面，带 ghost 的向量的行为类似于由 `VecCreateMPI()` 创建的任何其他 MPI 向量。不同之处在于，带 ghost 的向量具有一个额外的“局部”表示，允许访问 ghost 位置。这通过调用以下例程完成

```
VecGhostGetLocalForm(Vec g,Vec *l);
```

向量 `l` 是并行向量的顺序表示
`g`，它共享相同的数组空间（因此共享数值）；但
允许访问超出“数组末尾”的“ghost”值。注意，使用元素和 ghost 的局部编号访问 `l` 中的条目，而使用全局编号访问 `g` 中的条目。

带ghost值的向量的一种常见用法如下

```
VecGhostUpdateBegin(Vec globalin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
VecGhostUpdateEnd(Vec globalin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
VecGhostGetLocalForm(Vec globalin, Vec *localin);
VecGhostGetLocalForm(Vec globalout, Vec *localout);
...  Do local calculations from localin to localout ...
VecGhostRestoreLocalForm(Vec globalin, Vec *localin);
VecGhostRestoreLocalForm(Vec globalout, Vec *localout);
VecGhostUpdateBegin(Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
VecGhostUpdateEnd(Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
```

例程`VecGhostUpdateBegin()`和`VecGhostUpdateEnd()`等价于上面的例程`VecScatterBegin()`和`VecScatterEnd()`，不同之处在于，由于它们散射到ghost位置，因此不需要复制已经就位的局部向量值。此外，用户不必分配局部工作向量，因为带ghost值的向量已经分配了用于包含ghost值的槽位。

输入参数`INSERT_VALUES`和`SCATTER_FORWARD`使ghost值从相应进程得到正确更新。参数`ADD_VALUES`和`SCATTER_REVERSE`根据所有其他进程的ghost值更新向量的“局部”部分。例如，在执行载荷向量的有限元组装时，这会是合适的。还可以使用`MAX_VALUES`或
`MIN_VALUES`与`SCATTER_REVERSE`一起使用。

`DMPLEX`尚不支持与全局表示共享内存的带ghost值的向量。
这项工作仍在进行中；如果您对此功能感兴趣，请联系PETSc社区成员。

{any}`sec_partitioning`讨论了划分非结构化网格这一重要主题。

(sec_ao)=

## 应用排序

在编写并行PDE代码时，由于对顶点和自由度等对象存在多种索引（编号）和排序方式，会带来额外的复杂性。例如，网格生成器或划分器可能会对节点重新编号，从而需要调整引用这些对象的其他数据结构；参见图{any}`fig_daao`。PETSc提供了多种工具来帮助管理各种编号系统之间的映射。最基本的是`AO`
（应用排序），它支持在不同全局
（跨进程）编号方案之间进行映射。

在许多应用中，通常希望使用自由度、单元、节点等的一种或多种“排序”（或编号）。在并行环境中这样做会很复杂，因为每个进程无法保存不同排序之间映射的完整列表。此外，PETSc线性代数例程中使用的排序（通常是连续范围）可能不对应于应用的“自然”排序。

PETSc提供了一些实用例程，使用户能够清晰且高效地处理各种排序。要定义一个新的应用排序（在PETSc中称为`AO`），可以调用例程

```
AOCreateBasic(MPI_Comm comm, PetscInt n, const PetscInt apordering[], const PetscInt petscordering[], AO *ao);
```

数组`apordering`和`petscordering`分别包含应用排序中的整数列表及其在PETSc排序中对应的映射值。每个进程可以提供它所选择的排序的任意子集，但多个进程绝不应贡献重复值。参数`n`表示本地贡献值的数量。

例如，考虑一个长度为5的向量，其中应用排序中的节点0对应于PETSc排序中的节点3。此外，应用排序中的节点1、2、3和4分别对应于PETSc排序中的节点2、1、4和0。我们可以将这种对应关系写为

$$
\{ 0, 1, 2, 3, 4 \}  \to  \{ 3, 2, 1, 4, 0 \}.
$$

用户可以通过多种方式创建PETSc `AO`映射。例如，如果使用两个进程，可以调用

```
AOCreateBasic(PETSC_COMM_WORLD, 2,{0, 3}, {3, 4}, &ao);
```

在第一个进程上，并

```
AOCreateBasic(PETSC_COMM_WORLD, 3, {1, 2, 4}, {2, 1, 0}, &ao);
```

在另一个进程上。

创建应用排序后，可以使用以下任一命令

```
AOPetscToApplication(AO ao, PetscInt n, PetscInt *indices);
AOApplicationToPetsc(AO ao, PetscInt n, PetscInt *indices);
```

输入时，`n`维数组`indices`指定要映射的索引，而输出时，`indices`包含映射后的值。由于我们通常为`AO`映射使用并行数据库，因此所有调用了
`AOCreateBasic()`的进程也必须调用这些例程；这些例程*不能*
仅由调用`AOCreateBasic()`时使用的MPI通信器中的一部分进程调用。

创建应用排序的另一种例程`AO`是

```
AOCreateBasicIS(IS apordering, IS petscordering, AO *ao);
```

其中使用索引集而不是整数数组。

映射例程

```
AOPetscToApplicationIS(AO ao, IS indices);
AOApplicationToPetscIS(AO ao, IS indices);
```

将映射索引集（`IS`对象）在不同排序之间。两者都
`AOXxxToYyy()`和`AOXxxToYyyIS()`例程均可使用，无论
`AO`是否是用`AOCreateBasic()`创建的，还是
`AOCreateBasicIS()`.

`AO`上下文应使用`AODestroy(AO *ao)`销毁，并使用`AOView(AO ao,PetscViewer viewer)`查看。

尽管我们将这两种排序称为“PETSc”和“应用程序”排序，但用户可以自由地将它们都用于应用程序排序，并通过使用多个`AO`上下文来维护各种排序之间的关系。

`AOxxToxx()`例程允许输入整数数组中的负条目。这些条目不会被映射；它们保持不变。此功能使得例如映射邻居列表成为可能，这些列表使用负数来表示由于边界条件等而不存在的邻居。

由于PETSc用于管理其并行向量的全局排序
（以及矩阵）通常不对应于“自然”排序
对于二维或三维数组，`DMDA` 结构提供应用排序 `AO`（见 {any}`sec_ao`），它在矩形网格上的自然排序与 PETSc 用于并行化的排序之间进行映射。该排序上下文可通过命令获得

```
DMDAGetAO(DM dm, AO *ao);
```

在图 {any}`fig_daao` 中，我们给出了一个二维 `DMDA` 的排序，该数组分布在四个进程上。

:::{figure} /images/manual/danumbering.*
:alt: Natural Ordering and PETSc Ordering for a 2D Distributed Array (Four Processes)
:name: fig_daao

二维分布式数组的自然排序与 PETSc 排序（四个进程）
:::


(sec_petscsf)=

# PetscSF——低级 MPI 数据通信调用的替代方案

如上所述，`VecScatter` 对象允许通过用 `IS` 对象列出从一个向量要通信到另一个向量的哪些向量元素以及它们在第二个向量中的插入位置，来定义向量之间的并行通信。`PetscSF` 为任意 MPI 数据类型的数组提供了类似的更通用功能。

`PetscSF` 在 `rootdata` 和 `leafdata` 数组之间进行通信。`rootdata` 分布在 MPI 进程上，其元素由一个 `PetscSFNode` 对指示，该对由元素所在的 MPI `rank`
以及该 MPI 进程上数组中的 `index` 组成。

```
typedef struct {
  PetscInt rank;  /* MPI rank of owner */
  PetscInt index; /* Index of node on rank */
} PetscSFNode;
```

每个元素在该位置具有唯一所有权；同样，PETSc 全局向量对每个元素具有唯一的 MPI 进程所有权。

`leafdata` 类似于 PETSc 局部向量；每个 MPI 进程的 `leafdata` 数组可以包含“幽灵值”，这些值与 `leafdata` 其他位置（位于相同或不同
MPI 进程上）的值相匹配。所有这些匹配的幽灵值在 `rootdata` 中共享一个公共根值。


我们通过一个示例开始解释 `PetscSF` 的使用。首先，我们构造一个数组，它针对该 MPI 进程上的每个叶元素指出其根元素所在位置：

```
  PetscInt    nroots, nleaves;
  PetscSFNode *roots;

  if (rank == 0) {
    // the number of entries in rootdata on this MPI process
    nroots = 2;
    // provide the matching location in rootdata for each entry in leafdata
    nleaves = 3;
    roots[0].rank = 0; roots[0].index = 0;
    roots[1].rank = 1; roots[1].index = 0;
    roots[2].rank = 0; roots[2].index = 1;
  } else {
    nroots = 1;
    nleaves = 3;
    roots[0].rank = 0; roots[0].index = 0;
    roots[1].rank = 0; roots[1].index = 1;
    roots[2].rank = 1; roots[1].index = 0;
  }
```

接下来，我们构造封装此通信所需信息的 `PetscSF`：

```
  PetscSF sf;

  PetscSFCreate(PETSC_COMM_WORLD, &sf);
  PetscSFSetFromOptions(sf);
  PetscSFSetGraph(sf, nroots, nleaves, NULL, PETSC_OWN_POINTER, roots, PETSC_OWN_POINTER);
  PetscSFSetUp(sf);
```

接下来，我们填充 `rootdata`：

```
  PetscInt    *rootdata, *leafdata;

  if (rank == 0) {
    rootdata[0] = 1;
    rootdata[1] = 2;
  } else {
    rootdata[0] = 3;
  }
```

最后，我们使用 `PetscSF` 将 `rootdata` 通信到 `leafdata`：

```
  PetscSFBcastBegin(sf, MPIU_INT, rootdata, leafdata, MPI_REPLACE);
  PetscSFBcastEnd(sf, MPIU_INT, rootdata, leafdata, MPI_REPLACE);
```

现在，`leafdata` 在 MPI 进程 0 上包含 (1, 3, 2)，在 MPI 进程 1 上包含 (1, 2, 3)。

也可以使用以下方式将 `leafdata` 移动到 `rootdata`

```
  PetscSFReduceBegin(sf, MPIU_INT, leafdata, rootdata, MPIU_SUM);
  PetscSFReduceEnd(sf, MPIU_INT, leafdata, rootdata, MPIU_SUM);
```

在这种情况下，由于执行的归约操作（`PetscSFReduceBegin()` 的最后一个参数）是 `MPIU_SUM`，因此 `rootdata` 每个元素中的最终结果是该位置先前的值加上该元素所有叶值的总和。因此，`rootdata` 在 MPI 进程 0 上包含 (3, 6)，而在 MPI 进程 1 上包含 (9)。

如上例所示，`PetscSFBcastBegin()` 和 `PetscSFBcastEnd()`（以及其他 `PetscSF` 函数）也接受一个 `MPI_Op` 归约参数，尽管该参数几乎总是 `MPI_REPLACE`。

## 叶数据的非连续存储

在上面的示例中，我们将 `leafdata` 视为位于连续数组中，其元素从 0 到比 `nleaves` 小 1。这由
`NULL` 参数在调用 `PetscSFSetGraph()` 时指示。更一般地，`leafdata` 数组中可以包含不被 `PetscSF` 操作访问的元素。例如，

```
 PetscInt *leaves;

 if (rank == 0) {
   leaves[0] = 1;
   leaves[1] = 2;
   leaves[2] = 4;
 } else {
   leaves[0] = 2;
   leaves[1] = 1;
   leaves[2] = 0;
 }
  PetscSFSetGraph(sf, nroots, nleaves, leaves, PETSC_OWN_POINTER, roots, PETSC_OWN_POINTER);
```

这意味着 MPI 进程 0 上 `leafdata` 的三个受 `PetscSF` 通信影响的元素是数组位置 (1, 2, 4)；这也意味着 `leafdata` 的长度至少为 5。在 MPI 进程 1 上，来自 `roots` 中列出的三个根的到达值按相反顺序放入 `leafdata`。注意，在 MPI 进程 1 上提供 `leaves` 置换数组，等同于以相反顺序列出 `roots` 中的三个值。

如果我们用 `PetscSFBcastBegin()` 和 `PetscSFBcastEnd()` 重新运行初始通信，并使用修改后的 `sf`，则 `leavedata` 中的结果值在 MPI 进程 0 上为 (x, 1, 3, x, 2)，在 MPI 进程 1 上为 (3, 2, 1)，其中 x 表示 `leafdata` 中未改变的先前值。



## GPU 使用

`rootdata` 和 `leafdata` 可以位于 CPU 内存或 GPU 内存中。`PetscSF` 例程会自动检测内存类型。但调用 `CUDA` 或 `HIP`
用于执行此判断（`cudaPointerGetAttributes()` 或 `hipPointerGetAttributes()`）的例程的时间并非微不足道。为避免检查的开销，
`PetscSF` 提供例程 `PetscSFBcastWithMemTypeBegin()` 和 `PetscSFReduceWithMemTypeBegin()`，用户可在其中提供内存类型信息。

## 收集叶数据但不进行归约

可能希望为每个根收集 `leafdata` 的元素，但不将它们归约为单个值。这通过以下方式完成

```
  PetscSFGatherBegin(sf, MPIU_INT, leafdata, multirootdata);
  PetscSFGatherEnd(sf, MPIU_INT, leafdata, multirootdata);
```

这里 `multirootdata`（通常）是一个比 `rootdata` 更大的数组，其位置足以存储每个本地根的每个 `leaf` 的值。这些值对每个根连续存储；也就是说 `multirootdata` 将包含

```
(first leaf of first root, second leaf of first root, third leaf of first root, ..., last leaf of first root, first leaf of second root, second leaf of second root, ...)
```

每个本地根的叶数（有时称为根的度数）可以通过调用 `PetscSFComputeDegreeBegin()` 和 `PetscSFComputeDegreeEnd()` 获得。

`multirootdata` 中的数据可以使用以下方式通信到 `leafdata`

```
  PetscSFScatterBegin(sf, MPIU_INT, multirootdata, leafdata);
  PetscSFScatterEnd(sf, MPIU_INT, multirootdata, leafdata);
```

## 优化的通信模式


使用 `PetscSFSetGraph()` 的一个性能缺点是，它要求在数组中显式列出 `roots` 的所有元素。
`PetscSFSetGraphWithPattern()` 提供了一种替代方式，用于指示特定通信模式的通信图。








