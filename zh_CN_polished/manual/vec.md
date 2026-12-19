(ch_vectors)=

# 向量与并行数据

向量（`Vec`）用于存储偏微分方程的离散解、线性方程组的右端项等。用户既可以通过基本的低级接口直接创建和操作向量元素，也可以借助 PETSc 的 `DM` 对象，将向量操作与所用的离散化方式和网格类型关联起来。后一类高级接口处理了大部分向量交互细节，因此在多数情况下更为适用。本章内容如下：

- {any}`sec_veccreate`

  - 用户自行管理
  - {any}`sec_struct`
  - {any}`sec_stag`
  - {any}`sec_unstruct`
  - {any}`sec_network`

- 设置向量元素的值

  - 通用向量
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

PETSc提供了多种创建向量的方法。最基本的方法由用户自行管理向量条目的并行分布；此外，还有基于`DM`的多种高级方法，适用于结构化网格、交错网格、非结构化网格、网络和粒子等问题。

创建局部大小为`m`、全局大小为`M`的向量，最基本的方法是调用：

```
VecCreate(MPI_Comm comm, Vec *v);
VecSetSizes(Vec v, PetscInt m, PetscInt M);
VecSetFromOptions(Vec v);
```

这些例程会在`comm`中的所有进程上自动创建适当类型的向量（串行或并行）。可以将选项`-vec_type type`与`VecSetFromOptions()`配合使用，指定向量类型。例如，要使用NVIDIA CUDA向量，可指定`cuda`。基于GPU的向量可以在CPU或GPU上设置值，但计算在GPU上进行。

需要特别注意，`comm`中的所有进程*都必须*调用向量创建例程，因为这些例程是通信器中所有进程都必须参与的集合操作。如果您不熟悉MPI通信器，请参阅{any}`sec_writing`中的相关说明。此外，若要调用一系列创建例程，通信器中的各进程必须按相同顺序调用。

可以不调用`VecSetFromOptions()`，也可以在调用它之前，先调用：

```
VecSetType(Vec v, VecType type);
```

并指定向量类型，例如`VECCUDA`、`VECHIP`或`VECKOKKOS`。

也可以使用以下便捷例程创建条目存储在GPU上的向量：

```
VecCreateMPICUDA(MPI_Comm comm, PetscInt m, PetscInt M, Vec *x);
```

几乎所有向量类型都有相应的便捷创建例程。我们建议使用较为详细的创建方式，因为这样可以在运行时选择使用CPU还是GPU。

对于涉及多维结构化网格、非结构化网格、网络等的并行应用，由用户显式管理向量所需的局部大小和全局大小十分繁琐。因此，PETSc提供了两个强大的抽象对象来协助管理这类应用所需的向量和矩阵：较底层的`PetscSection`（见{any}`ch_petscsection`）和较高层的`DM`（见{any}`ch_dmbase`）。借助`DM`，可以轻松创建并行向量：

```
DMCreateGlobalVector(DM dm, Vec *v)
```

`DM`对象负责高效创建大小适当的并行向量。有关`DM`用于结构化网格、交错结构化网格和非结构化网格的更多信息，请参阅{any}`sec_struct`、{any}`sec_stag`和{any}`ch_unstructured`。调用以下例程可以设置`DM`创建的向量类型：

```
DMSetVecType(DM dm, VecType vt)
```

也可以调用 `DMSetFromOptions(DM dm)`，并通过选项 `-dm_vec_type (standard|cuda|kokkos|hip)` 指定向量类型。

可以使用 `MatCreateVecs()` 从 `Mat` 创建大小合适的向量，也可以使用 `KSPCreateVecs()` 创建。

无论通过何种方式创建 PETSc 向量，其所有条目最初均为零。调用 `VecSet()`、`VecSetRandom()`、`VecSetValues()` 或类似例程后，条目才会改变。因此，对新创建的 `Vec` 调用 `VecZeroEntries()` 既多余又浪费。

(sec_struct)=

### DMDA——为结构网格创建向量

每种 `DM` 类型都适用于一类问题。`DM` 类型中的第一种是 `DMDA`，适用于*逻辑结构化的矩形网格*：在某些局部计算开始之前，需要先通信获取非局部数据。`DMDA` 仅适用于数据可视为存储在标准多维数组中的情形。因此，`DMDA`*不*适用于交错数组或网格（`DMSTAG`，见 {any}`ch_stag`）以及非结构网格（`DMPLEX`，见 {any}`ch_unstructured`）等问题。

例如，并行求解 PDE 时，计算局部函数 `f(x)` 通常需要每个进程访问向量 `x` 的本地部分及其幽灵点（即由相邻进程拥有、与本地部分相邻的向量部分）。图 {any}`fig_ghosts` 展示了二维结构化并行网格中第七个进程所需的幽灵点。图中的每个方框代表一个进程；灰色区域表示第七个进程本地数组部分所需的幽灵点。

:::{figure} /images/manual/ghost.*
:alt: Ghost Points for Two Stencil Types on the Seventh Process
:name: fig_ghosts

第七个进程上两种模板类型对应的幽灵点
:::

`DMDA` 对象保存并行数据布局和通信信息，用于创建布局正确的向量和矩阵。

可使用便捷例程创建二维 `DMDA`：

```
DMDACreate2d(MPI_Comm comm, DMBoundaryType xperiod, DMBoundaryType yperiod, DMDAStencilType st, PetscInt M, PetscInt N, PetscInt m, PetscInt n, PetscInt dof, PetscInt s, PetscInt *lx, PetscInt *ly, DM *da);
```

参数 `M` 和 `N` 分别表示两个方向上的全局网格点数；`m` 和 `n` 分别表示两个方向上的进程划分数，且 `m*n` 必须等于 MPI 通信器 `comm` 中的进程数。也可以不指定进程布局，而将 `m` 和 `n` 设为 `PETSC_DECIDE`，由 PETSc 选择划分方式。数组在两个方向上的边界类型分别由 `xperiod` 和 `yperiod` 指定，可以是 `DM_BOUNDARY_NONE`（无周期性）、`DM_BOUNDARY_PERIODIC`（该方向上周期）、`DM_BOUNDARY_TWIST`（该方向上周期，但按逆序对应）、`DM_BOUNDARY_GHOSTED` 或 `DM_BOUNDARY_MIRROR`。参数 `dof` 表示每个数组点上的自由度数，`s` 表示模板宽度（即幽灵点区域的宽度）。可选数组 `lx` 和 `ly` 分别指定 x、y 方向上各分区的网格点数：`lx` 的长度为 `m`，`ly` 的长度为 `n`；也可以将它们设为 `NULL`。

