(ch_matrices)=

# 矩阵

PETSc 提供了多种矩阵实现，因为没有一种矩阵格式适合所有问题。目前，我们支持稠密存储和压缩稀疏行存储（包括顺序和并行版本），适用于基于 CPU 和 GPU 的矩阵，以及若干专用格式。还可以轻松添加其他专用格式。

本章总体介绍使用 PETSc 矩阵的基础知识
（无论选择何种特定格式），并讨论有关
高效使用几种简单单进程和并行矩阵类型的技巧。使用 PETSc 矩阵涉及以下操作：创建特定类型的矩阵、向其中插入值、处理矩阵、将矩阵用于各种计算，最后销毁矩阵。应用程序代码不需要知道或关心矩阵的特定存储格式。

(sec_matcreate)=

## 创建矩阵

与向量一样，PETSc 的 API 既允许用户指定矩阵创建过程的精确细节，也提供基于 `DM` 的创建例程，可为特定应用族自动处理大部分细节。这是通过

```
DMCreateMatrix(DM dm,Mat *A)
```

所创建矩阵的类型可以通过以下任一方式控制：

```
DMSetMatType(DM dm,MatType <MATAIJ or MATBAIJ or MATAIJCUSPARSE etc>)
```

或通过

```
DMSetFromOptions(DM dm)
```

以及选项数据库选项 `-dm_mat_type (aij|baij|aijcusparse|...)`。矩阵可以创建用于 CPU、GPU，以及同时用于 CPU 和 GPU。

`DM` 对象的创建在 {any}`sec_struct`、{any}`sec_unstruct`、{any}`sec_network` 中讨论。

## 底层矩阵创建例程

当对特定应用使用 `DM` 不切实际时，可以直接使用

```
MatCreate(MPI_Comm comm,Mat *A)
MatSetSizes(Mat A,PetscInt m,PetscInt n,PetscInt M,PetscInt N)
```

该例程在运行一个进程时生成顺序矩阵，在运行两个或更多进程时生成并行矩阵；特定矩阵格式由用户通过选项数据库命令设置。用户指定由 `M` 和 `N` 给出的全局矩阵维度，或由 `m` 和 `n` 给出的局部维度，而 PETSc 完全控制内存分配。该例程便于在各种矩阵类型之间切换，例如确定对某个应用最高效的格式。默认情况下，`MatCreate()` 采用稀疏 AIJ 格式，该格式在 {any}`sec_matsparse` 中详细讨论。有关可用矩阵格式的更多信息，请参见手册页。

## 组装（将值放入）矩阵

要在 CPU 上向矩阵插入或添加元素，可以调用以下例程的变体
`MatSetValues()`，即以下之一

```
MatSetValues(Mat A,PetscInt m,const PetscInt idxm[],PetscInt n,const PetscInt idxn[],const PetscScalar values[],INSERT_VALUES);
```

或

```
MatSetValues(Mat A,PetscInt m,const PetscInt idxm[],PetscInt n,const PetscInt idxn[],const PetscScalar values[],ADD_VALUES);
```

该例程插入或添加一个逻辑上稠密的子块，其维度为
`m*n`，放入矩阵中。整数索引 `idxm` 和 `idxn`，
分别表示要插入的全局行号和列号。
`MatSetValues()` 使用标准 C 约定，其中行和
列矩阵索引从零开始，*无论使用何种编程语言*。数组 `values` 在逻辑上是二维的，包含要插入的值。默认情况下，值按行主序给出，这与 Fortran 约定相反，意味着要放入行 `idxm[i]` 和列
`idxn[j]` 的值位于 `values[i*n+j]` 中。为了允许插入
按列主序的值，可以调用命令

```
MatSetOption(Mat A,MAT_ROW_ORIENTED,PETSC_FALSE);
```

*警告*：若干稀疏实现目前*不*
支持面向列的选项。

这种记号对任何人都不应神秘。例如，在使用 MATLAB 时将一个矩阵插入另一个矩阵，可以使用命令
`A(im,in) = B;`，其中 `im` 和 `in` 包含用于
行和列的索引。此操作与上文对以下内容的调用相同：
`MatSetValues()`.

当使用块压缩稀疏行矩阵格式（`MATSEQBAIJ` 或 `MATMPIBAIJ`）时，可以更高效地使用块变体 `MatSetValuesBlocked()` 或
`MatSetValuesBlockedLocal()`.

函数 `MatSetOption()` 接受若干其他输入；详情请参见手册页。

矩阵元素插入或添加到矩阵后，必须经过处理（也称为“组装”）才能使用。用于矩阵处理的例程是

```
MatAssemblyBegin(Mat A,MAT_FINAL_ASSEMBLY);
MatAssemblyEnd(Mat A,MAT_FINAL_ASSEMBLY);
```

通过在这两个调用之间放置其他代码，用户可以在消息传输期间执行计算。对 `MatSetValues()` 使用 `INSERT_VALUES` 和 `ADD_VALUES` 选项的调用*不能*在没有插入组装例程调用的情况下混合使用。对于此类中间组装调用，第二个例程参数通常应为 `MAT_FLUSH_ASSEMBLY`，这会省略完整组装过程的一些工作。`MAT_FINAL_ASSEMBLY` 仅在矩阵使用前的最后一次矩阵组装中需要。

尽管可以向PETSc矩阵中插入值而不考虑最终由哪个进程存储它们，但出于效率原因，我们通常建议在它们最终将被存储的进程上生成大多数元素。为帮助应用程序员完成这项任务，对于按范围分布在各个进程上的矩阵，该例程

```
MatGetOwnershipRange(Mat A,PetscInt *first_row,PetscInt *last_row);
```

通知用户从`first_row`到`last_row-1`的所有行
（因为在`last_row`中返回的值比全局
最后一个本地行的索引多一）将存储在本地进程上。

如果`Mat`是从`DM`（带有`DMCreateMatrix()`）获得的，则范围值由特定的`DM`确定。如果`Mat`是直接创建的，则范围值由传递给`MatSetSizes()`或`MatCreateAIJ()`的本地大小确定（以及其他`MatType`的此类低层函数）。如果`PETSC_DECIDE`被作为本地大小传递，则向量使用`PetscSplitOwnership()`的默认范围值。对于某些`DM`，例如`DMDA`，最好使用`DM`特定的例程，例如`DMDAGetGhostCorners()`，来确定矩阵中的本地值。有关行和列布局的完整详细信息，请参见{any}`sec_matlayout`。

在稀疏矩阵实现中，一旦调用了组装例程，矩阵就会被压缩，并可用于矩阵-向量乘法等。任何预分配的非零空间，如果没有通过调用`MatSetValues()`或相关例程填充，则在用`MAT_FINAL_ASSEMBLY`组装时会被压缩掉。如果打算以后使用该额外空间，请确保在用`MAT_FINAL_ASSEMBLY`组装之前插入显式零，以便该空间不会被压缩掉。一旦矩阵组装完成，插入新值将代价高昂，因为需要复制并可能进行内存分配。

可以重复组装保持相同非零模式的矩阵（例如在非线性或时间相关问题中）。在可能的情况下，数据结构和通信信息将在连续步骤中被重用（而不是重新生成），从而提高效率。参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex5.c.html">KSP Tutorial ex5</a>
有关使用相同矩阵数据结构求解两个线性方程组的简单示例。

