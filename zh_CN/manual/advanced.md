(ch_advanced)=

# 矩阵和求解器的高级功能

本章介绍PETSc矩阵和求解器的其他功能。

(sec_matsub)=

## 提取子矩阵

可以使用以下方式从给定的（并行）矩阵中提取一个（并行）子矩阵

```
MatCreateSubMatrix(Mat A,IS rows,IS cols,MatReuse call,Mat *B);
```

这将提取`rows`和`cols`（属于矩阵`A`）到
`B`。如果调用为`MAT_INITIAL_MATRIX`，它将创建矩阵
`B`。如果调用为`MAT_REUSE_MATRIX`，它将重用已创建的`B`
是在先前调用中创建的。此函数由`PCFIELDSPLIT`内部使用。

还可以使用以下方式为每个MPI进程提取一个或多个子矩阵

```
MatCreateSubMatrices(Mat A,PetscInt n,IS rows[],IS cols[],MatReuse call,Mat *B[]);
```

这将把`rows[k]`和`cols[k]`（来自矩阵`A`）提取到该进程上的串行矩阵数组`B[k]`中，共n个（零个或多个）矩阵。如果调用为`MAT_INITIAL_MATRIX`，它将创建矩阵数组
`B`。如果调用为`MAT_REUSE_MATRIX`，它将重用已创建的`B`
是在先前调用中创建的。`IS`参数是串行的。矩阵数组应使用`MatDestroySubMatrices()`销毁。此函数由`PCBJACOBI`和`PCASM`使用。

每个子矩阵可以是并行的，存在于一个`MPI_Comm`上，该对象与每对`IS` `rows[k]`和`cols[k]`相关联，使用

```
MatCreateSubMatricesMPI(Mat A,PetscInt n,IS rows[],IS cols[],MatReuse call,Mat *B[]);
```

最后，此版本有一个特化版本

```
MatGetMultiProcBlock(Mat A, MPI_Comm subComm, MatReuse scall,Mat *subMat);
```

其中一组组不重叠的MPI进程在其子通信器上共享单个并行矩阵。此函数由`PCBJACOBI`和`PCASM`使用。

例程

```
MatCreateRedundantMatrix(Mat A,PetscInt nsubcomm,MPI_Comm subcomm,MatReuse reuse,Mat *matredundant);
```

其中整个矩阵的`nsubcomm`个副本被存储，每个`subcomm`上存储一个。例程`PetscSubcommCreate()`及其
`PetscSubcomm`对象可以（但不必）用于构造`subcomm`。

例程

```
MatMPIAdjToSeq(Mat A,Mat *B);
```

是一个特化版本，它将整个`MATMPIADJ`矩阵复制到每个MPI进程上。

(sec_matfactor)=

## 矩阵分解

通常，PETSc用户将通过`KSP`接口访问矩阵求解器，如{any}`ch_ksp`中所述，但底层的分解和三角求解例程也可直接供用户使用。

ILU、LU、ICC、Cholesky和QR矩阵分解根据用户需要分为两个或三个阶段。第一阶段是为矩阵计算排序。排序通常用于减少稀疏分解中的填充；对于稠密矩阵没有太大意义。

```
MatGetOrdering(Mat matrix,MatOrderingType type,IS* rowperm,IS* colperm);
```

当前可用的排序`type`选项有

- `MATORDERINGNATURAL` - 自然排序
- `MATORDERINGND` - 嵌套剖分
- `MATORDERING1WD` - 单向剖分
- `MATORDERINGRCM` - 反向Cuthill-McKee
- `MATORDERINGQMD` - 商最小度

这些排序也可以通过选项数据库设置。

某些矩阵格式可能仅支持其中的一个子集。目前所有这些排序都是对称的；可能会添加非对称的排序例程。目前我们仅支持串行矩阵的排序。

用户可以通过提供具有以下调用序列的函数来添加自己的排序例程

```
PetscErrorCode reorder(Mat A, MatOrderingType type, IS *rowperm, IS *colperm);
```

这里`A`是我们希望为其生成新排序的矩阵，
`type`可以忽略，`rowperm`和`colperm`是行和
由排序例程生成的列置换。用户使用以下命令注册排序例程

```
MatOrderingRegister(const char ordname[], PetscErrorCode (*reorder)(Mat, MatOrderingType, IS *, IS *));
```