可通过 `st` 指定要创建的 `DMDA` 通信数据结构类型。`DMDA_STENCIL_STAR` 表示仅沿坐标方向延伸的星型模板，`DMDA_STENCIL_BOX` 表示盒型模板。例如，在二维情况下，宽度为 1 的 `DMDA_STENCIL_STAR` 对应标准五点模板，宽度为 1 的 `DMDA_STENCIL_BOX` 对应标准九点模板。两种模板所需的幽灵点相同，但星型模板会忽略其中一部分，因此能显著减少消息数量。需要注意的是，在二维和三维情况下，使用 `DMDA_STENCIL_STAR` 都可以减少进程间通信。

这些 `DMDA` 模板并不对应于离散化时所选用的某种具体有限差分模板；它们的作用只是确保应用用户定义的有限差分模板（或其他离散化方法）时，所需的数据已就绪。

在一维和三维中创建 `DMDA` 的命令类似：

```
DMDACreate1d(MPI_Comm comm, DMBoundaryType xperiod, PetscInt M, PetscInt w, PetscInt s, PetscInt *lc, DM *inra);
```

```
DMDACreate3d(MPI_Comm comm, DMBoundaryType xperiod, DMBoundaryType yperiod, DMBoundaryType zperiod, DMDAStencilType stencil_type, PetscInt M, PetscInt N, PetscInt P, PetscInt m, PetscInt n, PetscInt p, PetscInt w, PetscInt s, PetscInt *lx, PetscInt *ly, PetscInt *lz, DM *inra);
```

创建 `DM` 的例程是集体操作，通信器 `comm` 中的所有进程都必须按相同顺序调用相同的创建例程。

可以先创建一个 `DM`，再设置其类型：

```
DMCreate(comm,&dm);
DMSetType(dm,"Typename");  // for example, "DMDA"
```

随后可以执行特定于 `DMType` 的操作，以提供构建该 `DM` 所需的信息。例如：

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

### DMPLEX——为非结构化网格创建向量

有关使用 `DMPLEX` 创建向量的说明，请参见 {any}`ch_unstructured`。

(sec_network)=

### DMNETWORK——为网络创建向量

有关使用 `DMNETWORK` 创建向量的说明，请参见 {any}`ch_network`。

## 常用向量函数与操作

可以使用以下命令查看（打印）向量：

```
VecView(Vec x, PetscViewer v);
```

要将向量打印到屏幕上，可以使用查看器 `PETSC_VIEWER_STDOUT_WORLD`，以确保并行向量能正确输出到 `stdout`。要在 X 窗口中显示向量，可以使用默认的 X 窗口查看器 `PETSC_VIEWER_DRAW_WORLD`，也可以通过例程 `PetscViewerDrawOpen()` 创建查看器。有关各种查看器的更多信息，请参见 {any}`sec_viewers`。

要创建一个与现有向量具有相同格式和并行布局的新向量，请使用：

```
VecDuplicate(Vec old, Vec *new);
```

要创建多个与现有向量格式相同的新向量，请使用：

```
VecDuplicateVecs(Vec old, PetscInt n, Vec **new);
```

此例程会创建一个由向量指针组成的数组。这两个例程很有用：借助它们，库代码无需依赖所用向量的具体格式，子例程便可根据指定的现有向量自动创建工作向量。

不再需要向量时，应使用以下命令销毁：

```
VecDestroy(Vec *x);
```

要销毁向量数组，请使用以下命令：

```
VecDestroyVecs(PetscInt n,Vec **vecs);
```

也可以创建由用户提供数组存储空间、而非由 PETSc 在内部分配存储空间的向量。此类向量可通过以下例程创建：

```
VecCreateSeqWithArray(PETSC_COMM_SELF, PetscInt bs, PetscInt n, PetscScalar *array, Vec *V);
```

```
VecCreateMPIWithArray(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt N, PetscScalar *array, Vec *V);
```

```
VecCreateMPICUDAWithArray(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt N, PetscScalar *array, Vec *V);
```

对于 GPU 向量，`array` 应指向 GPU 内存。

注意，必须提供 `n` 的值，不能将其设为 `PETSC_DECIDE`。用户还须确保数组有足够的存储空间，即 `n*sizeof(PetscScalar)`。

## 组装向量（填充值）

可以使用以下例程将向量的所有分量设为同一个值：

```
VecSet(Vec x, PetscScalar value);
```

为便于编写高效的并行代码，给单个向量分量赋值的过程稍复杂一些。在 CPU 上为一组分量赋值分两步进行：首先调用

```
VecSetValues(Vec x, PetscInt n, PetscInt *indices, PetscScalar *values, INSERT_VALUES);
```

可在任意进程上调用任意次。参数 `n` 表示此次要设置的分量数。整数数组 `indices` 包含*全局分量索引*，数组 `values` 则给出要写入这些索引位置的值。任何进程都可以设置向量的任意分量；PETSc 会自动将其存储到正确的位置。所有值都通过 `VecSetValues()` 插入后，必须调用

```
VecAssemblyBegin(Vec x);
```

然后调用

```
VecAssemblyEnd(Vec x);
```

以完成非本地分量所需的消息传递。为使通信与计算能够重叠，用户可以在这两个调用之间执行任意一系列操作，此时消息仍在传输中。

`VecSetValues()` 的用法示例见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex2.c.html">src/vec/vec/tutorials/ex2.c</a>
和 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/vec/vec/tutorials/ex2f.F90.html">src/vec/vec/tutorials/exf.F90</a>。

除了向向量中插入元素，也可以将值累加到向量中，使用以下命令：

```
VecSetValues(Vec x, PetscInt n, PetscInt *indices, PetscScalar *values, ADD_VALUES);
```

所有值都添加完毕后，同样必须调用组装例程 `VecAssemblyBegin()` 和 `VecAssemblyEnd()`。注意，不能在同一阶段混用 `VecSetValues()` 的添加操作和插入操作；必须分阶段执行，并在两阶段之间调用组装例程。这样可以避免不同进程为同一位置分别生成添加值和插入值时出现不确定行为：这两种操作可能以任意顺序执行，导致该位置最终得到不同的值。由于 PETSc 不允许同时使用 `INSERT_VALUES` 和 `ADD_VALUES`，因此不会发生这种不确定行为。

可以调用 `VecGetValues()` 提取向量中由当前进程拥有的值，但不能提取其他进程拥有的值。

对于通过 `DMCreateGlobalVector()` 创建的向量，可以使用 `VecSetValuesLocal()` 设置全局向量的值，同时以向量条目的本地（含幽灵条目）索引指定位置。另请参见 {any}`sec_islocaltoglobalmap`，该节介绍了在不使用 `DM` 时如何提供任意的本地到全局映射。