对于与`DMDA`相关联的矩阵，有一个基于模板概念提供数值的更高层接口。用法请参见`MatSetValuesStencil()`的手册页。

对于GPU，应使用例程`MatSetPreallocationCOO()`和`MatSetValuesCOO()`来进行高效的矩阵组装，而不是`MatSetValues()`。

现在我们介绍各种PETSc矩阵族。`DMCreateMatrix()`自动管理预分配过程（下面介绍），因此许多用户无需担心预分配过程的细节。

(sec_matlayout)=

### 矩阵和向量的布局与存储位置

PETSc矩阵在MPI进程间的布局由两件事定义

- 矩阵-向量乘积 y = A * x 计算中两个兼容向量的布局，以及
- 矩阵各部分在MPI进程间存储的内存位置。

PETSc向量在每个MPI进程上总是存储一段连续的向量条目。第一个秩的条目从0到`rend1` - 1，下一个秩的条目从`rend1`到`rend2` - 1，依此类推。因此每个秩的所有权范围是从`rstart`到`rend`，这些值可以通过`VecGetOwnershipRange`(`Vec` x, `PetscInt` * `rstart`, `PetscInt` * `rend`)获得。每个PETSc `Vec`都有一个包含此信息的`PetscLayout`对象。

所有PETSc矩阵都有两个`PetscLayout`s，它们定义乘积 y = A * x 中 y 和 x 的向量布局。它们的所有权范围信息可以通过`MatGetOwnershipRange()`、`MatGetOwnershipRangeColumn()`、`MatGetOwnershipRanges()`和`MatGetOwnershipRangesColumn()`获得。注意`MatCreateVecs()`提供两个具有关联向量兼容布局的向量。

对于大多数PETSc矩阵（不包括`MATELEMENTAL`和`MATSCALAPACK`），通过`MatGetOwnershipRange()`获得的行所有权范围也定义了矩阵条目的存储位置；行`rstart`到`rend - 1`的矩阵条目存储在相应的MPI进程上。对于其他矩阵，每个矩阵条目存储的秩更复杂；有关存储位置的信息可以通过`MatGetOwnershipIS()`获得。注意，对于大多数PETSc矩阵，由`MatGetOwnershipIS()`返回的值与由`MatGetOwnershipRange()`返回的值相同，并且
`MatGetOwnershipRangeColumn()`.

PETSc对象`PetscLayout`包含由`VecGetOwnershipRange()`以及`MatGetOwnershipRange()`、`MatGetOwnershipRangeColumn()`提供的所有权信息。每个向量有一个布局，可通过`VecGetLayout()`和`MatGetLayouts()`获得。布局支持例程`PetscLayoutGetLocalSize()`、`PetscLayoutGetSize()`、`PetscLayoutGetBlockSize()`、`PetscLayoutGetRanges()`、`PetscLayoutCompare()`以及各种创建例程。这些由`Vec`和`Mat`使用，因此很少直接需要。最后，`PetscSplitOwnership()`是一个实用例程，它执行与`PetscLayout`相同的所有权范围拆分。

(sec_matsparse)=

### 稀疏矩阵

PETSc中的默认矩阵表示是通用稀疏AIJ格式（也称为压缩稀疏行格式，CSR）。本节讨论针对大规模应用*高效*使用该矩阵格式的技巧。其他格式
（例如块压缩行和块对称存储，它们
对于每个节点有多个自由度的问题通常效率高得多）将在下面讨论。初学者起初不必关心这些细节，可以直接转到{any}`sec_matoptions`。然而，当应用代码发展到针对效率进行调优和/或生成计时结果的阶段时，阅读这些信息是*至关重要的*。

#### 顺序AIJ稀疏矩阵

在PETSc AIJ矩阵格式中，我们按行存储非零元素，同时存储相应列号数组和指向每行开头的指针数组。注意对角线矩阵元素与其余非零元素一起存储（不单独存储）。

要创建顺序AIJ稀疏矩阵`A`，其有`m`行和
`n`列，可使用命令

```
MatCreateSeqAIJ(PETSC_COMM_SELF,PetscInt m,PetscInt n,PetscInt nz,PetscInt *nnz,Mat *A);
```

其中`nz`或`nnz`可用于预分配矩阵内存，如下所述。用户可设置`nz=0`和`nnz=NULL`供PETSc控制所有矩阵内存分配。

顺序和并行AIJ矩阵存储格式默认采用
*i节点*（相同节点）（当可能时）。我们搜索连续的
具有相同非零结构的行，从而重用矩阵信息以提高效率。相关选项数据库键为
`-mat_no_inode`（不使用i节点）和`-mat_inode_limit limit`
（设置i节点限制（最大限制=5））。注意具有单个自由度
每个网格节点的问题将自动不使用i节点。

AIJ格式的内部数据表示采用从零开始的索引。

#### 顺序AIJ稀疏矩阵的内存预分配

分配新内存并从旧存储复制到新存储的动态过程*本质上非常昂贵*。因此，要在组装AIJ矩阵时获得良好性能，预分配稀疏矩阵所需的内存至关重要。用户可通过`MatCreateSeqAIJ()`预分配矩阵内存有两种选择。

可以使用标量`nz`指定每行预期的非零元素数。如果整个矩阵中每行的非零元素数大致相同（或作为预分配的快速简便第一步），这通常没问题。如果低估了给定行中实际的非零元素数，那么在组装过程中PETSc将自动分配所需的额外空间。然而，这种额外的内存分配会减慢计算。

如果不同行的非零元素数差异很大，应尝试用可选数组`nnz`（长度为`m`）指出各行（几乎）确切的预期元素数，其中
`m`是行数，例如

```
PetscInt nnz[m];
nnz[0] = <nonzeros in row 0>
nnz[1] = <nonzeros in row 1>
....
nnz[m-1] = <nonzeros in row m-1>
```

在这种情况下，如果`nnz`估计正确，组装过程将不需要额外的内存分配。然而，如果
`nnz`估计不正确，PETSc将自动获取
所需的额外空间，但效率略有损失。

如果各行非零元素数变化很大，使用数组`nnz`预分配内存对于高效矩阵组装尤为重要。通常可以通过预先知道问题结构（例如结构化网格上有限差分问题的模板）或通过使用与常规矩阵组装类似的代码段预计算信息来设置`nnz`。确定`nnz`数组的开销与固有昂贵的
`malloc`和数据移动（动态分配所需）的开销相比将相当小
在矩阵组装期间。如果不知道确切值，总是高估
（额外空间比空间不足更便宜）。

因此，当组装各行非零元素数差异很大的稀疏矩阵时，对于有限差分方法，可以按如下步骤进行：

1. 分配整数数组`nnz`。
2. 遍历网格，统计
   与各网格点关联的行的预期非零元素数。
3. 通过`MatCreateSeqAIJ()`或替代方式创建稀疏矩阵。
4. 遍历网格，生成矩阵元素并插入矩阵
   通过`MatSetValues()`。

对于（基于顶点的）有限元类型计算，类似过程如下：

1. 分配整数数组`nnz`。
2. 遍历顶点，计算邻居顶点数，该数
   确定相应矩阵
   行的非零元素数。
3. 通过`MatCreateSeqAIJ()`或替代方式创建稀疏矩阵。
4. 遍历单元，生成矩阵元素并插入矩阵
   通过`MatSetValues()`。

