(ch_advanced)=

# 矩阵与求解器的高级功能

本章介绍 PETSc 矩阵和求解器的其他功能。

(sec_matsub)=

## 提取子矩阵

可以使用以下接口，从给定的并行或串行矩阵中提取子矩阵：

```
MatCreateSubMatrix(Mat A,IS rows,IS cols,MatReuse call,Mat *B);
```

该接口根据矩阵`A`的`rows`和`cols`提取子矩阵，并将结果存入`B`。若`call`为`MAT_INITIAL_MATRIX`，则创建矩阵`B`；若`call`为`MAT_REUSE_MATRIX`，则复用先前调用创建的`B`。`PCFIELDSPLIT`内部会使用此接口。

还可以使用以下接口，在每个 MPI 进程上提取一个或多个子矩阵：

```
MatCreateSubMatrices(Mat A,PetscInt n,IS rows[],IS cols[],MatReuse call,Mat *B[]);
```

该接口根据矩阵`A`的`rows[k]`和`cols[k]`，在当前进程上提取`n`个（可以为零个）串行矩阵，并将它们存入数组`B[k]`。若`call`为`MAT_INITIAL_MATRIX`，则创建矩阵数组`B`；若`call`为`MAT_REUSE_MATRIX`，则复用先前调用创建的`B`。`IS`参数必须是串行的。应使用`MatDestroySubMatrices()`销毁该矩阵数组。`PCBJACOBI`和`PCASM`会使用此接口。

每个子矩阵也可以是并行矩阵，分布在与相应`IS`对`rows[k]`和`cols[k]`关联的`MPI_Comm`上。可使用以下接口：

```
MatCreateSubMatricesMPI(Mat A,PetscInt n,IS rows[],IS cols[],MatReuse call,Mat *B[]);
```

此外，这一类接口还有一个特化版本：

```
MatGetMultiProcBlock(Mat A, MPI_Comm subComm, MatReuse scall,Mat *subMat);
```

一组组互不重叠的 MPI 进程可在各自的子通信器上共享一个并行矩阵。此函数由 `PCBJACOBI` 和 `PCASM` 使用。

还可以调用以下例程：

```
MatCreateRedundantMatrix(Mat A,PetscInt nsubcomm,MPI_Comm subcomm,MatReuse reuse,Mat *matredundant);
```

该例程在每个 `subcomm` 上存储整个矩阵的一个副本，共存储 `nsubcomm` 个副本。构造 `subcomm` 时，可以使用例程 `PetscSubcommCreate()` 及其 `PetscSubcomm` 对象，但并非必须使用。

另一个例程是：

```
MatMPIAdjToSeq(Mat A,Mat *B);
```

这是一个专用例程，可将整个 `MATMPIADJ` 矩阵复制到每个 MPI 进程上。

(sec_matfactor)=

## 矩阵分解

通常，PETSc 用户通过 `KSP` 接口使用矩阵求解器，详见 {any}`ch_ksp`。底层的矩阵分解和三角求解例程也可以直接调用。

根据用户需求，ILU、LU、ICC、Cholesky 和 QR 矩阵分解分为两个或三个阶段。第一阶段是确定矩阵的重排序。重排序通常用于减少稀疏矩阵分解中的填充；对于稠密矩阵，重排序通常没有实际意义。

```
MatGetOrdering(Mat matrix,MatOrderingType type,IS* rowperm,IS* colperm);
```

目前，`type` 支持以下矩阵重排序方式：

- `MATORDERINGNATURAL` - 自然排序
- `MATORDERINGND` - 嵌套剖分
- `MATORDERING1WD` - 单向剖分
- `MATORDERINGRCM` - 反向 Cuthill–McKee 排序
- `MATORDERINGQMD` - 商最小度排序

这些排序也可以通过选项数据库设置。

某些矩阵格式可能只支持其中一部分排序。目前提供的排序均为对称排序，后续可能会加入非对称排序例程。目前，排序例程仅支持串行矩阵。

用户可以通过提供具有以下调用序列的函数来添加自己的排序例程

```
PetscErrorCode reorder(Mat A, MatOrderingType type, IS *rowperm, IS *colperm);
```

这里，`A` 是要生成新排序的矩阵；`type` 可以忽略；`rowperm` 和 `colperm` 分别是排序例程生成的行置换和列置换。用户通过以下命令注册排序例程

```
MatOrderingRegister(const char ordname[], PetscErrorCode (*reorder)(Mat, MatOrderingType, IS *, IS *));
```

输入参数 `ordname` 是用户自选的字符串，可以是 `petscmat.h` 中定义的排序名称，也可以是用户新增的排序名称。有关如何编写重排序例程的示例，请参见 `src/mat/impls/order/sorder.c` 及该目录中的其他文件。