也可以直接与存储向量值的数组交互。例程 `VecGetArray()` 返回指向进程本地元素的指针：

```
VecGetArray(Vec v, PetscScalar **array);
```

当不再需要访问该数组时，用户应调用

```
VecRestoreArray(Vec v, PetscScalar **array);
```

对于数组数据也可能存储在 GPU 内存中的向量（例如 `VECCUDA`），此调用会确保 CPU 数组中的值是最新的；必要时会从 GPU 内存复制数据。

如果不需要修改这些值，则应使用例程

```
VecGetArrayRead(Vec v, const PetscScalar **array);
VecRestoreArrayRead(Vec v, const PetscScalar **array);
```

代替。

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex1.c.html">SNES 教程 src/snes/tutorials/ex1.c</a>
```{literalinclude} /../src/snes/tutorials/ex1.c
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:name: snesex1
:start-at: PetscErrorCode FormFunction1(SNES snes, Vec x, Vec f, PetscCtx ctx)
```
:::

`VecGetArray()` 和 `VecRestoreArray()` 的 Fortran 接口存在细微差异，如 {any}`sec_fortranarrays` 中所述。对于具有连续存储的标准 CPU 向量，这些例程提供无需复制的直接访问。对于 GPU 向量，主机访问可能需要传输和同步。有关流排序和主机访问的当前限制，请参见 {any}`ch_device`。

对于 GPU 向量，可以像上面那样访问 CPU 上的数组，也可以调用例如

```
VecCUDAGetArray(Vec v, PetscScalar **array);
```

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex47cu.cu.html">SNES 教程 src/snes/tutorials/ex47cu.cu</a>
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

在第一种情况下，该例程返回 GPU 内存地址；在第二种情况下，则根据向量类型返回 CPU 或 GPU 内存地址。随后可以启动访问向量内存的 GPU 内核。获取数组后，必须调用相应的恢复例程，并遵守 {any}`ch_device` 中说明的操作顺序。
`VecSetValues()` 仍可用于 GPU 向量，但它会在 CPU 上插入值。
要在 GPU 上填充向量，可以使用向设备数组写入数据的内核；也可以对支持这些操作的向量类型使用 `VecSetPreallocationCOO()` 和 `VecSetValuesCOO()`。

也可以将向量条目作为 Kokkos 视图来处理。首先创建 Kokkos 向量，然后调用

```
VecGetKokkosView(Vec v, Kokkos::View<const PetscScalar*, MemorySpace> *kv)
```

以设置或访问向量条目。

要向向量写入正确的值，必须知道每个 MPI 进程拥有向量的哪些部分。对于 CPU 或 GPU 上的并行向量，都可以通过以下例程查询进程拥有的本地范围：

```
VecGetOwnershipRange(Vec vec, PetscInt *start, PetscInt *end);
```

参数 `start` 表示本地进程拥有的第一个分量；参数 `end` 表示本地进程所拥有分量的后一位置。例如，组装并行向量时，这些参数可用于确定本地进程负责的范围。

如果 `Vec` 是通过 `DMCreateGlobalVector()` 从 `DM` 创建的，其索引范围由相应的 `DM` 决定。若直接创建 `Vec`，则范围由传给 `VecSetSizes()` 或 `VecCreateMPI()` 的局部大小决定。若将局部大小指定为 `PETSC_DECIDE`，PETSc 会调用 `PetscSplitOwnership()` 来确定默认的分配方式。对于某些 `DM`（例如 `DMDA`），最好使用该 `DM` 提供的专用例程（例如 `DMDAGetGhostCorners()`）查询向量的本地范围。

在极少数情况下，所有 MPI 进程都需要知道各进程的所有范围。可以调用以下例程获取这些范围：

```
VecGetOwnershipRanges(Vec vec, PetscInt range[]);
```

可以通过以下例程查询本地存储的元素数：

```
VecGetLocalSize(Vec v, PetscInt *size);
```

全局向量的长度可通过以下例程获取：

```
VecGetSize(Vec v, PetscInt *size);
```

(sec_struct_set)=

### DMDA：设置向量值

PETSc 提供了便捷的方式，可使用自然的网格索引设置和访问 `DMDA` 向量中的值。相关例程如下：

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

其中，`array` 是一个多维 C 数组，其维数与 `da` 的维数相同。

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

其中，`array` 是一个多维 C 数组，其维数比 `da` 多一维。向量 `l` 可以是全局向量，也可以是局部向量。访问 `array` 时使用整个网格的常规*全局*索引，但用户*只能*引用数组中的局部条目和幽灵条目；其他条目的值均未定义。例如，对于二维标量问题，可以使用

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

对于多分量 PDE，推荐将网格各节点上定义的场声明为一个 `struct`，例如：

```
typedef struct {
  PetscScalar u, v, omega, temperature;
} Node;
```

然后使用以下方式编写残差计算：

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

`DMDAVecGetArray` 系列例程也支持通过 CUDA、HIP 和 Kokkos 访问 GPU 数据。例如：

```
DMDAVecGetKokkosOffsetView(DM dm, Vec vec, Kokkos::View<const PetscScalar*XX*, MemorySpace> *ov)
```

其中 `*XX*` 可以包含任意数量的 `*`。借助这种视图，可以自然地编写 Kokkos 多维并行 for 内核，处理 `DMDA` 向量的局部数据。

:::{admonition} 代码示例：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex3k.kokkos.cxx.html">SNES 教程 src/snes/tutorials/ex3k.kokkos.cxx</a>
:name: snes-ex3-kokkos

```{literalinclude} /../src/snes/tutorials/ex3k.kokkos.cxx
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:start-at: PetscErrorCode KokkosFunction(SNES snes, Vec x, Vec r, PetscCtx ctx)
```
:::

可通过以下命令获取 `DMDA` 向量局部部分左下角的全局索引，以及局部数组的大小：

```
DMDAGetCorners(DM dm, PetscInt *x, PetscInt *y, PetscInt *z, PetscInt *m, PetscInt *n, PetscInt *p);
DMDAGetGhostCorners(DM dm, PetscInt *x, PetscInt *y, PetscInt *z, PetscInt *m, PetscInt *n, PetscInt *p);
```

这些值可用作局部函数求值的循环边界，具体用法见上面的函数示例。

第一个版本不包括幽灵点，第二个版本则包括幽灵点。`DMDAGetGhostCorners()` 会处理问题域边界处子数组的特殊情况：这类子数组只在朝向域内部的一侧包含幽灵点，靠近域边界的一侧则不包含。

