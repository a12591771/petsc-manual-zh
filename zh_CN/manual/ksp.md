(ch_ksp)=

# KSP：线性方程组求解器

`KSP`对象是PETSc的核心，因为它提供对该包所有线性方程组求解器的统一高效访问，包括并行与串行、直接与迭代。`KSP`旨在求解如下形式的方程组

$$
A x = b,
$$ (eq_axeqb)

其中$A$表示线性算子的矩阵表示，
$b$是右端向量，$x$是解
向量。`KSP`对线性方程组的直接解和迭代解使用相同的调用序列。此外，特定求解技术及其相关选项可在运行时选择。

`KSP`还可用于求解最小二乘问题，例如使用`KSPLSQR`。参见
`PETSCREGRESSORLINEAR`中专注于线性回归的工具。

Krylov子空间方法与预条件器的组合是大多数现代线性方程组迭代求解数值代码的核心。许多教科书（例如{cite}`fgn` {cite}`vandervorst2003`，或{cite}`saad2003`）概述了此类方法的理论。`KSP`包（在{any}`sec_ksp`中讨论）提供了许多流行的Krylov子空间迭代方法；`PC`模块（在{any}`sec_pc`中描述）包含多种预条件器。

(sec_usingksp)=

## 使用KSP

要用`KSP`求解线性方程组，必须首先用以下命令创建求解器上下文

```
KSPCreate(MPI_Comm comm,KSP *ksp);
```

这里`comm`是MPI通信器，`ksp`是新创建的求解器上下文。在实际用`KSP`求解线性方程组之前，用户必须调用以下例程来设置与线性方程组关联的矩阵：

```
KSPSetOperators(KSP ksp,Mat Amat,Mat Pmat);
```

参数`Amat`表示定义线性方程组的矩阵，是任何类型矩阵或算子的符号占位符。特别地，`KSP` *确实*支持无矩阵方法。例程
`MatCreateShell()`在{any}`sec_matrixfree`中
提供了关于无矩阵方法的更多信息。通常，用于构造预条件器的矩阵`Pmat`与定义线性方程组的矩阵`Amat`相同；然而，有时这些矩阵不同（例如，当用于计算预条件器的矩阵由比用于形成线性方程组矩阵的方法更低阶的方法获得时）。

`KSP`的许多强大功能可通过单个例程访问

```
KSPSetFromOptions(KSP ksp);
```

此例程接受选项`-help`以及下文讨论的任何`KSP`和`PC`选项。要解线性方程组，可使用以下命令设置右端向量和解向量

```
KSPSolve(KSP ksp,Vec b,Vec x);
```

其中`b`和`x`分别表示右端向量和解向量。返回时，可使用以下方式获得迭代过程停止时的迭代次数

```
KSPGetIterationNumber(KSP ksp, PetscInt *its);
```

注意，这并不表示该方法在该迭代处收敛：它也可能已达到最大迭代次数，或已发散。

{any}`sec_convergencetests`给出了关于收敛测试的更多细节。注意，同一`KSP`上下文可执行多次线性求解。一旦不再需要`KSP`上下文，应使用以下命令销毁它

```
KSPDestroy(KSP *ksp);
```

上述过程足以用于`KSP`包的一般使用。对于希望定制某些预条件器（例如参见{any}`sec_bjacobi`）或使用PETSc性能分析设施记录某些性能数据（如{any}`ch_profiling`所讨论）的用户，还需要一个额外步骤。在这种情况下，用户可以选择显式调用

```
KSPSetUp(KSP ksp);
```

在调用`KSPSolve()`之前执行线性求解器所需的任何设置。显式调用此例程可对设置阶段执行的任何计算进行单独性能分析，例如ILU预条件器的不完全分解。

`KSP`中的默认求解器是重启GMRES，`KSPGMRES`，在单进程情形下用ILU(0)预条件，在多进程情形下用块Jacobi方法预条件（每个进程一个块，每个块用ILU(0)求解）。还提供多种其他求解器和选项。为允许应用程序员直接在代码中设置任何预条件器或Krylov子空间选项，我们提供提取`PC`和`KSP`上下文的例程，

```
KSPGetPC(KSP ksp,PC *pc);
```

然后，应用程序员可直接调用任何`PC`或
`KSP`例程来修改相应的默认选项。

要用直接求解器（PETSc对串行矩阵支持，并且通过PETSc接口由若干外部求解器支持，参见{any}`sec_externalsol`）求解线性方程组，可使用选项`-ksp_type preonly`（或等价的`-ksp_type none`）
`-pc_type lu`或`-pc_type cholesky`（见下文）。

默认情况下，如果使用直接求解器，分解*不*在原位进行。这种方法可防止用户在线性求解后遇到矩阵损坏的意外情况。例程
`PCFactorSetUseInPlace()`（下文讨论）使分解为
就地完成。

## 求解连续线性方程组

当使用相同方法求解多个相同大小的线性方程组时，有若干选项可用。为求解具有*相同*矩阵（即具有完全相同矩阵元素的数据结构）但不同右端向量的连续线性方程组，而预条件器由该矩阵构造，用户只需多次调用 `KSPSolve()`。预条件器设置操作（例如，ILU 的分解）将仅在第一次调用 `KSPSolve()` 期间执行；这些操作在后续求解中*不会*重复。

为求解具有*不同*矩阵值的连续线性方程组（因为你已更改 `Mat` 对象中的矩阵值，而这些对象已传递给 `KSPSetOperators()`），仍只需调用 `KSPSolve()`。在这种情况下，预条件器将自动重新计算。使用选项 `-ksp_reuse_preconditioner true`，或调用
`KSPSetReusePreconditioner()`，以重用先前计算的预条件器。
对于许多问题，如果矩阵值仅发生微小变化，重用旧预条件器可能更高效。

对于矩阵通过平移发生变化的连续线性方程组情形，另请参见 {any}`sec_multishift`。

如果你希望将 `KSP` 重用于不同大小的矩阵和向量，则必须调用 `KSPReset()`，然后才能用新矩阵调用 `KSPSetOperators()`。

(sec_ksp)=

## Krylov 方法

Krylov 子空间方法接受若干选项，其中许多将在下文讨论。首先，要设置要使用的 Krylov 子空间方法，可调用命令

```
KSPSetType(KSP ksp,KSPType method);
```

类型可以是 `KSPRICHARDSON`、`KSPCHEBYSHEV`、`KSPCG` 之一，
`KSPGMRES`, `KSPTCQMR`, `KSPBCGS`, `KSPCGS`, `KSPTFQMR`,
`KSPCR`、`KSPLSQR`、`KSPBICG`、`KSPPREONLY`（或等效的 `KSPNONE`），或其他类型；参见
{any}`tab-kspdefaults` 或 `KSPType` 手册页以了解更多。`KSP` 方法也可以通过选项数据库命令设置
`-ksp_type`，后跟选项 `richardson` 之一，
`chebyshev`, `cg`, `gmres`, `tcqmr`, `bcgs`, `cgs`,
`tfqmr`、`cr`、`lsqr`、`bicg`、`preonly`（或等效的 `none`），或其他（参见
{any}`tab-kspdefaults` 或 `KSPType` 手册页）。存在特定于方法的选项。例如，对于 Richardson、Chebyshev 和 GMRES 方法：

```
KSPRichardsonSetScale(KSP ksp,PetscReal scale);
KSPChebyshevSetEigenvalues(KSP ksp,PetscReal emax,PetscReal emin);
KSPGMRESSetRestart(KSP ksp,PetscInt max_steps);
```

默认参数值为
`scale=1.0, emax=0.01, emin=100.0` 和 `max_steps=30`。该
GMRES 重启和 Richardson 阻尼因子也可以通过选项 `-ksp_gmres_restart n` 和
`-ksp_richardson_scale factor`.

GMRES 中 Krylov 向量正交化的默认技术是未修改的（经典）Gram-Schmidt 方法，可通过以下方式设置：

```
KSPOrthogonalizationSet(KSP ksp, KSPOrthogonalizationClassicalGramSchmidt);
```

或选项数据库命令 `-ksp_orthogonalization cgs`。默认情况下，这将*不会*使用迭代改进来提高正交化的稳定性。可以通过选项更改此设置

```
KSPOrthogonalizationSetCGSRefinementType(KSP ksp, KSPOrthogonalizationCGSRefinementType type)
```

或通过选项数据库使用

```
-ksp_orthogonalization_cgs_refinement_type (refine_never|refine_ifneeded|refine_always)
```

`KSPOrthogonalizationCGSRefinementType()` 的值为
`KSP_ORTHOGONALIZATION_CGS_REFINE_NEVER`, `KSP_ORTHOGONALIZATION_CGS_REFINE_IFNEEDED`
和 `KSP_ORTHOGONALIZATION_CGS_REFINE_ALWAYS`。

还可以通过使用正交化例程 `KSPOrthogonalizationModifiedGramSchmidt()` 或使用命令行选项 `-ksp_orthogonalization mgs` 来使用修改的 Gram-Schmidt。

对于复数共轭梯度法，根据矩阵是 Hermitian 对称还是真正对称，有两种略有不同的算法（默认假设其为 Hermitian 对称）。要指明其是对称的，可使用命令

```
KSPCGSetType(ksp,KSP_CG_SYMMETRIC);
```

注意，此选项并非对所有矩阵都有效。

某些 `KSP` 类型不支持预条件。例如，CGLS 算法不涉及预条件器；为与 `KSP` 对象配合使用而设置的任何预条件器，在选择了 `KSPCGLS` 时都会被忽略。

默认情况下，`KSP` 通过将所给解向量的初始值置零来假设初始猜测为零；此置零在调用 `KSPSolve()` 时完成。要使用非零初始猜测，用户*必须*调用

```
KSPSetInitialGuessNonzero(KSP ksp,PetscBool flg);
```

(sec_ksppc)=

### KSP 内的预条件

由于 Krylov 投影方法对特定线性方程组的收敛速率强烈依赖于其谱，通常使用预条件来改变谱，从而加速迭代技术的收敛速率。可以通过以下方式对系统 {eq}`eq_axeqb` 应用预条件：

$$
(M_L^{-1} A M_R^{-1}) \, (M_R x) = M_L^{-1} b,
$$ (eq_prec)

其中 $M_L$ 和 $M_R$ 表示预条件矩阵（或者，将从中构造预条件器的矩阵）。如果
$M_L = I$ 在 {eq}`eq_prec` 中，右预条件
会产生，并且 {eq}`eq_axeqb` 的残差，

$$
r \equiv b - Ax = b - A M_R^{-1} \, M_R x,
$$

被保留。相比之下，残差对于左
（$M_R = I$）和对称预条件会被改变，如下所示

$$
r_L \equiv M_L^{-1} b - M_L^{-1} A x = M_L^{-1} r.
$$

默认情况下，大多数 KSP 实现使用左预条件。不过，有些实现更自然地使用其他选项。例如，`KSPQCG` 默认使用对称预条件，而 `KSPFGMRES` 默认使用右预条件。对于某些方法，可以通过使用选项数据库命令来激活右预条件
`-ksp_pc_side right` 或调用例程

```
KSPSetPCSide(ksp,PC_RIGHT);
```

尝试对当前不支持右预条件的方法使用右预条件会导致如下形式的错误消息

```none
KSPSetUp_Richardson:No right preconditioning for KSPRICHARDSON
```

```{list-table} KSP 对象
:name: tab-kspdefaults
:header-rows: 1

* - 方法
  - KSPType
  - 选项数据库
* - Richardson
  - `KSPRICHARDSON`
  - `richardson`
* - Chebyshev
  - `KSPCHEBYSHEV`
  - `chebyshev`
* - 共轭梯度 {cite}`hs:52`
  - `KSPCG`
  - `cg`
* - 流水线共轭梯度 {cite}`ghyselsvanroose2014`
  - `KSPPIPECG`
  - `pipecg`
* - 流水线共轭梯度（Gropp）
  - `KSPGROPPCG`
  - `groppcg`
* - 带残差替换的流水线共轭梯度
  - `KSPPIPECGRR`
  - `pipecgrr`
* - 正规方程组的共轭梯度法
  - `KSPCGNE`
  - `cgne`
* - 灵活共轭梯度法 {cite}`flexiblecg`
  - `KSPFCG`
  - `fcg`
* - 流水线灵活共轭梯度法 {cite}`sananschneppmay2016`
  - `KSPPIPEFCG`
  - `pipefcg`
* - 最小二乘的共轭梯度法
  - `KSPCGLS`
  - `cgls`
* - 带约束的共轭梯度法 (1)
  - `KSPNASH`
  - `nash`
* - 带约束的共轭梯度法 (2)
  - `KSPSTCG`
  - `stcg`
* - 带约束的共轭梯度法 (3)
  - `KSPGLTR`
  - `gltr`
* - 带约束的共轭梯度法 (4)
  - `KSPQCG`
  - `qcg`
* - 双共轭梯度法
  - `KSPBICG`
  - `bicg`
* - BiCGSTAB {cite}`v:92`
  - `KSPBCGS`
  - `bcgs`
* - 改进的BiCGSTAB
  - `KSPIBCGS`
  - `ibcgs`
* - QMRCGSTAB {cite}`chan1994qmrcgs`
  - `KSPQMRCGS`
  - `qmrcgs`
* - 灵活BiCGSTAB
  - `KSPFBCGS`
  - `fbcgs`
* - 灵活BiCGSTAB（变体）
  - `KSPFBCGSR`
  - `fbcgsr`
* - 增强的BiCGSTAB(L)
  - `KSPBCGSL`
  - `bcgsl`
* - IDR(s) {cite}`gijzen:2011`
  - `KSPIDR`
  - `idr`
* - 最小残差法 {cite}`paige.saunders:solution`
  - `KSPMINRES`
  - `minres`
* - 广义最小残差法 {cite}`saad.schultz:gmres`
  - `KSPGMRES`
  - `gmres`
* - 灵活广义最小残差法 {cite}`saad1993`
  - `KSPFGMRES`
  - `fgmres`
* - 降维广义最小残差法
  - `KSPDGMRES`
  - `dgmres`
* - 流水线广义最小残差法 {cite}`ghyselsashbymeerbergenvanroose2013`
  - `KSPPGMRES`
  - `pgmres`
* - 流水线灵活广义最小残差法 {cite}`sananschneppmay2016`
  - `KSPPIPEFGMRES`
  - `pipefgmres`
* - 带加速重启的广义最小残差法
  - `KSPLGMRES`
  - `lgmres`
* - 用于多移位系统的扩展Krylov子空间法
  - `KSPEKSM`
  - `eksm`
* - 共轭残差法 {cite}`eisenstat1983variational`
  - `KSPCR`
  - `cr`
* - 广义共轭残差法
  - `KSPGCR`
  - `gcr`
* - 流水线共轭残差法
  - `KSPPIPECR`
  - `pipecr`
* - 流水线灵活共轭残差法 {cite}`sananschneppmay2016`
  - `KSPPIPEGCR`
  - `pipegcr`
* - FETI-DP
  - `KSPFETIDP`
  - `fetidp`
* - 共轭梯度平方法 {cite}`so:89`
  - `KSPCGS`
  - `cgs`
* - 无转置拟最小残差法 (1) {cite}`f:93`
  - `KSPTFQMR`
  - `tfqmr`
* - 无转置拟最小残差法 (2)
  - `KSPTCQMR`
  - `tcqmr`
* - 最小二乘法
  - `KSPLSQR`
  - `lsqr`
* - 对称LQ法 {cite}`paige.saunders:solution`
  - `KSPSYMMLQ`
  - `symmlq`
* - TSIRM
  - `KSPTSIRM`
  - `tsirm`
* - Python Shell
  - `KSPPYTHON`
  - `python`
* - 无`KSP`方法的外壳
  - `KSPNONE`
  - `none`
```