排序例程注册后，可在运行时通过命令行选项 `-pc_factor_mat_ordering_type ordname` 指定使用它。若通过 API 获取排序，用户应将 `ordname` 作为 `MatGetOrdering()` 的第二个参数。

PETSc 矩阵可通过 `MatSolverType` 接口调用多种外部分解器和求解器包。可用的类型包括：
`MATSOLVERSUPERLU_DIST`、`MATSOLVERMUMPS`、`MATSOLVERPASTIX`、`MATSOLVERMKL_PARDISO`、`MATSOLVERMKL_CPARDISO`、
`MATSOLVERUMFPACK`、`MATSOLVERCHOLMOD`、`MATSOLVERKLU`、
`MATSOLVERCUSPARSE`、`MATSOLVERCUDA`、`MATSOLVERHIPSPARSE` 和 `MATSOLVERHIP`。
CUDA 和 HIP 求解器后端支持 GPU。要构建支持 GPU 的 `MATSOLVERSUPERLU_DIST`，请在配置 PETSc 时指定 `--download-superlu_dist`，并指定 `--with-cuda` 或 `--with-hip`；后端配置方法见 {any}`doc_config_accel`。PETSc 中基于矩阵分解的求解器列表见 {any}`doc_linsolve`。

这些包大多会自行计算排序，不能使用外部提供的排序。因此，使用这些包调用以下例程时，可以将`NULL`作为`IS`置换参数传入。

以下例程可对对称和非对称矩阵执行不完全或完全分解，并支持原地、符号和数值分解：

```
MatICCFactor(Mat matrix,IS permutation,const MatFactorInfo *info);
MatCholeskyFactor(Mat matrix,IS permutation,const MatFactorInfo *info);
MatILUFactor(Mat matrix,IS rowpermutation,IS columnpermutation,const MatFactorInfo *info);
MatLUFactor(Mat matrix,IS rowpermutation,IS columnpermutation,const MatFactorInfo *info);
MatQRFactor(Mat matrix, IS columnpermutation, const MatFactorInfo *info);
```

参数`info->fill > 1`表示预估的分解填充量与原始矩阵填充量之比。例如，`info->fill = 2.0`表示预期分解后的矩阵非零元数量是原始矩阵的两倍。

对于稀疏矩阵，分解几乎不会真正原地进行。通常会为分解后的矩阵分配新空间，并释放原有空间。不过，对用户而言，这一操作看起来是原地的，因为分解后的矩阵会替换未分解的矩阵。

两个分解阶段也可以分开执行。推荐使用非原地模式：首先，通过以下例程获取用于存放因子的矩阵对象：

```
MatGetFactor(Mat matrix,MatSolverType package,MatFactorType ftype,Mat *factor);
```

然后执行分解：

```
MatICCFactorSymbolic(Mat factor,Mat matrix,IS perm,const MatFactorInfo *info);
MatCholeskyFactorSymbolic(Mat factor,Mat matrix,IS perm,const MatFactorInfo *info);
MatCholeskyFactorNumeric(Mat factor,Mat matrix,const MatFactorInfo);

MatILUFactorSymbolic(Mat factor,Mat matrix,IS rowperm,IS colperm,const MatFactorInfo *info);
MatLUFactorSymbolic(Mat factor,Mat matrix,IS rowperm,IS colperm,const MatFactorInfo *info);
MatLUFactorNumeric(Mat factor,Mat matrix,const MatFactorInfo *info);

MatQRFactorSymbolic(Mat factor,Mat matrix,IS perm,const MatFactorInfo *info);
MatQRFactorNumeric(Mat factor,Mat matrix,const MatFactorInfo *info);
```

在这种情况下，矩阵`factor`在符号分解和数值分解两个阶段之间的内容未定义。符号分解可以重用。第二次及后续分解时，只需以新的输入矩阵`matrix`和*同一个*已分解矩阵`factor`调用数值分解即可。新输入矩阵的非零结构必须与最初分解的矩阵完全相同，这一点*至关重要*。（数值分解只会覆盖已分解矩阵中的数值，不会改动符号部分，因此可以重用符号分解。）一般而言，对稠密矩阵调用`XXXFactorSymbolic`除了分配新矩阵外不会执行其他操作；所有工作都由`XXXFactorNumeric`例程完成。

既然可以直接调用两阶段例程，为什么还要提供普通的`XXXFactor`例程？这是因为，若要对稀疏矩阵进行原地分解，符号阶段与数值阶段之间的中间结果无法存入`factor`矩阵；而将这些中间值存入正在变换的原矩阵也不合适。最初，组合分解例程既支持原地分解，也支持非原地分解，但后来我们认为这种设计并无必要，而且容易造成混淆。