`-info`选项使例程`MatAssemblyBegin()`和
`MatAssemblyEnd()`打印关于预分配成功与否的信息
考虑以下针对`MATSEQAIJ`矩阵格式的示例：

```
MatAssemblyEnd_SeqAIJ:Matrix size 10 X 10; storage space:20 unneeded, 100 used
MatAssemblyEnd_SeqAIJ:Number of mallocs during MatSetValues is 0
```

第一行表明用户预分配了120个空间但只使用了100个。第二行表明用户预分配了足够空间，因此PETSc无需在内部额外分配空间（一项昂贵的操作）。在下一个示例中，用户没有预分配足够空间，表现为malloc次数非常大（不利于效率）：

```
MatAssemblyEnd_SeqAIJ:Matrix size 10 X 10; storage space:47 unneeded, 1000 used
MatAssemblyEnd_SeqAIJ:Number of mallocs during MatSetValues is 40000
```

尽管乍看之下这种预先确定矩阵结构的过程似乎不寻常，但它们实际上非常高效，因为它们避免了动态构建矩阵数据结构的需求，而后者可能非常昂贵。

#### 并行 AIJ 稀疏矩阵

采用 AIJ 格式的并行稀疏矩阵可以使用以下命令创建

```
MatCreateAIJ(MPI_Comm comm,PetscInt m,PetscInt n,PetscInt M,PetscInt N,PetscInt d_nz,PetscInt *d_nnz, PetscInt o_nz,PetscInt *o_nnz,Mat *A);
```

`A` 是新创建的矩阵，而参数 `m`、`M` 和
`N` 分别表示本地行数和全局行数
和列数。在 PETSc 分区方案中，所有矩阵列都是本地的，`n` 是对应于并行向量本地部分的列数。本地或全局参数都可以替换为 `PETSC_DECIDE`，以便 PETSc 确定它们。矩阵在每个进程上以固定的行数存储，由 `m` 给出，或者如果 `m` 是，则由 PETSc 确定
`PETSC_DECIDE`.

如果 `PETSC_DECIDE` 没有用于参数 `m` 和 `n`，那么用户必须确保它们的选择与向量兼容。为此，首先考虑矩阵-向量乘积
$y = A x$。在矩阵创建例程中使用的 `m`
`MatCreateAIJ()` 必须与向量创建中使用的本地大小匹配
例程 `VecCreateMPI()` 用于 `y`。同样，所使用的 `n` 必须与在 `VecCreateMPI()` 中用于 `x` 的本地大小匹配。

用户必须设置 `d_nz=0`、`o_nz=0`、`d_nnz=`NULL 和
`o_nnz=NULL`，以便 PETSc 控制矩阵内存的动态分配
空间。类似于例程的 `nz` 和 `nnz`
`MatCreateSeqAIJ()`，这些参数可选地指定非零
信息，用于对角线（`d_nz` 和 `d_nnz`）和非对角线
（`o_nz` 和 `o_nnz`）部分。对于方阵全局
矩阵，我们将每个进程的对角线部分定义为其本地行及对应列（一个方子矩阵）；每个进程的非对角线部分包含本地矩阵的其余部分（一个矩形子矩阵）。MPI 通信器中的秩决定了块的绝对顺序。也就是说，在给定给 `MatCreateAIJ()` 的通信器中秩为 0 的进程包含矩阵的顶部行；该通信器中的第 i$^{th}$ 个进程包含矩阵的第 i$^{th}$ 个块。

#### 并行 AIJ 稀疏矩阵的内存预分配

如上所述，内存预分配对于在矩阵组装期间获得良好性能至关重要，因为这减少了所需的分配和复制次数。我们给出一个三进程的示例，以说明如何对 `MATMPIAIJ` 矩阵格式进行此操作。考虑一个 8×8 矩阵，默认分区为第一个进程三行、第二个进程三行、第三个进程两行。

$$
\left( \begin{array}{cccccccccc}
1  & 2  & 0  & | & 0  & 3  & 0  & |  & 0  & 4  \\
0  & 5  & 6  & | & 7  & 0  & 0  & |  & 8  & 0 \\
9  & 0  & 10 & | & 11 & 0  & 0  & |  & 12 & 0  \\
\hline \\
13 & 0  & 14 & | & 15 & 16 & 17 & |  & 0  & 0  \\
0  & 18 & 0  & | & 19 & 20 & 21 & |  & 0  & 0 \\
0  & 0  & 0  & | & 22 & 23 & 0  & |  & 24 & 0 \\
\hline \\
25 & 26 & 27 & | & 0  & 0  & 28 & |  & 29 & 0 \\
30 & 0  & 0  & | & 31 & 32 & 33 & |  & 0  &34
\end{array} \right)
$$

第一个进程上的“对角线”子矩阵 `d` 由下式给出

$$
\left( \begin{array}{ccc}
1  & 2  & 0  \\
0  & 5  & 6  \\
9  & 0  & 10
\end{array} \right),
$$

而“非对角线”子矩阵 `o` 由下式给出

$$
\left( \begin{array}{ccccc}
 0  & 3  & 0   & 0  & 4  \\
 7  & 0  & 0   & 8  & 0  \\
 11 & 0  & 0   & 12 & 0  \\
\end{array} \right).
$$

对于第一个进程，可以将 `d_nz` 设置为 2（因为每行有 2 个非零元），或者，将 `d_nnz` 设置为 $\{2,2,2\}.$ 该
`o_nz` 可以设置为 2，因为 `o` 矩阵的每行有 2 个
非零元，或者 `o_nnz` 可以设置为 $\{2,2,2\}$。

对于第二个进程，`d` 子矩阵由下式给出

$$
\left( \begin{array}{cccccccccc}
 15 & 16 & 17 \\
 19 & 20 & 21 \\
 22 & 23 & 0
\end{array} \right) .
$$

因此，可以将 `d_nz` 设置为 3，因为每行中非零元的最大数量为 3，或者也可以将 `d_nnz` 设置为
$\{3,3,2\}$，从而表明前两行将有
3 个非零元，而第三行有 2 个。第二个进程对应的 `o` 子矩阵是

$$
\left( \begin{array}{cccccccccc}
13 & 0  & 14 &  0  & 0  \\
0  & 18 & 0  &  0  & 0 \\
0  & 0  & 0  &  24 & 0 \\
\end{array} \right)
$$

因此可以将 `o_nz` 设置为 2 或将 `o_nnz` 设置为 {2,1,1}。

请注意，用户从不直接操作 `d` 和 `o` 子矩阵，除非如上所述预分配存储空间。此外，用户无需预分配完全正确的空间量；只要给出足够接近的估计，矩阵组装的高效率就会保持。

如上所述，选项 `-info` 将打印有关矩阵组装期间预分配成功与否的信息。对于
`MATMPIAIJ` 和 `MATMPIBAIJ` 格式，PETSc 还将列出
每个进程所拥有的、在不同进程上生成的元素数量。例如，以下语句

```
MatAssemblyBegin_MPIAIJ:Stash has 10 entries, uses 0 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 3 entries, uses 0 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 5 entries, uses 0 mallocs
```

表明在不同进程上生成的值非常少。另一方面，以下语句

```
MatAssemblyBegin_MPIAIJ:Stash has 100000 entries, uses 100 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 77777 entries, uses 70 mallocs
```