输入参数`ordname`是用户选择的字符串，可以是`petscmat.h`中定义的排序，也可以是用户引入的新排序的名称。请参见
`src/mat/impls/order/sorder.c`以及该
目录中的其他文件，了解重排序例程可以如何编写。

一旦重排序例程已注册，就可以在运行时通过命令行选项选择使用它
`-pc_factor_mat_ordering_type ordname`。如果从API进行重排序，则
用户应提供`ordname`作为以下内容的第二个输入参数
`MatGetOrdering()`.

PETSc矩阵通过`MatSolverType`与多种外部分解/求解器包接口，它可以是
`MATSOLVERSUPERLU_DIST`, `MATSOLVERMUMPS`, `MATSOLVERPASTIX`, `MATSOLVERMKL_PARDISO`, `MATSOLVERMKL_CPARDISO`,
`MATSOLVERUMFPACK`, `MATSOLVERCHOLMOD`, `MATSOLVERKLU`,
`MATSOLVERCUSPARSE`、`MATSOLVERCUDA`、`MATSOLVERHIPSPARSE`和`MATSOLVERHIP`。
CUDA和HIP求解器后端提供GPU支持。要构建
支持GPU的`MATSOLVERSUPERLU_DIST`，请使用以下内容配置PETSc：
`--download-superlu_dist`以及`--with-cuda`或`--with-hip`；
有关后端设置，请参见{any}`doc_config_accel`。有关PETSc中基于分解的求解器的表格，请参见{any}`doc_linsolve`。

这些包中的大多数会计算自己的排序，不能使用提供的排序，因此使用这些包调用以下例程时可以将NULL作为`IS`置换传入。

以下例程对对称和非对称矩阵执行不完全和完全、原地、符号和数值分解：

```
MatICCFactor(Mat matrix,IS permutation,const MatFactorInfo *info);
MatCholeskyFactor(Mat matrix,IS permutation,const MatFactorInfo *info);
MatILUFactor(Mat matrix,IS rowpermutation,IS columnpermutation,const MatFactorInfo *info);
MatLUFactor(Mat matrix,IS rowpermutation,IS columnpermutation,const MatFactorInfo *info);
MatQRFactor(Mat matrix, IS columnpermutation, const MatFactorInfo *info);
```

参数`info->fill > 1`是分解后矩阵中预期的填充量，以原始填充量的比率表示。例如，
`info->fill = 2.0`将表示预期分解后的矩阵
具有原始矩阵两倍的非零元。

对于稀疏矩阵，分解实际上极不可能原地进行。更可能的是，为分解后的矩阵分配新空间并释放旧空间，但对用户而言看起来是原地的，因为分解后的矩阵替换了未分解的矩阵。

两个分解阶段也可以分开执行，通过使用首选的异地模式，首先使用以下方式获得将保存因子的矩阵对象

```
MatGetFactor(Mat matrix,MatSolverType package,MatFactorType ftype,Mat *factor);
```

然后执行分解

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

在这种情况下，矩阵`factor`的内容在符号分解和数值分解阶段之间是未定义的。可以重用符号分解。对于第二次及后续分解，只需用新的输入`matrix`和*相同*的已分解`factor`矩阵调用数值分解。这是
*至关重要的*是，新输入矩阵必须具有完全相同的非零
结构与原始已分解矩阵相同。（数值分解仅覆盖已分解矩阵中的数值，不干扰符号部分，从而支持重用符号阶段。）一般而言，用稠密矩阵调用`XXXFactorSymbolic`除了分配新矩阵外不会做任何事；`XXXFactorNumeric`例程将完成所有工作。

当可以直接调用两阶段例程时，为什么还要提供普通的`XXXFactor`例程？答案是，如果希望稀疏矩阵的原地分解，符号阶段和数值阶段之间的中间阶段无法存储在`factor`矩阵中，并且将中间值存储在正在变换的原始矩阵内部也没有意义。我们最初让组合分解例程执行原地或非原地分解，但后来决定不需要这种方法，而且它很容易导致混淆。

我们不提供自己的带主元选择的稀疏矩阵分解以保证数值稳定性。这是因为同时尝试减少填充和执行主元选择可能会变得相当复杂。相反，我们提供了一个较差的替代方案。在获得重排序后，使用
`MatGetOrdering(Mat A,MatOrdering type,IS *row,IS *col)`，可以调用

