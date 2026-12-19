(ch_matrices)=

# 矩阵

PETSc 提供多种矩阵实现，因为没有一种矩阵格式适用于所有问题。目前支持稠密存储和压缩稀疏行存储格式（均有顺序版和并行版），可用于 CPU 和 GPU；此外还支持若干专用格式，也可以轻松添加其他专用格式。

本章介绍 PETSc 矩阵的一般用法（与具体格式无关），并探讨高效使用几种简单的单进程和并行矩阵类型的技巧。使用 PETSc 矩阵通常包括以下步骤：创建特定类型的矩阵、向矩阵中插入数值、处理矩阵、用矩阵执行各种计算，最后销毁矩阵。应用程序代码无需了解或关心矩阵采用的具体存储格式。

(sec_matcreate)=

## 创建矩阵

与向量一样，PETSc 既提供 API，允许用户精确指定矩阵的创建细节，也提供基于 `DM` 的创建例程，可针对特定类型的应用自动处理大部分细节。创建矩阵时调用：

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

并通过选项数据库中的 `-dm_mat_type (aij|baij|aijcusparse|...)` 选项指定类型。矩阵可以创建为供 CPU 使用、供 GPU 使用，或同时供 CPU 和 GPU 使用。

`DM` 对象的创建方法见 {any}`sec_struct`、{any}`sec_unstruct` 和 {any}`sec_network`。

## 底层矩阵创建例程

对于不适合使用 `DM` 的应用，可以直接调用以下例程创建矩阵：

```
MatCreate(MPI_Comm comm,Mat *A)
MatSetSizes(Mat A,PetscInt m,PetscInt n,PetscInt M,PetscInt N)
```

运行一个进程时，这些例程创建顺序矩阵；运行两个或更多进程时，则创建并行矩阵。矩阵的具体格式由用户通过选项数据库命令设置。用户可以指定全局矩阵维度 `M` 和 `N`，也可以指定局部维度 `m` 和 `n`；内存分配则完全由 PETSc 管理。使用这些例程可以方便地切换矩阵类型，例如比较不同格式对特定应用的效率。默认情况下，`MatCreate()` 使用稀疏 AIJ 格式，详见 {any}`sec_matsparse`。有关可用矩阵格式的更多信息，请参阅手册页。

## 组装矩阵（插入矩阵元素）

要在 CPU 上向矩阵插入或累加元素，可以调用 `MatSetValues()` 的以下任一形式：

```
MatSetValues(Mat A,PetscInt m,const PetscInt idxm[],PetscInt n,const PetscInt idxn[],const PetscScalar values[],INSERT_VALUES);
```

或

```
MatSetValues(Mat A,PetscInt m,const PetscInt idxm[],PetscInt n,const PetscInt idxn[],const PetscScalar values[],ADD_VALUES);
```

该例程会向矩阵中插入或累加一个逻辑上稠密的子块，该子块有 `m` 行、`n` 列。整数索引数组 `idxm` 和 `idxn` 分别指定要插入元素的全局行号和列号。`MatSetValues()` 遵循标准 C 约定：矩阵的行、列索引均从零开始，*与所用编程语言无关*。数组 `values` 在逻辑上是二维的，包含待插入的值。默认情况下，数组按行主序排列，这与 Fortran 的约定相反。因此，插入到第 `idxm[i]` 行、第 `idxn[j]` 列的值位于 `values[i*n+j]`。若要按列主序插入值，可以调用

```
MatSetOption(Mat A,MAT_ROW_ORIENTED,PETSC_FALSE);
```

*警告*：目前有若干稀疏矩阵实现*不*支持按列排列的选项。

这种用法并不陌生。例如，在 MATLAB 中，可以用 `A(im,in) = B;` 将一个矩阵插入另一个矩阵，其中 `im` 和 `in` 分别包含行索引和列索引。其效果与上述 `MatSetValues()` 调用相同。

使用块压缩稀疏行矩阵格式（`MATSEQBAIJ` 或 `MATMPIBAIJ`）时，可以通过块版本的 `MatSetValuesBlocked()` 或 `MatSetValuesBlockedLocal()` 更高效地插入元素。

`MatSetOption()` 还接受其他若干选项，详情请参见手册页。

向矩阵插入或累加元素后，必须先对矩阵进行处理（也称为“组装”），才能使用它。矩阵组装例程如下：

```
MatAssemblyBegin(Mat A,MAT_FINAL_ASSEMBLY);
MatAssemblyEnd(Mat A,MAT_FINAL_ASSEMBLY);
```

用户可以在这两个调用之间执行其他代码，在消息传输期间进行计算。使用 `INSERT_VALUES` 和 `ADD_VALUES` 选项调用 `MatSetValues()` 时，必须在两种选项之间调用组装例程，不能直接混用。对于这类中间组装，第二个例程参数通常应为 `MAT_FLUSH_ASSEMBLY`，因为它省略了完整组装过程中的部分工作。只有在矩阵最后一次组装、即将使用之前，才需要指定 `MAT_FINAL_ASSEMBLY`。

尽管向 PETSc 矩阵插入值时无需考虑最终由哪个进程存储这些值，但为了提高效率，通常建议尽量在负责存储相应值的进程上生成矩阵元素。对于按行范围分布在各进程上的矩阵，应用程序可以调用以下例程来确定本地进程负责的行：

```
MatGetOwnershipRange(Mat A,PetscInt *first_row,PetscInt *last_row);
```

该例程会告知用户，`first_row` 到 `last_row-1`（含首尾）这些行将存储在本地进程上。返回的 `last_row` 比本地最后一行的全局索引大 1。

如果通过 `DMCreateMatrix()` 从 `DM` 创建 `Mat`，行范围由相应的 `DM` 决定。如果直接创建 `Mat`，行范围则由传递给 `MatSetSizes()`、`MatCreateAIJ()` 或其他 `MatType` 对应的底层创建函数的本地大小决定。如果本地大小指定为 `PETSC_DECIDE`，则会使用 `PetscSplitOwnership()` 计算默认的范围。对于 `DMDA` 等某些 `DM`，最好使用相应的 `DM` 专用例程（例如 `DMDAGetGhostCorners()`）来确定矩阵的本地值。有关行布局和列布局的完整说明，请参见 {any}`sec_matlayout`。

对于稀疏矩阵实现，调用组装例程后，矩阵会被压缩，此后即可用于矩阵-向量乘法等操作。预分配但未通过 `MatSetValues()` 或相关例程填入的非零元空间，会在使用 `MAT_FINAL_ASSEMBLY` 组装时被释放。如果打算以后使用这部分额外空间，请在最终组装前显式插入零，以免空间被释放。矩阵组装完成后再插入新值会开销较大，因为这需要复制数据，并且可能还要分配内存。