表明许多值在“错误”的进程上生成。这种情况可能非常低效，因为将值传输到“正确”进程通常代价高昂。通过使用命令
`MatGetOwnershipRange()` 在应用程序代码中，用户应该能够
在拥有进程上生成大多数条目。

*注意*：在“错误”进程上生成一些条目是可以的。
通常，这可以产生更清晰、更简单、更少错误的代码。绝不应为了使所有值都在本地生成而将代码过度复杂化。相反，应组织代码，使*大多数*值在本地生成。

例程 `MatCreateAIJCUSPARSE()` 允许为 NVIDIA 系统创建基于 GPU 的矩阵。
`MatCreateAIJHIPSPARSE()` 为 AMD GPU 创建矩阵。
`MatCreateAIJKokkos()` 可以创建用于 CPU、OpenMP、NVIDIA、AMD 或基于 Intel 的 GPU 系统的矩阵。

有时难以高效地计算所需的预分配信息，因此 PETSc 提供了一个特殊的 `MatType`、`MATPREALLOCATOR`，有助于使计算此信息更加直接。首先创建这种类型的矩阵，然后使用与实际计算矩阵数值时相同的代码，为该矩阵调用 `MatSetValues()`，而无需提供任何预分配信息（无需提供矩阵数值）。完成此操作后，使用 `MatPreallocatorPreallocate()` 将累积的预分配信息提供给将用于计算的实际矩阵。我们希望将来简化此过程，允许移除 `MATPREALLOCATOR`，而是直接允许在任何矩阵类型的首次组装期间自动使用其高效插入过程，而无需详细的预分配信息。

有关 PETSc 中可用的矩阵类型表，请参见 {any}`doc_matrix`。

(sec_matlmvm)=

#### 有限内存变度量（LMVM）矩阵

变度量方法，也称为拟牛顿法，常用于求根问题，并基于割线条件通过顺序非线性更新来近似雅可比矩阵或其逆矩阵。有限内存变体不存储完整的显式雅可比矩阵，而是基于固定数量的存储更新向量来计算前向乘积和逆应用。

```{list-table} PETSc LMVM 矩阵实现。
:name: tab_matlmvmimpl
:header-rows: 1

* - 方法
  - PETSc 类型
  - 名称
  - 属性
* - "好" Broyden   {cite}`keyprefix-griewank2012broyden`
  - `MATLMVMBrdn`
  - `lmvmbrdn`
  - 方阵
* - "坏" Broyden {cite}`keyprefix-griewank2012broyden`
  - `MATLMVMBadBrdn`
  - `lmvmbadbrdn`
  - 方阵
* - 对称秩-1 {cite}`keyprefix-nocedal2006numerical`
  - `MATLMVMSR1`
  - `lmvmsr1`
  - 对称
* - Davidon-Fletcher-Powell（DFP）{cite}`keyprefix-nocedal2006numerical`
  - `MATLMVMDFP`
  - `lmvmdfp`
  - SPD
* - 稠密 Davidon-Fletcher-Powell（DFP）{cite}`keyprefix-ErwayMarcia2017`
  - `MATLMVMDDFP`
  - `lmvmddfp`
  - SPD
* - Broyden-Fletcher-Goldfarb-Shanno（BFGS）{cite}`keyprefix-nocedal2006numerical`
  - `MATLMVMBFGS`
  - `lmvmbfgs`
  - SPD
* - 稠密 Broyden-Fletcher-Goldfarb-Shanno（BFGS）{cite}`keyprefix-ErwayMarcia2017`
  - `MATLMVMDBFGS`
  - `lmvmdbfgs`
  - SPD
* - 稠密拟牛顿
  - `MATLMVMDQN`
  - `lmvmdqn`
  - SPD
* - 受限 Broyden 族 {cite}`keyprefix-erway2017solving`
  - `MATLMVMSymBrdn`
  - `lmvmsymbrdn`
  - SPD
* - 受限 Broyden 族（全内存对角线）
  - `MATLMVMDiagBrdn`
  - `lmvmdiagbrdn`
  - SPD
```

PETSc 实现了上表中列出的七种不同的 LMVM 矩阵。它们可以使用
`MatCreate()` 和 `MatSetType()` 工作流来创建，并共享若干
公共接口函数。我们将在下面回顾最重要的几个：

- `MatLMVMAllocate(Mat B, Vec X, Vec F)` – 创建内部数据
  结构，用于存储非线性更新并计算
  前向/逆应用。`X` 向量定义求解
  空间，而 `F` 定义用于更新历史的函数空间
  更新。
- `MatLMVMUpdate(Mat B, Vec X, Vec F)` – 将非线性更新应用于
  近似雅可比矩阵，使得 $s_k = x_k - x_{k-1}$ 和
  $y_k = f(x_k) - f(x_{k-1})$，其中 $k$ 是
  更新的索引。
- `MatLMVMReset(Mat B, PetscBool destructive)` – 清空
  累积的非线性更新，并将矩阵重置到初始
  状态。如果 `destructive = PETSC_TRUE`，该重置还会销毁
  内部数据结构，并且需要另一次分配调用
  之后矩阵才能被更新并用于乘积和求解。
- `MatLMVMSetJ0(Mat B, Mat J0)` – 定义初始雅可比矩阵，以
  将更新应用于其上。如果未提供初始雅可比矩阵，则更新
  应用于单位矩阵。

LMVM 矩阵可以通过以下方式以前向模式应用于向量：
`MatMult()` 或 `MatMultAdd()`，以及通过以下方式以逆模式：
`MatSolve()`。它们还支持 `MatCreateVecs()`、`MatDuplicate()`
和 `MatCopy()` 操作。

受限 Broyden 族、DFP 和 BFGS 方法（包括其稠密版本）还实现了特殊的雅可比矩阵初始化和缩放选项，可通过
`-mat_lmvm_scale_type (none|scalar|diagonal)` 使用。我们描述这些
选择如下：

- `none` – 将初始雅可比矩阵设置为等于单位
  矩阵。在获得搜索
  方向或更新近似时不需要额外计算。然而，
  使牛顿解收敛所需的函数评估次数
  通常远大于使用其他
  初始化时所需的次数。

- `scalar` – 将初始雅可比矩阵定义为
  单位矩阵的标量倍数。标量值 $\sigma$ 通过求解
  一维优化问题来选择

  $$
  \min_\sigma \|\sigma^\alpha Y - \sigma^{\alpha - 1} S\|_F^2,
  $$

  其中 $S$ 和 $Y$ 是其列包含
  更新向量 $s_k$ 和 $y_k$ 的子集的矩阵，并且
  $\alpha \in [0, 1]$ 由用户通过
  `-mat_lmvm_alpha` 定义，并且对每个 LMVM
  实现具有不同的默认值（例如：BFGS 的默认 $\alpha = 1$ 产生
  众所周知的 $y_k^T s_k / y_k^T y_k$ 标量初始化）。
  要在 $S$ 和 $Y$
  矩阵中使用的更新数量默认为 1（即：仅最新更新），并且可以
  通过 `-mat_lmvm_sigma_hist` 更改。此技术受
  Gilbert 和 Lemarechal {cite}`keyprefix-gilbert-lemarechal` 启发。