注意：双共轭梯度法需要同时应用矩阵及其转置以及预条件器及其转置。目前并非所有矩阵和预条件器都提供此支持，因此`KSPBICG`不能总是使用。

注意：PETSc将FETI-DP（有限元撕裂与互联对偶-原始）方法实现为`KSP`的一种实现，因为它将原问题重新表述为带拉格朗日乘子的约束最小化问题。唯一支持的矩阵类型是`MATIS`。提供了对鞍点问题的支持。有关更多细节，请参见`KSPFETIDP`的手册页。

(sec_convergencetests)=

### 收敛测试

默认收敛测试 `KSPConvergedDefault()` 根据 `KSPType` 和 `KSPNormType`（通过 `KSPSetNormType` 设置），采用预条件残差 $B(b - A x)$ 或未预条件残差 $b - Ax$ 的 $l_2$ 范数。对于 `KSPCG` 和 `KSPGMRES`，默认是预条件残差的范数。默认情况下，预条件残差用于所有左预条件 `KSP` 方法的收敛测试。对于共轭梯度、Richardson 和 Chebyshev 方法，真实残差可通过选项数据库命令使用
`-ksp_norm_type unpreconditioned`或调用例程

```
KSPSetNormType(ksp, KSP_NORM_UNPRECONDITIONED);
```

`KSPCG`还支持使用由对称正定
矩阵定义线性方程组的自然范数，通过选项数据库命令`-ksp_norm_type natural`或调用例程

```
KSPSetNormType(ksp, KSP_NORM_NATURAL);
```

收敛（或发散）由三个量决定：残差范数相对于右端项范数的减小量`rtol`、残差范数的绝对大小`atol`以及残差的相对增加量`dtol`。在迭代$k$检测到收敛，如果

$$
\| r_k \|_2 < {\rm max} ( \text{rtol} \| b \|_2, \text{atol}),
$$

其中$r_k = b - A x_k$。如果满足以下条件则检测到发散

$$
\| r_k \|_2 > \text{dtol} \| b \|_2.
$$

这些参数以及最大允许迭代次数可以通过例程设置

```
KSPSetTolerances(KSP ksp,PetscReal rtol,PetscReal atol,PetscReal dtol,PetscInt maxits);
```

用户可以通过将`PETSC_CURRENT`指定为相应容差来保留这些参数中任何一个的当前值；默认值为`rtol=1e-5`、`atol=1e-50`、`dtol=1e5`以及
`maxits=1e4`。使用`PETSC_DETERMINE`会将参数重置为它们的
初始值（当对象类型被设置时）。这些参数也可以通过选项数据库使用命令`-ksp_rtol rtol`、`-ksp_atol atol`、`-ksp_divtol dtol`和`-ksp_max_it maxit`设置。

除了提供简单收敛测试的接口外，
`KSP`允许应用程序员灵活地提供
自定义收敛测试例程。用户可以通过命令指定自定义例程

```
KSPSetConvergenceTest(KSP ksp, PetscErrorCode (*test)(KSP ksp, PetscInt it, PetscReal rnorm, KSPConvergedReason *reason, PetscCtx ctx), PetscCtx ctx, PetscErrorCode (*destroy)(PetscCtxRt ctx));
```

最后一个例程参数`ctx`是用户定义收敛例程`test`的可选私有数据上下文。其他`test`例程参数是迭代次数`it`和残差范数`rnorm`。用于检测收敛的例程，
`test`应将`reason`设置为正数表示收敛，0表示不
收敛，负数表示未能收敛。可能值的完整列表在`KSPConvergedReason`手册页中给出。您可以在之后使用`KSPGetConvergedReason()`
`KSPSolve()`查看为何检测到收敛/发散。

(sec_kspmonitor)=

### 收敛监控

默认情况下，Krylov求解器`KSPSolve()`静默运行，不显示迭代信息。用户可以通过在选项数据库中使用`-ksp_monitor`来指示每次迭代时显示残差范数。要在图形窗口（在X Windows下运行）中显示残差范数，应使用
`-ksp_monitor draw::draw_lg`。应用程序员还可以
通过使用命令提供自己的例程来执行监控

```
KSPMonitorSet(KSP ksp, PetscErrorCode (*mon)(KSP ksp, PetscInt it, PetscReal rnorm, PetscCtx ctx), PetscCtx ctx, (PetscCtxDestroyFn *)mondestroy);
```

最后一个例程参数`ctx`是用户定义监控例程`mon`的可选私有数据上下文。其他`mon`例程参数是迭代次数（`it`）和残差范数（`rnorm`），如上文{any}`sec_convergencetests`所述。用户定义监控器中的一个有用例程是`PetscObjectGetComm((PetscObject)ksp,MPI_Comm *comm)`，它在`comm`中返回`KSP`上下文的MPI通信器。有关在PETSc中使用MPI通信器的更多讨论，请参见{any}`sec_writing`。

PETSc提供了许多监控例程，包括

```
KSPMonitorResidual(KSP, PetscInt, PetscReal, PetscCtx);
KSPMonitorSingularValue(KSP, PetscInt, PetscReal, PetscCtx);
KSPMonitorTrueResidual(KSP, PetscInt, PetscReal, PetscCtx);
```

默认监控器仅在每次迭代时打印残差范数的估计值。例程
`KSPMonitorSingularValue()`仅适用于与
共轭梯度法或GMRES一起使用，因为它通过Lanczos或Arnoldi算法计算并打印每次迭代时预条件算子的极端奇异值的估计值。

由于`KSPMonitorTrueResidual()`通过使用公式$r = b - Ax$实际计算残差来打印每次迭代的真实残差，该例程速度较慢，应仅用于测试或收敛性研究，而非计时。这些`KSPSolve()`监控器可通过命令行选项`-ksp_monitor`访问，
`-ksp_monitor_singular_value`和`-ksp_monitor_true_residual`。

要使用默认图形监控器，应使用命令
`-ksp_monitor draw::draw_lg`.

可以在运行时通过以下方式取消KSP的硬编码监控例程
`-ksp_monitor_cancel`.

### 理解算子的谱

由于Krylov子空间方法的收敛性强烈依赖于预条件算子的谱（特征值），PETSc提供了通过Arnoldi或Lanczos迭代进行特征值近似的特定例程。首先，在线性求解之前必须调用

```
KSPSetComputeEigenvalues(ksp,PETSC_TRUE);
```

然后在`KSP`求解之后调用

```
KSPComputeEigenvalues(KSP ksp,PetscInt n,PetscReal *realpart,PetscReal *complexpart,PetscInt *neig);
```

这里，`n`是两个数组的大小，特征值被插入这两个数组中。`neig`是计算出的特征值数量；该数量取决于线性方程组求解过程中生成的Krylov空间的大小，对于GMRES，它永远不会大于
`restart`参数。还有一个额外的例程

```
KSPComputeEigenvaluesExplicitly(KSP ksp, PetscInt n,PetscReal *realpart,PetscReal *complexpart);
```

仅对非常小的问题有用。它显式计算预条件算子的完整表示，并调用LAPACK计算其特征值。它应仅用于大小最多几百的矩阵。`PetscDrawSP*()`例程对于绘制特征值的散点图非常有用。

特征值也可以通过选项数据库命令`-ksp_view_eigenvalues draw`和
`-ksp_view_eigenvalues_explicit draw`进行计算并以图形方式显示。或者它们可以被转储到
通过`-ksp_view_eigenvalues`以ASCII文本形式屏幕输出，以及
`-ksp_view_eigenvalues_explicit`.

(sec_flexibleksp)=

### 灵活Krylov方法

标准Krylov方法要求预条件器是线性算子，因此，例如，标准的`KSP`方法不能在其预条件器中使用`KSP`，例如这在Block-Jacobi方法`PCBJACOBI`中很常见。灵活Krylov方法是允许（对内存有适度额外要求）预条件器为非线性的方法子集。例如，它们可以与`PCKSP`预条件器一起使用。灵活的`KSP`方法在{any}`tab-kspdefaults`中带有“Flexible”标签。

可以使用 `KSPMonitorDynamicTolerance()` 控制内部 `KSP` 求解器在 `PCKSP`、`PCBJACOBI` 和 `PCDEFLATION` 中使用的容差。

除了支持`PCKSP`之外，灵活方法还支持`KSPFlexibleSetModifyPC()`，允许用户提供一个回调函数，在每个Krylov迭代中更改预条件器。其调用序列如下。

```
PetscErrorCode f(KSP ksp, PetscInt total_its, PetscInt its_since_restart, PetscReal res_norm, PetscCtx ctx);
```

(sec_pipelineksp)=

### 流水线Krylov方法

标准Krylov方法在每次迭代中由于内积或范数的计算而产生一个或多个全局归约。这些归约需要阻塞直到所有MPI进程都收到结果。对于大量MPI进程（此数量取决于机器，但可能超过10,000个进程），这种同步非常耗时，并可能显著减慢计算。流水线Krylov方法将归约操作与本地计算（通常是矩阵-向量乘积和预条件器的应用）重叠，从而有效地“隐藏”归约时间。此外，它们可以通过重新安排计算来减少全局同步的次数，使得其中一些可以合并，例如，两次或更多次对`MPI_Allreduce()`的调用可以合并为一次调用。流水线`KSP`方法在{any}`tab-kspdefaults`中带有“Pipeline”标签。

可能需要特殊配置MPI以使归约能够异步推进，这对于流水线方法的性能很重要。有关详细信息，请参见{any}`doc_faq_pipelined`。

### 其他KSP选项

要从`KSP`上下文获取解向量和右端项，使用

```
KSPGetSolution(KSP ksp,Vec *x);
KSPGetRhs(KSP ksp,Vec *rhs);
```

在迭代过程中，解可能尚未计算，或者可能存储在不同位置。要在迭代过程中访问近似解，使用命令

```
KSPBuildSolution(KSP ksp,Vec w,Vec *v);
```

其中解返回到`v`中。用户可以选择在`w`中提供一个向量作为存储该向量的位置；然而，如果`w`为`NULL`，则使用PETSc在`KSP`上下文中分配的空间。不应销毁此向量。对于某些`KSP`方法（例如GMRES），构造解是昂贵的，而对于许多其他方法，甚至不需要向量复制。

访问残差的方式类似，使用命令

```
KSPBuildResidual(KSP ksp,Vec t,Vec w,Vec *v);
```

同样，对于GMRES和某些其他方法，这是一个昂贵的操作。

(sec_pc)=

## 预条件器

如{any}`sec_ksppc`中所讨论，Krylov子空间方法通常与预条件器结合使用。要采用特定的预条件方法，用户可以使用形式为`-pc_type type`的输入从选项数据库中选择它，或使用命令设置该方法

```
PCSetType(PC pc,PCType method);
```

在{any}`tab-pcdefaults`中，我们总结了PETSc支持的基本预条件方法。完整列表请参见`PCType`手册页。

`PCSHELL`预条件器允许用户提供自己的特定、由应用程序提供的自定义预条件器。

直接预条件器，`PCLU`，实际上是使用LU分解求解线性方程组的直接求解器。`PCLU`被包含为预条件器，以便PETSc在直接和迭代线性求解器之间具有一致的接口。

PETSc提供若干区域分解方法/预条件器，包括
`PCASM`、`PCGASM`、`PCBDDC`和`PCHPDDM`。此外，PETSc提供
多种多重网格求解器/预条件器，包括`PCMG`、`PCGAMG`、`PCHYPRE`、
`PCML`和`PCAIR`。进一步讨论见下文。

```{list-table} PETSc预条件器（部分列表）
:name: tab-pcdefaults
:header-rows: 1

* - 方法
  - PCType
  - 选项数据库
* - Jacobi
  - `PCJACOBI`
  - `jacobi`
* - 块Jacobi
  - `PCBJACOBI`
  - `bjacobi`
* - SOR（和SSOR）
  - `PCSOR`
  - `sor`
* - 带Eisenstat技巧的SOR
  - `PCEISENSTAT`
  - `eisenstat`
* - 不完全Cholesky
  - `PCICC`
  - `icc`
* - 不完全LU
  - `PCILU`
  - `ilu`
* - 加性Schwarz
  - `PCASM`
  - `asm`
* - 广义加性Schwarz
  - `PCGASM`
  - `gasm`
* - 代数多重网格
  - `PCGAMG`
  - `gamg`
* - 基于约束的平衡区域分解
  - `PCBDDC`
  - `bddc`
* - 线性求解器
  - `PCKSP`
  - `ksp`
* - 预条件器的组合
  - `PCCOMPOSITE`
  - `composite`
* - LU
  - `PCLU`
  - `lu`
* - Cholesky
  - `PCCHOLESKY`
  - `cholesky`
* - 无预条件
  - `PCNONE`
  - `none`
* - 用于用户定义`PC`的外壳
  - `PCSHELL`
  - `shell`
```

每个预条件器可能关联一组选项，可以使用为此提供的例程和选项数据库命令来设置这些选项。此类例程名和命令的形式均为
`PCTYPEOPTION`和`-pc_TYPE_OPTION value`，其中`TYPE`表示对象的类型名，例如`JACOBI`，而`OPTION`表示名称
该类型选项的。完整列表可通过查阅`PCType`手册页找到；我们将在下面各节中仅讨论少数几个。

(sec_ilu_icc)=

### ILU和ICC预条件器

ILU预条件器的一些选项为

```
PCFactorSetLevels(PC pc,PetscInt levels);
PCFactorSetReuseOrdering(PC pc,PetscBool flag);
PCFactorSetDropTolerance(PC pc,PetscReal dt,PetscReal dtcol,PetscInt dtcount);
PCFactorSetReuseFill(PC pc,PetscBool flag);
PCFactorSetUseInPlace(PC pc,PetscBool flg);
PCFactorSetAllowDiagonalFill(PC pc,PetscBool flg);
```

注意，此处所有基于分解的预条件器共享一些由`PCFactorXXX()`指示的公共选项。当使用相同的`KSP`上下文重复求解线性方程组时，可以重用第一次线性求解期间计算的一些信息。特别是，`PCFactorSetReuseOrdering()`使第一次分解中计算出的排序（例如，使用`-pc_factor_mat_ordering_type` `order`设置）在后续分解中重用。
`PCFactorSetUseInPlace()`通常与`PCASM`或
`PCBJACOBI`一起使用（当使用零填充时），因为它重用矩阵空间
来存储不完全分解，从而节省内存和复制时间。注意，原地分解不适用于除自然排序之外的任何排序，并且不能与丢弃容差分解一起使用。这些选项可以在数据库中通过以下方式设置

- `-pc_factor_levels levels`
- `-pc_factor_reuse_ordering`
- `-pc_factor_reuse_fill`
- `-pc_factor_in_place`
- `-pc_factor_nonzeros_along_diagonal`
- `-pc_factor_diagonal_fill`

有关为分解期间预期填充而预分配内存的信息，请参见{any}`sec_symbolfactor`。通过减轻动态内存分配的可观开销，此类调优可以显著提高性能。

PETSc支持针对几种矩阵类型的顺序矩阵的不完全分解预条件器（例如
`MATSEQAIJ`、`MATSEQBAIJ`和`MATSEQSBAIJ`）。

### SOR和SSOR预条件器

PETSc仅提供顺序SOR预条件器；它只能与顺序矩阵一起使用，或在使用块Jacobi或ASM预条件时作为子块预条件器使用（见下文）。

使用`PCSOR`的SOR预条件的选项为

```
PCSORSetOmega(PC pc,PetscReal omega);
PCSORSetIterations(PC pc,PetscInt its,PetscInt lits);
PCSORSetSymmetric(PC pc,MatSORType type);
```