可以反复组装非零模式保持不变的矩阵（例如在非线性问题或时变问题中）。在可能的情况下，后续步骤会重用数据结构和通信信息，而不是重新生成，从而提高效率。有关使用同一矩阵数据结构求解两个线性方程组的简单示例，请参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex5.c.html">KSP Tutorial ex5</a>。

对于与`DMDA`关联的矩阵，可以使用基于模板的高层接口来设置数值。用法请参见`MatSetValuesStencil()`的手册页。

在GPU上进行高效矩阵组装时，应使用`MatSetPreallocationCOO()`和`MatSetValuesCOO()`，而不是`MatSetValues()`。

下面将介绍PETSc矩阵的各种类型。`DMCreateMatrix()`会自动处理预分配过程（下文将介绍），因此许多用户无需了解预分配的具体细节。

(sec_matlayout)=

### 矩阵与向量的布局和存储位置

PETSc矩阵在各MPI进程间的布局由以下两方面决定：

- 计算矩阵-向量乘积 y = A * x 时，两个兼容向量的布局；
- 矩阵各部分在各MPI进程上的存储位置。

PETSc向量在每个MPI进程上存储的条目总是连续的。第一个进程存储从0到`rend1` - 1的条目，下一个进程存储从`rend1`到`rend2` - 1的条目，依此类推。因此，每个进程的所有权范围为`rstart`到`rend`；可通过`VecGetOwnershipRange`(`Vec` x, `PetscInt` * `rstart`, `PetscInt` * `rend`)获取这两个值。每个PETSc `Vec`都包含一个`PetscLayout`对象，其中记录了这些信息。

每个PETSc矩阵都有两个`PetscLayout`对象，分别定义乘积 y = A * x 中向量 y 和 x 的布局。可通过`MatGetOwnershipRange()`、`MatGetOwnershipRangeColumn()`、`MatGetOwnershipRanges()`和`MatGetOwnershipRangesColumn()`获取相应的所有权范围信息。注意，`MatCreateVecs()`会创建两个布局与该矩阵相兼容的向量。

对于除`MATELEMENTAL`和`MATSCALAPACK`之外的大多数PETSc矩阵，`MatGetOwnershipRange()`返回的行所有权范围也决定了矩阵条目的存储位置：行号从`rstart`到`rend - 1`的矩阵条目存储在相应的MPI进程上。对于其他矩阵，矩阵条目的存储进程可能更复杂；可通过`MatGetOwnershipIS()`查询存储位置信息。注意，对于大多数PETSc矩阵，`MatGetOwnershipIS()`返回的值与`MatGetOwnershipRange()`和`MatGetOwnershipRangeColumn()`返回的值相同。

PETSc对象`PetscLayout`包含由`VecGetOwnershipRange()`、`MatGetOwnershipRange()`和`MatGetOwnershipRangeColumn()`提供的所有权信息。每个向量都有一个布局，可通过`VecGetLayout()`和`MatGetLayouts()`获取。布局提供`PetscLayoutGetLocalSize()`、`PetscLayoutGetSize()`、`PetscLayoutGetBlockSize()`、`PetscLayoutGetRanges()`、`PetscLayoutCompare()`等例程，以及多种创建例程。这些例程供`Vec`和`Mat`使用，因此通常不需要直接调用。最后，`PetscSplitOwnership()`是一个实用例程，可像`PetscLayout`一样拆分所有权范围。

(sec_matsparse)=

### 稀疏矩阵

PETSc默认采用通用稀疏AIJ格式表示矩阵，该格式也称为压缩稀疏行格式（CSR）。本节介绍在大规模应用中*高效*使用这种矩阵格式的技巧。下文还将介绍其他格式，例如块压缩行格式和块对称存储格式；对于每个节点有多个自由度的问题，这些格式通常效率更高。初学者暂时不必关心这些细节，可以直接阅读{any}`sec_matoptions`。不过，当应用代码进入性能调优或生成计时结果的阶段时，*务必*阅读本节内容。

#### 顺序AIJ稀疏矩阵

PETSc的AIJ矩阵格式按行存储非零元素，并同时存储对应的列号数组和指向各行起始位置的指针数组。注意，对角线元素与其他非零元素一起存储，不会单独存放。

要创建一个有`m`行、`n`列的顺序AIJ稀疏矩阵`A`，可使用以下命令：

```
MatCreateSeqAIJ(PETSC_COMM_SELF,PetscInt m,PetscInt n,PetscInt nz,PetscInt *nnz,Mat *A);
```

其中，`nz`或`nnz`可用于预分配矩阵内存，具体说明见下文。也可以将`nz`设为`0`、将`nnz`设为`NULL`，由PETSc负责分配所有矩阵内存。

顺序和并行AIJ矩阵格式默认会在条件允许时使用*i-node*（相同非零结构的行节点）。PETSc会查找非零结构相同的连续行，以便重用矩阵信息、提高效率。相关选项数据库键包括`-mat_no_inode`（禁用i-node）和`-mat_inode_limit limit`（设置i-node上限，最大值为5）。注意，如果每个网格节点只有一个自由度，程序将自动禁用i-node。

AIJ格式的内部数据表示采用从零开始的索引。

#### 顺序AIJ稀疏矩阵的内存预分配

动态分配新内存并将旧存储中的内容复制到新存储中，*本质上代价很高*。因此，要在组装AIJ矩阵时获得良好性能，必须预先分配稀疏矩阵所需的内存。通过`MatCreateSeqAIJ()`预分配矩阵内存有两种方式：

可以用标量`nz`指定每行预期的非零元素数。如果矩阵各行的非零元素数大致相同，这种做法通常就足够了；也可以将其作为快速简便的预分配起步方案。如果低估了某行实际的非零元素数，PETSc会在组装过程中自动分配所需的额外空间，但这会降低计算效率。

如果各行的非零元素数差异很大，应尽量用可选数组`nnz`为每行指定（几乎）精确的预期元素数。该数组长度为`m`，其中`m`为矩阵的行数。例如：

```
PetscInt nnz[m];
nnz[0] = <nonzeros in row 0>
nnz[1] = <nonzeros in row 1>
....
nnz[m-1] = <nonzeros in row m-1>
```

如果`nnz`中的估计值准确，组装过程中就不需要额外分配内存。若估计不准确，PETSc会自动分配所需的额外空间，但效率会略有降低。

当各行的非零元素数差异很大时，使用数组`nnz`预分配内存对于高效组装矩阵尤为重要。通常可以根据已知的问题结构（例如结构化网格上有限差分问题的模板）设置`nnz`，也可以编写一段与常规矩阵组装过程类似的代码来预先计算这些信息。与矩阵组装过程中动态分配内存所需的`malloc`调用和数据搬移相比，计算`nnz`数组的开销通常很小。如果无法确定精确值，宁可估得偏大一些（多分配空间的代价低于空间不足）。