- `diagonal` – 使用全内存受限 Broyden 更新公式
  来构造用于雅可比矩阵初始化的对角矩阵。
  尽管使用了全内存公式，实际内存
  占用仅限于表示对角线的向量
  以及其构造中使用的一些额外工作向量。
  对角线项还会按照以下建议在每次更新时重新缩放：
  {cite}`keyprefix-gilbert-lemarechal`。此初始化需要
  在可用选择中计算量最大，但通常
  导致函数
  求值次数显著减少，这些求值用于计算解。

稠密实现在数值上等价于DFP和BFGS，但它们以存储{cite}`keyprefix-ErwayMarcia2017`为代价尽量最小化内存传输。通常，DFP和BFGS的稠密形式`MATLMVMDDFP`和`MATLMVMDBFGS`在CPU和GPU上都应比经典递归版本更快。需要注意，稠密BFGS的`MatMult`和稠密DFP的`MatSolve`需要Cholesky分解；如果使用除`none`之外的Jacobian选项，这可能在数值上不稳定。因此，默认实现启用经典递归算法以避免Cholesky分解。该选项可通过
`-mat_lbfgs_recursive`和`-mat_ldfp_recursive`进行切换。

稠密拟牛顿，`MATLMVMDQN`是一种实现，它使用
`MatSolve`（来自`MATLMVMDBFGS`）作为其`MatSolve`，并使用
`MatMult`（来自`MATLMVMDDFP`）作为其`MatMult`。它可以
被视为一种混合实现，以避免递归实现和Cholesky分解，以数值精度换取性能。

注意，用户通过`MatLMVMSetJ0()`提供的初始Jacobian会覆盖并禁用所有内置初始化方法。

(sec_matdense)=

### 稠密矩阵

PETSc同时提供串行和并行稠密矩阵格式，其中每个进程按通常的Fortran风格将条目存储在列主序数组中。要创建串行稠密PETSc矩阵`A`（维度为`m`乘`n`），用户应调用

```
MatCreateSeqDense(PETSC_COMM_SELF,PetscInt m,PetscInt n,PetscScalar *data,Mat *A);
```

变量`data`使用户能够可选地提供矩阵存储数据的位置（面向希望自行分配存储空间的Fortran用户）。大多数用户只需将
`data`设为`NULL`，以便PETSc控制矩阵内存分配。要
创建并行稠密矩阵`A`，用户应调用

```
MatCreateDense(MPI_Comm comm,PetscInt m,PetscInt n,PetscInt M,PetscInt N,PetscScalar *data,Mat *A)
```

参数`m`、`n`、`M`和`N`分别表示局部行数和列数以及全局行数和列数。局部或全局参数都可以替换为
`PETSC_DECIDE`，以便PETSc确定它们。矩阵是
在每个进程上以固定行数存储，该行数由`m`给出；若`m`为`PETSC_DECIDE`，则由PETSc确定。

PETSc不提供并行稠密直接求解器，而是与提供这些求解器的外部软件包接口。我们的重点是稀疏迭代求解器。

(sec_matnest)=

### 块矩阵

当耦合具有不同含义的变量时会出现块矩阵，尤其是在求解带约束的问题（例如不可压缩流）和“多物理”问题时。通常块的数量很少，并且每个块都并行划分。我们以一个
我们以一个$3\times 3$系统为例，其分量标记为$a,b,c$。通过
对未知数的某种编号，该矩阵可写为

$$
\left( \begin{array}{ccc}
    A_{aa} & A_{ab} & A_{ac} \\
    A_{ba} & A_{bb} & A_{bc} \\
    A_{ca} & A_{cb} & A_{cc}
  \end{array} \right) .
$$

该矩阵有两种根本不同的存储方式：作为单个已组装稀疏矩阵，其中所有块的条目合并在一起（“整体式”），或作为每个块单独的已组装矩阵（“嵌套式”）。这些格式根据所执行的操作具有不同的性能特征。特别是，许多预条件器需要整体式格式，但某些对求解块系统非常有效的预条件器（见{any}`sec_block_matrices`）在使用嵌套格式时更高效。为了保持灵活性，我们希望能够在整体式和嵌套式两种格式下使用相同的代码组装块矩阵。此外，出于软件可维护性和测试考虑，尤其是在多物理背景下不同小组可能负责组装各个块，最好能够使用完全相同的代码独立组装单个块，并将其作为更大系统的一部分进行组装。为此，我们引入{numref}`fig_localspaces`所示的四个空间。

- 整体式全局空间是Krylov和
  Newton求解器运行的空间，并在整个
  块系统上具有集体语义。
- 分裂全局空间将各块分开，但每个分裂仍
  具有集体语义。
- 分裂局部空间添加幽灵点并分离各块。
  在此空间中的操作可以在没有并行
  通信的情况下执行。这通常是最自然的，也无疑是最
  强大的矩阵组装代码空间。
- 整体式局部空间可以看作是在
  整体式全局空间上添加幽灵点，但通常更自然地将其
  简单地用作每个进程上分裂局部空间的拼接。
  通常不会在此
  空间中显式操作向量或矩阵（至少在组装期间不会），但它对于
  声明正在组装矩阵的哪一部分很有用。

:::{figure} /images/manual/localspaces.svg
:alt: The relationship between spaces used for coupled assembly.
:name: fig_localspaces

用于耦合组装的空间之间的关系。
:::

与格式无关的组装的关键是函数

```
MatGetLocalSubMatrix(Mat A,IS isrow,IS iscol,Mat *submat);
```

其提供“视图”`submat`以进入在整体全局空间中作用的矩阵`A`。`submat`从由`iscol`定义的分裂局部空间变换到由定义的分裂局部空间
`isrow`定义的拆分局部空间。索引集指定整体局部
空间中`submat`应操作的部分。如果使用嵌套矩阵格式，则`MatGetLocalSubMatrix()`找到嵌套块并返回它而不进行任何复制。在这种情况下，`submat`是完全可用的，并具有并行通信器。如果使用整体矩阵格式，则`MatGetLocalSubMatrix()`在`PETSC_COMM_SELF`上返回一个代理矩阵，该矩阵不提供值或实现
`MatMult()`，但确实实现`MatSetValuesLocal()`，并且如果
`isrow,iscol`具有恒定块大小，
`MatSetValuesBlockedLocal()`。注意，尽管`submat`可能不是
完全可用的矩阵，并且调用者甚至事先不知道它将驻留在哪个通信器上，但它总是实现局部组装函数（这些函数不是集合操作）。索引集
`isrow,iscol`可以使用`DMCompositeGetLocalISs()`获得，如果
正在使用`DMCOMPOSITE`。`DMCOMPOSITE`也可用于创建
矩阵，在这种情况下，`MATNEST`格式可以使用
`-prefix_dm_mat_type nest`指定，并且`MATAIJ`可以使用
`-prefix_dm_mat_type aij`指定。参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex28.c.html">SNES Tutorial ex28</a>
使用此接口的简单示例。

(sec_matoptions)=

## 基本矩阵操作

表{any}`2.2 <fig_matrixops>`总结了基本的PETSc矩阵操作。下面我们更详细地简要讨论其中一些例程。

并行矩阵可以将具有`n`个局部条目的向量相乘，返回具有`m`个局部条目的向量。也就是说，要形成乘积

```
MatMult(Mat A,Vec x,Vec y);
```

向量`x`和`y`应使用以下方式生成