无论使用 `DMDA_STENCIL_STAR` 还是 `DMDA_STENCIL_BOX` 模板，带幽灵点的局部向量都表示为矩形数组；使用 `DMDA_STENCIL_STAR` 时，数组还包含额外的角元素。这使得通过二维（或三维）索引访问元素十分简单。两种模板的唯一区别是：使用 `DMDA_STENCIL_STAR` 时，额外的角分量不会在进程间散布，因此其值未定义，不应使用。

(sec_stag_set)=

### DMSTAG：设置向量值

对于数据交错分布在单元、面、边和/或顶点上的结构化网格，可使用 `DMStag` 对象。它的用法与 `DMDA` 类似；更多信息请参阅 `DMSTAG` 手册页。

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

关于使用 `DMPLEX` 设置向量值的说明，请参见 {any}`ch_unstructured`。

(sec_network_set)=

### DMNETWORK - 设置向量值

关于使用 `DMNETWORK` 设置向量值的说明，请参见 {any}`ch_network`。

(sec_vecbasic)=

## 基本向量操作

% 可使用 cloud_sptheme.ext.table_styling 等方式改进表格样式，例如取消以下行的注释
% :column-alignment: left left
% :widths: 72 28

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
  - $y = x$，同时 $x = y$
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

如表中所列，PETSc 向量库支持一些基本向量操作。之所以选择这些操作，是因为它们常见于应用程序代码中。`VecNorm()` 的参数 `NormType` 可取 `NORM_1`、`NORM_2` 或 `NORM_INFINITY`。1-范数为 $\sum_i |x_{i}|$，2-范数为 $( \sum_{i} x_{i}^{2})^{1/2}$，无穷范数为 $\max_{i} |x_{i}|$。

除 `VecDot()`、`VecMDot()` 和 `VecNorm()` 外，PETSc 还提供这些操作的分阶段版本，使多个相互独立的内积和/或范数计算能够共用一次通信，从而提高并行效率。例如，可以先调用：

```
VecDot(Vec x, Vec y, PetscScalar *dot);
VecMDot(Vec x, PetscInt nv, Vec y[], PetscScalar *dot);
VecNorm(Vec x, NormType NORM_2, PetscReal *norm2);
VecNorm(Vec x, NormType NORM_1, PetscReal *norm1);
```

这段代码可以正常工作，但会执行四次独立的并行通信操作。也可以改用分阶段版本：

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

使用这段代码时，通信会推迟到第一次调用 `VecxxxEnd()` 时进行；届时，所有结果值会通过一次 MPI 归约完成通信。必须按照调用 `VecxxxBegin()` 的顺序调用对应的 `VecxxxEnd()`。如果调用顺序有误，PETSc 会报错并指出问题。此外，还提供了 `VecTDotBegin()` 和 `VecTDotEnd()`，以及 `VecMTDotBegin()` 和 `VecMTDotEnd()`。

对于 GPU 向量（如 CUDA 向量），数值计算默认在 GPU 上执行。标量结果（例如 `VecDot()` 的返回值）则存放在 CPU 内存中。

(sec_localglobal)=

## 局部/全局向量及向量间通信

许多 PDE 问题需要在每个 MPI 进程上使用幽灵值（ghost 值，也称晕值），有时还需要进行更一般的向量值并行通信。这些值用于在相应进程上执行函数求值。所需幽灵值的具体结构取决于所用网格类型。`DM` 为通信这些值提供统一的 API。下面以 `DMDA` 为例详细介绍这一概念。

每个 `DM` 对象都定义了两种向量的布局：分布式全局向量，以及包含适当幽灵点空间的局部向量。`DM` 对象提供这两种向量的大小和布局信息。用户可以调用以下例程，创建采用该 `DM` 布局的向量对象：

```
DMCreateGlobalVector(DM dm, Vec *g);
DMCreateLocalVector(DM dm, Vec *l);
```

这些向量通常用作构造局部和全局 PDE 解等对象的基础。如果程序还需要其他采用相同布局的向量，可以使用 `VecDuplicate()` 或 `VecDuplicateVecs()` 复制 `l` 或 `g` 来创建。

需要强调的是，`DM` 提供了在进程之间通信幽灵值所需的信息。在大多数情况下，多个不同的向量可以共享同一套通信信息，也就是说，它们可以共用同一个 `DM`。`DM` 对象的设计使这一点很容易实现：每个 `DM` 操作都可以作用于大小合适的向量。这些向量可以通过 `DMCreateLocalVector()` 或 `DMCreateGlobalVector()` 创建，也可以通过 `VecDuplicate()` 复制得到。

在许多应用的某些阶段，需要处理包含幽灵点的向量局部部分。可以通过以下两阶段命令，将全局向量散射到各进程对应的局部向量中：

```
DMGlobalToLocalBegin(DM dm, Vec g, InsertMode iora, Vec l);
DMGlobalToLocalEnd(DM dm, Vec g, InsertMode iora, Vec l);
```

这样可以让通信与计算重叠进行。`g` 和 `l` 分别是全局向量和局部向量，必须与相应的 `DM` 兼容；因此，它们应由 `DMCreateGlobalVector()` 和 `DMCreateLocalVector()` 创建，或通过 `VecDuplicate()` 复制这类向量得到。`InsertMode` 可以是 `ADD_VALUES`、`INSERT_VALUES` 或其他允许的值。

也可以使用以下命令，将局部向量散射到分布式全局向量中：

```
DMLocalToGlobal(DM dm, Vec l, InsertMode mode, Vec g);
```

也可以使用以下命令：

```
DMLocalToGlobalBegin(DM dm, Vec l, InsertMode mode, Vec g);
/* (Computation to overlap with communication) */
DMLocalToGlobalEnd(DM dm, Vec l, InsertMode mode, Vec g);
```

通常，此操作使用 `ADD_VALUES` 模式。若要向全局向量中插入值，应直接访问全局向量并写入这些值。

第三种 `DM` 散射操作，是将局部向量（其中的幽灵点可能包含无关值）散射到另一个局部向量，并使后者的幽灵点取值正确。此操作可通过以下命令完成：

```
DMLocalToLocalBegin(DM dm, Vec l1, InsertMode iora, Vec l2);
DMLocalToLocalEnd(DM dm, Vec l1, InsertMode iora, Vec l2);
```

由于局部向量 `l1` 和 `l2` 都必须与 `da` 兼容，因此应使用 `DMCreateLocalVector()` 创建它们，或使用 `VecDuplicate()` 复制此类向量。`InsertMode` 可以是 `ADD_VALUES` 或 `INSERT_VALUES`。

在大多数应用中，局部带幽灵点的向量只在用户进行“函数求值”时临时使用。PETSc 提供了一种简单轻量的方法来临时获取这些工作向量，并在不再需要时归还；获取和归还操作基本不消耗 CPU 时间。使用以下例程：