这些命令中的第一个设置逐次超（欠）松弛的松弛因子。第二个命令设置内部迭代次数`its`和局部迭代次数`lits`（在从其他进程进行幽灵点更新之前，在一个进程上进行的平滑扫描次数），以在Krylov空间方法的步骤之间使用。SOR扫描的总次数由`its*lits`给出。第三个命令设置SOR扫描的种类，其中参数`type`可以是以下之一
`SOR_FORWARD_SWEEP`、`SOR_BACKWARD_SWEEP`或
`SOR_SYMMETRIC_SWEEP`，默认为`SOR_FORWARD_SWEEP`。
将类型设置为`SOR_SYMMETRIC_SWEEP`会产生SSOR方法。此外，每个进程可以在本地独立地执行指定变体的SOR，类型为`SOR_LOCAL_FORWARD_SWEEP`、
`SOR_LOCAL_BACKWARD_SWEEP`和`SOR_LOCAL_SYMMETRIC_SWEEP`。这些
变体也可以通过选项`-pc_sor_omega omega`设置，
`-pc_sor_its its`, `-pc_sor_lits lits`, `-pc_sor_backward`,
`-pc_sor_symmetric`, `-pc_sor_local_forward`,
`-pc_sor_local_backward`和`-pc_sor_local_symmetric`。

用于SSOR预条件的Eisenstat技巧{cite}`eisenstat81`可与方法`PCEISENSTAT`一起使用
（`-pc_type` `eisenstat`）。通过同时使用左和右
线性方程组的预条件，这种SSOR变体所需的浮点运算约为传统SSOR的一半。选项`-pc_eisenstat_no_diagonal_scaling`（或例程
`PCEisenstatSetNoDiagonalScaling()`）在结合
Eisenstat SSOR方法时关闭对角缩放，而选项
`-pc_eisenstat_omega omega`（或例程
`PCEisenstatSetOmega(PC pc,PetscReal omega)`）设置SSOR松弛
系数，`omega`，如上所述。

(sec_factorization)=

### LU分解

LU预条件器提供若干选项。第一个由命令给出

```
PCFactorSetUseInPlace(PC pc,PetscBool flg);
```

导致分解原地执行，因而破坏原始矩阵。该命令的选项数据库变体是
`-pc_factor_in_place`。另一个直接预条件器选项是
用命令选择方程的排序
`-pc_factor_mat_ordering_type ordering`。可能的排序有

- `MATORDERINGNATURAL` - 自然排序
- `MATORDERINGND` - 嵌套剖分
- `MATORDERING1WD` - 单向剖分
- `MATORDERINGRCM` - 逆Cuthill-McKee
- `MATORDERINGQMD` - 商最小度

这些排序也可以通过指定以下之一在选项数据库中设置：`-pc_factor_mat_ordering_type`
`natural`，或`nd`，或`1wd`，或`rcm`，或`qmd`。此外，
参见`MatGetOrdering()`，在{any}`sec_matfactor`中讨论。

PETSc提供的稀疏LU分解不进行数值稳定性的主元选取（因为它们设计为保持非零结构），因此有时LU分解会因零主元而失败，而实际上矩阵是非奇异的。选项
`-pc_factor_nonzeros_along_diagonal tol`通常有助于消除
零主元，通过预处理列排序以从对角线移除小值。这里，`tol`是决定值是否非零的可选容差；默认情况下为`1.e-10`。

此外，{any}`sec_symbolfactor`提供关于为分解期间预期填充而预分配内存的信息。这种调优可以显著提高性能，因为它消除了动态内存分配的相当大开销。

(sec_bjacobi)=

### 块Jacobi和重叠加性Schwarz预条件器

PETSc中的块Jacobi和重叠加性Schwarz（区域分解）方法支持并行；然而，块Gauss-Seidel方法只有单进程版本可用。默认情况下，这些方法的PETSc实现在每个单独块上采用ILU(0)分解（即每个子块上的默认求解器是
`PCType=PCILU`、`KSPType=KSPPREONLY`（或等价地 `KSPType=KSPNONE`）；用户可以设置替代方案。
线性求解器通过选项`-sub_ksp_type`和`-sub_pc_type`。实际上，所有`KSP`和`PC`选项都可以通过将前缀`-sub_`插入选项名称开头来应用于子问题。这些选项数据库命令为全局问题内的*所有*块设置特定选项。此外，例程

```
PCBJacobiGetSubKSP(PC pc,PetscInt *n_local,PetscInt *first_local,KSP **subksp);
PCASMGetSubKSP(PC pc,PetscInt *n_local,PetscInt *first_local,KSP **subksp);
```

提取每个局部块的`KSP`上下文。参数
`n_local`是调用进程上的块数，而
`first_local`表示第一个块在
进程上的全局编号。块由进程从零到$b_g-1$依次编号，其中$b_g$是全局块数。局部块的`KSP`上下文数组由
`subksp`给出。此机制使用户能够为
各个块设置不同的求解器。要设置适当的数据结构，用户
*必须*在调用之前显式调用`KSPSetUp()`
`PCBJacobiGetSubKSP()`或`PCASMGetSubKSP(`）。有关更多细节，
参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex7.c.html">KSP Tutorial ex7</a>
或
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex8.c.html">KSP Tutorial ex8</a>.

块Jacobi、块Gauss-Seidel和加性Schwarz预条件器允许用户设置问题划分的块数。设置该值的选项数据库命令是`-pc_bjacobi_blocks` `n`和`-pc_bgs_blocks` `n`，在程序中，相应的例程是

```
PCBJacobiSetTotalBlocks(PC pc,PetscInt blocks,PetscInt *size);
PCASMSetTotalSubdomains(PC pc,PetscInt n,IS *is,IS *islocal);
PCASMSetType(PC pc,PCASMType type);
```

可选参数`size`是一个指示每个块大小的数组。目前，对于某些并行矩阵格式，每个进程仅支持单个块。然而，`MATMPIAIJ`和
`MATMPIBAIJ`格式支持使用一般块，只要没有
块在进程间共享。`is`参数包含定义子域的索引集。

对象`PCASMType`是`PC_ASM_NONE`、
`PC_ASM_RESTRICT`、`PC_ASM_INTERPOLATE`、`PC_ASM_BASIC`或`PC_ASM_WEIGHTED`之一，并且也可以
通过选项数据库`-pc_asm_type (none|restrict|interpolate|basic|weighted)`设置。类型`PC_ASM_NONE`（或
`-pc_asm_type none`）在限制和插值中均忽略进程外值
。类型`PC_ASM_RESTRICT`（或
`-pc_asm_type restrict`）使用完整限制算子，但在
插值过程中忽略进程外值。类似地，
`PC_ASM_INTERPOLATE`（或`-pc_asm_type interpolate`）使用有限
限制过程与完整插值相结合，而
`PC_ASM_BASIC`（或`-pc_asm_type basic`）对应于标准
加性Schwarz方法，使用完整限制和插值算子。具有有限限制或插值的ASM类型由Xiao-Chuan Cai和Marcus Sarkis {cite}`cs99`提出。`PC_ASM_RESTRICT`是PETSc的默认值，因为它节省大量通信，并且对于许多问题具有比标准加性Schwarz方法收敛所需迭代次数更少的额外好处。

类型`PC_ASM_WEIGHTED`（或`-pc_asm_type weighted`）使用完整限制和插值算子，如`PC_ASM_BASIC`，但用提供的对角权重$D_i$缩放每个局部校正

```
PCASMWeightedSetScaling(PC pc, PetscInt n, Vec scaling[]);
```

因此，如果$R_i$是到子域$i$的限制算子，则预条件器应用$\sum_i R_i^T D_i A_i^{-1} R_i$。这将`PC_ASM_RESTRICT`的布尔归属加权推广到任意单位分解，其中用户负责确保$\sum_i R_i^T D_i R_i = I$。每个重叠子域提供一个顺序`Vec`，按照由`PCASMGetLocalSubdomains()`返回的对应索引集的局部排序，因此必须在之后调用`PCASMWeightedSetScaling()`
`PCSetUp()`。创建每个 `Vec`，使用 `MatCreateVecs()` 从返回的匹配子矩阵
由`PCASMGetLocalSubmatrices()`返回，使其具有本地求解器所期望的大小和`VecType`。权重可通过`PCASMWeightedGetScaling()`检索，并被其他`PCASMType`忽略。或者，在设置之前注册`PCASMWeightedSetComputeScaling()`，以通过回调填充PETSc创建的缩放向量。

用户还可以使用以下命令按进程设置块的数量和大小：

```
PCBJacobiSetLocalBlocks(PC pc,PetscInt blocks,PetscInt *size);
PCASMSetLocalSubdomains(PC pc,PetscInt N,IS *is,IS *islocal);
```

对于ASM预条件器，可以使用以下命令设置构造子域时要计算的重叠。

```
PCASMSetOverlap(PC pc,PetscInt overlap);
```

重叠默认值为1，因此如果希望不计算超出通过调用以下函数可能已设置的重叠之外的任何额外重叠，
`PCASMSetTotalSubdomains()`或`PCASMSetLocalSubdomains()`，则
必须将`overlap`设置为0。特别地，如果用户*不*
在应用程序代码中显式设置子域，那么所有重叠都将由PETSc内部计算，而使用0重叠将导致一种等价于块Jacobi预条件器的ASM变体。注意，可以定义初始索引集`is`，使其具有
*任意*重叠：通过`PCASMSetTotalSubdomains()`或
`PCASMSetLocalSubdomains()`；例程`PCASMSetOverlap()`仅
允许PETSc在需要时进一步扩展该重叠。

`PCGASM`是`PCASM`的推广，它允许
用户指定跨越多个MPI进程的子域。这对于小子域导致收敛性差的问题可能有用。为了有效，多处理器子问题必须使用足够强的子求解器求解，例如`PCLU`，对此可以使用`SuperLU_DIST`或类似的并行直接求解器；其他选择可能包括子域上的多重网格求解器。

`PCGASM`的接口与`PCASM`的接口类似。特别地，`PCGASMType`是`PC_GASM_BASIC`之一，
`PC_GASM_INTERPOLATE`、`PC_GASM_RESTRICT`、`PC_GASM_NONE`。这些
选项与`PCASM`中的含义相同，也可以使用选项数据库`-pc_gasm_type (basic|interpolate|restrict|none)`进行设置。

然而，与`PCASM`不同，`PCGASM`允许用户定义跨越多个MPI进程的子域。最简单的方法是调用`PCGASMSetTotalSubdomains(PC pc,PetscInt N)`，并将子域总数`N`设置为小于MPI通信器`size`。在这种情况下，`PCGASM`会将`size/N`个连续的单秩子域合并为一个多秩子域。单秩子域包含与用于计算预条件器的`PCGASM`矩阵的本地拥有行相对应的自由度——这些是`PCASM`和`PCGASM`默认使用的子域。

每个多秩子域子问题都定义在包含合并后的`PCGASM`个进程的子通信器上。一般来说，如果与合并进程对应的单秩问题连接性不是很强，这可能不会得到很好的子问题。将来，将通过分层划分器来解决此问题，该划分

同时，用户可以通过调用 `PCGASMSetSubdomains(PC,IS[],IS[])` 提供自己的多秩子域，其中列表上的每个 `IS` 对象定义 `IS` 对象的子通信器上的内部（不含重叠）或外部（含重叠）子域。一个辅助子例程
`PCGASMCreateSubdomains2D()` 与 PCASM 的类似，但能够
构造随后可与
`PCGASMSetSubdomains()`。创建多秩的另一种方式
子域的方法是使用底层的 `DM` 对象，如果它能够通过 `DMCreateDomainDecomposition()` 生成此类分解。通常，由用户通过
`PCGASMSetSubdomains()` 优先，除非
`PCGASMSetUseDMSubdomains()` 指示 `PCGASM` 优先采用
`DM` 创建的分解。

目前不支持通过 `PCGASMSetOverlap()` 增加多秩子域的重叠——此功能仅适用于位于单个 MPI 进程内的子域，完全如同在
`PCASM`.

所述 `PCGASM` 用法的示例可见于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex62.c.html">KSP Tutorial ex62</a>.
特别是，`runex62_superlu_dist` 说明了使用
`SuperLU_DIST` 作为子域求解器，用于合并的多秩
子域。`runex62_2D_*` 示例说明了使用
`PCGASMCreateSubdomains2D()`.

(sec_amg)=

### 代数多重网格（AMG）预条件器