因此，对于各行非零元素数差异很大的稀疏矩阵，采用有限差分方法时，可以按以下步骤进行：

1. 分配整数数组`nnz`。
2. 遍历网格，统计与各网格点关联的行的预期非零元素数。
3. 通过`MatCreateSeqAIJ()`或其他方式创建稀疏矩阵。
4. 遍历网格，生成矩阵元素，并通过`MatSetValues()`将其插入矩阵。

对于基于顶点的有限元计算，可以采用类似的步骤：

1. 分配整数数组`nnz`。
2. 遍历顶点，计算每个顶点的邻居数；该数决定相应矩阵行的非零元素数。
3. 通过`MatCreateSeqAIJ()`或其他方式创建稀疏矩阵。
4. 遍历单元，生成矩阵元素，并通过`MatSetValues()`将其插入矩阵。

使用`-info`选项时，例程`MatAssemblyBegin()`和`MatAssemblyEnd()`会输出预分配是否成功的信息。以下是针对`MATSEQAIJ`矩阵格式的示例：

```
MatAssemblyEnd_SeqAIJ:Matrix size 10 X 10; storage space:20 unneeded, 100 used
MatAssemblyEnd_SeqAIJ:Number of mallocs during MatSetValues is 0
```

第一行表明，用户预分配了 120 个存储位置，但实际只使用了 100 个。第二行表明，预分配空间足够，PETSc 无需在内部额外分配空间（这类分配操作开销较大）。下一个示例中，用户预分配的空间不足；`malloc` 次数很多，说明效率较低：

```
MatAssemblyEnd_SeqAIJ:Matrix size 10 X 10; storage space:47 unneeded, 1000 used
MatAssemblyEnd_SeqAIJ:Number of mallocs during MatSetValues is 40000
```

乍看之下，预先确定矩阵结构似乎不太常见，但这样做实际上效率很高，因为它避免了动态构建矩阵数据结构，而这类操作的开销可能很大。

#### 并行 AIJ 稀疏矩阵

可以使用以下命令创建 AIJ 格式的并行稀疏矩阵：

```
MatCreateAIJ(MPI_Comm comm,PetscInt m,PetscInt n,PetscInt M,PetscInt N,PetscInt d_nz,PetscInt *d_nnz, PetscInt o_nz,PetscInt *o_nnz,Mat *A);
```

`A` 是新创建的矩阵。参数 `m` 表示本地行数，`M` 和 `N` 分别表示全局行数和全局列数。在 PETSc 的分区方案中，矩阵列按进程分配；`n` 表示与并行向量本地部分对应的列数。本地或全局参数均可设为 `PETSC_DECIDE`，由 PETSc 确定。每个进程存储固定数量的行，该数量由 `m` 指定；若 `m` 为 `PETSC_DECIDE`，则由 PETSc 确定。

如果参数 `m` 和 `n` 未设为 `PETSC_DECIDE`，用户必须确保它们与向量的本地大小相匹配。考虑矩阵-向量乘积 $y = A x$：在 `MatCreateAIJ()` 中指定的 `m` 必须与创建向量 `y` 时在 `VecCreateMPI()` 中指定的本地大小一致；同样，指定的 `n` 必须与创建向量 `x` 时在 `VecCreateMPI()` 中指定的本地大小一致。

若要由 PETSc 动态分配矩阵存储空间，用户必须将 `d_nz` 和 `o_nz` 设为 `0`，并将 `d_nnz` 和 `o_nnz` 设为 `NULL`。与 `MatCreateSeqAIJ()` 中的 `nz` 和 `nnz` 类似，这些参数也可用于指定非零元信息：`d_nz` 和 `d_nnz` 指定对角部分，`o_nz` 和 `o_nnz` 指定非对角部分。对于全局方阵，每个进程的对角部分由其本地行及对应列构成，是一个方形子矩阵；非对角部分则包含本地行对应的其余列，是一个矩形子矩阵。各块的排列顺序由 MPI 通信器中的进程秩决定。也就是说，在传给 `MatCreateAIJ()` 的通信器中，秩为 0 的进程拥有矩阵最上方的行；秩为 i 的进程拥有矩阵的第 i 个行块。

#### 并行 AIJ 稀疏矩阵的内存预分配

如上所述，预分配内存对于提升矩阵组装性能至关重要，因为它可以减少内存分配和数据复制的次数。下面以三个进程为例，说明如何为 `MATMPIAIJ` 格式的矩阵预分配内存。考虑一个 8×8 矩阵，默认分区方式为：第一个进程负责三行，第二个进程负责三行，第三个进程负责两行。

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

第一个进程上的“对角线”子矩阵 `d` 为

$$
\left( \begin{array}{ccc}
1  & 2  & 0  \\
0  & 5  & 6  \\
9  & 0  & 10
\end{array} \right),
$$

“非对角线”子矩阵 `o` 为

$$
\left( \begin{array}{ccccc}
 0  & 3  & 0   & 0  & 4  \\
 7  & 0  & 0   & 8  & 0  \\
 11 & 0  & 0   & 12 & 0  \\
\end{array} \right).
$$

对于第一个进程，可以将 `d_nz` 设为 2（每行有 2 个非零元），也可以将 `d_nnz` 设为 $\{2,2,2\}.$ 同理，由于 `o` 矩阵的每行有 2 个非零元，可以将 `o_nz` 设为 2，或者将 `o_nnz` 设为 $\{2,2,2\}$。

第二个进程上的 `d` 子矩阵为

$$
\left( \begin{array}{cccccccccc}
 15 & 16 & 17 \\
 19 & 20 & 21 \\
 22 & 23 & 0
\end{array} \right) .
$$

因此，可以将 `d_nz` 设置为 3，因为每行非零元的最大数量为 3；也可以将 `d_nnz` 设置为
$\{3,3,2\}$，表示前两行各有 3 个非零元，第三行有 2 个。第二个进程对应的 `o` 子矩阵为

$$
\left( \begin{array}{cccccccccc}
13 & 0  & 14 &  0  & 0  \\
0  & 18 & 0  &  0  & 0 \\
0  & 0  & 0  &  24 & 0 \\
\end{array} \right)
$$

因此，可以将 `o_nz` 设置为 2，也可以将 `o_nnz` 设置为 {2,1,1}。

请注意，除预分配存储空间时（如上所述）外，用户不会直接操作 `d` 和 `o` 子矩阵。此外，预分配的空间不必完全准确；只要估算得足够接近，矩阵组装仍能保持较高效率。

如上所述，选项 `-info` 会输出矩阵组装期间预分配是否成功的信息。对于
`MATMPIAIJ` 和 `MATMPIBAIJ` 格式，PETSc 还会列出每个进程上由其他进程生成、并由该进程负责存储的元素数量。例如，以下输出