```
DMGetLocalVector(DM dm, Vec *l);
... use the local vector l ...
DMRestoreLocalVector(DM dm, Vec *l);
```

(sec_scatter)=

## 底层向量通信

大多数能够使用 `DM` 的 PETSc 用户无需使用本节后续介绍的底层例程，可以直接跳到 {any}`ch_matrices`。

为了便于创建通用的向量散射与收集操作（例如，为尚无 `DM` 的问题更新幽灵点），PETSc 通过 `IS` 类引入了*索引集*的概念。索引集是对整数索引集合的推广，可用于定义向量和矩阵上的散射、收集及类似操作。实现 `DMGlobalToLocal` 通信的许多底层代码都基于下文介绍的基础设施。

以下命令根据整数列表创建索引集：

```
ISCreateGeneral(MPI_Comm comm, PetscInt n, PetscInt *indices, PetscCopyMode mode, IS *is);
```

当 `mode` 为 `PETSC_COPY_VALUES` 时，此例程会复制整数数组 `indices` 中传入的 `n` 个索引。因此，用户应在不再需要该数组时将其释放，例如可在调用 `ISCreateGeneral()` 后立即释放。通信器 `comm` 应包含所有使用此 `IS` 的进程。

另一种常用的索引集由起始位置（`first`）和步长（`step`）定义，可通过以下命令创建：

```
ISCreateStride(MPI_Comm comm, PetscInt n, PetscInt first, PetscInt step, IS *is);
```

`n`、`first` 和 `step` 的含义与 MATLAB 表达式 `first:step:first+n*step` 相对应。

可以使用以下命令销毁索引集：

```
ISDestroy(IS &is);
```

在少数情况下，用户可能需要直接获取索引集中的信息。以下命令可用于此目的：

```
ISGetSize(IS is, PetscInt *size);
ISStrideGetInfo(IS is, PetscInt *first, PetscInt *stride);
ISGetIndices(IS is, PetscInt **indices);
```

函数 `ISGetIndices()` 返回一个指针，指向索引集中的索引列表。对于某些索引集，该函数会专门为本次调用生成一个临时索引数组。用户用完该数组后，应调用以下例程：

```
ISRestoreIndices(IS is, PetscInt **indices);
```

这样系统便能释放为生成索引列表而可能分配的空间。

可以使用以下命令创建块索引集：

```
ISCreateBlock(MPI_Comm comm, PetscInt bs, PetscInt n, PetscInt *indices, PetscCopyMode mode, IS *is);
```

此版本用于定义这样的操作：索引集中的每个元素都表示一个包含 `bs` 个向量条目的块。与前述例程类似的相关例程还包括
`ISBlockGetIndices()`, `ISBlockGetSize()`,
`ISBlockGetLocalSize()`, `ISGetBlockSize()`。

大多数 PETSc 应用程序使用特定的 `DM` 对象管理网格所需的通信细节。但在少数情况下，代码需要直接设置所需的通信模式，此时可使用 PETSc 的 `VecScatter`；对于向量以外的更一般数据，则可使用 `PetscSF`。可以选取一个向量的任意分量子集，并将其插入或累加到另一个向量的任意分量子集中。我们将这类操作称为*广义散射*；它们实际上结合了散射和收集操作。

要将一个向量中选定的分量复制到另一个向量，可使用以下命令：

```
VecScatterCreate(Vec x, IS ix, Vec y, IS iy, VecScatter *ctx);
VecScatterBegin(VecScatter ctx, Vec x, Vec y, INSERT_VALUES, SCATTER_FORWARD);
VecScatterEnd(VecScatter ctx, Vec x, Vec y, INSERT_VALUES, SCATTER_FORWARD);
VecScatterDestroy(VecScatter *ctx);
```

这里，`ix` 是源向量的索引集，`iy` 是目标向量的索引集。向量可以是并行向量，也可以是串行向量。要求只有两个：`ix` 和 `iy` 中的条目数相同，并且向量足够长，能够包含索引集引用的所有索引。如果 `x` 和 `y` 都是并行向量，则它们的通信器必须包含相同的进程集合，但进程的排列顺序可以不同。参数 `INSERT_VALUES` 表示将向量元素写入目标向量的指定位置，并覆盖该位置已有的值。若要累加分量而非插入分量，应使用 `ADD_VALUES`，而不是 `INSERT_VALUES`。还可以使用 `MAX_VALUES` 或 `MIN_VALUES`，使目标位置的值分别取其当前值与散射值中的最大值或最小值。

若要执行常规的收集操作，可将目标索引集 `iy` 设置为步长为 1 的步长索引集。类似地，若初始（发送）索引集是步长索引集，则可执行常规的散射操作。散射例程是集体操作（即，所有拥有并行向量的进程*都必须*调用这些例程）。从并行向量散射到串行向量时，每个进程都有自己的串行向量，并根据其索引集指定的位置接收值。反过来，从串行向量散射到并行向量时，每个进程都有自己的串行向量，向并行向量提供值。

*注意*：使用 `INSERT_VALUES` 时，如果不同进程向并行向量的同一分量提供了不同的值，最终插入哪个值并不确定。使用 `ADD_VALUES` 时，各进程提供的值会正确累加到相应位置。

有时需要“撤销”散射，即反向执行散射，交换发送方和接收方的角色。此时使用：

```
VecScatterBegin(VecScatter ctx, Vec y, Vec x, INSERT_VALUES, SCATTER_REVERSE);
VecScatterEnd(VecScatter ctx, Vec y, Vec x, INSERT_VALUES, SCATTER_REVERSE);
```

请注意，使用 `SCATTER_REVERSE` 选项时，必须交换这两个例程的前两个参数。

创建 `VecScatter` 对象后，只要向量具有相同的并行数据布局（即每个进程上的元素数相同），就可以将该对象用于这些向量，并以它们调用 `VecScatterBegin()` 和 `VecScatterEnd()`，而不必使用创建该对象时传入 `VecScatterCreate()` 的向量。通常，这些替代向量是通过对创建散射对象时使用的原始向量调用 `VecDuplicate()` 得到的。

`VecGetValues()` 只能访问向量中的本地值。若要获取其他进程上的值，应创建一个新向量用于存放这些分量，并执行相应的向量散射。例如，若要获取并行向量 `p` 的第 100 和第 200 个元素，可以使用下面的代码。该示例将这两个元素的值放入数组 `values`。执行后，每个进程都获得这两个元素的值；当然，也可以让各进程收集所需的任意元素，或者创建不含条目的索引集，使其不收集任何元素。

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