```
MatReorderForNonzeroDiagonal(Mat A,PetscReal tol,IS row, IS col);
```

它将尝试对列进行重排序，以确保对角线上的值绝对值都不小于`tol`。如果检测到小值并加以修正，将导致行和列的非对称置换。这不能保证有效，但如果只是原始排序不巧，可能会有帮助。使用`KSP`求解器接口时，可以使用选项`-pc_factor_nonzeros_along_diagonal tol`。这里，`tol`是用于判断值是否非零的可选容差；默认值为`1.e-10`。

外部`MatSolverType`的`MATSOLVERSUPERLU_DIST`和`MATSOLVERMUMPS`确实在其API内部管理数值主元选择。

外部分解包各自提供大量可供选择的选项，详细信息可通过查阅求解器包的手册页找到，例如，
`MATSOLVERSUPERLU_DIST`。大多数选项可以通过选项数据库轻松设置
即使通过`KSP`访问分解求解器也是如此。

一旦矩阵完成分解，求解线性方程组就很自然了。以下四个例程支持此过程：

```
MatSolve(Mat A,Vec x, Vec y);
MatSolveTranspose(Mat A, Vec x, Vec y);
MatSolveAdd(Mat A,Vec x, Vec y, Vec w);
MatSolveTransposeAdd(Mat A, Vec x, Vec y, Vec w);
```

这些例程的矩阵`A`必须来自分解例程；否则将生成错误。一般而言，用户应使用下一章介绍的`KSP`求解器，而不是直接使用这些分解和求解例程。

一些分解还支持使用存储在`Mat`中的多个右端项进行求解，使用

```
MatMatSolve(Mat A,Mat B,Mat X);
```

以及

```
MatMatSolveTranspose(Mat A,Mat B,Mat X);
```

最后，`MATSOLVERMUMPS`提供对部分分解后获得的舒尔补的访问，以及通过`MatGetInertia()`访问矩阵的惯性。

(sec_matmatproduct)=

## 矩阵-矩阵乘积

PETSc矩阵提供用于计算各种矩阵-矩阵乘积的代码。本节将介绍可用的两组例程。目前请查阅`MatCreateProduct()`和`MatMatMult()`。

## 直接创建PC

用户从`KSP`上下文通过命令`KSPGetPC()`获得其预条件器上下文。可以直接创建、操作和销毁`PC`上下文，尽管很少需要此功能。要创建`PC`上下文，可使用命令

```
PCCreate(MPI_Comm comm,PC *pc);
```

例程

```
PCSetType(PC pc,PCType method);
```

设置要使用的预条件器方法。例程

```
PCSetOperators(PC pc,Mat Amat,Mat Pmat);
```

设置要与预条件器一起使用的矩阵。例程

```
PCGetOperators(PC pc,Mat *Amat,Mat *Pmat);
```

返回用`PCSetOperators()`设置的值。

PETSc中的预条件器可以以多种方式使用。两个最基本的例程分别应用预条件器或其转置，分别由

```
PCApply(PC pc,Vec x,Vec y);
PCApplyTranspose(PC pc,Vec x,Vec y);
```

特别地，对于已通过以下方式设置的矩阵`B`
`PCSetOperators(pc,Amat,Pmat)`，例程PCApply(pc,x,y)计算
$y = B^{-1} x$，通过求解线性方程组$By = x$，使用
指定的预条件器方法。

其他预条件器例程包括

```
PCApplyBAorAB(PC pc,PCSide right,Vec x,Vec y,Vec work);
PCApplyBAorABTranspose(PC pc,PCSide right,Vec x,Vec y,Vec work);
PCApplyRichardson(PC pc,Vec x,Vec y,Vec work,PetscReal rtol,PetscReal atol, PetscReal dtol,PetscInt maxits,PetscBool zeroguess,PetscInt *outits,PCRichardsonConvergedReason*);
```

前两个例程根据`right`是`PC_LEFT`还是`PC_RIGHT`，应用矩阵作用后接预条件器，或预条件器后接矩阵作用。最后一个例程应用`its`次Richardson方法迭代。最后三个例程用于提高某些Krylov子空间方法的效率。

不再需要的`PC`上下文可以用以下命令销毁

```
PCDestroy(PC *pc);
```