```
MatAssemblyBegin_MPIAIJ:Stash has 10 entries, uses 0 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 3 entries, uses 0 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 5 entries, uses 0 mallocs
```

表明由其他进程生成的值很少。另一方面，以下输出

```
MatAssemblyBegin_MPIAIJ:Stash has 100000 entries, uses 100 mallocs
MatAssemblyBegin_MPIAIJ:Stash has 77777 entries, uses 70 mallocs
```

表明有大量值是在“错误”的进程上生成的。这种情况可能导致效率低下，因为将值传送到“正确”的进程通常代价高昂。在应用程序代码中使用 `MatGetOwnershipRange()`，应有助于用户在拥有这些条目的进程上生成大多数条目。

*注意*：在“错误”的进程上生成一些条目并无妨。这通常能让代码更清晰、更简洁，也更不容易出错。切勿为了让所有值都在本地生成而使代码过于复杂；应合理组织代码，让*大多数*值在本地生成。

例程 `MatCreateAIJCUSPARSE()` 可用于为 NVIDIA 系统创建基于 GPU 的矩阵。
`MatCreateAIJHIPSPARSE()` 可用于为 AMD GPU 创建矩阵。
`MatCreateAIJKokkos()` 可用于创建适用于 CPU、OpenMP、NVIDIA、AMD 或 Intel GPU 系统的矩阵。

有时难以高效计算所需的预分配信息。为此，PETSc 提供了特殊的 `MatType` `MATPREALLOCATOR`，使这一计算更加简便。首先创建这种类型的矩阵，然后使用实际计算矩阵数值时所用的代码，为该矩阵调用 `MatSetValues()`；此时无需提供预分配信息，也无需提供矩阵的数值。完成后，调用 `MatPreallocatorPreallocate()`，将累积的预分配信息提供给实际用于计算的矩阵。PETSc 希望今后进一步简化这一过程，最终移除 `MATPREALLOCATOR`：届时，任何类型的矩阵在首次组装时都可直接自动采用这种高效的插入方式，而无需用户提供详细的预分配信息。

有关 PETSc 中可用的矩阵类型表，请参见 {any}`doc_matrix`。

(sec_matlmvm)=

#### 有限内存变度量（LMVM）矩阵

变度量方法又称拟牛顿法，常用于求根问题。此类方法基于割线条件，通过逐次非线性更新来近似雅可比矩阵或其逆矩阵。有限内存变体不存储完整的显式雅可比矩阵，而是利用固定数量的更新向量计算前向作用和逆作用。

```{list-table} PETSc 中的 LMVM 矩阵实现。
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
* - 受限 Broyden 族（全存储对角形式）
  - `MATLMVMDiagBrdn`
  - `lmvmdiagbrdn`
  - SPD
```

PETSc 实现了上表所列的七种 LMVM 矩阵。可通过调用
`MatCreate()` 和 `MatSetType()` 创建这些矩阵；它们还共享若干
接口函数。下面介绍其中最重要的几个：

- `MatLMVMAllocate(Mat B, Vec X, Vec F)` – 创建内部数据
  结构，用于存储非线性更新并计算
  矩阵的前向和逆向作用。向量 `X` 定义解空间，向量 `F` 定义
  更新历史所用的函数空间。
- `MatLMVMUpdate(Mat B, Vec X, Vec F)` – 根据非线性更新修正
  近似雅可比矩阵，使得 $s_k = x_k - x_{k-1}$，且
  $y_k = f(x_k) - f(x_{k-1})$，其中 $k$ 为
  更新序号。
- `MatLMVMReset(Mat B, PetscBool destructive)` – 清除
  累积的非线性更新，并将矩阵重置为初始
  状态。如果 `destructive = PETSC_TRUE`，重置还会销毁
  内部数据结构；此后必须再次调用分配函数，矩阵才能继续接受更新，
  并用于矩阵乘法和求解。
- `MatLMVMSetJ0(Mat B, Mat J0)` – 设置应用更新所依据的
  初始雅可比矩阵。如果未提供初始雅可比矩阵，更新将应用于单位矩阵。

LMVM 矩阵支持通过 `MatMult()` 或 `MatMultAdd()` 将矩阵作用于向量，
也支持通过 `MatSolve()` 求逆作用。此外，它们还支持
`MatCreateVecs()`、`MatDuplicate()` 和 `MatCopy()` 操作。

受限 Broyden 族、DFP 和 BFGS 方法（包括其稠密版本）还支持特殊的雅可比矩阵初始化和缩放选项，可通过
`-mat_lmvm_scale_type (none|scalar|diagonal)` 设置。下面介绍这些
选项：

- `none` – 将初始雅可比矩阵设为单位矩阵。计算搜索方向或更新近似时
  无须额外计算。不过，与采用其他初始化方式相比，
  要使牛顿法收敛，通常需要进行更多次函数求值。

- `scalar` – 将初始雅可比矩阵设为单位矩阵的标量倍数。通过求解下面的
  一维优化问题确定标量值 $\sigma$：

  $$
  \min_\sigma \|\sigma^\alpha Y - \sigma^{\alpha - 1} S\|_F^2,
  $$

  其中，矩阵 $S$ 和 $Y$ 的列分别由部分更新向量 $s_k$ 和 $y_k$ 构成。
  $\alpha \in [0, 1]$ 由用户通过 `-mat_lmvm_alpha` 设置；不同 LMVM
  实现的默认值可能不同。例如，BFGS 的默认值为 $\alpha = 1$，此时得到
  经典的标量初始化 $y_k^T s_k / y_k^T y_k$。默认使用 1 次更新（即仅使用最新一次更新）
  构造矩阵 $S$ 和 $Y$；可通过 `-mat_lmvm_sigma_hist` 更改更新次数。此方法受
  Gilbert 和 Lemarechal {cite}`keyprefix-gilbert-lemarechal` 启发。

- `diagonal` – 使用全内存受限 Broyden 更新公式构造用于雅可比矩阵初始化的对角矩阵。
  虽然采用的是全内存公式，实际内存占用却仅包括表示对角线的向量，以及构造该向量所需的一些工作向量。
  此外，按照 {cite}`keyprefix-gilbert-lemarechal` 中的建议，每次更新时都会重新缩放对角线项。这种初始化方法在所有可用选项中计算量最大，但通常能显著减少求解所需的函数求值次数。

稠密实现与 DFP 和 BFGS 在数值上等价，但通过增加存储开销来尽量减少内存数据传输 {cite}`keyprefix-ErwayMarcia2017`。通常，DFP 和 BFGS 的稠密形式 `MATLMVMDDFP` 和 `MATLMVMDBFGS` 在 CPU 和 GPU 上都应比经典递归版本更快。需要注意的是，稠密 BFGS 的 `MatMult` 和稠密 DFP 的 `MatSolve` 都需要进行 Cholesky 分解；使用 `none` 以外的雅可比矩阵选项时，这种分解可能导致数值不稳定。因此，默认情况下启用经典递归算法，以避免进行 Cholesky 分解。可通过 `-mat_lbfgs_recursive` 和 `-mat_ldfp_recursive` 切换此选项。