PETSc 具有原生代数多重网格预条件器 `PCGAMG`——
*gamg*——以及四个外部 AMG 包的接口：*hypre*、*ML*、
*AMGx*（仅限 CUDA 平台）和 *PFLARE*，可在
配置阶段（例如 `--download-hypre` ）下载，并通过指定该命令行参数（例如 `-pc_type hypre`）使用。
*Hypre* 相对而言是整体式的，因为 PETSc 矩阵会被转换为 hypre
矩阵，然后调用 *hypre* 求解整个问题。*ML* 更加模块化，因为 PETSc 只让 *ML* 生成粗网格空间
（延拓算子的列），这是 AMG 方法的核心，
然后通过 Galerkin 粗网格算子构造来构造一个 `PCMG`。*PFLARE* 提供 `PCAIR`，这是一种针对非对称系统的、使用近似理想限制（AIR）的基于降阶的 AMG，以及 `PCPFLAREINV`，后者使用多项式（GMRES/Neumann）或稀疏方法构建近似逆。`PCGAMG` 从一开始就设计为模块化，以便轻松添加新组件，并且还填充一个多重网格预条件器 `PCMG`，从而使用通用多重网格参数（参见 {any}`sec_mg`）。PETSc 提供完全支持的（平滑）聚合 AMG，但支持添加新方法
(`-pc_type gamg -pc_gamg_type agg` 或 `PCSetType(pc,PCGAMG)` 且
`PCGAMGSetType(pc, PCGAMGAGG)`。扩展的示例是以下内容的参考实现：
经典AMG方法（`-pc_gamg_type classical`）、（2D）混合几何AMG方法（`-pc_gamg_type geo`）不受支持。2.5D AMG方法 DofColumns {cite}`isaacstadlerghattas2015` 支持在第三维挤出的2D粗化。`PCGAMG` 确实需要使用 `MATAIJ` 矩阵。例如，不支持 `MATBAIJ` 矩阵。可以使用 `MATAIJ` 代替 `MATBAIJ`，而无需更改除构造函数（或命令行中的 `-mat_type`）之外的任何代码。例如，
`MatSetValuesBlocked` 适用于 `MATAIJ` 矩阵。

**PCGAMGAGG**的重要参数

- 控制粗网格的生成

  > - `-pc_gamg_aggressive_coarsening n` 在最细的 `n` 层上使用激进粗化来构造较粗网格。默认仅在最细层上。
  > 参见 `PCGAMGAGGSetNSmooths()`。较大的值产生创建和求解更快的预条件器，但收敛可能更慢。
  > - `-pc_gamg_low_memory_threshold_filter (true|false)` 在粗化网格之前过滤小的矩阵条目。
  > 参见 `PCGAMGSetLowMemoryFilter()`。
  > - `-pc_gamg_threshold tol` 使用 `-pc_gamg_low_memory_threshold_filter` 时要丢弃的小值的阈值；它
  > 必须小于1。负值意味着甚至保留值为0.0的位置。参见 `PCGAMGSetThreshold()`
  > - `-pc_gamg_threshold_scale scale` 设置一个比例因子，在[0,1]范围内，应用于每个较粗层，当
  > 使用 `-pc_gamg_low_memory_threshold_filter` 时。参见 `PCGAMGSetThresholdScale()`。
  > - `-pc_gamg_mat_coarsen_type (mis|hem|misk)` 用于粗化矩阵图的算法。参见 `MatCoarsenSetType()`。
  > - `-pc_gamg_mat_coarsen_max_it it` 要使用的最大HEM迭代次数。参见 `MatCoarsenSetMaximumIterations()`。
  > - `-pc_gamg_aggressive_mis_k k` 粗化中要使用的MIS粗化中的k距离（>2为“激进”）。
  > 参见 `PCGAMGMISkSetAggressive()`。较大的值产生创建和求解更快的预条件器，但收敛可能更慢。
  > 此选项和前一个选项共同决定网格粗化的激进程度。
  > - `-pc_gamg_mis_k_minimum_degree_ordering (true|false)` 在用于粗化的贪心MIS算法中使用最小度排序。
  > 参见 `PCGAMGMISkSetMinDegreeOrdering()`。

- 控制 `PCGAMGAGG` 的延拓生成。

  > - `-pc_gamg_agg_nsmooths n` 构造延拓时使用的平滑步数。对于对称问题，
  > 通常，一个或多个最佳。对于某些强非对称问题，0可能最佳。参见 `PCGAMGSetNSmooths()`。
  > - `-pc_gamg_prolongator_filter thr` 从（可选平滑的）延拓器中过滤小条目，同时保留
  > 近零空间。将细节点耦合到粗节点的条目形成一个小稠密块；当一个块的
  > Frobenius范数低于该细节点行中最大此类块范数的 `thr` 倍时，则校正每一行以
  > 维持约束 $P B_c = B$。值为0禁用过滤（默认）。典型值为0.01-0.1。这可以
  > 减少算子复杂度并改善求解时间，而对收敛的影响最小。在那些不
  > 实现 `MatEliminateZeros()` 的矩阵类型上，丢弃的条目被置零但仍保留在稀疏模式中，因此复杂度降低
  > 未实现。参见 `PCGAMGSetProlongatorFilter()`。
  > - `-pc_gamg_prolongator_filter_scale scale` 在每一个相继的更粗层上将延拓器过滤阈值乘以 `scale`
  > 层；层 $l$ 上的阈值是 `thr` 乘以 `scale` 的 $l$ 次幂，其中 $l=0$ 是最细层。小于1的值
  > 在较粗层上过滤不那么激进，那里延拓器更稠密；不允许大于1的值。该
  > 默认值为1。参见 `PCGAMGSetProlongatorFilterScale()`。

- 控制各层上的并行度

  > - `-pc_gamg_process_eq_limit n` 设置粗化时每个进程允许的最小方程数（否则，使用更少的MPI进程
  > 用于较粗网格）。较大的值将导致较粗问题在更少的MPI进程上运行，从而
  > 减少通信并可能缩短求解时间。参见 `PCGAMGSetProcEqLim()`。
  >
  > - `-pc_gamg_rank_reduction_factors rn,rn-1,...,r1` 设置粗网格上MPI进程缩减的计划。`See PCGAMGSetRankReductionFactors()`
  > 这会覆盖由 `-pc_gamg_process_eq_limit` 引起的进程减少。
  >
  > - `-pc_gamg_repartition (true|false)` 在每个生成的较粗网格上运行分区器，而不是使用由
  > 较细网格产生的默认分区。参见 `PCGAMGSetRepartition()`。这会增加预条件器设置时间，但会减少每次
  > 求解器迭代的时间。
  >
  > - `-pc_gamg_parallel_coarse_grid_solver (true|false)` 允许粗网格求解并行运行，取决于 `-pc_gamg_coarse_eq_limit` 的值。
  > 参见 `PCGAMGSetParallelCoarseGridSolve()`。如果粗网格问题很大，那么这可以
  > 改善求解时间。
  >
  > - `-pc_gamg_coarse_eq_limit n` 设置粗化时最粗层上每个进程允许的最小方程数
  > （否则将使用更少的MPI进程）。较大的值将导致粗问题在更少的MPI进程上运行。
  > 这仅当 `-pc_gamg_parallel_coarse_grid_solver` 设置为true时适用。参见 `PCGAMGSetCoarseEqLim()`。

- 控制平滑器

  > - `-pc_mg_levels n` 设置要使用的最大层数。
  > - `-mg_levels_ksp_type type` 如果未使用 `KSPCHEBYSHEV` 或 `KSPRICHARDSON`，则Krylov
  > 整个多重网格求解的方法必须是一种灵活的方法，例如 `KSPFGMRES`。通常，
  > Krylov方法越强，收敛越快，但每次迭代的成本更高。参见 `KSPSetType()`。
  > - `-mg_levels_ksp_max_it maxit` 设置每一层上运行平滑器的迭代次数。通常，迭代次数越多
  > ，收敛越快，但每次多重网格迭代的成本更高。参见 `PCMGSetNumberSmooth()`。
  > - `-mg_levels_ksp_xxx` 设置各层平滑器中 `KSP` 的选项。
  > - `-mg_levels_pc_type type` 设置每层要使用的平滑器。参见 `PCSetType()`。通常，
  > 预条件器越强，收敛越快，但每次迭代的成本更高。
  > - `-mg_levels_pc_xxx` 设置各层平滑器中 `PC` 的选项。
  > - `-mg_coarse_ksp_type type` 设置在最粗层使用的求解器 `KSPType`。
  > - `-mg_coarse_pc_type type` 设置在最粗层使用的求解器 `PCType`。
  > - `-pc_gamg_asm_use_agg (true|false)` 将 `PCASM` 用作每层的平滑器，其中由粗化过程定义的聚集体是
  > 子域。此选项会自动将各层的平滑器切换为 `PCASM`。
  > - `-mg_levels_pc_asm_overlap n` 使用与 `-pc_gamg_asm_use_agg` 的非零重叠。参见 `PCASMSetOverlap()`。

- 控制多重网格算法

  > - `-pc_mg_type (additive|multiplicative|full|kaskade)` 要使用的多重网格类型。通常，乘性是最快的。
  > - `-pc_mg_cycle_type (v|w)` 使用 V 循环或 W 循环，配合 `-pc_mg_type multiplicative`

`PCGAMG` 提供未平滑聚集（`-pc_gamg_agg_nsmooths 0`）和
平滑聚集（`-pc_gamg_agg_nsmooths 1` 或
`PCGAMGSetNSmooths(pc,1)`）。平滑聚集（SA）、{cite}`vanek1996algebraic`、{cite}`vanek2001convergence` 是推荐的
用于对称正定系统。未平滑聚集可用于非对称问题以及最高特征估计值有问题的问题。如果使用平滑版本时观察到较差的收敛率，可以测试未平滑聚集。

**特征值估计：** KSP 特征估计器的参数，
用于 SA 的参数，可以用 `-pc_gamg_esteig_ksp_max_it` 和
`-pc_gamg_esteig_ksp_type`。例如，CG 通常收敛到
最高特征值，比 GMRES（KSP 的默认值）更快，如果你的问题是对称正定的。可以用
`-pc_gamg_esteig_ksp_type cg`。默认值为
`-pc_gamg_esteig_ksp_max_it` 是 10，我们发现它相当安全
使用（默认）安全因子 1.1。可以像 Chebyshev KSP 求解器那样指定实特征值的范围
（平滑器），用 `-pc_gamg_eigenvalues emin,emax` 指定。GAMG 将 MG
平滑器类型默认设置为 chebyshev。默认情况下，如果平滑器使用 Jacobi 预条件，GAMG 会将其特征估计（如果有）用于 Chebyshev 平滑器。这可以通过
`-pc_gamg_use_sa_esteig  (true|false)`.

AMG 方法需要知道每个顶点的自由度数目；默认值为 1（标量问题）。像弹性这样的向量问题应使用以下方式适当地设置矩阵的块大小：
`-mat_block_size bs` 或 `MatSetBlockSize(mat,bs)`。方程必须按
按“顶点主序”排序（例如，
$x_1,y_1,z_1,x_2,y_2,...$).

**近零空间：** 平滑聚集需要显式的
算子（近）零空间的表示以获得最佳性能。可以用 `MatSetNearNullSpace()` 提供一组正交归一的零空间向量。对于由块大小给出的每个变量，全 1 向量是默认值（例如，平移刚体模态）。对于弹性问题，需要旋转刚体模态来补全近零空间，可以使用
`MatNullSpaceCreateRigidBody()` 创建零空间向量，并
然后用 `MatSetNearNullSpace()`。

**粗网格数据模型：** GAMG 框架提供了一种减少
粗网格上的活动进程数，以便在并行度不足以保持相对通信成本较低时降低通信成本。大多数 AMG 求解器在最粗网格上减少到仅一个活动进程（PETSc MG 框架还支持在所有进程上冗余求解粗网格，以潜在地降低通信成本）。然而，如果希望使用并行粗网格求解器，可以覆盖这种强制为单个进程的做法。GAMG 通过减少其他粗网格上的活动进程数对此进行了推广。GAMG 将根据每个进程期望的方程数（通过
`-pc_gamg_process_eq_limit n` 设置）在每个层上，给定该层的大小
每个层。如果希望在某层上有 $P_i < P$ 个处理器
$i$，那么前 $P_i$ 个进程会填充该网格
其余进程在该网格上为空。可以（而且可能应该）用 `-pc_gamg_repartition true` 重新划分粗网格，否则会选择整数进程缩减因子（$q$），并将前 $q$ 个进程上的方程移动到进程 0，依此类推。如前所述，多重网格通常会将问题粗化，直到其小到足以在相对较短的时间内用精确求解器（例如 LU 或 SVD）求解。当网格上的方程数低于由以下给出的阈值时，GAMG 将停止粗化：
`-pc_gamg_coarse_eq_limit 50`.

**粗网格参数：** 有几个选项可提供
粗化算法和并行数据布局的参数。使用 `PCGAMG` 和 `-help` 运行代码，以获得带简短描述的 GAMG 参数完整列表。粗化速率对 AMG 性能至关重要——过慢的粗化会导致每次迭代的求解器过于昂贵，而过快的粗化会导致收敛率下降。`-pc_gamg_threshold -1` 和 `-pc_gamg_aggressive_coarsening N` 是控制粗化速率的主要参数，这对 AMG 性能非常重要。粗化中使用贪心最大独立集（MIS）算法。对图进行平方可实现 MIS-2；聚集体中的根顶点与另一个根顶点相距超过两条边，而不是 MIS 中的超过一条边。阈值参数设置一个归一化阈值，据此从 MIS 图中移除边，从而使粗化更慢。零将保留所有非零边，负数将保留零条边，正数将丢弃小边。典型的有限阈值在 $0.01 - 0.05$ 范围内。还有其他参数用于更改粗网格上的权重。

并行MIS算法要求对称权重/矩阵。因此，如果图不对称，`PCGAMG`将自动使图对称。由于这有额外开销，用户应通过调用

```
MatSetOption(mat,MAT_SYMMETRIC,PETSC_TRUE (or PETSC_FALSE))
```

或

```
MatSetOption(mat,MAT_STRUCTURALLY_SYMMETRIC,PETSC_TRUE (or PETSC_FALSE)).
```

如果他们知道矩阵尽管未来会发生变化（例如使用`MatSetValues()`）但始终具有对称性，那么他们还应调用

```
MatSetOption(mat,MAT_SYMMETRY_ETERNAL,PETSC_TRUE (or PETSC_FALSE))
```

或

```
MatSetOption(mat,MAT_STRUCTURAL_SYMMETRY_ETERNAL,PETSC_TRUE (or PETSC_FALSE)).
```

使用此信息允许算法跳过不必要的计算。

**代数多重网格方法故障排除：** 如果`PCGAMG`、*ML*、*AMGx*或
*hypre*性能不佳；首先应尝试其他方法之一
方法。通常，默认参数或不同算法的强度可以解决性能问题或提供有用信息以指导进一步调试。AMG求解器性能不佳有几个来源，通常必须开发特殊用途方法以发挥多重网格的全部潜力。仅举几个目前可能无法通过PETSc参数修复的性能下降来源：非椭圆算子、旋度/旋度算子、高度拉伸网格或高度各向异性问题、具有复杂几何形状的材料系数大跳变（AMG特别适合系数跳变，但并非完美解决方案）、高度不可压缩弹性，更不用说不适定问题等。对于Grad-Div和Curl-Curl算子，您可能想尝试辅助空间麦克斯韦求解器（AMS，
`-pc_type hypre -pc_hypre_type ams`）或辅助空间散度
求解器（ADS，`-pc_type hypre -pc_hypre_type ads`）求解器。这些求解器需要底层网格的一些附加信息；具体来说，AMS需要离散梯度算子，可以通过`PCHYPRESetDiscreteGradient()`指定。除了离散梯度，ADS还需要指定离散旋度算子，可以使用`PCHYPRESetDiscreteCurl()`设置。

**我收敛缓慢，怎么办？** AMG方法对
粗化率和粗化方法敏感；对于GAMG，使用`-pc_gamg_threshold x`或`PCGAMGSetThreshold()`来调节粗化率；较高的值会降低粗化率。高阈值（例如$x=0.08$）将导致昂贵但可能强大的预条件器，而低阈值
（例如$x=0.0$）将导致更快的粗化、更少的层级、
更便宜的求解，以及通常更差的收敛率。

Aggressive_coarsening是提高粗化率从而降低粗网格成本并通常降低求解器收敛率的第二种机制。使用`-pc_gamg_aggressive_coarsening N`，或
`PCGAMGSetAggressiveLevels(pc,N)`，以在最细的N层上积极粗化图
层级。默认是$N=1$。积极粗化有两个选项：1）默认的方形图：在MIS粗化算法中使用$A^T A$，2）使用MIS-2粗化（而不是默认的MIS-1）。使用`-pc_gamg_aggressive_square_graph false`来使用MIS-k粗化，使用`-pc_gamg_aggressive_mis_k k`选择MIS的层级而不是默认的$k=2$。方形图方法似乎粗化较慢，导致更大的粗网格且更昂贵，但通常提高收敛率。如果粗网格计算昂贵且占用大量内存，使用MIS-2是一个好的替代方案（设置MIS-1实际上关闭积极粗化）。注意也支持MIS-3。

可以使用`-info :pc`运行并grep `PCGAMG`来获取每个层级的统计信息，这可用于查看是否以适当的速率粗化。对于平滑聚合，通常希望在每个维度上以大约3:1的速率粗化。粗化太慢会导致粗网格上每行非零元数量很大（这是报告的内容）。非零元数量可能非常高，比如大约300
（乘以每个顶点的自由度）在3D六面体网格上。还可以
查看网格复杂度，这也是报告的内容（所有层级的矩阵条目总数与细层级矩阵条目数的比率）。网格复杂度应远低于2.0，最好在$1.3$左右或更低。如果收敛性差且Galerkin粗网格构造时间远小于每次求解的时间，则可以安全地降低粗化率。
`-pc_gamg_threshold` $-1.0$是最简单和最稳健的
选项，如果观察到收敛率差，建议使用，至少直到发现问题根源。总之，如果收敛缓慢，应尝试降低粗化率（增加阈值）。

**关于Chebyshev平滑器的说明。** Chebyshev求解器作为
多重网格平滑器，因为它们可以针对谱的特定区间，这正是平滑器的目的。Chebyshev求解器的谱边界易于计算，因为它们依赖于（对角预条件）算子的最高特征值，这在概念上易于计算。然而，如果这个最高特征值估计不准确（太低），求解器可能会失败并显示不定预条件器消息。可以使用`-info`运行并grep `PCGAMG`来获取这些估计，或使用`-ksp_view`。这些最高特征值通常在1.5-3.0之间。对于对称正定系统，CG是更好的特征值估计器
`-mg_levels_esteig_ksp_type cg`。糟糕的特征值估计常常导致矩阵不定消息。显式阻尼 Jacobi 或 Krylov
平滑器可以作为 Chebyshev 的替代方案，且 *hypre* 有替代平滑器。

**现在，我求解得还行吗？我能期望更好吗？** 如果你发现你
每次迭代残差约减少一位数，并且使用适量的点平滑步骤（例如，SOR 的 1-4 次迭代），那么你可能已经相当接近教科书式的多重网格效率。然而，你还需要检查设置成本。这可以通过使用 `-log_view` 运行并检查 Galerkin 粗网格构造（`MatPtAP()`）的时间不超过（远不超过）每次求解（`KSPSolve()`）所花时间来确定。如果 `MatPtAP()` 时间太大，则可以通过降低阈值并使用激进粗化来提高粗化率
（`-pc_gamg_aggressive_coarsening N`，对图求平方，在最细的 N
层）。同样，如果你的 `MatPtAP()` 时间短且你的收敛速率如果不理想，你可以降低粗化率。