散射分为两个阶段，以便通信与计算能够重叠。`VecScatter` 上下文使散射的通信模式只需计算一次，之后即可重复使用。通常，建立散射所需的通信模式本身也需要通信，因此应尽可能重用这些信息。

散射为非结构化网格计算中所需的幽灵值通信提供了一种通用方法：先将全局向量散射到带幽灵值的局部工作向量中，在局部工作向量上执行计算，再将结果散射回全局解向量。最简单的情形可以写成：

```
VecScatterBegin(VecScatter scatter, Vec globalin, Vec localin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
VecScatterEnd(VecScatter scatter, Vec globalin, Vec localin, InsertMode INSERT_VALUES, ScatterMode SCATTER_FORWARD);
/* For example, do local calculations from localin to localout */
...
VecScatterBegin(VecScatter scatter, Vec localout, Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
VecScatterEnd(VecScatter scatter, Vec localout, Vec globalout, InsertMode ADD_VALUES, ScatterMode SCATTER_REVERSE);
```

此处对散射的用法类似于上文讨论的 `DMGlobalToLocal()` 和 `DMLocalToGlobal()`。

(sec_islocaltoglobalmap)=

### 局部到全局映射

处理向量的全局表示（通常是通过 `DMCreateGlobalVector()` 获得的向量）以及该向量包含局部计算所需幽灵点的局部表示（通过 `DMCreateLocalVector()` 获得）时，PETSc 提供了一些例程，可将索引从局部编号映射到 PETSc 的全局编号。上文介绍 `VecSetValuesLocal()` 时已展示过这类映射的用法。相关例程如下：

```
ISLocalToGlobalMappingCreate(MPI_Comm comm, PetscInt bs, PetscInt N, PetscInt* globalnum, PetscCopyMode mode, ISLocalToGlobalMapping* ctx);
ISLocalToGlobalMappingApply(ISLocalToGlobalMapping ctx, PetscInt n, PetscInt *in, PetscInt *out);
ISLocalToGlobalMappingApplyIS(ISLocalToGlobalMapping ctx, IS isin, IS* isout);
ISLocalToGlobalMappingDestroy(ISLocalToGlobalMapping *ctx);
```

这里 `N` 表示局部索引的数量，`globalnum` 存储每个局部编号对应的全局编号。`ISLocalToGlobalMapping` 是创建得到的 PETSc 对象，其中包含映射所需的信息，可通过 `ISLocalToGlobalMappingApply()` 或 `ISLocalToGlobalMappingApplyIS()` 应用映射。

注意，`ISLocalToGlobalMapping` 例程与 `AO` 例程的用途不同。前者用于将局部编号（包括 ghost 点）映射到全局编号；后者则用于在两种全局编号之间建立映射。许多应用程序会同时使用这两类例程：首先用 `AO` 将应用程序的全局排序（与并行处理等无关）映射到 PETSc 的排序方案，使每个进程拥有一段连续编号的索引。随后，为了在各进程上局部计算函数或雅可比矩阵，使用包含 ghost 点的局部编号方案；再通过 `ISLocalToGlobalMapping` 例程将这些局部编号映射回 PETSc 的全局编号。

如果给定一个全局编号下的块索引列表，可以调用以下例程：

```
ISGlobalToLocalMappingApplyBlock(ISLocalToGlobalMapping ctx, ISGlobalToLocalMappingMode type, PetscInt nin, PetscInt idxin[], PetscInt *nout, PetscInt idxout[]);
```

该例程会返回一个采用局部编号的新索引列表。与前面一样，`idxin` 中的负值不会进行映射。此外，如果将 `type` 设为 `IS_GTOLM_MASK`，则 `nout` 会被设为 `nin`，并且 `idxin` 中未出现在局部到全局映射中的全局编号会被替换为 -1。如果将 `type` 设为 `IS_GTOLM_DROP`，则 `idxin` 中未出现在映射中的索引不会写入 `idxout`，因此 `nout` 可能小于 `nin`。传入的数组必须足够大，能够容纳所有索引。可以先将 `idxout` 设为 `NULL` 调用 `ISGlobalToLocalMappingApplyBlock()`，以确定所需的数组长度（由 `nout` 返回）；分配足够的空间后，再次调用该例程以填入索引。

通常，使用局部节点编号而非全局节点编号向向量设置元素更为方便。例如，每个进程可以维护自己的顶点和单元子列表，并在局部为它们编号。要使用局部编号向向量设置值，必须先调用

```
VecSetLocalToGlobalMapping(Vec v, ISLocalToGlobalMapping ctx);
```

然后调用

```
VecSetValuesLocal(Vec x, PetscInt n, const PetscInt indices[], const PetscScalar values[], INSERT_VALUES);
```

此时，`indices` 中使用的是局部编号，而非全局编号；其取值范围为 $[0,n)$，其中 $n$ 是向量的局部大小。由 `DM` 获取的全局向量已由该 `DM` 提供全局到局部映射。

组装全局刚度矩阵时，可以使用全局索引调用 `MatSetValues()` 或 `MatSetValuesStencil()`。也可以调用以下例程，获取每个局部节点（包括 ghost 节点）对应的全局节点编号：

```
DMGetLocalToGlobalMapping(DM dm, ISLocalToGlobalMapping *map);
```

然后调用

```
VecSetLocalToGlobalMapping(Vec v, ISLocalToGlobalMapping map);
MatSetLocalToGlobalMapping(Mat A, ISLocalToGlobalMapping rmapping, ISLocalToGlobalMapping cmapping);
```

现在，可以使用局部编号调用 `VecSetValuesLocal()` 和 `MatSetValuesLocal()`，向向量和矩阵中添加条目。

示例
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES Tutorial ex5</a>
展示了如何使用 `DMDA` 求解非线性问题。对应的 Fortran 程序是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">SNES Tutorial ex5f90</a>；关于非线性求解器的讨论，见 {any}`ch_snes`。

(sec_vecghost)=

### 带 ghost 值存储空间的全局向量

上述用于非结构化网格的基本方法有两个小缺点：

- 需要额外的内存来存储局部工作向量 `localin`；它与 `globalin` 中的局部值重复。
- 需要额外的时间将局部值从 `localin` 复制到 `globalin`。

另一种做法是创建全局向量，并为 ghost 值预留空间。

```
VecCreateGhost(MPI_Comm comm, PetscInt n, PetscInt N, PetscInt nghost, PetscInt *ghosts, Vec *vv)
```

或

```
VecCreateGhostWithArray(MPI_Comm comm, PetscInt n, PetscInt N, PetscInt nghost, PetscInt *ghosts, PetscScalar *array, Vec *vv)
```