稠密拟牛顿实现 `MATLMVMDQN` 使用 `MATLMVMDBFGS` 的 `MatSolve` 实现自身的 `MatSolve`，并使用 `MATLMVMDDFP` 的 `MatMult` 实现自身的 `MatMult`。它是一种混合实现，既避免递归实现，也避免 Cholesky 分解，但代价是数值精度有所降低。

注意，用户通过 `MatLMVMSetJ0()` 提供的初始雅可比矩阵会覆盖并禁用所有内置初始化方法。

(sec_matdense)=

### 稠密矩阵

PETSc 提供串行和并行两种稠密矩阵格式。每个进程都以通常的 Fortran 列主序格式存储矩阵元素。要创建维度为 `m` × `n` 的 PETSc 串行稠密矩阵 `A`，可调用：

```
MatCreateSeqDense(PETSC_COMM_SELF,PetscInt m,PetscInt n,PetscScalar *data,Mat *A);
```

参数 `data` 可用于指定矩阵存储空间的位置（适用于希望自行分配存储空间的 Fortran 用户）。大多数用户只需将 `data` 设为 `NULL`，由 PETSc 管理矩阵内存分配。要创建并行稠密矩阵 `A`，可调用：

```
MatCreateDense(MPI_Comm comm,PetscInt m,PetscInt n,PetscInt M,PetscInt N,PetscScalar *data,Mat *A)
```

参数 `m`、`n`、`M` 和 `N` 分别表示局部行数、局部列数、全局行数和全局列数。局部参数或全局参数都可以设为 `PETSC_DECIDE`，由 PETSc 确定相应的大小。矩阵在每个进程上存储固定数量的行：若 `m` 已指定，则该数量由 `m` 给出；若 `m` 为 `PETSC_DECIDE`，则由 PETSc 确定。

PETSc 不提供并行稠密直接求解器，而是通过接口调用提供此类求解器的外部软件包。本手册重点介绍稀疏迭代求解器。

(sec_matnest)=

### 块矩阵

当需要耦合含义不同的变量时，常会用到块矩阵，尤其是在求解带约束的问题（例如不可压缩流）和多物理场问题时。块的数量通常较少，且每个块都进行并行划分。下面以一个分量标记为 $a,b,c$ 的 $3\times 3$ 系统为例。对未知数进行适当编号后，矩阵可写为

$$
\left( \begin{array}{ccc}
    A_{aa} & A_{ab} & A_{ac} \\
    A_{ba} & A_{bb} & A_{bc} \\
    A_{ca} & A_{cb} & A_{cc}
  \end{array} \right) .
$$

该矩阵有两种截然不同的存储方式：一种是将所有块的条目合并到一个已组装的稀疏矩阵中（“整体式”）；另一种是为每个块分别存储一个已组装的矩阵（“嵌套式”）。这两种格式在不同操作下的性能表现各异。许多预条件器要求使用整体式格式；而某些对求解块系统非常有效的预条件器（见 {any}`sec_block_matrices`）使用嵌套式格式时效率更高。为保持灵活性，我们希望同一套代码既能以整体式格式，也能以嵌套式格式组装块矩阵。此外，出于软件可维护性和测试的考虑，尤其是在多物理场问题中各团队可能分别负责组装不同的块，最好能用完全相同的代码单独组装一个块，或将它作为更大系统的一部分来组装。为此，我们引入 {numref}`fig_localspaces` 所示的四个空间。

- 整体式全局空间是 Krylov 和 Newton 求解器运行的空间；在整个块系统中，相关操作均采用集体调用语义。
- 分块全局空间将各块分开，但每个分块仍采用集体调用语义。
- 分块局部空间添加幽灵点，并将各块分开。在此空间中执行操作无需并行通信。这通常是矩阵组装代码最自然、也最灵活的空间。
- 整体式局部空间可以看作在整体式全局空间中添加幽灵点所得的空间。不过，通常将其简单视为每个进程上各分块局部空间的拼接更为自然。组装期间一般不会在此空间中显式操作向量或矩阵，但它便于指定正在组装矩阵的哪一部分。

:::{figure} /images/manual/localspaces.svg
:alt: The relationship between spaces used for coupled assembly.
:name: fig_localspaces

耦合组装所用空间之间的关系。
:::

与矩阵格式无关的组装，关键在于使用函数

```
MatGetLocalSubMatrix(Mat A,IS isrow,IS iscol,Mat *submat);
```

该函数提供矩阵`A`的一个“视图”`submat`。矩阵`A`在整体全局空间中作用，而`submat`将由`iscol`定义的分块局部空间映射到由`isrow`定义的分块局部空间。索引集指定了整体局部空间中`submat`所作用的部分。

如果使用嵌套矩阵格式，`MatGetLocalSubMatrix()`会找到相应的嵌套块并直接返回，不会复制数据。在这种情况下，`submat`是功能完整的矩阵，并具有并行通信器。如果使用整体矩阵格式，`MatGetLocalSubMatrix()`则会在`PETSC_COMM_SELF`上返回一个代理矩阵。该代理矩阵不提供矩阵元素值，也不实现`MatMult()`；但它实现了`MatSetValuesLocal()`，并且当`isrow`和`iscol`具有相同的固定块大小时，还实现了`MatSetValuesBlockedLocal()`。

请注意，`submat`不一定是功能完整的矩阵，而且调用者事先甚至无法知道它属于哪个通信器；但它始终实现局部组装函数，这些函数都不是集体操作。如果使用`DMCOMPOSITE`，可通过`DMCompositeGetLocalISs()`获取索引集`isrow`和`iscol`。`DMCOMPOSITE`也可用于创建矩阵：使用`-prefix_dm_mat_type nest`可指定`MATNEST`格式，使用`-prefix_dm_mat_type aij`可指定`MATAIJ`格式。有关该接口的简单示例，请参见<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex28.c.html">SNES 教程 ex28</a>。

(sec_matoptions)=

## 基本矩阵操作

表{any}`2.2 <fig_matrixops>`总结了 PETSc 的基本矩阵操作。下面简要介绍其中几种操作。

并行矩阵可以与一个含有`n`个局部元素的向量相乘，得到一个含有`m`个局部元素的向量。也就是说，要计算乘积

```
MatMult(Mat A,Vec x,Vec y);
```

应按如下方式创建向量`x`和`y`：

```
VecCreateMPI(MPI_Comm comm,n,N,&x);
VecCreateMPI(MPI_Comm comm,m,M,&y);
```