PETSc 的 AMG 求解器是一个框架，便于开发者轻松添加 AMG 功能，例如新的 AMG 方法或像矩阵三重积这样的 AMG 组件。如果你有兴趣贡献，请直接联系我们。

将代数多重网格用作“独立”求解器是可能的，但不推荐，因为它没有用 Krylov 方法对其加速。使用 `KSPType`（类型为 `KSPRICHARDSON`）
（或等价地 `-ksp_type richardson`）来实现这一点。使用 `KSPPREONLY` 不会奏效，因为它只应用单个多重网格循环。

(sec_gamg_memory)=

#### 减少 PCGAMG 的内存使用量

`PCGAMG` 的高水位线在 `PCSetUp()` 中，而不是在求解中，并且它
通常是细网格矩阵本身内存的数倍。这在 GPU 上最为重要，因为设备内存是约束瓶颈：内存不足故障通常表现为 `MatProduct` 内部的分配失败，且不指示算法的哪一部分请求了内存。

**内存去向。** 大致按大小递减顺序：

> - *平方图。* 使用激进粗化（最细
> 层）`PCGAMG` 在运行之前形成 $G^T G$，该对象属于强度图 $G$
> 最大独立集算法。这增加了非零元数量
> 每行约三到五倍，因此这个单一对象
> 通常是整个求解的峰值。$G$ 是标量图（一个顶点
> 每节点，而不是每自由度），这使平方图小得多
> 相比对算子求平方会得到的大小，但在 3D 问题上它仍然
> 是 PETSc 分配的最大矩阵。
> - *强度图及其阈值过滤器。* 默认情况下，该图是
> 在不进行过滤的情况下构建的，然后阈值被应用到第二个
> 矩阵中，因此同一时间存在图的两个副本。
> - *平滑延拓器。* 每个平滑步骤形成 `MatMatMult()` 的
> 算子与当前 $P$，因此前一个和新的、更稠密的 $P$ 都
> 同时驻留在峰值处。
> - *Galerkin 粗算子* $P^T A P$：粗算子本身，
> 由 `-info :pc` 报告的算子复杂度概括，加上
> 矩阵三重积的工作区。
> - *粗层上的所有内容*：填充最粗层直接
> 求解器、层平滑器存储的任何因子，以及临时量
>   `-pc_gamg_repartition`.

请注意，在 GPU 上，PETSc 的日志记录统计主机 `PetscMalloc()` 调用，并不跟踪设备分配，因此 `-log_view_memory` 和 `-memory_view` 都不报告设备内存。使用 `nvidia-smi`、`rocm-smi` 或厂商分析器来采样设备高水位线。确实会延续的量是每层 `nnz/row (ave)` 以及来自 `-info :pc` 的算子复杂度，因为算子、延拓器和图的设备副本与主机副本大小相同。

**要更改什么。** 大致按它们节省量的递减顺序：

> - `-pc_gamg_aggressive_square_graph false` 使用 MIS-2 粗化，而不是
> 对图求平方，这会完全移除峰值对象。这是
> 可用的最大单项节省。粗化稍快，因此
> 粗网格也更小，但以一定的收敛速率为代价。参见
> `PCGAMGSetAggressiveSquareGraph()`。请注意，将激进粗化
> 完全关闭（使用 `-pc_gamg_aggressive_coarsening 0`）也会移除
> 平方图，但它粗化得更慢，因此会增加层数和粗算子
> 内存；MIS-2 是更好的折衷。
> - `-pc_gamg_prolongator_filter thr` 从平滑的
> 延拓器中丢弃弱耦合，这会缩小 $P$、Galerkin 乘积以及每个粗
> 算子。参见下面的讨论。
> - `-pc_gamg_low_memory_threshold_filter true` 应用强度阈值
> 在图构建时，而不是通过
> 过滤器复制图，从而避免第二个副本。参见 `PCGAMGSetLowMemoryFilter()`。
> - `-pc_gamg_threshold tol` 提高阈值会丢弃更多边，使
> 图和它的平方图都更稀疏，但它粗化得更慢，因此
> 增加层数和粗算子内存。这两种效应相互
> 对立；应测量而非假定。

**延拓算子过滤。** 平滑使延拓算子稠密化，而这种填充
通过 Galerkin 乘积被平方，因此 $P$ 的非零元同时决定形成 $P^T A P$ 的代价以及每个粗算子的大小。
`-pc_gamg_prolongator_filter thr` 丢弃细节点与
粗节点之间的耦合，其中该块 Frobenius 范数低于该细节点各行中最大此类块的 `thr` 倍，然后修正每一行以精确恢复 $P B_c = B$，从而保留近零空间，包括弹性问题的旋转模态。过滤默认关闭。在三维弹性问题上，这种权衡非常有利：高达 0.05 的阈值使迭代次数保持不变，同时将细层 $P$ 的非零元削减约一半，并将 Galerkin 乘积时间降至三分之一，但这因问题而异。阈值过大降低收敛性。0.03 是合理的首次尝试值，或者从 0 开始逐步增大。另请注意，复杂度的降低并非在所有矩阵类型上都能实现：丢弃的项被 `MatEliminateZeros()` 置零并从稀疏模式中移除，而在未实现该功能的类型上，零仍保留在模式中，因此求解不变，但内存和 Galerkin 工作量并未减少。`-info :pc` 报告何时跳过消除。

#### 自适应插值

**插值** 将函数从粗空间转移到细空间。我们希望这一过程对粗网格所能分辨的函数准确，特别是那里计算出的近似解。默认情况下，我们通过将细网格对偶基函数局部插值到粗基中来创建这些矩阵。然而，自适应过程可以优化插值器的系数，以重现粗/细函数对，这些函数对应近似广义特征值问题的最低模态

$$
A x = \lambda M x
$$

其中 $A$ 是系统矩阵，$M$ 是平滑器。请注意，对于缺陷校正 MG，从粗空间插值得到的解不必与细解同样精确，原因与迭代精化中的更新可以精度较低相同。然而，在 FAS 中或全多重网格每一层的最终插值步骤中，插值必须与细解同样精确，因为我们移动的是整个解本身。

**注入** 应准确地将细解转移到粗网格。这里的准确性意味着粗对偶函数作用于二者应产生近似相同的结果。在结构化网格情形下，这意味着我们只需在粗点上使用相同的值。这可能导致混叠。

**限制** 旨在将细残差转移到粗空间。这里我们使用平均（通常是插值操作的转置）来衰减细空间贡献。因此，它不如注入准确，但避免高频模态的混叠。

对于多重网格循环，插值器 $P$ 旨在在细空间中准确重现来自粗空间的“平滑”函数，同时使插值函数的能量大致保持不变。对于结构化网格上的拉普拉斯算子，容易确定这些低频函数是什么。它们就是傅里叶模态。然而，任意算子 $A$ 将具有不同的粗模态，我们希望能在细网格上准确分辨它们，从而使粗求解为细问题提供良好猜测。我们如何确保插值器 $P$ 能做到这一点？

我们首先必须确定所谓对某些函数的准确插值意味着什么。假设我们知道所关心的连续函数 $f$，并且只对离散函数的有限元描述感兴趣。那么表示 $f$ 的粗函数由下式给出

$$
f^C = \sum_i f^C_i \phi^C_i,
$$

类似地，细网格形式为

$$
f^F = \sum_i f^F_i \phi^F_i.
$$

现在我们希望将粗表示函数插值到细网格所得的插值函数，在最小二乘意义下尽可能接近细表示函数，这意味着我们要求解最小化问题

$$
\min_{P} \| f^F - P f^C \|_2
$$

现在我们可以将 $P$ 表示为矩阵，方法是考察矩阵元素 $P_{ij} = \phi^F_i P \phi^C_j$。于是我们有

$$
\begin{aligned}
  &\phi^F_i f^F - \phi^F_i P f^C \\
= &f^F_i - \sum_j P_{ij} f^C_j
\end{aligned}
$$

因此我们的离散优化问题是

$$
\min_{P_{ij}} \| f^F_i - \sum_j P_{ij} f^C_j \|_2
$$

并且我们将把插值器的每一行作为单独的优化问题处理。我们可以允许任意稀疏模式，或者像稀疏近似逆预条件化中那样尝试自适应确定。然而，我们知道有限元中基函数的支撑集，因此可以使用来自局部插值的朴素稀疏模式。

这里我们指出，Brannick 等人的 BAMG 框架 {cite}`brandtbrannickkahllivshits2011` 不使用细、粗函数空间，而是使用细点/粗点划分，我们这里不采用后者。我们的通用 PETSc 例程应适用于两者，因为输入将是检查集（细基函数系数或细空间点）和近似集（支撑中的粗基函数系数或稀疏模式中的粗点）。

我们可以使用 QR 分解轻松求解上述问题。然而，粗空间中有许多我们希望精确插值的平滑函数，而单个 $f$ 无法很好地约束值 $P_{ij}`$。因此，我们将在最小化中使用多个函数 $\{f_k\}$，

$$
\begin{aligned}
  &\min_{P_{ij}} \sum_k w_k \| f^{F,k}_i - \sum_j P_{ij} f^{C,k}_j \|_2 \\
= &\min_{P_{ij}} \sum_k \| \sqrt{w_k} f^{F,k}_i - \sqrt{w_k} \sum_j P_{ij} f^{C,k}_j \|_2 \\
= &\min_{P_{ij}} \| W^{1/2} \mathbf{f}^{F}_i - W^{1/2} \mathbf{f}^{C} p_i \|_2
\end{aligned}
$$

其中

$$
\begin{aligned}
W         &= \begin{pmatrix} w_0 & & \\ & \ddots & \\ & & w_K \end{pmatrix} \\
\mathbf{f}^{F}_i &= \begin{pmatrix} f^{F,0}_i \\ \vdots \\ f^{F,K}_i \end{pmatrix} \\
\mathbf{f}^{C}   &= \begin{pmatrix} f^{C,0}_0 & \cdots & f^{C,0}_n \\ \vdots & \ddots &  \vdots \\ f^{C,K}_0 & \cdots & f^{C,K}_n \end{pmatrix} \\
p_i       &= \begin{pmatrix} P_{i0} \\ \vdots \\ P_{in} \end{pmatrix}
\end{aligned}
$$

或者替代地

$$
\begin{aligned}
[W]_{kk}     &= w_k \\
[f^{F}_i]_k  &= f^{F,k}_i \\
[f^{C}]_{kj} &= f^{C,k}_j \\
[p_i]_j      &= P_{ij}
\end{aligned}
$$

因此我们得到一个标准最小二乘问题

$$
\min_{P_{ij}} \| b - A x \|_2
$$

其中

$$
\begin{aligned}
A &= W^{1/2} f^{C} \\
b &= W^{1/2} f^{F}_i \\
x &= p_i
\end{aligned}
$$

可使用 LAPACK 求解。

我们通常会在多重网格层级 $l$ 上执行此优化，当来自层级 $l+1$ 的特征值变化相对较大时，即

$$
\frac{|\lambda_l - \lambda_{l+1}|}{|\lambda_l|}.
$$

这表明与该特征值关联的广义特征向量未被 $P^l_{l+1}`$ 充分表示，并且应重新计算插值器。

```{raw} html
<hr>
```

(sec_bddc)=

### 基于约束的平衡区域分解

`PCBDDC` 实现了基于约束的平衡区域分解（BDDC），
一种用于有限元问题的非重叠区域分解预条件器。PETSc 实现及其定制在 {cite}`zampini2016pcbddc` 中描述。默认方法有两层：局部子域求解和由原始约束定义的全局粗问题。多层变体将 BDDC 递归应用于粗问题。

#### 矩阵表示与局部求解器

`PCBDDC` 要求预条件矩阵具有类型 `MATIS`。此格式
保留局部子域矩阵及其局部到全局映射；参见
`MatCreateIS()` 和 `MatISGetLocalMat()`。使用以下方式选择预条件器
`-pc_type bddc`。该实现支持实数和复数算术，
非对称和不定方程组，以及每个 MPI 进程多个子域。对于非对称方程组，在构造原始基函数时使用 `-pc_bddc_symmetric false`。如果局部矩阵包含不连通的子域，
`-pc_bddc_detect_disconnected` 启用其检测。检测是自动的
当 `MATIS` 局部到全局映射允许重复条目通过时
`MatISSetAllowRepeated()`.

应用预条件器将局部 Dirichlet 求解（其消去子域内部未知量）与受约束的局部 Neumann 修正以及全局粗求解结合起来。底层的 `KSP` 对象接受以下选项前缀，前面可加上在父级 `PC` 上设置的任何前缀：

| 求解器 | 前缀 |
| --- | --- |
| 局部 Dirichlet 问题 | `-pc_bddc_dirichlet_` |
| 局部 Neumann 修正 | `-pc_bddc_neumann_` |
| 粗问题 | `-pc_bddc_coarse_` |

局部求解器默认使用 `KSPPREONLY` 和直接分解。
`PCBDDC` 作用于所有自由度，包括子域内部，
这也允许近似局部求解器 {cite}`dohrmann2007approximate`。使用 `-pc_bddc_dirichlet_approximate` 或 `-pc_bddc_neumann_approximate` 请求相应的零空间修正。例如，

```text
-pc_bddc_dirichlet_ksp_type richardson -pc_bddc_dirichlet_pc_type gamg -pc_bddc_dirichlet_approximate
```

选择近似 Dirichlet 求解器。提供相关的局部零空间或近零空间信息，使用 `MatSetNullSpace()` 或
`MatSetNearNullSpace()` 在从 `MatISGetLocalMat()` 获得的局部矩阵上。

#### 界面信息与原始约束

BDDC 从局部到全局映射和局部连通图识别界面顶点、边和面。这些是由相同子域共享的自由度的代数等价类。场和边界信息可在 `PCSetUp()` 之前提供，使用全局编号或 `MATIS` 内局部矩阵的编号：

| 信息 | 全局编号 | 局部编号 |
| --- | --- | --- |
| 场 | `PCBDDCSetDofsSplitting()` | `PCBDDCSetDofsSplittingLocal()` |
| 原始顶点 | `PCBDDCSetPrimalVerticesIS()` | `PCBDDCSetPrimalVerticesLocalIS()` |
| Dirichlet 边界 | `PCBDDCSetDirichletBoundaries()` | `PCBDDCSetDirichletBoundariesLocal()` |
| Neumann 边界 | `PCBDDCSetNeumannBoundaries()` | `PCBDDCSetNeumannBoundariesLocal()` |

`PCBDDCSetLocalAdjacencyGraph()` 提供局部编号的自定义图。
边界设置器描述离散化问题；它们不对矩阵或右端项施加边界条件。

原始约束决定粗空间，并且对收敛至关重要。默认情况下，BDDC 强制顶点处的连续性并使用边平均。使用 `-pc_bddc_use_vertices (true|false)` 控制这些选择，
`-pc_bddc_use_edges (true|false)` 和 `-pc_bddc_use_faces (true|false)`。
要自定义约束，将一个 `MatNullSpace` 附加到预条件矩阵，使用 `MatSetNearNullSpace()`。其向量提供界面分量上的候选求积权重；一个向量可以包含多个分量的权重。BDDC 将这些向量限制到每个分量，并使用奇异值分解保留独立模态。刚体模态是弹性问题的有用选择。`-pc_bddc_use_nnsp_true` 直接使用提供的向量，无需此正交归一化。

基变换可将原始约束转化为显式自由度 {cite}`klawonn2006dual`。使用 `-pc_bddc_use_change_of_basis` 启用边上的内部构造，并在面上也使用
`-pc_bddc_use_change_on_faces`。应用程序可以提供自己的矩阵
通过 `PCBDDCSetChangeOfBasisMat()`。