```
VecCreateMPI(MPI_Comm comm,n,N,&x);
VecCreateMPI(MPI_Comm comm,m,M,&y);
```

默认情况下，如果用户让PETSc决定本地存储的分量数（通过将`PETSC_DECIDE`作为第二个参数传递给
`VecCreateMPI()`或使用`VecCreate()`），则
相同维度的向量和矩阵自动兼容并行矩阵-向量操作。

除了矩阵-向量乘法例程外，还有一个用于矩阵转置的版本，

```
MatMultTranspose(Mat A,Vec x,Vec y);
```

还有将结果加到另一个向量的版本：

```
MatMultAdd(Mat A,Vec x,Vec y,Vec w);
MatMultTransposeAdd(Mat A,Vec x,Vec y,Vec w);
```

这些例程分别产生$w = A x + y$和
$w = A^{T} x + y$。在C中，向量`y`和
`w`可以是相同的。在Fortran中，这种情况被
语言标准禁止，但我们仍然允许。

可以使用以下命令将矩阵（串行或并行）打印到屏幕

```
MatView(Mat mat,PETSC_VIEWER_STDOUT_WORLD);
```

也可以使用其他查看器。例如，可以使用以下命令将矩阵的非零结构绘制到默认X窗口中

```
MatView(Mat mat,PETSC_VIEWER_DRAW_WORLD);
```

还可以使用

```
MatView(Mat mat,PetscViewer viewer);
```

其中`viewer`是通过`PetscViewerDrawOpen()`获得的。其他查看器和选项在`MatView()`手册页和{any}`sec_viewers`中给出。

```{list-table} PETSc矩阵操作
:name: fig_matrixops
:header-rows: 1

* - 函数名
  - 操作
* - `MatAXPY(Mat Y, PetscScalar a, Mat X, MatStructure s);`
  - $Y = Y + a*X$
* - `MatAYPX(Mat Y, PetscScalar a, Mat X, MatStructure s);`
  - $Y = a*Y + X$
* - `MatMult(Mat A,Vec x, Vec y);`
  - $y = A*x$
* - `MatMultAdd(Mat A,Vec x, Vec y,Vec z);`
  - $z = y + A*x$
* - `MatMultTranspose(Mat A,Vec x, Vec y);`
  - $y = A^{T}*x$
* - `MatMultTransposeAdd(Mat A, Vec x, Vec y, Vec z);`
  - $z = y + A^{T}*x$
* - `MatNorm(Mat A,NormType type, PetscReal *r);`
  - $r = A_{type}$
* - `MatDiagonalScale(Mat A,Vec l,Vec r);`
  - $A = \text{diag}(l)*A*\text{diag}(r)$
* - `MatScale(Mat A,PetscScalar a);`
  - $A = a*A$
* - `MatConvert(Mat A, MatType type, Mat *B);`
  - $B = A$
* - `MatCopy(Mat A, Mat B, MatStructure s);`
  - $B = A$
* - `MatGetDiagonal(Mat A, Vec x);`
  - $x = \text{diag}(A)$
* - `MatTranspose(Mat A, MatReuse, Mat* B);`
  - $B = A^{T}$
* - `MatZeroEntries(Mat A);`
  - $A = 0$
* - `MatShift(Mat Y, PetscScalar a);`
  - $Y =  Y + a*I$
```

```{list-table} MatStructure的值
:name: fig_matstructure
:header-rows: 1

* - 名称
  - 含义
* - `SAME_NONZERO_PATTERN`
  - 矩阵具有相同的非零模式
* - `DIFFERENT_NONZERO_PATTERN`
  - 矩阵可能具有不同的非零模式
* - `SUBSET_NONZERO_PATTERN`
  - 第二个矩阵具有第一个矩阵中非零元的子集
* - `UNKNOWN_NONZERO_PATTERN`
  - 关于两个矩阵的非零模式之间的关系一无所知
```

`NormType`参数（传给`MatNorm()`）是`NORM_1`之一，
`NORM_INFINITY`和`NORM_FROBENIUS`。

(sec_matrixfree)=

## 应用特定的自定义矩阵

有些人喜欢使用无矩阵方法，这些方法不需要显式存储矩阵，用于偏微分方程的数值求解。类似地，用户可能已经拥有自定义矩阵数据结构和针对该数据结构的例程，并希望将其代码封装到`Mat`中；也就是说，提供自己的自定义矩阵类型。

要使用PETSc提供的使用有限差分近似矩阵-向量乘积的无矩阵矩阵，请使用`MatCreateMFFD()`，参见{any}`sec_nlmatrixfree`。要提供自己的矩阵操作（例如`MatMult()`），请使用以下命令创建`Mat`结构，而无需实际生成矩阵：

```
MatCreateShell(MPI_Comm comm, PetscInt m, PetscInt n, PetscInt M, PetscInt N, PetscCtx ctx, Mat *mat);
```

这里`M`和`N`是全局矩阵维度（行和列），`m`和`n`是局部矩阵维度，`ctx`是指向任何用户定义的壳矩阵操作所需数据的指针；手册页有关于这些参数的更多细节。大多数无矩阵算法只需要将线性算子应用于向量。要提供此操作，用户必须编写具有以下调用序列的例程

```
UserMult(Mat mat,Vec x,Vec y);
```

然后使用以下命令将其与矩阵`mat`关联

```
MatShellSetOperation(Mat mat,MatOperation MATOP_MULT, (void(*)(void)) PetscErrorCode (*UserMult)(Mat,Vec,Vec));
```

这里`MATOP_MULT`是矩阵-向量乘法的操作名称。在每个用户定义的例程（例如
`UserMult()`）内，用户应调用`MatShellGetContext()`以获得
用户定义上下文`ctx`，它由`MatCreateShell()`设置。此壳矩阵可与后续章节中讨论的迭代线性方程求解器一起使用。

例程`MatShellSetOperation()`也可用于设置任何其他矩阵操作。文件
`$PETSC_DIR/include/petscmat.h`（<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscmat.h.html">源代码</a>）
提供了矩阵操作的完整列表，其形式为
`MATOP_<OPERATION>`，其中`<OPERATION>`是名称（全部大写
字母）的用户接口例程（例如，`MatMult()`
$\to$ `MATOP_MULT`）。所有用户提供的函数具有相同的
调用序列，与通常的矩阵接口例程相同，因为用户定义的函数旨在通过相同的接口访问，例如，`MatMult(Mat,Vec,Vec)` $\to$
`UserMult(Mat,Vec,Vec)`。最终参数用于
`MatShellSetOperation()`需要转换为`void *`，因为
最终参数可能（取决于`MatOperation`）是多种不同的函数。

注意，`MatShellSetOperation()`也可以用作“后门”手段，为其他存储格式在矩阵操作中引入用户定义的更改（例如，覆盖PETSc内为`MATSEQAIJ`格式提供的默认LU分解例程）。但是，我们敦促任何引入此类更改的人谨慎行事，因为很容易在新例程中意外创建可能影响其他例程的错误。

另请参见{any}`sec_nlmatrixfree`，了解用于非线性求解器的无矩阵方法的一组有用工具的详细信息。

(sec_mattranspose)=

## 矩阵的转置

PETSc提供了几种处理矩阵转置的方法。

```
MatTranspose(Mat A,MatReuse MAT_INITIAL_MATRIX or MAT_INPLACE_MATRIX or MAT_REUSE_MATRIX,Mat *B)
```