默认情况下，如果由 PETSc 决定每个进程本地存储的分量数（即将`PETSC_DECIDE`作为第二个参数传给`VecCreateMPI()`，或使用`VecCreate()`），那么维度相同的向量和矩阵会自动兼容，可用于并行矩阵-向量运算。

除了矩阵-向量乘法例程，PETSc还提供了计算矩阵转置与向量乘积的例程：

```
MatMultTranspose(Mat A,Vec x,Vec y);
```

还有将结果加到另一个向量的版本：

```
MatMultAdd(Mat A,Vec x,Vec y,Vec w);
MatMultTransposeAdd(Mat A,Vec x,Vec y,Vec w);
```

这两个例程分别计算$w = A x + y$和$w = A^{T} x + y$。在C语言中，`y`和`w`可以是同一个向量。在Fortran中，语言标准不允许这样做，但PETSc仍支持这种用法。

可以使用以下命令将矩阵（无论是串行矩阵还是并行矩阵）输出到屏幕：

```
MatView(Mat mat,PETSC_VIEWER_STDOUT_WORLD);
```

也可以使用其他查看器。例如，以下命令可将矩阵的非零结构绘制到默认的X窗口中：

```
MatView(Mat mat,PETSC_VIEWER_DRAW_WORLD);
```

还可以使用

```
MatView(Mat mat,PetscViewer viewer);
```

其中`viewer`是通过`PetscViewerDrawOpen()`获得的。其他查看器和选项在`MatView()`手册页和{any}`sec_viewers`中给出。

```{list-table} PETSc矩阵运算
:name: fig_matrixops
:header-rows: 1

* - 函数名
  - 运算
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

```{list-table} MatStructure 的取值
:name: fig_matstructure
:header-rows: 1

* - 名称
  - 含义
* - `SAME_NONZERO_PATTERN`
  - 两个矩阵的非零模式相同
* - `DIFFERENT_NONZERO_PATTERN`
  - 两个矩阵的非零模式可能不同
* - `SUBSET_NONZERO_PATTERN`
  - 第二个矩阵的非零模式是第一个矩阵非零模式的子集
* - `UNKNOWN_NONZERO_PATTERN`
  - 两个矩阵的非零模式之间的关系未知