对于 $H(\mathrm{curl})$ 问题的 Nedelec 离散化，
`PCBDDCSetDiscreteGradient()` 提供用于分析
子域边并构造基变换。对于 $H(\mathrm{div})$ 和混合格式，`PCBDDCSetDivergenceMat()` 提供用于计算无净通量约束的离散散度。其矩阵还必须具有类型 `MATIS`，局部速度编号与预条件矩阵一致，或提供显式的局部索引映射。对于具有不连续压力空间的鞍点问题，`-pc_bddc_benign_trick` 启用 {cite}`zampinitu2017` 中描述的良好子空间方法。

#### 缩放和自适应粗空间

缩放控制子域修正如何在界面上平均。豪华缩放（通过 `-pc_bddc_use_deluxe_scaling` 选择）使用局部舒尔补信息，适用于系数强烈变化的问题。其他选择可通过
`PCISSetSubdomainScalingFactor()`、`PCISSetSubdomainDiagonalScaling()` 和
`PCISSetUseStiffnessScaling()`.

当系数跳跃与子域界面不对齐时，自适应约束可以通过丰富粗空间来提高鲁棒性。对于对称正定问题，典型配置是

```text
-pc_bddc_use_deluxe_scaling -pc_bddc_adaptive_threshold 5
```

阈值控制保留局部广义特征值问题的哪些模态。对于 SPD 问题，大于 1 的值是常用的；较小的值通常会添加约束并改善收敛性，但代价是粗问题更大。所得条件数界取决于问题和分解；阈值不是条件数的通用估计。Raviart-Thomas 场的自适应豪华方法在 {cite}`ohwidlundzampinidohrmann2017` 中分析，其向混合 Darcy 问题的多层扩展在 {cite}`zampinitu2017` 中分析。

自适应选择需要 MUMPS 或 MKL_PARDISO 来形成显式舒尔补。使用以下选项选择可用的后端
`-sub_schurs_mat_solver_type (mumps|mkl_pardiso)`。选项
`-pc_bddc_adaptive_nmin count` 和 `-pc_bddc_adaptive_nmax count` 限制
每个界面分量的约束数量。使用
`-pc_bddc_adaptive_userdefined` 以保留用户提供的近零空间
约束，除自适应约束之外。经济豪华选项
`-pc_bddc_schur_layers layers` 限制用于计算
舒尔补主子式；默认值 -1 使用所有内部自由度。

#### 多层方法和粗问题分布

当许多子域贡献原始约束时，粗求解可能成为瓶颈。`-pc_bddc_coarse_eqs_per_proc neq` 设置最粗层上每个进程的目标方程数；增大它会使粗问题集中在更少的进程上，负值则使用一个进程。这独立于通过 `-pc_bddc_coarse_` 前缀选择的粗求解器来控制重新分布。

对于多层方法 {cite}`mandel2008multispace`，使用
`-pc_bddc_levels levels` 或 `PCBDDCSetLevels()`。该值是最大
额外 BDDC 层的数量：0 给出默认的两层方法，1 允许在第一个粗问题上使用 BDDC。使用 `-pc_bddc_coarsening_ratio ratio` 或 `PCBDDCSetCoarseningRatio()` 设置目标聚合大小；其默认值为 8。对于进程子域，这是每个粗聚合的目标子域数。当局部 `MATIS` 矩阵存储多个单元时，它是每个聚合的目标局部单元数。较大的比率产生较少的聚合。`-pc_bddc_coarse_eqs_limit neq` 一旦粗问题至多具有指定数量的方程，就停止添加层。

进程子域使用 `MatPartitioning` 划分，局部单元聚合使用 `PetscPartitioner` 构造。在层 `n`，聚合前缀是 `-pc_bddc_aggregator_n_`。例如，
`-pc_bddc_aggregator_0_mat_partitioning_type parmetis` 选择进程
最细层上的分区器（当 ParMETIS 可用时）。选项
`-pc_bddc_aggregator_mat_partitioning_type type` 和
`-pc_bddc_aggregator_petscpartitioner_type type` 将选择应用于所有层
通过数字前缀回退。

层 0 是最细的 BDDC 层。对于层 `N` > 0，其局部和粗求解器使用 `-pc_bddc_dirichlet_lN_`、`-pc_bddc_neumann_lN_` 和
`-pc_bddc_coarse_lN_`。粗层 `PCBDDC` 本身的选项使用其
继承的粗求解器前缀。例如，

```text
-pc_bddc_levels 1 -pc_bddc_coarse_pc_bddc_use_deluxe_scaling -pc_bddc_coarse_pc_bddc_adaptive_threshold 5
```

请求额外一个 BDDC 层并在该层使用自适应豪华约束。原始 `PC` 上的任何用户前缀都位于这些前缀之前。

使用 `-pc_bddc_check_level level` 进行设置诊断，并参见
`PCBDDCSaveCustomization()` 和 `PCBDDCLoadCustomization()` 用于保存和
恢复自定义数据。`PCBDDC` 手册页列出了更多选项。相关的对偶-原始 FETI-DP 求解器可通过 `KSPFETIDP` 获得。

### 壳预条件器

壳预条件器简单地使用应用程序提供的例程来实现预条件器。也就是说，它允许用户将自己的自定义预条件器编写或包装为 `PC`，并与 `KSP` 等一起使用。

要提供自定义预条件器应用程序，使用

```
PCShellSetApply(PC pc,PetscErrorCode (*apply)(PC,Vec,Vec));
```

预条件器通常需要访问应用程序提供的数据结构。为此，应使用

```
PCShellSetContext(PC pc, PetscCtx ctx);
```

来设置此数据结构，并

```
PCShellGetContext(PC pc, PetscCtxRt ctx);
```

在 `apply` 中检索它。`apply()` 的三个例程参数分别是 `PC`、输入向量和输出向量。

对于在使用前需要某种“设置”、且每次算子更改时都需要新设置的预条件器，可以提供每次算子更改时都会调用的例程
（通常通过 `KSPSetOperators()`）。

```
PCShellSetSetUp(PC pc,PetscErrorCode (*setup)(PC));
```

`setup` 例程的参数是同一个 `PC` 对象，该对象可用于通过 `PCGetOperators()` 获取算子，以及使用其设置的应用提供的数据结构
`PCShellSetContext()`.

(sec_combining_pcs)=

### 组合预条件器

`PC` 类型 `PCCOMPOSITE` 允许通过组合已定义的预条件器和求解器来形成新的预条件器。组合预条件器通常需要一些试验，以找到比任何单一方法效果更好的预条件器组合。这是一件棘手的事情，在应用程序代码完整并运行且你正试图提高性能之前，不建议这样做。在许多情况下，使用单个预条件器比组合更好；一个例外是多网格/多层级预条件器
（求解器），它们总是某种形式的组合，参见 {any}`sec_mg`。

令 $B_1$ 和 $B_2$ 表示两个类型为 `type1` 和 `type2` 的预条件器的应用。该预条件器
$B = B_1 + B_2$ 可通过以下方式获得

```
PCSetType(pc,PCCOMPOSITE);
PCCompositeAddPCType(pc,type1);
PCCompositeAddPCType(pc,type2);
```

可以用这种方式添加任意数量的预条件器。

这种组合预条件器的方式称为加法式，因为预条件器的作用被加在一起。这是默认行为。可以通过选项设置另一种方式

```
PCCompositeSetType(pc,PC_COMPOSITE_MULTIPLICATIVE);
```

在这种形式中，在应用每个预条件器后更新新的残差，并将下一个预条件器应用于下一个残差。例如，对于两个组合的预条件器：$B_1$ 和
$B_2$；$y = B x$ 由以下方式获得

$$
\begin{aligned}
y    = B_1 x \\
w_1  = x - A y \\
y    = y + B_2 w_1\end{aligned}
$$

粗略地说，这对应于 Gauss-Seidel 迭代，而加法式对应于 Jacobi 迭代。

在大多数情况下，乘法形式所需的迭代次数是加法形式的一半；然而，乘法形式确实需要在预条件器内部应用 $A$。

在乘法版本中，预条件器内部残差的计算可以通过两种方式进行：使用原始线性方程组矩阵，或使用用于构建预条件器的矩阵
$B_1$、$B_2$ 等。默认情况下，它使用“预条件器
矩阵”，要使用 `Amat` 矩阵，请使用选项

```
PCSetUseAmat(PC pc);
```

各个预条件器可通过以下方式访问（以便设置选项）

```
PCCompositeGetPC(PC pc,PetscInt count,PC *subpc);
```

例如，要将第一个子预条件器设置为使用 ILU(1)

```
PC subpc;
PCCompositeGetPC(pc,0,&subpc);
PCFactorSetFill(subpc,1);
```

也可以更改用于构造特定
`PC` 在组合 `PC` 中，调用 `PCSetOperators()` 于获得的 `PC`。
`PCFIELDSPLIT`、{any}`sec_block_matrices` 提供了一种定义组合预条件器的替代方法
并具有各种预定义组合。

这些各种选项也可以通过选项数据库设置。例如，`-pc_type` `composite` `-pc_composite_pcs` `jacobi,ilu` 使组合预条件器与两个预条件器一起使用：Jacobi 和 ILU。选项 `-pc_composite_type` `multiplicative` 启动算法的乘法版本，而
`-pc_composite_type` `additive` 为加法版本。使用
`Amat` 矩阵通过选项 `-pc_use_amat` 获得。设置
用额外前缀 `-sub_N_` 设置子预条件器的选项，其中 `N` 是子预条件器的编号。例如，
`-sub_0_pc_ifactor_fill` `0`.

PETSc 还允许预条件器是一个完整的 `KSPSolve()` 线性求解器。这通过 `PCKSP` 类型实现。

```
PCSetType(PC pc,PCKSP);
PCKSPGetKSP(pc,&ksp);
 /* set any KSP/PC options */
```

从命令行可以使用 5 次带 ILU(0) 预条件化的 biCG-stab 迭代作为预条件器，使用
`-pc_type ksp -ksp_pc_type ilu -ksp_ksp_max_it 5 -ksp_ksp_type bcgs`.

默认情况下，内部 `KSP` 求解器使用外部预条件器矩阵 `Pmat` 作为线性方程组中要求解的矩阵；要使用定义线性方程组的矩阵 `Amat`，请使用选项

```
PCSetUseAmat(PC pc);
```

或在命令行中使用 `-pc_use_amat`。

当然，可以在组合预条件器内部使用 `PCKSP` 预条件器。例如，
`-pc_type composite -pc_composite_pcs ilu,ksp -sub_1_pc_type jacobi -sub_1_ksp_max_it 10`
使用两个预条件器：ILU(0) 和带 Jacobi 预条件化的 10 次 GMRES 迭代。然而，尚不清楚是否有人会希望做这样的事情。

(sec_mg)=

### 多网格预条件器

有一大批例程可用于将几何多网格用作预条件器 [^id3]。在 `PCMG` 框架中，用户需要提供粗网格求解器、平滑器、限制和插值算子，以及计算残差的代码。`PCMG` 包允许将这些组件封装在符合 PETSc 的预条件器中。我们完全支持无矩阵和基于矩阵的多网格求解器。

多网格预条件器通过四个命令创建

```
KSPCreate(MPI_Comm comm,KSP *ksp);
KSPGetPC(KSP ksp,PC *pc);
PCSetType(PC pc,PCMG);
PCMGSetLevels(pc,PetscInt levels,MPI_Comm *comms);
```

如果没有用 `PCMGSetLevels()` 或 `-pc_mg_levels` 设置层数，并且没有 `DM` 已附加到 `PCMG`，使用 `KSPSetDM()`（或 `SNESSetDM()` 或 `TSSetDM()`），那么
`PCMG` 仅使用一层！这与代数多网格方法不同
例如 `PCGAMG`、`PCML` 和 `PCHYPRE`，它们内部确定要使用的层数。

许多参数会影响多网格行为。命令

```
PCMGSetType(PC pc,PCMGType mode);
```

指示要应用哪种形式的多网格 {cite}`1sbg`。

对于标准 V 或 W 循环多网格，将 `mode` 设置为
`PC_MG_MULTIPLICATIVE`；对于加性形式（在某些情况下
可归约为BPX方法、加性多层Schwarz或多层对角缩放），使用`PC_MG_ADDITIVE`作为`mode`。对于完全多重网格的一种变体，可以使用`PC_MG_FULL`，而对于Kaskade算法使用`PC_MG_KASKADE`。对于乘性和完全多重网格选项，可以通过调用以下命令使用W循环

```
PCMGSetCycleType(PC pc,PCMGCycleType ctype);
```

将`PC_MG_CYCLE_W`的值用于`ctype`。上述命令也可以从选项数据库设置。选项名称为
`-pc_mg_type (multiplicative|additive|full|kaskade)`，以及
`-pc_mg_cycle_type ctype`.

用户可以通过配置各层上的求解器来控制平滑量。默认情况下，上行和下行平滑器相同。如果需要分别配置上行和下行平滑器，可以通过选项`-pc_mg_distinct_smoothup`或例程来请求

```
PCMGSetDistinctSmoothUp(PC pc);
```

确定所使用的求解器以及插值/限制算子的多重网格例程是必需的。要设置粗网格求解器，必须调用

```
PCMGGetCoarseSolve(PC pc,KSP *ksp);
```

并在`ksp`中设置适当的选项。类似地，平滑器通过首先调用以下例程来控制

```
PCMGGetSmoother(PC pc,PetscInt level,KSP *ksp);
```

然后设置`ksp.`中的各种选项。例如，

```
PCMGGetSmoother(pc,1,&ksp);
KSPSetOperators(ksp,A1,A1);
```

设置定义多重网格第1层上平滑器的矩阵。而

```
PCMGGetSmoother(pc,1,&ksp);
KSPGetPC(ksp,&pc);
PCSetType(pc,PCSOR);
```

设置SOR作为第1层上使用的平滑器。

要使用不同的预平滑器或后平滑器，应改为调用以下例程。

```
PCMGGetSmootherUp(PC pc,PetscInt level,KSP *upksp);
PCMGGetSmootherDown(PC pc,PetscInt level,KSP *downksp);
```

使用

```
PCMGSetInterpolation(PC pc,PetscInt level,Mat P);
```

以及

```
PCMGSetRestriction(PC pc,PetscInt level,Mat R);
```

来定义网格间传递操作。如果只设置了其中一个，则另一个将使用其转置。

这些插值操作可以是无矩阵的（见{any}`sec_matrixfree`）；然后应确保这些操作是为传入的（无矩阵）矩阵定义的。注意，该系统的安排使得如果插值是限制的转置，你可以传递相同的
`mat`参数给`PCMGSetRestriction()`和
`PCMGSetInterpolation()`.

在除最粗层之外的每一层上，还必须设置用于计算残差的例程。以下命令就足够了：

```
PCMGSetResidual(PC pc,PetscInt level,PetscErrorCode (*residual)(Mat,Vec,Vec,Vec),Mat mat);
```

通常不需要设置`residual()`函数，如果算子以`Mat`格式存储。在某些情况下，直接计算残差比通过通常公式$b - Ax$便宜得多，用户可能希望提供替代方案。

最后，用户可以为每一层提供三个工作向量（最细层除外，那里只需要残差工作向量）。工作向量通过以下命令设置

```
PCMGSetRhs(PC pc,PetscInt level,Vec b);
PCMGSetX(PC pc,PetscInt level,Vec x);
PCMGSetR(PC pc,PetscInt level,Vec r);
```

`PC`会引用这些向量，因此在使用完它们后应调用`VecDestroy()`。如果未提供这些向量中的任何一个，预条件器将分配它们。