我们不提供自有的、通过主元选取保证数值稳定性的稀疏矩阵分解算法，因为同时减少填充并进行主元选取可能相当复杂。作为替代，我们提供了一种效果较差的办法。取得重排序后，可使用`MatGetOrdering(Mat A,MatOrdering type,IS *row,IS *col)`，然后调用

```
MatReorderForNonzeroDiagonal(Mat A,PetscReal tol,IS row, IS col);
```

该例程会尝试重排列，使对角线元素的绝对值均不小于`tol`。如果检测到绝对值过小的元素并对其作出调整，行和列将发生不同的置换。此方法不保证有效，但如果问题仅仅是初始排序不理想，或许能有所帮助。使用`KSP`求解器接口时，可以通过选项`-pc_factor_nonzeros_along_diagonal tol`启用此功能。这里的`tol`是可选参数，用于判断某个值是否视为非零；默认值为`1.e-10`。

外部`MatSolverType`中的`MATSOLVERSUPERLU_DIST`和`MATSOLVERMUMPS`会在各自的API内部进行数值主元选取。

外部分解软件包各自提供了许多可选项。有关详情，请查阅相应求解器软件包的手册页，例如`MATSOLVERSUPERLU_DIST`。即使通过`KSP`调用这些分解求解器，大多数选项也可以通过选项数据库轻松设置。

矩阵完成因子分解后，便可用它求解线性方程组。以下四个例程可用于求解：

```
MatSolve(Mat A,Vec x, Vec y);
MatSolveTranspose(Mat A, Vec x, Vec y);
MatSolveAdd(Mat A,Vec x, Vec y, Vec w);
MatSolveTransposeAdd(Mat A, Vec x, Vec y, Vec w);
```

这些例程中的矩阵`A`必须由分解例程生成；否则会报错。通常，用户应使用下一章介绍的`KSP`求解器，而不是直接调用这些分解和求解例程。

某些分解还支持求解多个右端项，这些右端项存储在`Mat`中。可使用

```
MatMatSolve(Mat A,Mat B,Mat X);
```

以及

```
MatMatSolveTranspose(Mat A,Mat B,Mat X);
```

最后，`MATSOLVERMUMPS`支持访问部分分解后得到的舒尔补，也支持通过`MatGetInertia()`获取矩阵的惯性。

(sec_matmatproduct)=

## 矩阵-矩阵乘积

PETSc提供了计算多种矩阵-矩阵乘积的例程。本节将介绍两类可用例程。具体用法请参阅`MatCreateProduct()`和`MatMatMult()`。

## 直接创建PC

用户可通过`KSPGetPC()`从`KSP`上下文获取预条件器上下文。虽然通常很少需要，但也可以直接创建、操作和销毁`PC`上下文。创建`PC`上下文时，可调用

```
PCCreate(MPI_Comm comm,PC *pc);
```

用于设置预条件器类型的例程为

```
PCSetType(PC pc,PCType method);
```

用于设置要与预条件器配合使用的矩阵。

```
PCSetOperators(PC pc,Mat Amat,Mat Pmat);
```

用于获取预条件器矩阵的例程为

```
PCGetOperators(PC pc,Mat *Amat,Mat *Pmat);
```

返回通过`PCSetOperators()`设置的矩阵。

PETSc中的预条件器有多种使用方式。最基本的两种例程分别用于应用预条件器及其转置：

```
PCApply(PC pc,Vec x,Vec y);
PCApplyTranspose(PC pc,Vec x,Vec y);
```

特别地，若通过`PCSetOperators(pc,Amat,Pmat)`设置了矩阵`B`，则例程`PCApply(pc,x,y)`使用指定的预条件器方法求解线性方程组$By = x$，计算$y = B^{-1} x$。

其他预条件器例程包括

```
PCApplyBAorAB(PC pc,PCSide right,Vec x,Vec y,Vec work);
PCApplyBAorABTranspose(PC pc,PCSide right,Vec x,Vec y,Vec work);
PCApplyRichardson(PC pc,Vec x,Vec y,Vec work,PetscReal rtol,PetscReal atol, PetscReal dtol,PetscInt maxits,PetscBool zeroguess,PetscInt *outits,PCRichardsonConvergedReason*);
```

前两个例程根据`right`的值是`PC_LEFT`还是`PC_RIGHT`，依次应用矩阵作用和预条件器，或依次应用预条件器和矩阵作用。最后一个例程执行`its`次Richardson迭代。这三个例程有助于提高某些Krylov子空间方法的效率。

不再需要的`PC`上下文可通过以下命令销毁：


```
PCDestroy(PC *pc);
```