这里，`n` 是局部向量条目数，`N` 是全局向量条目数（也可以设为 `NULL`），`nghost` 是 ghost 条目数。数组 `ghosts` 的大小为 `nghost`，其中每个元素给出一个局部 ghost 位置对应的全局向量位置。对带 ghost 的向量调用 `VecDuplicate()` 或 `VecDuplicateVecs()`，生成的向量也会带有 ghost。

带 ghost 的向量在许多方面与 `VecCreateMPI()` 创建的其他 MPI 向量相同。不同之处在于，它还提供一种额外的“局部”表示，可用于访问 ghost 位置。可通过以下调用获取这种表示：

```
VecGhostGetLocalForm(Vec g,Vec *l);
```

向量 `l` 是并行向量 `g` 的顺序表示。两者共享同一数组空间，因此数值也相同；不过，`l` 还允许访问数组末尾之后的 ghost 值。访问 `l` 中的条目时使用元素和 ghost 的局部编号，访问 `g` 中的条目时则使用全局编号。

带 ghost 的向量通常按以下方式使用：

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

`VecGhostUpdateBegin()`和`VecGhostUpdateEnd()`与上面的`VecScatterBegin()`和`VecScatterEnd()`等价。不同之处在于，它们将数据散射到ghost位置时，无需复制已经就位的局部向量值。此外，用户无需分配局部工作向量，因为带ghost值的向量已预留了存放这些值的空间。

使用`INSERT_VALUES`和`SCATTER_FORWARD`，可以从相应进程正确更新ghost值。使用`ADD_VALUES`和`SCATTER_REVERSE`，则可以根据其他进程的ghost值更新向量的“局部”部分。例如，组装有限元载荷向量时就适合采用这种方式。`SCATTER_REVERSE`也可以与`MAX_VALUES`或`MIN_VALUES`搭配使用。

`DMPLEX`目前尚不支持带ghost值的向量与全局表示共享内存。这项功能仍在开发中；如果您对此感兴趣，请联系PETSc社区。

{any}`sec_partitioning`介绍了非结构化网格划分这一重要主题。

(sec_ao)=

## 应用编号映射

编写并行PDE代码时，顶点、自由度等对象可能有多种索引（编号）和排序方式，这会增加代码的复杂性。例如，网格生成器或划分器可能会重新排列节点编号，因此必须相应调整引用这些对象的其他数据结构；参见图{any}`fig_daao`。PETSc提供了多种工具来管理不同编号系统之间的映射。最基本的工具是`AO`（应用排序对象，application ordering），用于在不同的全局（跨进程）编号方案之间建立映射。

在许多应用中，用户需要采用一种或多种自由度、单元、节点等对象的排序（或编号）。并行环境下，这项工作更为复杂，因为单个进程无法保存不同排序之间映射的完整列表。此外，PETSc线性代数例程采用的排序（通常为连续编号范围）可能与应用所需的“自然”排序不一致。

PETSc提供了一些实用例程，帮助用户清晰、高效地处理不同排序。要定义一种新的应用排序（在PETSc中称为`AO`），可以调用：

```
AOCreateBasic(MPI_Comm comm, PetscInt n, const PetscInt apordering[], const PetscInt petscordering[], AO *ao);
```

数组`apordering`和`petscordering`分别列出应用排序中的整数及其在PETSc排序中的对应值。每个进程可以提供自己选定的排序子集，但不同进程提供的值不得重复。参数`n`表示本进程提供的值的数量。

例如，考虑一个长度为5的向量：应用排序中的节点0对应PETSc排序中的节点3；应用排序中的节点1、2、3、4分别对应PETSc排序中的节点2、1、4、0。可以将这种对应关系写为

$$
\{ 0, 1, 2, 3, 4 \}  \to  \{ 3, 2, 1, 4, 0 \}.
$$

用户可以通过多种方式创建 PETSc `AO` 映射。例如，使用两个进程时，可以在第一个进程上调用

```
AOCreateBasic(PETSC_COMM_WORLD, 2,{0, 3}, {3, 4}, &ao);
```

并在另一个进程上调用

```
AOCreateBasic(PETSC_COMM_WORLD, 3, {1, 2, 4}, {2, 1, 0}, &ao);
```

。

创建应用排序后，可以使用以下任一命令进行映射：

```
AOPetscToApplication(AO ao, PetscInt n, PetscInt *indices);
AOApplicationToPetsc(AO ao, PetscInt n, PetscInt *indices);
```

输入时，`n` 维数组 `indices` 指定待映射的索引；输出时，`indices` 中存放映射后的值。由于 `AO` 映射通常采用并行数据结构，因此所有调用过 `AOCreateBasic()` 的进程都必须调用这些例程；不能只让调用 `AOCreateBasic()` 时所用 MPI 通信器中的部分进程调用。

创建应用排序 `AO` 还可以使用以下例程：

```
AOCreateBasicIS(IS apordering, IS petscordering, AO *ao);
```

此例程使用索引集，而不是整数数组。

以下映射例程

```
AOPetscToApplicationIS(AO ao, IS indices);
AOApplicationToPetscIS(AO ao, IS indices);
```

这些例程可在不同排序之间映射索引集（`IS` 对象）。无论 `AO` 是通过 `AOCreateBasic()` 还是 `AOCreateBasicIS()` 创建的，都可以使用 `AOXxxToYyy()` 和 `AOXxxToYyyIS()` 例程。

应使用 `AODestroy(AO *ao)` 销毁 `AO` 上下文，并可使用 `AOView(AO ao,PetscViewer viewer)` 查看它。

虽然这里将两种排序称为“PETSc 排序”和“应用程序排序”，但用户可以将二者都用于应用程序排序，也可以通过创建多个 `AO` 上下文来维护多种排序之间的对应关系。

`AOxxToxx()` 例程允许输入整数数组中包含负值。负值不会被映射，而是保持不变。因此，可以用这些例程映射邻居列表；这类列表可能用负数表示因边界条件等原因不存在的邻居。

PETSc 用于管理并行向量（和矩阵）的全局排序通常与二维或三维数组的“自然”排序不同。为此，`DMDA` 结构提供了应用排序 `AO`（见 {any}`sec_ao`），用于在矩形网格的自然排序与 PETSc 的并行排序之间进行映射。可通过以下命令获取该排序上下文：

```
DMDAGetAO(DM dm, AO *ao);
```

图 {any}`fig_daao` 展示了分布在四个进程上的二维 `DMDA` 的两种排序。

:::{figure} /images/manual/danumbering.*
:alt: Natural Ordering and PETSc Ordering for a 2D Distributed Array (Four Processes)
:name: fig_daao

二维分布式数组的自然排序和 PETSc 排序（四个进程）
:::


(sec_petscsf)=