可以控制各层（以及粗网格）上使用的`KSP`和`PC`选项，使用前缀`mg_levels_`
（粗网格为`mg_coarse_`）。例如，
`-mg_levels_ksp_type cg`将导致CG方法被用作
每一层的Krylov方法。或者
`-mg_levels_pc_type ilu -mg_levels_pc_factor_levels 2`将导致
在每一层上使用ILU预条件器，并在不完全分解中填充两个层级。

如果已调用`KSPSetDM()`（或`SNESSetDM()`或`TSSetDM()`），则`PCMG`将使用来自`DM`的几何信息自动构造多重网格层次结构。在这种情况下，不需要调用上面列出的各种`PCMGSet`例程。

(sec_block_matrices)=

## 使用PCFIELDSPLIT求解块矩阵

块矩阵代表数值线性代数中一类重要问题，并提供了比仅将整个矩阵视为黑箱更高效的迭代求解器的可能性。在本节中，我们使用块矩阵的常见线性代数定义，其中矩阵被划分为少量（两、三或左右）与问题规模无关的非常大的块。这些块自然源于问题的底层物理或离散化，例如速度和压力。在某种未知量编号下，矩阵可以写成

$$
\left( \begin{array}{cccc}
A_{00}   & A_{01} & A_{02} & A_{03} \\
A_{10}   & A_{11} & A_{12} & A_{13} \\
A_{20}   & A_{21} & A_{22} & A_{23} \\
A_{30}   & A_{31} & A_{32} & A_{33} \\
\end{array} \right),
$$

其中每个$A_{ij}$是一个完整的块。并行计算机上的矩阵不会以这种方式显式存储。相反，每个进程将拥有$A_{0*}$、$A_{1*}$等的某些行。在一个进程上，这些块可以存储为一个块接一个块

$$
\left( \begin{array}{ccccccc}
A_{{00}_{00}}   & A_{{00}_{01}} & A_{{00}_{02}} & ... & A_{{01}_{00}} & A_{{01}_{01}} & ...  \\
A_{{00}_{10}}   & A_{{00}_{11}} & A_{{00}_{12}} & ... & A_{{01}_{10}} & A_{{01}_{11}} & ... \\
A_{{00}_{20}}   & A_{{00}_{21}} & A_{{00}_{22}} & ... & A_{{01}_{20}} & A_{{01}_{21}}  & ...\\
... \\
A_{{10}_{00}}   & A_{{10}_{01}} & A_{{10}_{02}} & ... & A_{{11}_{00}} & A_{{11}_{01}}  & ... \\
A_{{10}_{10}}   & A_{{10}_{11}} & A_{{10}_{12}} & ... & A_{{11}_{10}} & A_{{11}_{11}}  & ... \\
... \\
\end{array} \right)
$$

或者交错存储，例如有四个块

$$
\left( \begin{array}{ccccc}
A_{{00}_{00}}   & A_{{01}_{00}} &  A_{{00}_{01}} & A_{{01}_{01}} &  ... \\
A_{{10}_{00}}   & A_{{11}_{00}} &  A_{{10}_{01}} & A_{{11}_{01}} &  ... \\
A_{{00}_{10}}   & A_{{01}_{10}} & A_{{00}_{11}} & A_{{01}_{11}} & ...\\
A_{{10}_{10}}   & A_{{11}_{10}} & A_{{10}_{11}} & A_{{11}_{11}} & ...\\
...
\end{array} \right).
$$

注意，对于交错存储，每个块的行/列数必须相同。使用`DMCreateMatrix()`获得的矩阵，其中`DM`是`DMDA`，始终以交错方式存储。块矩阵也可以使用`MATNEST`格式存储，该格式保存单独组装的块。这些嵌套矩阵中的每一个本身都是并行分布的。将`MATNEST`与本节所述方法一起使用更高效，因为副本更少，并且可以为组件使用更好的格式（例如`MATBAIJ`或`MATSBAIJ`），但不可能将许多其他方法与
`MATNEST`一起使用。有关组装的更多信息，请参见{any}`sec_matnest`。
块矩阵，而不依赖于特定的矩阵格式。

PETSc `PCFIELDSPLIT` 预条件器实现了 PETSc 中的“块”求解器，{cite}`elman2008tcp`。有三种方式提供定义块的信息。如果矩阵以交错方式存储，则可以重复调用 `PCFieldSplitSetFields()` 来指示哪些场属于每个块。更一般地
`PCFieldSplitSetIS()` 可用于准确指示哪些
矩阵的行/列属于特定的块（场）。可以使用这些例程为每个块提供名称；如果不提供，则从 0 开始编号。使用这两种方法时，块可以重叠（尽管通常不会重叠）。如果只定义了一个块，则使用矩阵的补集来定义另一个块。最后，选项 `-pc_fieldsplit_detect_saddle_point` 会导致找到两个对角块，一个与对角线上为零的所有行/列相关联，另一个为其余部分。

**PCFIELDSPLIT** 的重要参数

- 控制所使用的场

  - `-pc_fieldsplit_detect_saddle_point (true|false)` 生成两个场，第一个由对角线上非零的所有行组成，第二个将是所有行
    对角线上为零。参见 `PCFieldSplitSetDetectSaddlePoint()`。

  - `-pc_fieldsplit_dm_splits (true|false)` 使用附加到预条件器的 `DM` 来确定场。参见 `PCFieldSplitSetDMSplits()` 和
    `DMCreateFieldDecomposition()`.

  - `-pc_fieldsplit_%d_fields f1,f2,...` 使用 f1、f2、... 来定义场 `d`。`fn` 位于 0、...、bs-1 的范围内，其中 bs 是块大小
    矩阵的，或通过 `PCFieldSplitSetBlockSize()` 设置。参见 `PCFieldSplitSetFields()`。

    - `-pc_fieldsplit_default (true|false)` 自动添加任何需要但尚未由 `-pc_fieldsplit_%d_fields` 显式提供的场。

  - `PCFieldSplitSetIS()` 提供定义特定场的 `IS`。

- 控制块预条件器的类型

  - `-pc_fieldsplit_type (additive|multiplicative|symmetric_multiplicative|schur|gkb)` 应用场求解的顺序。
    对于使用 `KSPCG` 的对称问题，必须使用 `symmetric_multiplicative` 而不是 `multiplicative`。`additive` 是成本最低的
    应用，但提供最差的收敛性。`schur` 需要 Schur 补的良好预条件器或自然良态的
    Schur 补，但当其效果良好时可以极其有效。参见 `PCFieldSplitSetType()`。`gkb` 用于对称鞍点问题（右下
    块为零）。

  - `-pc_fieldsplit_diag_use_amat (true|false)` 使用传递给 `KSPSetOperators()` 的第一个矩阵来构造算法中使用的块对角子矩阵，
    默认情况下，使用第二个矩阵。

  - Schur 预条件器的选项：`-pc_fieldsplit_type`
    `schur`

    - `-pc_fieldsplit_schur_fact_type (diag|lower|upper|full)` 参见 `PCFieldSplitSetSchurFactType()`。`full` 减少迭代次数，但每次迭代需要额外的
      场求解。

    - `-pc_fieldsplit_schur_precondition (self|selfp|user|a11|full:user)` Schur 补如何进行预条件。参见 `PCFieldSplitSetSchurPre()`。

      - `-fieldsplit_1_mat_schur_complement_ainv_type (diag|lump)` 使用 $A_{00}$ 的集总对角（当 `-pc_fieldsplit_schur_precondition` 时）。
        `selfp` 被使用。

    - `-pc_fieldsplit_schur_scale scale` 控制 S 的符号翻转，用于 `-pc_fieldsplit_schur_fact_type` `diag`。
      参见 `PCFieldSplitSetSchurScale()`

    - `fieldsplit_1_xxx` 控制 Schur 补系统的求解器。
      如果由 `DM` 提供了场，则使用在 `DM` 中设置的第二个场名，而不是 1。

      - `-fieldsplit_1_pc_type` `lsc` `-fieldsplit_1_lsc_pc_xxx` 使用
        最小二乘交换子 {cite}`elmanhowleshadidshuttleworthtuminaro2006` {cite}`silvester2001efficient`
        用于 Schur 补的预条件器，搭配最小二乘矩阵的任意预条件器，参见 `PCLSC`。
        如果由 `DM` 提供了场，则使用在 `DM` 中设置的第二个场名，而不是 1。

    - `-fieldsplit_upper_xxx` 当 `-pc_fieldsplit_schur_fact_type` 时设置上层求解器中求解器的选项
      `upper` 或 `full` 被使用时。默认为
      使用随 `-fieldsplit_0_xxx` 提供的求解器。

    - `-fieldsplit_1_inner_xxx` 设置 Schur 补应用内部求解器的选项；
      默认为使用随 `-fieldsplit_0_xxx` 提供的求解器。如果 `DM` 提供场，则使用在 `DM` 中设置的第二个场名，而不是 1。

  - GKB 预条件器的选项：`-pc_fieldsplit_type` gkb

    - `-pc_fieldsplit_gkb_tol tol` 参见 `PCFieldSplitSetGKBTol()`。
    - `-pc_fieldsplit_gkb_delay delay` 参见 `PCFieldSplitSetGKBDelay()`。
    - `-pc_fieldsplit_gkb_nu nu` 参见 `PCFieldSplitSetGKBNu()`。
    - `-pc_fieldsplit_gkb_maxit maxit` 参见 `PCFieldSplitSetGKBMaxit()`。
    - `-pc_fieldsplit_gkb_monitor (true|false)` 监控内层求解器的收敛。

- 加法和乘法场求解器的选项：

   - `-fieldsplit_%d_xxx` 设置场编号 `d` 的求解器的选项。例如，`-fieldsplit_0_pc_type`
    `jacobi`。当从 `DM` 获得场时，使用
    场名而不是 `d`。

为简单起见，在本节其余部分中我们将矩阵限制为二乘二块。因此矩阵为

$$
\left( \begin{array}{cc}
A_{00}   & A_{01} \\
A_{10}   & A_{11} \\
\end{array} \right).
$$

有时，用户可能提供另一个矩阵，用于构造预条件器的各部分

$$
\left( \begin{array}{cc}
Ap_{00}   & Ap_{01} \\
Ap_{10}   & Ap_{11} \\
\end{array} \right).
$$

为符号简洁起见，定义 $\text{ksp}(A,Ap)$ 表示使用 `KSP` 近似求解一个线性方程组，其算子为
$A$，预条件器由矩阵 $Ap$ 构造。

对于定义了任意数量块的矩阵，有三种可用的“块”算法：块 Jacobi、

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
  0   & \text{ksp}(A_{11},Ap_{11}) \\
\end{array} \right)
$$

块 Gauss-Seidel、

$$
\left( \begin{array}{cc}
I   & 0 \\
0 & A^{-1}_{11} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
-A_{10} & I \\
\end{array} \right)
\left( \begin{array}{cc}
A^{-1}_{00}   & 0 \\
0 & I \\
\end{array} \right)
$$

其实现为 [^id4]

$$
\left( \begin{array}{cc}
I   & 0 \\
  0 & \text{ksp}(A_{11},Ap_{11}) \\
\end{array} \right)
$$

$$
\left[
\left( \begin{array}{cc}
0   & 0 \\
0 & I \\
\end{array} \right) +
\left( \begin{array}{cc}
I   & 0 \\
-A_{10} & -A_{11} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
0 & 0 \\
\end{array} \right)
\right]
$$

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
0 & I \\
\end{array} \right)
$$

以及对称块 Gauss-Seidel

$$
\left( \begin{array}{cc}
A_{00}^{-1}   & 0 \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
I   & -A_{01} \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00}   & 0 \\
0 & A_{11}^{-1} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
-A_{10} & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00}^{-1}   & 0 \\
0 & I \\
\end{array} \right).
$$

可通过以下方式访问这些算法：
`-pc_fieldsplit_type (additive|multiplicative|symmetric_multiplicative)`
或函数 `PCFieldSplitSetType()`。内部 KSP 的选项前缀由 `-fieldsplit_name_` 给出。

默认情况下，块 $A_{00}, A_{01}$ 等从
`Pmat` 中提取，该矩阵是 `KSP` 用于构建预条件器的矩阵，
而不是从 `Amat`（即 $A$ 本身）中提取。然而，如上所述，在 {any}`sec_combining_pcs` 中，可以通过调用使用 `Amat` 而不是 `Pmat`
`PCSetUseAmat(pc)` 或在命令行上使用 `-pc_use_amat`。
或者，你可以让 `PCFIELDSPLIT` 提取对角块
$A_{00}, A_{11}$ 等从 `Amat` 中提取，通过调用
`PCFieldSplitSetDiagUseAmat(pc,PETSC_TRUE)` 或提供命令行
参数 `-pc_fieldsplit_diag_use_amat`。类似地，
`PCFieldSplitSetOffDiagUseAmat(pc,{PETSC_TRUE`）或
`-pc_fieldsplit_off_diag_use_amat` 将导致非对角块
$A_{01},A_{10}$ 等从 `Amat` 中提取出来。

仅对于二乘二块，还有另一类基于舒尔补的求解器。舒尔补分解的逆为

$$
\left[
\left( \begin{array}{cc}
I   & 0 \\
A_{10}A_{00}^{-1} & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00}  & 0 \\
0 & S \\
\end{array} \right)
\left( \begin{array}{cc}
I   & A_{00}^{-1} A_{01} \\
0 & I \\
\end{array} \right)
\right]^{-1} =
$$

$$
\left( \begin{array}{cc}
I   & A_{00}^{-1} A_{01} \\
0 & I \\
\end{array} \right)^{-1}
\left( \begin{array}{cc}
A_{00}^{-1}  & 0 \\
0 & S^{-1} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
A_{10}A_{00}^{-1} & I \\
\end{array} \right)^{-1} =
$$

$$
\left( \begin{array}{cc}
I   & -A_{00}^{-1} A_{01} \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00}^{-1}  & 0 \\
0 & S^{-1} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
-A_{10}A_{00}^{-1} & I \\
\end{array} \right) =
$$

$$
\left( \begin{array}{cc}
A_{00}^{-1}   & 0 \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
I   & -A_{01} \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00} & 0 \\
0 & S^{-1} \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
-A_{10} & I \\
\end{array} \right)
\left( \begin{array}{cc}
A_{00}^{-1}   & 0 \\
0 & I \\
\end{array} \right).
$$

预条件器通过 `-pc_fieldsplit_type` `schur` 访问，并实现为

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
0 & I \\
\end{array} \right)
\left( \begin{array}{cc}
I   & -A_{01} \\
0 & I \\
\end{array} \right)
$$

$$
\left( \begin{array}{cc}
I  & 0 \\
  0 & \text{ksp}(\hat{S},\hat{S}p) \\
\end{array} \right)
\left( \begin{array}{cc}
I   & 0 \\
  -A_{10} \text{ksp}(A_{00},Ap_{00}) & I \\
\end{array} \right).
$$

其中
$\hat{S} = A_{11} - A_{10} \text{ksp}(A_{00},Ap_{00}) A_{01}$ 是
近似舒尔补。

通过丢弃一些项，可以得到舒尔补预条件器的几种变体；这些可以通过
`-pc_fieldsplit_schur_fact_type (diag|lower|upper|full)` 或
函数 `PCFieldSplitSetSchurFactType()`。注意 `diag` 形式使用预条件器

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
  0 & -\text{ksp}(\hat{S},\hat{S}p) \\
\end{array} \right).
$$

这样做是为了确保预条件器对于一类常见问题，即具有正定
$A_{00}$：对于这些，舒尔补是负定的。

舒尔补预条件器的有效性取决于是否有良好的预条件器 $\hat Sp$ 用于舒尔补矩阵。通常，您负责提供
$\hat Sp$ 通过
`PCFieldSplitSetSchurPre(pc,PC_FIELDSPLIT_SCHUR_PRE_USER,Sp)`.
如果没有良好的针对特定问题的 $\hat Sp$，您可以使用一些内置选项。