将进行原地或非原地的矩阵显式转置构造。在使用`MAT_INPLACE_MATRIX`调用后，可以再次使用`MAT_REUSE_MATRIX`调用，如果A矩阵已更改，它将重新计算转置。内部跟踪A的非零模式是否未改变，因此为了提高效率，在可能时会重用符号转置。

```
MatTransposeSymbolic(Mat A,Mat *B)
```

仅对矩阵进行符号转置。调用后，可以使用`MatTranspose()`调用
`MAT_REUSE_MATRIX`来计算数值转置。

有时可能已经有一个具有所需稀疏模式的B矩阵来存储转置，并希望重用该空间，而不是通过调用`MatTranspose`(A,\`\`MAT_INITIAL_MATRIX\`\`,&B)创建新矩阵，但他们不能直接调用
`MatTranspose`(A,\`\`MAT_REUSE_MATRIX\`\`,&B)，因此他们可以改为调用`MatTransposeSetPrecusor`(A,B)，然后调用
`MatTranspose`(A,\`\`MAT_REUSE_MATRIX\`\`,&B)。此例程仅向B提供计算数值所需的元数据
分解高效进行。

例程`MatCreateTranspose`(A,&B)提供一个代理矩阵B，其行为类似于A的转置，而无需显式构造转置。例如，`MatMult`(B,x,y)将计算A转置乘以x的矩阵-向量乘积。

(sec_othermat)=

## 其他矩阵操作

在许多迭代计算中（例如，在非线性方程求解器中），为了提高效率，重用矩阵的非零结构而不是每次生成矩阵时重新确定它，这一点很重要。要保留给定矩阵但重新初始化其内容，可以使用

```
MatZeroEntries(Mat A);
```

此例程将数据结构的矩阵条目置零，但保留所有指示非零元素位置的数据。这样，新的矩阵组装将便宜得多，因为不需要内存分配或复制。当然，也可以通过调用`MatSetValues()`显式地将选定的矩阵元素设置为零。

默认情况下，如果在之前不存在非零元素的位置创建新条目，将为新条目分配空间。为了防止分配额外内存并直接丢弃这些新条目，可以使用选项

```
MatSetOption(Mat A,MAT_NEW_NONZERO_LOCATIONS,PETSC_FALSE);
```

一旦矩阵组装完成，就可以进行数值分解，而无需重复排序或符号分解。此选项可以节省一些计算时间，尽管它确实要求分解不是原地进行的。

在椭圆偏微分方程的数值求解中，处理Dirichlet边界条件可能很麻烦。特别是，人们希望在不考虑边界条件的情况下组装矩阵，然后在最后应用Dirichlet边界条件。在数值分析课程中，此过程通常被表述为将已知边界条件移到右侧，然后为内部未知量求解一个更小的线性方程组。不幸的是，实现这一点需要从原始矩阵中提取大型子矩阵并创建其对应的数据结构。此过程在时间和内存方面可能都很昂贵。

处理此困难的一种简单方法是将矩阵中与已知边界条件相关的那些行替换为单位矩阵的行（或其某种缩放）。此操作可以通过以下命令完成

```
MatZeroRows(Mat A,PetscInt numRows,PetscInt rows[],PetscScalar diag_value,Vec x,Vec b),
```

或者等价地，

```
MatZeroRowsIS(Mat A,IS rows,PetscScalar diag_value,Vec x,Vec b);
```

对于稀疏矩阵，这会移除矩阵某些行的数据结构。如果指针`diag_value`是`NULL`，它甚至会移除对角线条目。如果指针不为空，它会在被消除行的对角线条目中的指针位置使用给定值。

这种方法的一个优点是，当求解非线性问题时，如果每次迭代中 Dirichlet 边界条件处于相同位置且矩阵保持相同的非零结构，用户可以在第一次迭代中调用 `MatZeroRows()`。然后，在第二次迭代生成矩阵之前，用户应调用

```
MatSetOption(Mat A,MAT_NEW_NONZERO_LOCATIONS,PETSC_FALSE);
```

从那时起，不会向矩阵的那些（边界）行插入新值。

如果为每个进程提供矩阵局部编号中的 Dirichlet 位置，也可以使用函数 `MatZeroRowsLocal()` 和 `MatZeroRowsLocalIS()`。`MatZeroRows()` 的一个缺点是它会破坏矩阵的对称性。因此可以使用

```
MatZeroRowsColumns(Mat A,PetscInt numRows,PetscInt rows[],PetscScalar diag_value,Vec x,Vec b),
```

或等价地，

```
MatZeroRowsColumnsIS(Mat A,IS rows,PetscScalar diag_value,Vec x,Vec b);
```

需要注意，对于所有这些方法，给定一个已组装矩阵，只能调用一次来更新 x 和 b 向量。如果希望针对同一矩阵求解多个右端项问题，则不能使用它，因为更新 b 向量所需的矩阵元素在第一次使用时已被移除。

一旦零化行被移除，新矩阵可能有许多仅含一个对角元素的行，这会影响并行负载均衡。该
`PCREDISTRIBUTE` 预条件器移除所有被置零的行（以及
关联的列，并根据被移除的列调整右端项），然后在各进程间重新平衡所得较小矩阵的行。因此可以使用 `MatZeroRows()` 设置 Dirichlet 点，然后用预条件器 `PCREDISTRIBUTE` 求解。注意，如果原矩阵是对称的，则求解的较小矩阵也将是对称的。

另一个感兴趣的矩阵例程是

```
MatConvert(Mat mat,MatType newtype,Mat *M)
```

它将矩阵 `mat` 转换为新矩阵 `M`，其格式可以相同或不同。将 `newtype` 设置为 `MATSAME` 以复制矩阵，保持相同的矩阵格式。参见
用于其他可用的矩阵类型；标准类型有 `$PETSC_DIR/include/petscmat.h`、
了解其他可用的矩阵类型；标准类型有 `MATSEQDENSE`、
`MATSEQAIJ`、`MATMPIAIJ`、`MATSEQBAIJ` 和 `MATMPIBAIJ`。

在某些应用中，应用程序代码可能需要直接访问矩阵的元素。这可以通过使用命令（仅限本地行）来完成

```
MatGetRow(Mat A,PetscInt row, PetscInt *ncols,const PetscInt (*cols)[],const PetscScalar (*vals)[]);
```

参数 `ncols` 返回该行中非零元的数量，而
`cols` 和 `vals` 返回列索引（索引从
零开始）以及该行中的值。如果只需要列索引
（而不需要对应的矩阵元素），可以对 `NULL` 用于
`vals` 参数。类似地，可以对 `NULL` 用于 `cols` 参数。用户只能检查通过
元素，必须使用 `MatGetRow()`。
条目，必须使用 `MatSetValues()`。

一旦用户使用完一行，他或她 *必须* 调用

```
MatRestoreRow(Mat A,PetscInt row,PetscInt *ncols,PetscInt **cols,PetscScalar **vals);
```

以释放调用 `MatGetRow()` 期间分配的任何空间。

(sec_symbolic_numeric)=

## 稀疏矩阵操作中的符号阶段和数值阶段

`MatTranspose()`，以及 `MatCreateSubMatrices()`。
`MatCholeskyFactorSymbolic()` 和 `MatCholeskyFactorNumeric()`。
PETSc 使用两种不同的 API 来利用这些优化。

第二种方法以 `MatCholeskyFactorSymbolic()` 为例，它没有在 API 中显式暴露这两个阶段，而是通过 API 传递一个标志 `MatCholeskyFactorNumeric()`，以指示符号数据结构是已经可用还是需要计算。因此先调用 `MatGetNonzeroState()`，然后

第二种方法，以 `MatTranspose()` 为例，没有在 API 中显式暴露这两个阶段，而是通过 API 传递一个标志 `MatReuse`，以指示符号数据结构是否已经可用或需要计算。因此首先调用 `MatTranspose(A,MAT_INITIAL_MATRIX,&B)`，然后
`MatTranspose(A,MAT_REUSE_MATRIX,&B)` 可以用 A 矩阵中的新数值反复调用。理论上，如果 A 的非零结构发生变化，则
B 的符号计算可以在同一个 B 矩阵内部自动重做，当 A 矩阵的非零状态发生变化时。在实践中，在 PETSc 中，
`MAT_REUSE_MATRIX` 对于大多数 PETSc 例程仅在非零结构不变时有效，否则代码可能崩溃。这种方法的优点
（当非零结构变化被正确处理时）是调用代码不需要跟踪矩阵的非零状态；一切
“正常工作”。然而，调用者仍然必须知道何时是对例程的第一次调用，因此正在使用标志 `MAT_INITIAL_MATRIX`。如果底层实现语言支持在运行时检测尚未初始化的变量，则不需要 `MatReuse` 标志。

PETSc使用两种方法，因为在PETSc早期开发期间，同一个编程问题用两种不同方式解决。更好的模型将结合这两种方法；显式分离各阶段，以及一个内部适当利用这两个阶段并处理非零结构变化的统一操作。使用这种方法可以在许多地方简化代码，在大多数地方，使用统一API将取代使用分离阶段。

参见{any}`sec_matsub`和{any}`sec_matmatproduct`。

(sec_graph)=

## 图操作

PETSc有四类图操作，将稀疏`Mat`视为表示图。

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 操作
  - 类型
  - 可用方法
  - 用户指南
* - 减少填充的排序
  - N/A
  - `MatOrderingType`
  - {any}`sec_matfactor`
* - 用于并行性的划分
  - `MatPartitioning`
  - `MatPartitioningType`
  - {any}`sec_partitioning`
* - 用于并行性或雅可比矩阵的着色
  - `MatColoring`
  - `MatColoringType`
  - {any}`sec_fdmatrix`
* - 用于多重网格的粗化
  - `MatCoarsen`
  - `MatCoarsenType`
  - {any}`sec_amg`
```

(sec_partitioning)=

## 划分

对于几乎所有非结构化网格计算，网格各部分在进程工作负载和内存上的分布会对性能产生非常大的影响。在大多数PDE计算中，网格划分和跨进程分布可以（并且应该）在数值计算之前的“预处理”步骤中完成。然而，这并不意味着它必须在一个单独的串行程序中完成；相反，它应该在实际程序中设置并行网格数据结构之前完成。PETSc提供了到ParMETIS的接口（由George Karypis开发；有关安装PETSc以使用ParMETIS的说明，参见[PETSc安装说明](https://petsc.org/release/install/)）以允许并行完成划分。PETSc目前不直接支持动态重划分、通过迁移进程间的矩阵条目进行负载平衡等。对于需要网格细化的问题，PETSc使用“重建数据结构”的方法，而不是“维护支持插入/删除额外向量和矩阵行和列条目的动态数据结构”的方法。

PETSc中的划分围绕`MatPartitioning`对象组织。首先创建一个并行矩阵，其中包含要划分的网格（或其他图类型对象）的连通性信息。这通过以下命令完成

```
MatCreateMPIAdj(MPI_Comm comm,int mlocal,PetscInt n,const PetscInt ia[],const PetscInt ja[],PetscInt *weights,Mat *Adj);
```

参数`mlocal`表示给定进程提供的图的行数，`n`是总列数；等于所有`mlocal`之和。参数`ia`和`ja`是给定行的行指针和列指针；这些是并行压缩稀疏行存储的常用格式，使用从0开始的索引，*不是*1。

:::{figure} /images/manual/usg.*
:alt: Numbering on Simple Unstructured Grid
:name: fig_usg

简单非结构化网格上的编号
:::

当然，这假设已经分布了网格
（图）信息到各进程。这个初始的
分布并不重要；它可以简单地通过将文件中的前$n_0$个节点分配给第一个进程，将接下来的$n_1$个节点分配给第二个进程等来确定。

例如，我们展示三角形网格的`ia`和`ja`的形式，其中我们

1. 按单元（三角形）划分

- 进程0：`mlocal = 2`，`n = 4`，`ja =``{2,3, 3}`，
  `ia =` `{0,2,3}`
- 进程1：`mlocal = 2`，`n = 4`，`ja =``{0, 0,1}`，
  `ia =``{0,1,3}`

注意单元不与自身连接，我们只指示边连接（在某些上下文中，单元之间的单顶点连接也可能包括在内）。我们在上面使用空格来表示矩阵中行之间的转换；并且

2. 按顶点划分。

- 进程0：`mlocal = 3`，`n = 6`，
  `ja =``{3,4, 4,5, 3,4,5}`, `ia =``{0, 2, 4, 7}`
- 进程1：`mlocal = 3`，`n = 6`，
  `ja =``{0,2, 4, 0,1,2,3,5, 1,2,4}`,
  `ia =``{0, 3, 8, 11}`.

一旦创建了连通性矩阵，以下代码将生成新划分所需的重编号

```
MatPartitioningCreate(MPI_Comm comm,MatPartitioning *part);
MatPartitioningSetAdjacency(MatPartitioning part,Mat Adj);
MatPartitioningSetFromOptions(MatPartitioning part);
MatPartitioningApply(MatPartitioning part,IS *is);
MatPartitioningDestroy(MatPartitioning *part);
MatDestroy(Mat *Adj);
ISPartitioningToNumbering(IS is,IS *isg);
```

得到的`isg`包含每个局部节点的新全局编号。得到的`is`包含每个局部节点被分配到的进程编号。

既然已经确定了节点的新编号，就必须重新编号所有节点，并将网格信息迁移到正确的进程。该命令

```
AOCreateBasicIS(isg,NULL,&ao);
```

生成（参见{any}`sec_ao`）一个`AO`对象，该对象可与`is`和`isg`一起使用，将相关网格信息移动到正确的进程并重新编号节点等。在此上下文中，新排序是“应用”排序，因此
`AOPetscToApplication()`将旧全局索引转换为新全局
索引，并且`AOApplicationToPetsc()`将新全局索引转换回旧全局索引。

PETSc目前不提供完全管理迁移和节点重编号的工具，因为这将取决于你用于存储网格信息的特定数据结构以及应用所需的网格信息类型。我们确实计划将来为此包含更多支持，但设计适当的通用用户界面并提供可用于各种不同网格的可扩展实现需要大量时间。

关于执行图着色以及计算图重排序以减少稀疏矩阵分解中填充的讨论，请参见 {any}`sec_fdmatrix` 和 {any}`sec_matfactor`。

```{bibliography} /petsc.bib
:filter: docname in docnames
:keyprefix: keyprefix-
:labelprefix: ref-
```