```

`MatNorm()`的`NormType`参数可取`NORM_1`、
`NORM_INFINITY`或`NORM_FROBENIUS`。

(sec_matrixfree)=

## 应用专用的自定义矩阵

有些用户倾向于采用矩阵自由方法求解偏微分方程，因为这类方法无需显式存储矩阵。用户也可能已有自定义的矩阵数据结构及其操作例程，并希望将其封装为`Mat`，即实现自己的矩阵类型。

要使用PETSc提供的矩阵自由矩阵，通过有限差分近似矩阵-向量乘积，请调用`MatCreateMFFD()`，参见{any}`sec_nlmatrixfree`。若要提供自己的矩阵操作（例如`MatMult()`），可使用以下命令创建`Mat`结构，而不实际生成矩阵：

```
MatCreateShell(MPI_Comm comm, PetscInt m, PetscInt n, PetscInt M, PetscInt N, PetscCtx ctx, Mat *mat);
```

这里，`M`和`N`分别是矩阵的全局行数和列数，`m`和`n`分别是局部行数和列数；`ctx`是指向用户自定义壳矩阵操作所需数据的指针。关于这些参数的更多信息，请参阅手册页。大多数矩阵自由算法只需将线性算子作用于向量。为实现这一操作，用户必须编写一个调用形式如下的例程：

```
UserMult(Mat mat,Vec x,Vec y);
```

然后，使用以下命令将该例程与矩阵`mat`关联：

```
MatShellSetOperation(Mat mat,MatOperation MATOP_MULT, (void(*)(void)) PetscErrorCode (*UserMult)(Mat,Vec,Vec));
```

这里，`MATOP_MULT`是矩阵-向量乘法操作的名称。在每个用户自定义例程（例如`UserMult()`）中，用户应调用`MatShellGetContext()`获取由`MatCreateShell()`设置的用户上下文`ctx`。这个壳矩阵可用于后续章节讨论的迭代线性方程求解器。

例程`MatShellSetOperation()`也可用于设置其他矩阵操作。文件
`$PETSC_DIR/include/petscmat.h`（<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscmat.h.html">源代码</a>）
列出了所有矩阵操作，其名称形式为`MATOP_<OPERATION>`；其中
`<OPERATION>`是对应用户接口例程名称的大写形式（例如，`MatMult()`
$\to$ `MATOP_MULT`）。所有用户提供的函数都采用与常规矩阵接口例程相同的调用序列，因为它们要通过同一接口调用。例如，`MatMult(Mat,Vec,Vec)` $\to$
`UserMult(Mat,Vec,Vec)`。由于最后一个参数可能是多种不同的函数（具体取决于`MatOperation`），因此传给`MatShellSetOperation()`的最后一个参数需要转换为`void *`。

注意，`MatShellSetOperation()`也可作为一种“后门”手段，为其他存储格式的矩阵操作引入用户自定义行为（例如，替换PETSc为`MATSEQAIJ`格式提供的默认LU分解例程）。不过，我们建议谨慎使用这种方式，因为新例程中的错误很容易影响其他例程。

另请参见{any}`sec_nlmatrixfree`，了解用于非线性求解器无矩阵方法的一组实用工具。

(sec_mattranspose)=

## 矩阵的转置

PETSc提供了几种处理矩阵转置的方法。

```
MatTranspose(Mat A,MatReuse MAT_INITIAL_MATRIX or MAT_INPLACE_MATRIX or MAT_REUSE_MATRIX,Mat *B)
```

此调用会显式构造矩阵转置，可以原地进行，也可以生成新矩阵。使用`MAT_INPLACE_MATRIX`调用后，还可以使用`MAT_REUSE_MATRIX`再次调用；如果矩阵A发生变化，转置也会重新计算。内部会跟踪A的非零模式是否发生变化，以便在模式未变时重用符号转置，提高效率。

```
MatTransposeSymbolic(Mat A,Mat *B)
```

此例程只计算矩阵的符号转置。调用后，可以使用`MatTranspose()`并指定`MAT_REUSE_MATRIX`，以计算数值转置。

有时，已有的B矩阵具有存储转置所需的稀疏模式，因此希望重用该矩阵，而不是调用`MatTranspose`(A,\`\`MAT_INITIAL_MATRIX\`\`,&B)创建新矩阵。但此时不能直接调用`MatTranspose`(A,\`\`MAT_REUSE_MATRIX\`\`,&B)，而应先调用`MatTransposeSetPrecusor`(A,B)，再调用`MatTranspose`(A,\`\`MAT_REUSE_MATRIX\`\`,&B)。该例程会为B设置所需的元数据，以便高效计算数值转置。

例程 `MatCreateTranspose`(A,&B) 会创建一个代理矩阵 B，使其行为等同于 A 的转置，而不显式构造转置矩阵。例如，`MatMult`(B,x,y) 会计算 A 的转置与 x 的矩阵-向量乘积。

(sec_othermat)=

## 其他矩阵操作

在许多迭代计算中（例如使用非线性方程求解器时），重用矩阵的非零结构可以提高效率，避免每次生成矩阵时都重新确定其结构。要保留矩阵及其非零结构，同时清零矩阵元素，可以使用

```
MatZeroEntries(Mat A);
```

此例程会将矩阵数据结构中的元素置零，但保留表示非零元素位置的信息。因此，后续组装矩阵的开销会小得多，因为无需分配或复制内存。当然，也可以调用 `MatSetValues()`，显式地将选定的矩阵元素置零。

默认情况下，如果在之前不存在非零元素的位置创建新条目，将为新条目分配空间。为了防止分配额外内存并直接丢弃这些新条目，可以使用选项

```
MatSetOption(Mat A,MAT_NEW_NONZERO_LOCATIONS,PETSC_FALSE);
```

矩阵组装完成后，可以只进行数值分解，而不必重新排序或进行符号分解。这样可以节省一些计算时间，但要求分解不能原地进行。

数值求解椭圆型偏微分方程时，处理 Dirichlet 边界条件可能比较麻烦。通常希望先不考虑边界条件组装矩阵，再在最后施加 Dirichlet 边界条件。在数值分析课程中，这一过程通常描述为：将已知的边界条件移至右端，然后求解只包含内部未知量的较小线性系统。然而，这种做法需要从原矩阵中提取大型子矩阵，并为其创建相应的数据结构，因而可能耗费大量时间和内存。

一种简单的处理方法是将矩阵中对应于已知边界条件的行替换为单位矩阵对应的行（或其缩放形式）。可以使用以下命令完成此操作：

```
MatZeroRows(Mat A,PetscInt numRows,PetscInt rows[],PetscScalar diag_value,Vec x,Vec b),
```

或者等价地，

```
MatZeroRowsIS(Mat A,IS rows,PetscScalar diag_value,Vec x,Vec b);
```

对于稀疏矩阵，此操作会移除指定行的数据结构。如果指针 `diag_value` 为 `NULL`，还会移除对角线项；如果指针不为 `NULL`，则会将其指向的值用作被消除行的对角线项。

这种方法的一个优点是：求解非线性问题时，如果每次迭代中的 Dirichlet 边界条件位置相同，且矩阵的非零结构保持不变，用户可以在第一次迭代中调用 `MatZeroRows()`。在第二次迭代生成矩阵之前，用户应调用

```
MatSetOption(Mat A,MAT_NEW_NONZERO_LOCATIONS,PETSC_FALSE);
```

此后，不会再向矩阵的这些（边界）行插入新值。

如果为每个进程提供以矩阵局部编号表示的 Dirichlet 位置，也可以使用 `MatZeroRowsLocal()` 和 `MatZeroRowsLocalIS()`。`MatZeroRows()` 的一个缺点是会破坏矩阵的对称性。因此，可以改用

```
MatZeroRowsColumns(Mat A,PetscInt numRows,PetscInt rows[],PetscScalar diag_value,Vec x,Vec b),
```

或等价地，

```
MatZeroRowsColumnsIS(Mat A,IS rows,PetscScalar diag_value,Vec x,Vec b);
```

对于已组装的矩阵，这些函数都只能调用一次来更新向量 x 和 b。如果要用同一个矩阵求解多个右端项问题，就不能使用这些函数，因为首次调用时，用于更新向量 b 的矩阵项就会被移除。

将行置零后，新矩阵中可能会有许多行只含一个对角线项，从而影响并行负载均衡。`PCREDISTRIBUTE` 预条件器会移除所有置零的行及其对应的列，根据移除的列调整右端项，然后在各进程间重新分配所得较小矩阵的行。因此，可以用 `MatZeroRows()` 处理 Dirichlet 点，再使用 `PCREDISTRIBUTE` 预条件器求解。注意，如果原矩阵是对称矩阵，求解时使用的较小矩阵也会保持对称。

另一个值得关注的矩阵例程是

```
MatConvert(Mat mat,MatType newtype,Mat *M)
```

该函数将矩阵 `mat` 转换为新矩阵 `M`，新矩阵的格式可以与原矩阵相同，也可以不同。将 `newtype` 设为 `MATSAME`，即可复制矩阵并保持其格式。其他可用的矩阵类型见 `$PETSC_DIR/include/petscmat.h`（[源文件](PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscmat.h.html)）；常见类型包括 `MATSEQDENSE`、`MATSEQAIJ`、`MATMPIAIJ`、`MATSEQBAIJ` 和 `MATMPIBAIJ`。

在某些应用中，应用程序可能需要直接访问矩阵元素。对于本地行，可以使用以下命令：

```
MatGetRow(Mat A,PetscInt row, PetscInt *ncols,const PetscInt (*cols)[],const PetscScalar (*vals)[]);
```

参数 `ncols` 返回该行中非零元的数量；`cols` 和 `vals` 分别返回该行的列索引（索引从零开始）和值。如果只需要列索引而不需要对应的矩阵元素，可以将 `vals` 参数设为 `NULL`；同样，如果只需要矩阵元素，也可以将 `cols` 参数设为 `NULL`。通过 `MatGetRow()` 取出的值只能读取，不能修改。要更改矩阵元素，必须使用 `MatSetValues()`。

使用完一行后，*必须* 调用

```
MatRestoreRow(Mat A,PetscInt row,PetscInt *ncols,PetscInt **cols,PetscScalar **vals);
```

以释放调用 `MatGetRow()` 时分配的空间。

(sec_symbolic_numeric)=

## 稀疏矩阵操作的符号阶段与数值阶段

许多稀疏矩阵操作可以分为两个阶段，以便优化计算：符号阶段负责创建所需的数据结构，并完成所有不依赖矩阵数值的计算；随后，数值阶段可以利用符号阶段计算得到的信息执行一次或多次计算。此类操作包括 `MatTranspose()`、`MatCreateSubMatrices()`、`MatCholeskyFactorSymbolic()` 和 `MatCholeskyFactorNumeric()`。PETSc 提供了两种不同的 API 来利用这些优化。

第一种方法在 API 中显式区分这两个阶段，例如 `MatCholeskyFactorSymbolic()` 和 `MatCholeskyFactorNumeric()`。调用者可以根据对稀疏矩阵非零结构变化的了解，在需要时调用相应的例程。实际上，调用者可以使用 `MatGetNonzeroState()` 判断是否需要重新进行符号计算。这种方法的缺点是，非零结构发生变化时，调用者必须负责创建新的矩阵。

第二种方法以 `MatTranspose()` 为例，不在 API 中显式区分两个阶段，而是通过 API 传递 `MatReuse` 标志，指明符号数据结构是否已经可用，还是需要重新计算。因此，先调用 `MatTranspose(A,MAT_INITIAL_MATRIX,&B)`，之后便可在 A 矩阵的数值发生变化时，反复调用 `MatTranspose(A,MAT_REUSE_MATRIX,&B)`。理论上，如果 A 的非零结构发生变化，PETSc 可以在同一个 B 矩阵中自动重新执行符号计算。但实际上，对于大多数 PETSc 例程，只有在非零结构保持不变时，`MAT_REUSE_MATRIX` 才能正常工作；否则代码可能崩溃。这种方法的优点是，只要正确处理非零结构变化，调用代码就不必跟踪矩阵的非零状态，一切都会“自动完成”。不过，调用者仍须知道何时是首次调用，并在首次调用时使用 `MAT_INITIAL_MATRIX` 标志。如果底层实现语言支持在运行时检测尚未初始化的变量，就不需要 `MatReuse` 标志。

PETSc采用两种方法，是因为在其早期开发过程中，同一编程问题曾以两种不同方式解决。更理想的模型应将二者结合起来：既显式区分各个阶段，又提供统一操作，在内部恰当地调用这两个阶段，并处理非零结构的变化。这样可以在许多地方简化代码；多数情况下，统一 API 可以取代分阶段调用。

参见 {any}`sec_matsub` 和 {any}`sec_matmatproduct`。

(sec_graph)=

## 图操作

PETSc提供四类图操作，将稀疏 `Mat` 矩阵视为图来处理。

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
* - 用于并行计算的划分
  - `MatPartitioning`
  - `MatPartitioningType`
  - {any}`sec_partitioning`
* - 用于并行计算或构造雅可比矩阵的着色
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

对于几乎所有非结构化网格计算，网格各部分在进程间的分布会显著影响性能，也会影响各进程的工作负载和内存占用。在大多数 PDE 计算中，网格划分及其在进程间的分布可以（也应当）作为数值计算前的预处理步骤完成。但这并不意味着必须使用单独的串行程序；实际上，只需在程序创建并行网格数据结构之前完成即可。PETSc提供了ParMETIS接口（ParMETIS由George Karypis开发；关于安装PETSc以使用ParMETIS，请参见[PETSc安装说明](https://petsc.org/release/install/)），因此可以并行完成划分。目前，PETSc不直接支持动态重划分、通过在进程间迁移矩阵条目来实现负载均衡等功能。对于需要网格细化的问题，PETSc采用“重建数据结构”的方式，而不采用“维护支持插入或删除额外向量和矩阵行列的动态数据结构”的方式。

PETSc使用 `MatPartitioning` 对象实现划分。首先，创建一个并行矩阵，其中存储待划分网格（或其他图结构对象）的连通信息。可使用以下命令创建该矩阵：

```
MatCreateMPIAdj(MPI_Comm comm,int mlocal,PetscInt n,const PetscInt ia[],const PetscInt ja[],PetscInt *weights,Mat *Adj);
```

参数 `mlocal` 表示该进程提供的图行数；`n` 表示总列数，即所有进程的 `mlocal` 之和。参数 `ia` 和 `ja` 分别是这些行的行指针和列索引，采用并行压缩稀疏行格式，索引从 0 开始，*而不是*从 1 开始。

:::{figure} /images/manual/usg.*
:alt: 简单非结构化网格上的编号
:name: fig_usg

简单非结构化网格上的编号
:::

当然，这要求网格（图）的信息已经分布到各进程上。初始分布方式并不重要；例如，可以将文件中的前 $n_0$ 个节点分配给第一个进程，将接下来的 $n_1$ 个节点分配给第二个进程，以此类推。

例如，下面展示三角形网格按以下方式划分时 `ia` 和 `ja` 的形式：

1. 按单元（三角形）划分

- 进程 0：`mlocal = 2`，`n = 4`，`ja =``{2,3, 3}`，
  `ia =` `{0,2,3}`
- 进程 1：`mlocal = 2`，`n = 4`，`ja =``{0, 0,1}`，
  `ia =``{0,1,3}`

注意，单元不与自身相连；这里只列出边连接（在某些情况下，也可能包括单元之间仅共享一个顶点的连接）。上面的空格表示矩阵行之间的分隔。接下来：

2. 按顶点划分。

- 进程 0：`mlocal = 3`，`n = 6`，
  `ja =``{3,4, 4,5, 3,4,5}`, `ia =``{0, 2, 4, 7}`
- 进程 1：`mlocal = 3`，`n = 6`，
  `ja =``{0,2, 4, 0,1,2,3,5, 1,2,4}`,
  `ia =``{0, 3, 8, 11}`。

创建连通性矩阵后，可运行以下代码生成新划分所需的编号映射：

```
MatPartitioningCreate(MPI_Comm comm,MatPartitioning *part);
MatPartitioningSetAdjacency(MatPartitioning part,Mat Adj);
MatPartitioningSetFromOptions(MatPartitioning part);
MatPartitioningApply(MatPartitioning part,IS *is);
MatPartitioningDestroy(MatPartitioning *part);
MatDestroy(Mat *Adj);
ISPartitioningToNumbering(IS is,IS *isg);
```

得到的 `isg` 为每个局部节点提供其新的全局编号；`is` 则给出每个局部节点被分配到的进程编号。

确定节点的新编号后，必须对所有节点重新编号，并将网格信息迁移到相应的进程。命令

```
AOCreateBasicIS(isg,NULL,&ao);
```

生成一个 `AO` 对象（参见 {any}`sec_ao`）。该对象可与 `is` 和 `isg` 配合使用，将相关网格信息迁移到正确的进程，并重新编号节点。在这里，新排序称为“应用程序”排序。因此，`AOPetscToApplication()` 将旧的全局索引转换为新的全局索引，而 `AOApplicationToPetsc()` 则将新的全局索引转换回旧的全局索引。

目前，PETSc 尚未提供可全面管理数据迁移和节点重编号的工具，因为这取决于网格信息的存储数据结构，以及应用程序所需网格信息的类型。PETSc 计划今后进一步支持这类操作，但要设计出合适的通用用户接口，并提供适用于各种网格的可扩展实现，还需要投入大量时间。

关于如何进行图着色，以及如何计算图重排序以减少稀疏矩阵分解中的填充，请参见 {any}`sec_fdmatrix` 和 {any}`sec_matfactor`。

```{bibliography} /petsc.bib
:filter: docname in docnames
:keyprefix: keyprefix-
:labelprefix: ref-
```