在命令行上使用 `-pc_fieldsplit_schur_precondition user` 会激活以编程方式提供的矩阵，如上所述。

使用 `-pc_fieldsplit_schur_precondition a11`（默认）
$\hat Sp = A_{11}$ 用于构建预条件器，用于
$\hat S$.

否则，`-pc_fieldsplit_schur_precondition self` 将设置
$\hat Sp = \hat S$ 并使用舒尔补矩阵本身来
构建预条件器。

最后一种方法的问题在于 $\hat S$ 以未组装、无矩阵形式使用，并且许多预条件器（例如 ILU）无法由这样的矩阵构建。相反，您可以*组装* $\hat S$ 的近似，通过求逆 $A_{00}$，但只是近似地求逆，以尽可能确保 $\hat Sp$ 的稀疏性。具体来说，使用
`-pc_fieldsplit_schur_precondition selfp` 将组装
$\hat Sp = A_{11} - A_{10} \text{inv}(A_{00}) A_{01}$.

默认情况下，$\text{inv}(A_{00})$ 是对角线的逆，针对
$A_{00}$，但使用
`-fieldsplit_1_mat_schur_complement_ainv_type lump` 将集中
$A_{00}$ 首先。使用
`-fieldsplit_1_mat_schur_complement_ainv_type blockdiag` 将使用
$A_{00}$ 的块对角线的逆。选项
`-mat_schur_complement_ainv_type` 适用于任何矩阵，属于
`MatSchurComplement` 类型，并且这里它与前缀一起使用
第二个分裂中线性方程组的 `-fieldsplit_1`。

最后，您可以将 `PCLSC` 预条件器用于舒尔补，配合 `-pc_fieldsplit_type schur -fieldsplit_1_pc_type lsc`。这使用算子作为 $\hat{S}$ 的预条件器

$$
\text{ksp}(A_{10} A_{01},A_{10} A_{01}) A_{10} A_{00} A_{01} \text{ksp}(A_{10} A_{01},A_{10} A_{01})
$$

当然，这为舒尔补的每次应用引入了两个额外的内部求解。这个内部的选项前缀
`KSP` 是 `-fieldsplit_1_lsc_`。而不是构造矩阵
$A_{10} A_{01}$，用户可以自己提供矩阵。这是
通过将矩阵/矩阵附加到他们提供的 $Sp$ 矩阵来完成，使用

```
PetscObjectCompose((PetscObject)Sp,"LSC_L",(PetscObject)L);
PetscObjectCompose((PetscObject)Sp,"LSC_Lp",(PetscObject)Lp);
```

(sec_singular)=

## 求解奇异系统

有时需要求解奇异线性方程组。在这种情况下，系统矩阵具有非平凡零空间。例如，具有诺伊曼边界条件的拉普拉斯算子的离散化具有常数函数的零空间。PETSc 有工具帮助求解这些系统。这种方法仅保证对左预条件有效（参见 `KSPSetPCSide()`）；例如在某些情况下使用 `KSPFGMRES` 可能无效。

首先，必须知道零空间是什么，并使用标准正交基将其存储在一个 PETSc Vec 数组中。常数函数可以单独处理，因为它们是非常常见的情况。创建一个
`MatNullSpace` 对象，使用命令

```
MatNullSpaceCreate(MPI_Comm,PetscBool hasconstants,PetscInt dim,Vec *basis,MatNullSpace *nsp);
```

这里，`dim` 是 `basis` 中的向量数，`hasconstants` 指示零空间是否包含常数函数。如果零空间包含常数函数，您无需将其包含在您提供的 `basis` 向量中，也无需包含在计数 `dim` 中。

然后通过调用告知您正在使用的 `KSP` 对象零空间是什么

```
MatSetNullSpace(Mat Amat,MatNullSpace nsp);
```

`Amat` 应该是与……一起使用的*第一个*矩阵参数
`KSPSetOperators()`、`SNESSetJacobian()` 或 `TSSetIJacobian()`。
PETSc 求解器现在将在求解过程中处理零空间。

如果线性方程组的右端项不在 `Amat` 的值域中，即它不正交于 `Amat` 转置的零空间，则 Krylov 迭代的残差范数将不会收敛到零；当解收敛到线性方程组的最小二乘解时，它将收敛到一个非零值。如果需要，可以在调用之前将 `MatNullSpaceRemove()` 连同 `Amat` 转置的零空间应用于右端项
`KSPSolve()`。然后残差范数将收敛到零。

如果选择直接求解器（或不完全分解），它仍可能检测到零主元。您可以使用附加选项运行，或
`-pc_factor_shift_type NONZERO`
`-pc_factor_shift_amount dampingfactor` 来防止零主元。
`dampingfactor` 的一个好选择是 1.e-10。

如果矩阵是非对称的，并且您希望求解转置线性方程组，则必须使用 `MatSetTransposeNullSpace()` 提供转置矩阵的零空间。

(sec_externalsol)=

## 使用外部线性求解器

PETSc 与若干外部线性求解器接口（另见 {any}`acknowledgements`）。要使用这些求解器，可以：

1. 使用附加选项运行 `configure`
   `--download-packagename` e.g. `--download-superlu_dist`
   `--download-parmetis`（SuperLU_DIST 需要 ParMETIS）或
   `--download-mumps` `--download-scalapack`（MUMPS 需要
   ScaLAPACK）。
2. 构建 PETSc 库。
3. 使用运行时选项：`-ksp_type preonly`（或等价地 `-ksp_type none`）`-pc_type type`
   `-pc_factor_mat_solver_type packagename`。例如：
   `-pc_factor_mat_solver_type packagename`。例如：
   `-ksp_type preonly -pc_type lu`
   `-pc_factor_mat_solver_type superlu_dist`.

```{list-table} 外部求解器选项
:name: tab-externaloptions
:header-rows: 1

* - MatType
  - PCType
  - MatSolverType
  - 软件包
* - `seqaij`
  - `lu`
  - `MATSOLVERESSL`
  - `essl`
* - `seqaij`
  - `lu`
  - `MATSOLVERLUSOL`
  - `lusol`
* - `seqaij`
  - `lu`
  - `MATSOLVERMATLAB`
  - `matlab`
* - `aij`
  - `lu`
  - `MATSOLVERMUMPS`
  - `mumps`
* - `aij`
  - `cholesky`
  - \-
  - \-
* - `sbaij`
  - `cholesky`
  - \-
  - \-
* - `seqaij`
  - `lu`
  - `MATSOLVERSUPERLU`
  - `superlu`
* - `aij`
  - `lu`
  - `MATSOLVERSUPERLU_DIST`
  - `superlu_dist`
* - `seqaij`
  - `lu`
  - `MATSOLVERUMFPACK`
  - `umfpack`
* - `seqaij`
  - `cholesky`
  - `MATSOLVERCHOLMOD`
  - `cholmod`
* - `seqaij`
  - `lu`
  - `MATSOLVERKLU`
  - `klu`
* - `dense`
  - `lu`
  - `MATSOLVERELEMENTAL`
  - `elemental`
* - `dense`
  - `cholesky`
  - \-
  - \-
* - `seqaij`
  - `lu`
  - `MATSOLVERMKL_PARDISO`
  - `mkl_pardiso`
* - `aij`
  - `lu`
  - `MATSOLVERMKL_CPARDISO`
  - `mkl_cpardiso`
* - `aij`
  - `lu`
  - `MATSOLVERPASTIX`
  - `pastix`
* - `aij`
  - `cholesky`
  - `MATSOLVERBAS`
  - `bas`
* - `aijcusparse`
  - `lu`
  - `MATSOLVERCUSPARSE`
  - `cusparse`
* - `aijcusparse`
  - `cholesky`
  - \-
  - \-
* - `aij`
  - `lu`, `cholesky`
  - `MATSOLVERPETSC`
  - `petsc`
* - `baij`
  - \-
  - \-
  - \-
* - `aijcrl`
  - \-
  - \-
  - \-
* - `aijperm`
  - \-
  - \-
  - \-
* - `seqdense`
  - \-
  - \-
  - \-
* - `aij`
  - \-
  - \-
  - \-
* - `baij`
  - \-
  - \-
  - \-
* - `aijcrl`
  - \-
  - \-
  - \-
* - `aijperm`
  - \-
  - \-
  - \-
* - `seqdense`
  - \-
  - \-
  - \-
```

通过运行时指定 `-help`，可以找到每个外部软件的默认和可用输入选项。

作为使用运行时标志来采用这些外部软件包的替代方案，某些软件包提供了过程调用。例如，以下过程调用等价于运行时选项
`-ksp_type preonly`（或等价地 `-ksp_type none`）`-pc_type lu`
`-pc_factor_mat_solver_type mumps` `-mat_mumps_icntl_7 3`:

```
KSPSetType(ksp, KSPPREONLY); // (or equivalently KSPSetType(ksp, KSPNONE))
KSPGetPC(ksp, &pc);
PCSetType(pc, PCLU);
PCFactorSetMatSolverType(pc, MATSOLVERMUMPS);
PCFactorSetUpMatSolverType(pc);
PCFactorGetMatrix(pc, &F);
icntl=7; ival = 3;
MatMumpsSetIcntl(F, icntl, ival);
```

也可以通过先调用 `MatCreate()`，再调用 `MatSetType()` 并从 {any}`tab-externaloptions` 中指定所需矩阵类型，来创建具有相应能力的矩阵。这些矩阵类型继承其 PETSc 父矩阵的能力：
`MATSEQAIJ`、`MATMPIAIJ` 等。因此，预分配例程
`MatSeqAIJSetPreallocation()`、`MatMPIAIJSetPreallocation()` 等。
以及基类的任何其他类型特定例程都受到支持。还可以原地调用 `MatConvert()`，在不执行昂贵的数据复制的情况下，将矩阵转换为其基类以及从基类转换回来。
`MatConvert()` 不能用于已经
分解的矩阵。

在 {any}`tab-externaloptions` 中，基类 `aij` 指的是：当使用单进程通信器构造时继承基于 `MATSEQAIJ`，否则基于 `MATMPIAIJ`。对于 `baij` 和 `sbaij` 也是如此。对于打算根据 `mpiexec` 命令既可作为单进程运行也可作为多进程运行的代码，建议对这两组预分配例程都针对这些通信器变形类型进行调用。对不正确类型的调用将被直接忽略，不会造成任何损害或消息。

(sec_multishift)=

## 求解多个移位线性方程组

在某些应用中，需要求解一系列线性方程组，其中右端项不变而矩阵通过移位发生变化。更一般地，假设有一个离散化 PDE，其刚度矩阵为 $K$、质量矩阵为 $M$，待求解的线性方程组为

$$
(K + \sigma_i M) x_i = b, \qquad i=1,\dots,n_s,
$$ (eq_shiftedsys)

其中我们有 $n_s$ 个移位 $\sigma_i$。如果未提供 $M$，则回退到移位矩阵 $K + \sigma_i I$ 的情形。

PETSc 针对这种情况提供了一个特定的 `KSP` 求解器 `KSPEKSM`，它会同时求解 {eq}`eq_shiftedsys` 中的所有线性方程组，并利用以下性质：
（扩展的）Krylov子空间是移位不变的。用户界面组织成一种
方式，使得既可以选择 `KSPEKSM`，也可以选择其他 `KSP` 求解器。在数学上，我们创建一个单一的线性方程组，它包含 {eq}`eq_shiftedsys` 中的所有线性方程组

$$
\left( \begin{array}{cccc}
K + \sigma_1 M   & & & \\
& K + \sigma_2 M & & \\
& & \ddots & \\
& & & K + \sigma_{n_s} M \\
\end{array} \right)
\left( \begin{array}{c}
x_1 \\ x_2 \\ \vdots \\ x_{n_s}
\end{array} \right)
=
\left( \begin{array}{c}
b \\ b \\ \vdots \\ b
\end{array} \right).
$$ (eq_shiftedsyssingle)

第一步是调用 `MatCreateNestFromMultipleShifts()` 和 `MatCreateVecNestFromMultipleShifts()`，分别将 {eq}`eq_shiftedsyssingle` 的系数矩阵和右端项构建为 `MATNEST` 和 `VECNEST`。然后可以像往常一样将这些对象传递给 `KSP`，并且只有
`KSPEKSM` 会利用该结构，比标准求解器更高效地计算解。

当 PETSc 使用实标量构建时，移位 $\sigma_i$ 必须为实数或成复共轭对出现。在这种情况下，两个移位矩阵可以用实数值以等价的 $2\times 2$ 块形式一起表示

$$
\left( \begin{array}{cc}
K + \sigma_i^R M & -\sigma_i^I M \\
\sigma_i^I M & K + \sigma_i^R M
\end{array} \right)
\left( \begin{array}{c}
x_i^R \\ x_i^I
\end{array} \right)
=
\left( \begin{array}{c}
b \\ 0
\end{array} \right),
$$ (eq_complexpair)

其中 $R$ 和 $I$ 上标分别表示实部和虚部。因此，该对复移位的解为 $x_i^R \pm x_i^I\mathrm{i}$，而实部和虚部则在 $x$ 的两个连续子向量中返回。

(sec_pcmpi)=

## 从非 MPI 程序使用 PETSc 的 MPI 并行线性求解器

使用 PETSc 的 MPI 线性求解器服务器，当应用程序代码（包括矩阵生成）在单个 MPI 进程上运行（带或不带 OpenMP）时，可以使用多个 MPI 进程来求解一个线性方程组。应用程序代码必须使用 MPI 构建，并且必须
在程序的最开始调用 `PetscInitialize()`，并以 `PetscFinalize()` 结束。该
应用程序代码可以利用 OpenMP。代码可以创建多个矩阵和 `KSP` 对象并调用 `KSPSolve()`；类似地，代码可以利用 `SNES` 非线性求解器、`TS` ODE 积分器，以及 `Tao` 优化算法（这些算法使用 `KSP`）。

然后必须使用启动 MPI 程序的标准方法并附加 PETSc 选项 `-mpi_linear_solver_server` 来启动该程序。线性求解按通常方式通过选项数据库控制（使用你可能已通过 `KSPSetOptionsPrefix()` 提供的任何选项前缀，例如 `-ksp_type cg -ksp_monitor -pc_type bjacobi -ksp_view`。求解器选项不能通过函数接口设置，例如 `KSPSetType()` 等。

选项 `-mpi_linear_solver_server_view` 将在程序完成时打印 MPI 线性求解器服务器求解的所有系统的摘要。默认情况下，线性求解器服务器只会将其认为适合为并行求解获得加速的程度对线性求解进行并行化；例如，如果矩阵有 1,000 行和列，则默认不会对求解进行并行化。可以使用选项 `-mpi_linear_solver_server_minimum_count_per_rank 5000` 使线性求解器服务器在并行求解中允许每个 MPI 进程少至 5,000 个未知数。

有关求解器的更多详细信息，请参见`PCMPI`、`PCMPIServerBegin()`和`PCMPIServerEnd()`。

当MPI线性求解器服务器出现任何问题时，如需帮助，请参见`PCMPIServerBegin()`。

阿姆达尔定律清楚地表明，仅将数值代码的一部分并行化只能有限地改善计算时间；因此，理解计算中哪些阶段必须并行化（通过MPI、OpenMP或某种其他模型）以确保性能得到有效提升至关重要。关键阶段之一很可能是矩阵元素的生成；在OpenMP代码中使用`MatSetPreallocationCOO()`和`MatSetValuesCOO()`可以并行化矩阵的生成。

请参见{any}`sec_pcmpi_study`，了解在特定PETSc应用中使用`PCMPI`的研究。

```{rubric} 脚注
```

[^id3]: 有关使用代数多重网格的信息，请参见 {any}`sec_amg`。

[^id4]: 这似乎是一种奇怪的实现方式，因为它涉及“额外”乘以 $-A_{11}$。这样实现的原因是，该方法适用于任意数量且可能重叠的块。

```{rubric} 参考文献
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```