# PetscSF——低级 MPI 通信调用的替代方案

如上所述，`VecScatter` 对象可通过 `IS` 对象指定要从一个向量传递到另一个向量的元素，以及这些元素在目标向量中的插入位置，从而定义向量之间的并行通信。`PetscSF` 提供了类似但更通用的功能，可用于任意 MPI 数据类型的数组。

`PetscSF` 在 `rootdata` 和 `leafdata` 数组之间传递数据。`rootdata` 分布在各个 MPI 进程上，其元素由一个 `PetscSFNode` 结构体指定。该结构体包含元素所在的 MPI 进程 `rank`，以及该进程数组中的元素 `index`。

```
typedef struct {
  PetscInt rank;  /* MPI rank of owner */
  PetscInt index; /* Index of node on rank */
} PetscSFNode;
```

每个条目在其所属位置上只有一个所有者；与 PETSc 全局向量中每个条目都由唯一的 MPI 进程拥有的情形相同。

`leafdata` 类似于 PETSc 局部向量。每个 MPI 进程的 `leafdata` 数组都可以包含“幽灵值”，即与同一进程或其他 MPI 进程上 `leafdata` 数组中的其他位置相对应的值。所有这些对应的幽灵值都关联到 `rootdata` 中同一个根值。


下面通过一个示例说明如何使用 `PetscSF`。首先，我们构造一个数组，为该 MPI 进程上的每个叶条目指定其对应的根条目所在位置：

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

接下来，构造 `PetscSF`，封装通信所需的信息：

```
  PetscSF sf;

  PetscSFCreate(PETSC_COMM_WORLD, &sf);
  PetscSFSetFromOptions(sf);
  PetscSFSetGraph(sf, nroots, nleaves, NULL, PETSC_OWN_POINTER, roots, PETSC_OWN_POINTER);
  PetscSFSetUp(sf);
```

接下来，填入 `rootdata`：

```
  PetscInt    *rootdata, *leafdata;

  if (rank == 0) {
    rootdata[0] = 1;
    rootdata[1] = 2;
  } else {
    rootdata[0] = 3;
  }
```

最后，使用 `PetscSF` 将 `rootdata` 中的数据传递到 `leafdata`：

```
  PetscSFBcastBegin(sf, MPIU_INT, rootdata, leafdata, MPI_REPLACE);
  PetscSFBcastEnd(sf, MPIU_INT, rootdata, leafdata, MPI_REPLACE);
```

此时，MPI 进程 0 上的 `leafdata` 为 (1, 3, 2)，MPI 进程 1 上的 `leafdata` 为 (1, 2, 3)。

也可以使用以下方式将 `leafdata` 中的数据归约到 `rootdata`：

```
  PetscSFReduceBegin(sf, MPIU_INT, leafdata, rootdata, MPIU_SUM);
  PetscSFReduceEnd(sf, MPIU_INT, leafdata, rootdata, MPIU_SUM);
```

这里执行的归约操作（即 `PetscSFReduceBegin()` 的最后一个参数）是 `MPIU_SUM`。因此，`rootdata` 的每个元素最终等于该位置原有的值与所有关联叶节点值之和。归约后，MPI 进程 0 上的 `rootdata` 为 (3, 6)，MPI 进程 1 上的 `rootdata` 为 (9)。

如上例所示，`PetscSFBcastBegin()` 和 `PetscSFBcastEnd()`（以及其他 `PetscSF` 函数）也接受一个 `MPI_Op` 类型的归约操作参数，不过该参数几乎总是 `MPI_REPLACE`。

## 叶数据的非连续存储

在上面的示例中，`leafdata` 被视为一个连续数组，其元素位置从 0 到 `nleaves - 1`。调用 `PetscSFSetGraph()` 时传入 `NULL`，表示采用这种默认布局。更一般地，`leafdata` 中可以有一些元素不参与 `PetscSF` 操作。例如：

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

这表示 MPI 进程 0 上，`PetscSF` 通信会影响 `leafdata` 中位置为 (1, 2, 4) 的三个元素，因此 `leafdata` 的长度至少为 5。在 MPI 进程 1 上，来自 `roots` 中所列三个根的值会按相反顺序写入 `leafdata`。注意，在 MPI 进程 1 上提供 `leaves` 置换数组，等价于将 `roots` 中的三个值按相反顺序列出。

如果使用修改后的 `sf`，通过 `PetscSFBcastBegin()` 和 `PetscSFBcastEnd()` 重新执行最初的通信，则 `leavedata` 中的结果在 MPI 进程 0 上为 (x, 1, 3, x, 2)，在 MPI 进程 1 上为 (3, 2, 1)。其中，x 表示 `leafdata` 中未被修改的原有值。



## 在 GPU 上使用

`rootdata` 和 `leafdata` 可以位于 CPU 内存或 GPU 内存中。`PetscSF` 例程会自动检测内存类型，但调用 `CUDA` 或 `HIP` 例程（`cudaPointerGetAttributes()` 或 `hipPointerGetAttributes()`）来检测内存类型会产生不可忽略的开销。为避免这项开销，`PetscSF` 提供了 `PetscSFBcastWithMemTypeBegin()` 和 `PetscSFReduceWithMemTypeBegin()`，由用户提供内存类型信息。

## 收集叶数据，但不进行归约

有时需要收集每个根对应的 `leafdata` 元素，但不将这些元素归约为单个值。可以通过以下调用实现：

```
  PetscSFGatherBegin(sf, MPIU_INT, leafdata, multirootdata);
  PetscSFGatherEnd(sf, MPIU_INT, leafdata, multirootdata);
```

这里的 `multirootdata` 通常比 `rootdata` 大，其容量足以存储每个本地根对应的所有 `leaf` 的值。这些值按根连续存储；也就是说，`multirootdata` 中的数据排列如下：

```
(first leaf of first root, second leaf of first root, third leaf of first root, ..., last leaf of first root, first leaf of second root, second leaf of second root, ...)
```

每个本地根对应的叶数（有时称为根的度数）可以通过调用 `PetscSFComputeDegreeBegin()` 和 `PetscSFComputeDegreeEnd()` 获取。

可以通过以下调用将 `multirootdata` 中的数据发送到 `leafdata`：

```
  PetscSFScatterBegin(sf, MPIU_INT, multirootdata, leafdata);
  PetscSFScatterEnd(sf, MPIU_INT, multirootdata, leafdata);
```

## 优化的通信模式


使用 `PetscSFSetGraph()` 的一个性能缺点是，必须在数组中显式列出 `roots` 的所有项。
`PetscSFSetGraphWithPattern()` 则提供了另一种方式，可针对特定通信模式指定通信图。








