(ch_ksp)=

# KSP：线性方程组求解器

`KSP`是PETSc的核心对象，可统一、高效地调用该软件包中的各类线性方程组求解器，包括并行和串行求解器、直接和迭代求解器。`KSP`用于求解如下形式的方程组

$$
A x = b,
$$ (eq_axeqb)

其中，$A$表示线性算子的矩阵表示，$b$为右端向量，$x$为解向量。`KSP`用同一套调用流程求解线性方程组，无论采用直接法还是迭代法。用户还可以在运行时选择具体的求解方法及其相关选项。

`KSP`也可用于求解最小二乘问题，例如使用`KSPLSQR`。有关线性回归的工具，参见`PETSCREGRESSORLINEAR`。

Krylov子空间方法与预条件器相结合，是现代数值程序迭代求解线性方程组的常用基础。许多教科书（例如{cite}`fgn`、{cite}`vandervorst2003`和{cite}`saad2003`）介绍了这类方法的理论。{any}`sec_ksp`介绍的`KSP`软件包提供多种常用的Krylov子空间迭代方法；{any}`sec_pc`介绍的`PC`模块则包含多种预条件器。

(sec_usingksp)=

## 使用 KSP

要使用`KSP`求解线性方程组，首先需要调用以下命令创建求解器上下文：

```
KSPCreate(MPI_Comm comm,KSP *ksp);
```

其中，`comm`是MPI通信器，`ksp`是新创建的求解器上下文。使用`KSP`求解线性方程组前，必须调用以下例程设置与该方程组关联的矩阵：

```
KSPSetOperators(KSP ksp,Mat Amat,Mat Pmat);
```

参数`Amat`表示定义线性方程组的矩阵；它是一个符号占位符，可代表任意类型的矩阵或算子。`KSP`也支持无矩阵方法。关于无矩阵方法的更多信息，参见{any}`sec_matrixfree`中的`MatCreateShell()`例程。通常，用于构造预条件器的矩阵`Pmat`与定义线性方程组的矩阵`Amat`相同；但有时二者不同。例如，构造预条件器所用的矩阵可能由低阶方法生成，而定义线性方程组的矩阵则由高阶方法生成。

调用以下单个例程，即可使用`KSP`的许多强大功能：

```
KSPSetFromOptions(KSP ksp);
```

此例程接受`-help`选项，以及下文介绍的`KSP`和`PC`选项。要解线性方程组，可使用以下命令设置右端项向量和解向量：

```
KSPSolve(KSP ksp,Vec b,Vec x);
```

其中，`b`和`x`分别表示右端项向量和解向量。例程返回后，可通过以下方式获取迭代过程停止时的迭代次数：

```
KSPGetIterationNumber(KSP ksp, PetscInt *its);
```

注意，该迭代次数并不表示方法已收敛；迭代过程也可能是达到最大迭代次数后停止，或因发散而停止。

{any}`sec_convergencetests`对收敛性测试作了进一步说明。同一个`KSP`上下文可以用于多次线性求解。不再需要该上下文时，应使用以下命令将其销毁：

```
KSPDestroy(KSP *ksp);
```

上述步骤足以满足一般的`KSP`使用需求。如果需要定制某些预条件器（例如参见{any}`sec_bjacobi`），或使用PETSc的性能分析工具记录性能数据（参见{any}`ch_profiling`），则还需执行一个额外步骤。此时，用户可以选择显式调用：

```
KSPSetUp(KSP ksp);
```

在调用`KSPSolve()`之前，执行线性求解器所需的设置操作。显式调用此例程后，可以单独分析设置阶段的计算开销，例如ILU预条件器的不完全分解。

`KSP`默认使用重启GMRES求解器`KSPGMRES`：单进程时采用ILU(0)预条件，多进程时采用块Jacobi预条件（每个进程对应一个块，每个块使用ILU(0)求解）。此外，`KSP`还提供多种求解器和选项。若要在代码中直接设置预条件器或Krylov子空间选项，应用程序可以通过以下例程获取`PC`和`KSP`上下文：

```
KSPGetPC(KSP ksp,PC *pc);
```

然后，应用程序可直接调用任何 `PC` 或 `KSP` 例程，修改相应的默认选项。

要使用直接求解器求解线性方程组（PETSc 支持对串行矩阵使用直接求解器；此外，还有若干外部求解器可通过 PETSc 接口使用，参见 {any}`sec_externalsol`），可设置选项 `-ksp_type preonly`（或等价的 `-ksp_type none`），并设置 `-pc_type lu` 或 `-pc_type cholesky`（见下文）。

默认情况下，直接求解器不会原位进行分解。这样可避免线性求解后矩阵意外被破坏。下文介绍的例程 `PCFactorSetUseInPlace()` 可使分解在原位进行。

## 连续求解线性方程组

如果要用相同的方法求解多个规模相同的线性方程组，有多种选择。如果这些方程组使用相同的矩阵（即矩阵数据结构相同，且矩阵元素完全一致）构造预条件器，只是右端向量不同，那么只需多次调用 `KSPSolve()`。预条件器的设置操作（例如 ILU 分解）只会在第一次调用 `KSPSolve()` 时执行，后续求解时*不会*重复执行。

如果连续求解的线性方程组使用的矩阵元素不同（即传递给 `KSPSetOperators()` 的 `Mat` 对象中的矩阵元素已更改），仍只需调用 `KSPSolve()`；此时预条件器会自动重新计算。若要复用先前计算的预条件器，可设置选项 `-ksp_reuse_preconditioner true`，或调用 `KSPSetReusePreconditioner()`。对于许多问题，如果矩阵元素只有少量变化，复用旧预条件器可能更高效。

关于矩阵通过平移而变化时连续求解线性方程组的情况，另请参见 {any}`sec_multishift`。

如果要将 `KSP` 用于规模不同的矩阵和向量，必须先调用 `KSPReset()`，再用新矩阵调用 `KSPSetOperators()`。

(sec_ksp)=

## Krylov 方法

Krylov 子空间方法提供了多种选项，下文将介绍其中许多选项。首先，调用以下命令设置要使用的 Krylov 子空间方法：

```
KSPSetType(KSP ksp,KSPType method);
```

类型可以是 `KSPRICHARDSON`、`KSPCHEBYSHEV`、`KSPCG`、`KSPGMRES`、`KSPTCQMR`、`KSPBCGS`、`KSPCGS`、`KSPTFQMR`、`KSPCR`、`KSPLSQR`、`KSPBICG`、`KSPPREONLY`（或等价的 `KSPNONE`）等；更多类型见 {any}`tab-kspdefaults` 或 `KSPType` 手册页。也可以通过选项数据库设置 `KSP` 方法：指定 `-ksp_type`，并在其后给出 `richardson`、`chebyshev`、`cg`、`gmres`、`tcqmr`、`bcgs`、`cgs`、`tfqmr`、`cr`、`lsqr`、`bicg`、`preonly`（或等价的 `none`）等选项。更多选项见 {any}`tab-kspdefaults` 或 `KSPType` 手册页。每种方法还提供了特定选项。例如，Richardson、Chebyshev 和 GMRES 方法都有各自的选项：

```
KSPRichardsonSetScale(KSP ksp,PetscReal scale);
KSPChebyshevSetEigenvalues(KSP ksp,PetscReal emax,PetscReal emin);
KSPGMRESSetRestart(KSP ksp,PetscInt max_steps);
```

默认参数为 `scale=1.0`、`emax=0.01`、`emin=100.0` 和 `max_steps=30`。也可以通过选项 `-ksp_gmres_restart n` 和 `-ksp_richardson_scale factor` 设置 GMRES 的重启步数和 Richardson 方法的阻尼因子。

GMRES 默认使用未修正的（经典）Gram–Schmidt 方法对 Krylov 向量进行正交化。可以通过以下调用显式设置：

```
KSPOrthogonalizationSet(KSP ksp, KSPOrthogonalizationClassicalGramSchmidt);
```

也可以使用选项数据库命令 `-ksp_orthogonalization cgs`。默认情况下，不会使用迭代改进来提高正交化的稳定性。可以通过以下选项更改这一设置：

```
KSPOrthogonalizationSetCGSRefinementType(KSP ksp, KSPOrthogonalizationCGSRefinementType type)
```

或通过选项数据库使用

```
-ksp_orthogonalization_cgs_refinement_type (refine_never|refine_ifneeded|refine_always)
```

`KSPOrthogonalizationCGSRefinementType()` 可取以下值：
`KSP_ORTHOGONALIZATION_CGS_REFINE_NEVER`、`KSP_ORTHOGONALIZATION_CGS_REFINE_IFNEEDED` 和 `KSP_ORTHOGONALIZATION_CGS_REFINE_ALWAYS`。

也可以使用修正 Gram–Schmidt 正交化例程 `KSPOrthogonalizationModifiedGramSchmidt()`，或通过命令行选项 `-ksp_orthogonalization mgs` 启用该方法。

对于复数情形下的共轭梯度法，矩阵为 Hermitian 对称或普通对称时，所用算法略有不同。默认假设矩阵为 Hermitian 对称。若要指定矩阵为普通对称，可使用以下命令：

```
KSPCGSetType(ksp,KSP_CG_SYMMETRIC);
```

注意，此选项并非对所有矩阵都有效。

某些 `KSP` 类型不支持预条件。例如，CGLS 算法不使用预条件器；选择 `KSPCGLS` 时，为该 `KSP` 对象设置的任何预条件器都会被忽略。

默认情况下，`KSP` 假设初始猜测为零，并会在调用 `KSPSolve()` 时将传入的解向量初值置零。若要使用非零初始猜测，用户*必须*调用

```
KSPSetInitialGuessNonzero(KSP ksp,PetscBool flg);
```

(sec_ksppc)=

### KSP 中的预条件

对于特定线性方程组，Krylov 投影方法的收敛速度很大程度上取决于系统的谱。因此，通常通过预条件改变系统的谱，以加快迭代方法的收敛。可以通过以下方式对系统 {eq}`eq_axeqb` 应用预条件：

$$
(M_L^{-1} A M_R^{-1}) \, (M_R x) = M_L^{-1} b,
$$ (eq_prec)

其中 $M_L$ 和 $M_R$ 表示预条件矩阵（或用于构造预条件器的矩阵）。若在 {eq}`eq_prec` 中令 $M_L = I$，则得到右预条件形式；此时，{eq}`eq_axeqb` 的残差

$$
r \equiv b - Ax = b - A M_R^{-1} \, M_R x,
$$

而左预条件（$M_R = I$）和对称预条件会改变残差，变为

$$
r_L \equiv M_L^{-1} b - M_L^{-1} A x = M_L^{-1} r.
$$

默认情况下，大多数 KSP 实现使用左预条件。不过，有些实现通常采用其他预条件方式。例如，`KSPQCG` 默认使用对称预条件，`KSPFGMRES` 默认使用右预条件。对于某些方法，可通过选项数据库命令 `-ksp_pc_side right` 或调用例程启用右预条件：

```
KSPSetPCSide(ksp,PC_RIGHT);
```

如果某个方法当前不支持右预条件，尝试对其使用右预条件时会报出类似以下错误：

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
* - 共轭梯度法 {cite}`hs:52`
  - `KSPCG`
  - `cg`
* - 流水线共轭梯度法 {cite}`ghyselsvanroose2014`
  - `KSPPIPECG`
  - `pipecg`
* - 流水线共轭梯度法（Gropp）
  - `KSPGROPPCG`
  - `groppcg`
* - 带残差替换的流水线共轭梯度法
  - `KSPPIPECGRR`
  - `pipecgrr`
* - 正规方程的共轭梯度法
  - `KSPCGNE`
  - `cgne`
* - 灵活共轭梯度法 {cite}`flexiblecg`
  - `KSPFCG`
  - `fcg`
* - 流水线灵活共轭梯度法 {cite}`sananschneppmay2016`
  - `KSPPIPEFCG`
  - `pipefcg`
* - 最小二乘共轭梯度法
  - `KSPCGLS`
  - `cgls`
* - 带约束的共轭梯度法（1）
  - `KSPNASH`
  - `nash`
* - 带约束的共轭梯度法（2）
  - `KSPSTCG`
  - `stcg`
* - 带约束的共轭梯度法（3）
  - `KSPGLTR`
  - `gltr`
* - 带约束的共轭梯度法（4）
  - `KSPQCG`
  - `qcg`
* - 双共轭梯度法
  - `KSPBICG`
  - `bicg`
* - BiCGSTAB {cite}`v:92`
  - `KSPBCGS`
  - `bcgs`
* - 改进的 BiCGSTAB
  - `KSPIBCGS`
  - `ibcgs`
* - QMRCGSTAB {cite}`chan1994qmrcgs`
  - `KSPQMRCGS`
  - `qmrcgs`
* - 灵活 BiCGSTAB
  - `KSPFBCGS`
  - `fbcgs`
* - 灵活 BiCGSTAB（变体）
  - `KSPFBCGSR`
  - `fbcgsr`
* - 增强型 BiCGSTAB(L)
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
* - 消去型广义最小残差法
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
* - 用于多移位系统的扩展 Krylov 子空间法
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
* - 无转置拟最小残差法（1）{cite}`f:93`
  - `KSPTFQMR`
  - `tfqmr`
* - 无转置拟最小残差法（2）
  - `KSPTCQMR`
  - `tcqmr`
* - 最小二乘法
  - `KSPLSQR`
  - `lsqr`
* - 对称 LQ 法 {cite}`paige.saunders:solution`
  - `KSPSYMMLQ`
  - `symmlq`
* - TSIRM
  - `KSPTSIRM`
  - `tsirm`
* - Python Shell
  - `KSPPYTHON`
  - `python`
* - 不使用 `KSP` 方法的 Shell
  - `KSPNONE`
  - `none`
```

注意：双共轭梯度法需要同时应用矩阵及其转置，以及预条件器及其转置。目前并非所有矩阵和预条件器都支持这些操作，因此并非总能使用 `KSPBICG`。

注意：PETSc 将 FETI-DP（有限元撕裂与对偶-原始互联）方法实现为一种 `KSP` 方法，因为该方法将原问题改写为带拉格朗日乘子的约束最小化问题。该方法仅支持 `MATIS` 矩阵类型，也支持鞍点问题。详情请参见 `KSPFETIDP` 手册页。

(sec_convergencetests)=

### 收敛测试

默认的收敛测试 `KSPConvergedDefault()` 根据 `KSPType` 和通过 `KSPSetNormType` 设置的 `KSPNormType`，采用预条件残差 $B(b - A x)$ 或未预条件残差 $b - Ax$ 的 $l_2$ 范数。对于 `KSPCG` 和 `KSPGMRES`，默认采用预条件残差的范数。所有左预条件 `KSP` 方法默认都使用预条件残差进行收敛测试。对于共轭梯度、Richardson 和 Chebyshev 方法，可以通过选项数据库命令 `-ksp_norm_type unpreconditioned` 或调用以下例程来使用真实残差：

```
KSPSetNormType(ksp, KSP_NORM_UNPRECONDITIONED);
```

`KSPCG` 还支持使用由定义线性方程组的对称正定矩阵所诱导的自然范数。可通过选项数据库命令 `-ksp_norm_type natural` 或调用以下例程启用：

```
KSPSetNormType(ksp, KSP_NORM_NATURAL);
```

收敛或发散由三个参数控制：相对收敛容差`rtol`、绝对收敛容差`atol`和发散阈值`dtol`。在第$k$次迭代中，若满足以下条件，则判定为收敛：

$$
\| r_k \|_2 < {\rm max} ( \text{rtol} \| b \|_2, \text{atol}),
$$

其中$r_k = b - A x_k$。若满足以下条件，则判定为发散：

$$
\| r_k \|_2 > \text{dtol} \| b \|_2.
$$

这些参数以及最大允许迭代次数可通过以下例程设置：

```
KSPSetTolerances(KSP ksp,PetscReal rtol,PetscReal atol,PetscReal dtol,PetscInt maxits);
```

用户可以将`PETSC_CURRENT`指定为相应参数，以保留其当前值。默认值为`rtol=1e-5`、`atol=1e-50`、`dtol=1e5`和`maxits=1e4`。使用`PETSC_DETERMINE`可将参数重置为设置对象类型时的初始值。这些参数也可以通过选项数据库中的`-ksp_rtol rtol`、`-ksp_atol atol`、`-ksp_divtol dtol`和`-ksp_max_it maxit`命令设置。

除了提供简单的收敛测试接口，`KSP`还允许应用程序员自定义收敛测试例程。用户可通过以下命令指定自定义例程：

```
KSPSetConvergenceTest(KSP ksp, PetscErrorCode (*test)(KSP ksp, PetscInt it, PetscReal rnorm, KSPConvergedReason *reason, PetscCtx ctx), PetscCtx ctx, PetscErrorCode (*destroy)(PetscCtxRt ctx));
```

最后一个例程参数`ctx`是可选上下文，用于存放用户自定义收敛测试例程`test`所需的私有数据。`test`的其他参数包括迭代次数`it`和残差范数`rnorm`。收敛测试例程应将`reason`设为正数表示收敛、0表示尚未收敛、负数表示未能收敛。可能取值的完整列表见`KSPConvergedReason`手册页。调用`KSPSolve()`后，可使用`KSPGetConvergedReason()`查看收敛或发散的原因。

(sec_kspmonitor)=

### 收敛监控

默认情况下，Krylov 求解器`KSPSolve()`静默运行，不显示迭代信息。若要在每次迭代时显示残差范数，可在选项数据库中指定`-ksp_monitor`。若要在图形窗口中显示残差范数（需在 X Windows 环境下运行），可使用`-ksp_monitor draw::draw_lg`。应用程序员也可以通过以下命令提供自定义监控例程：

```
KSPMonitorSet(KSP ksp, PetscErrorCode (*mon)(KSP ksp, PetscInt it, PetscReal rnorm, PetscCtx ctx), PetscCtx ctx, (PetscCtxDestroyFn *)mondestroy);
```

最后一个参数`ctx`是可选的上下文，用于向用户定义的监控例程`mon`传递私有数据。`mon`的其他参数分别是迭代次数（`it`）和残差范数（`rnorm`），详见上文{any}`sec_convergencetests`。用户自定义监控器时，一个实用的例程是`PetscObjectGetComm((PetscObject)ksp,MPI_Comm *comm)`；它将`KSP`上下文所用的MPI通信器返回到`comm`中。有关在PETSc中使用MPI通信器的更多讨论，请参见{any}`sec_writing`。

PETSc提供了许多监控例程，包括：

```
KSPMonitorResidual(KSP, PetscInt, PetscReal, PetscCtx);
KSPMonitorSingularValue(KSP, PetscInt, PetscReal, PetscCtx);
KSPMonitorTrueResidual(KSP, PetscInt, PetscReal, PetscCtx);
```

默认监控器只在每次迭代时输出残差范数的估计值。`KSPMonitorSingularValue()`仅适用于共轭梯度法或GMRES。它通过Lanczos或Arnoldi算法估算预条件算子的极端奇异值，并在每次迭代时输出估计值。

`KSPMonitorTrueResidual()`会在每次迭代时根据公式$r = b - Ax$实际计算并输出真实残差，因此速度较慢，只适合用于测试或研究收敛性，不适合用于计时。可通过命令行选项`-ksp_monitor`、`-ksp_monitor_singular_value`和`-ksp_monitor_true_residual`启用相应的`KSPSolve()`监控器。

要启用默认图形监控器，请使用命令`-ksp_monitor draw::draw_lg`。

运行时可通过选项`-ksp_monitor_cancel`取消KSP中内置的监控例程。

### 理解算子的谱

Krylov子空间方法的收敛性在很大程度上取决于预条件算子的谱（特征值）。为此，PETSc提供了通过Arnoldi或Lanczos迭代近似计算特征值的例程。在线性求解之前，首先必须调用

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

特征值也可以通过选项数据库命令`-ksp_view_eigenvalues draw`和`-ksp_view_eigenvalues_explicit draw`计算并以图形方式显示；也可以通过`-ksp_view_eigenvalues`和`-ksp_view_eigenvalues_explicit`将其以ASCII文本形式输出到屏幕。

(sec_flexibleksp)=

### 灵活Krylov方法

标准Krylov方法要求预条件器是线性算子。因此，标准`KSP`方法不能以`KSP`作为预条件器；而在Block-Jacobi方法`PCBJACOBI`中，这种做法很常见。灵活Krylov方法允许预条件器是非线性的，但会增加少量内存开销。例如，这类方法可以与`PCKSP`预条件器配合使用。灵活的`KSP`方法在{any}`tab-kspdefaults`中标有“Flexible”。

可以使用 `KSPMonitorDynamicTolerance()` 控制内部 `KSP` 求解器在 `PCKSP`、`PCBJACOBI` 和 `PCDEFLATION` 中使用的容差。

除了支持`PCKSP`，灵活方法还支持`KSPFlexibleSetModifyPC()`，用户可通过它提供一个回调函数，在每次Krylov迭代时修改预条件器。回调函数的调用形式如下：

```
PetscErrorCode f(KSP ksp, PetscInt total_its, PetscInt its_since_restart, PetscReal res_norm, PetscCtx ctx);
```

(sec_pipelineksp)=

### 流水线 Krylov 方法

标准 Krylov 方法在每次迭代中都会因计算内积或范数而执行一次或多次全局归约。这些归约必须等待所有 MPI 进程收到结果后才能继续。MPI 进程数量较多时（具体数量取决于机器，可能超过 10,000），这种同步会非常耗时，显著拖慢计算。流水线 Krylov 方法将归约操作与本地计算（通常是矩阵-向量乘法和预条件器应用）重叠，从而有效地“隐藏”归约所耗费的时间。此外，通过重新安排计算，这些方法还可以减少全局同步次数；例如，可以将两次或更多次 `MPI_Allreduce()` 调用合并为一次。流水线 `KSP` 方法在 {any}`tab-kspdefaults` 中标有“Pipeline”标签。

为使归约操作能够异步推进，可能需要对 MPI 进行特殊配置；这对流水线方法的性能很重要。详情请参见 {any}`doc_faq_pipelined`。

### 其他 KSP 选项

要从 `KSP` 上下文获取解向量和右端项，可使用：

```
KSPGetSolution(KSP ksp,Vec *x);
KSPGetRhs(KSP ksp,Vec *rhs);
```

迭代过程中，解可能尚未计算出来，也可能存储在其他位置。要在迭代过程中访问近似解，可使用以下命令：

```
KSPBuildSolution(KSP ksp,Vec w,Vec *v);
```

解向量通过 `v` 返回。用户可以选择提供向量 `w`，用作存储解向量的位置；如果 `w` 为 `NULL`，则使用 PETSc 在 `KSP` 上下文中分配的空间。不要销毁该向量。对于某些 `KSP` 方法（例如 GMRES），构造解的开销较大；而对于许多其他方法，构造解甚至不需要复制向量。

访问残差的方式类似，可使用以下命令：

```
KSPBuildResidual(KSP ksp,Vec t,Vec w,Vec *v);
```

同样，对于 GMRES 和某些其他方法，构造残差的开销较大。

(sec_pc)=

## 预条件器

如{any}`sec_ksppc`所述，Krylov子空间方法通常与预条件器配合使用。要选择预条件方法，可以在选项数据库中指定`-pc_type type`，也可以调用以下命令：

```
PCSetType(PC pc,PCType method);
```

{any}`tab-pcdefaults`汇总了PETSc支持的基本预条件方法。完整列表请参见`PCType`手册页。

`PCSHELL`允许用户提供自定义预条件器，并将其实现封装在应用程序中。

`PCLU`实际上是一个直接求解器，通过LU分解求解线性方程组。将它归为预条件器，是为了让PETSc的直接求解器和迭代线性求解器使用一致的接口。

PETSc提供多种区域分解方法（预条件器），包括`PCASM`、`PCGASM`、`PCBDDC`和`PCHPDDM`；还提供多种多重网格求解器（预条件器），包括`PCMG`、`PCGAMG`、`PCHYPRE`、`PCML`和`PCAIR`。下文将进一步介绍。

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
* - SOR（及SSOR）
  - `PCSOR`
  - `sor`
* - Eisenstat技巧SOR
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
* - 约束平衡区域分解
  - `PCBDDC`
  - `bddc`
* - 线性求解器
  - `PCKSP`
  - `ksp`
* - 预条件器组合
  - `PCCOMPOSITE`
  - `composite`
* - LU
  - `PCLU`
  - `lu`
* - Cholesky
  - `PCCHOLESKY`
  - `cholesky`
* - 不进行预条件
  - `PCNONE`
  - `none`
* - 用户自定义`PC`的外壳
  - `PCSHELL`
  - `shell`
```

每种预条件器都可以配置一组选项，可通过相应的例程或选项数据库命令进行设置。这些例程和命令的名称分别采用`PCTYPEOPTION`和`-pc_TYPE_OPTION value`的形式，其中`TYPE`是对象类型名（例如`JACOBI`），`OPTION`是该类型下的选项名。完整选项列表请参阅`PCType`手册页；下面仅介绍其中几项。

(sec_ilu_icc)=

### ILU和ICC预条件器

ILU预条件器的部分选项如下：

```
PCFactorSetLevels(PC pc,PetscInt levels);
PCFactorSetReuseOrdering(PC pc,PetscBool flag);
PCFactorSetDropTolerance(PC pc,PetscReal dt,PetscReal dtcol,PetscInt dtcount);
PCFactorSetReuseFill(PC pc,PetscBool flag);
PCFactorSetUseInPlace(PC pc,PetscBool flg);
PCFactorSetAllowDiagonalFill(PC pc,PetscBool flg);
```

请注意，所有基于矩阵分解的预条件器都共享一组通用选项，这些选项以`PCFactorXXX()`表示。使用同一个`KSP`上下文重复求解线性方程组时，可以重用首次求解过程中计算的一些信息。特别是，`PCFactorSetReuseOrdering()`会在后续分解中重用首次分解时计算出的排序（例如，通过`-pc_factor_mat_ordering_type` `order`设置的排序）。
`PCFactorSetUseInPlace()`通常与`PCASM`或
`PCBJACOBI`搭配使用，尤其是在采用零填充时。它利用矩阵所占的空间存储不完全分解，从而节省内存并减少数据复制。请注意，原位分解只能采用自然排序，且不能用于丢弃容差分解。可通过以下数据库选项设置这些选项：

- `-pc_factor_levels levels`
- `-pc_factor_reuse_ordering`
- `-pc_factor_reuse_fill`
- `-pc_factor_in_place`
- `-pc_factor_nonzeros_along_diagonal`
- `-pc_factor_diagonal_fill`

有关为分解过程中预计产生的填充预分配内存的信息，请参见{any}`sec_symbolfactor`。这种调优可以减少动态内存分配带来的显著开销，从而大幅提升性能。

PETSc支持对若干种顺序矩阵类型进行不完全分解预条件，例如`MATSEQAIJ`、`MATSEQBAIJ`和`MATSEQSBAIJ`。

### SOR和SSOR预条件器

PETSc仅提供顺序 SOR 预条件器；它只能用于顺序矩阵，或在采用块 Jacobi 或 ASM 预条件时作为子块预条件器使用（见下文）。

`PCSOR` 的选项如下：

```
PCSORSetOmega(PC pc,PetscReal omega);
PCSORSetIterations(PC pc,PetscInt its,PetscInt lits);
PCSORSetSymmetric(PC pc,MatSORType type);
```

第一个命令设置逐次超松弛（或逐次欠松弛）的松弛因子。第二个命令设置内部迭代次数 `its` 和局部迭代次数 `lits`。其中，`lits` 表示每个进程在从其他进程更新幽灵点之前执行的平滑扫描次数。这些迭代用于 Krylov 子空间方法的各个步骤之间。SOR 扫描总次数为 `its*lits`。第三个命令设置 SOR 扫描类型。参数 `type` 可取 `SOR_FORWARD_SWEEP`、`SOR_BACKWARD_SWEEP` 或 `SOR_SYMMETRIC_SWEEP`，默认值为 `SOR_FORWARD_SWEEP`。将类型设为 `SOR_SYMMETRIC_SWEEP` 即得到 SSOR 方法。此外，各进程也可以在本地独立执行相应的 SOR 变体，类型为 `SOR_LOCAL_FORWARD_SWEEP`、`SOR_LOCAL_BACKWARD_SWEEP` 或 `SOR_LOCAL_SYMMETRIC_SWEEP`。还可以通过以下选项设置这些参数：`-pc_sor_omega omega`、`-pc_sor_its its`、`-pc_sor_lits lits`、`-pc_sor_backward`、`-pc_sor_symmetric`、`-pc_sor_local_forward`、`-pc_sor_local_backward` 和 `-pc_sor_local_symmetric`。

SSOR 预条件还可以采用 Eisenstat 技巧 {cite}`eisenstat81`，即使用 `PCEISENSTAT` 方法（`-pc_type` `eisenstat`）。该方法对线性方程组同时采用左、右预条件，所需浮点运算约为传统 SSOR 的一半。选项 `-pc_eisenstat_no_diagonal_scaling`（或例程 `PCEisenstatSetNoDiagonalScaling()`）可在使用 Eisenstat SSOR 时关闭对角缩放；选项 `-pc_eisenstat_omega omega`（或例程 `PCEisenstatSetOmega(PC pc,PetscReal omega)`）则设置 SSOR 松弛系数 `omega`，具体含义见上文。

(sec_factorization)=

### LU分解

LU预条件器提供若干选项。首先，可以使用以下命令：

```
PCFactorSetUseInPlace(PC pc,PetscBool flg);
```

该命令使分解原地执行，因此会破坏原始矩阵。对应的选项数据库选项为
`-pc_factor_in_place`。另一个预条件器选项用于选择方程排序，可通过命令
`-pc_factor_mat_ordering_type ordering`指定。可用的排序方式如下：

- `MATORDERINGNATURAL` - 自然排序
- `MATORDERINGND` - 嵌套剖分
- `MATORDERING1WD` - 单向剖分
- `MATORDERINGRCM` - 逆 Cuthill–McKee 排序
- `MATORDERINGQMD` - 商最小度排序

也可以通过选项数据库设置这些排序方式：使用选项
`-pc_factor_mat_ordering_type`，并将其值设为`natural`、`nd`、`1wd`、`rcm`或`qmd`之一。此外，另请参阅{any}`sec_matfactor`中介绍的`MatGetOrdering()`。

PETSc提供的稀疏LU分解不进行数值稳定性所需的主元选取（因为这些分解旨在保持矩阵的非零结构），因此有时即使矩阵非奇异，LU分解也会因出现零主元而失败。选项
`-pc_factor_nonzeros_along_diagonal tol`会预先调整列排序，使对角线上较小的元素移出对角线位置，通常有助于避免零主元。`tol`是用于判断元素是否为零的可选容差，默认值为`1.e-10`。

此外，{any}`sec_symbolfactor`介绍了如何为分解过程中预计产生的填充预分配内存。调整这类设置可以显著提升性能，因为它能避免动态分配内存所带来的大量开销。

(sec_bjacobi)=

### 块Jacobi和重叠加性Schwarz预条件器

PETSc中的块Jacobi和重叠加性Schwarz（区域分解）方法支持并行；块Gauss–Seidel方法则仅提供单进程版本。默认情况下，PETSc会在每个块上采用ILU(0)分解（即每个子块上的默认求解器为`PCType=PCILU`，且`KSPType=KSPPREONLY`，或等价的`KSPType=KSPNONE`）。用户可以通过选项`-sub_ksp_type`和`-sub_pc_type`指定其他线性求解器。事实上，在选项名称前加上前缀`-sub_`，即可将所有`KSP`和`PC`选项应用于子问题。这些选项数据库命令会为全局问题中的*所有*块设置相应选项。此外，以下例程可以提取每个本地块对应的`KSP`上下文：

```
PCBJacobiGetSubKSP(PC pc,PetscInt *n_local,PetscInt *first_local,KSP **subksp);
PCASMGetSubKSP(PC pc,PetscInt *n_local,PetscInt *first_local,KSP **subksp);
```

这两个例程提取每个局部块的`KSP`上下文。参数
`n_local`表示调用进程上的块数，
`first_local`表示该进程上第一个块的全局编号。各进程的块依次编号，从0到$b_g-1$，其中$b_g$为全局块数。
局部块的`KSP`上下文数组由`subksp`给出。借助这一机制，用户可以为
不同的块设置不同的求解器。为建立相应的数据结构，用户
*必须*先显式调用`KSPSetUp()`，再调用
`PCBJacobiGetSubKSP()`或`PCASMGetSubKSP()`。有关详情，
参见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex7.c.html">KSP Tutorial ex7</a>
或
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex8.c.html">KSP Tutorial ex8</a>。

块Jacobi、块Gauss-Seidel和加性Schwarz预条件器都允许用户指定问题划分成多少个块。可通过选项数据库命令`-pc_bjacobi_blocks` `n`和`-pc_bgs_blocks` `n`设置块数；在程序中，可调用以下相应例程：

```
PCBJacobiSetTotalBlocks(PC pc,PetscInt blocks,PetscInt *size);
PCASMSetTotalSubdomains(PC pc,PetscInt n,IS *is,IS *islocal);
PCASMSetType(PC pc,PCASMType type);
```

可选参数`size`是一个数组，用于指定每个块的大小。目前，对于某些并行矩阵格式，每个进程仅支持一个块。不过，`MATMPIAIJ`和
`MATMPIBAIJ`格式支持使用一般块，但块不能由多个进程共享。`is`参数包含用于定义子域的索引集。

`PCASMType`的取值包括`PC_ASM_NONE`、
`PC_ASM_RESTRICT`、`PC_ASM_INTERPOLATE`、`PC_ASM_BASIC`和`PC_ASM_WEIGHTED`，也可通过选项数据库中的`-pc_asm_type (none|restrict|interpolate|basic|weighted)`设置。

`PC_ASM_NONE`（或`-pc_asm_type none`）在限制和插值过程中都忽略进程外的值。`PC_ASM_RESTRICT`（或
`-pc_asm_type restrict`）使用完整的限制算子，但在插值过程中忽略进程外的值。类似地，
`PC_ASM_INTERPOLATE`（或`-pc_asm_type interpolate`）采用受限的限制过程和完整的插值过程；而
`PC_ASM_BASIC`（或`-pc_asm_type basic`）对应标准加性Schwarz方法，使用完整的限制算子和插值算子。限制或插值过程受限的ASM类型由Xiao-Chuan Cai和Marcus Sarkis提出{cite}`cs99`。`PC_ASM_RESTRICT`是PETSc的默认类型，因为它能显著减少通信；对于许多问题，与标准加性Schwarz方法相比，它还可能以更少的迭代次数收敛。

类型`PC_ASM_WEIGHTED`（或`-pc_asm_type weighted`）与`PC_ASM_BASIC`一样，使用完整的限制和插值算子，但会用提供的对角权重$D_i$缩放每个局部校正：

```
PCASMWeightedSetScaling(PC pc, PetscInt n, Vec scaling[]);
```

因此，若$R_i$是到子域$i$的限制算子，则预条件器应用$\sum_i R_i^T D_i A_i^{-1} R_i$。这将`PC_ASM_RESTRICT`中的布尔归属权重推广为任意单位分解；用户需确保$\sum_i R_i^T D_i R_i = I$。每个重叠子域需提供一个顺序`Vec`，其元素顺序与`PCASMGetLocalSubdomains()`返回的对应索引集中的局部顺序一致。因此，调用`PCASMWeightedSetScaling()`前必须先调用`PCSetUp()`。使用`MatCreateVecs()`根据`PCASMGetLocalSubmatrices()`返回的对应子矩阵创建各个`Vec`，以确保其大小和`VecType`符合局部求解器的要求。权重可通过`PCASMWeightedGetScaling()`获取；其他`PCASMType`不会使用这些权重。也可以在设置之前注册`PCASMWeightedSetComputeScaling()`，通过回调填充PETSc创建的缩放向量。

用户也可以使用以下命令，分别为每个进程设置块数和块大小：

```
PCBJacobiSetLocalBlocks(PC pc,PetscInt blocks,PetscInt *size);
PCASMSetLocalSubdomains(PC pc,PetscInt N,IS *is,IS *islocal);
```

对于ASM预条件器，可以使用以下命令设置构造子域时采用的重叠量：

```
PCASMSetOverlap(PC pc,PetscInt overlap);
```

重叠量默认为1。如果不希望在通过`PCASMSetTotalSubdomains()`或`PCASMSetLocalSubdomains()`设置的重叠之外再增加重叠，则必须将`overlap`设为0。特别是，如果应用程序代码没有显式设置子域，PETSc会在内部计算所有重叠；此时将`overlap`设为0，得到的ASM变体等价于块Jacobi预条件器。注意，使用`PCASMSetTotalSubdomains()`或`PCASMSetLocalSubdomains()`定义初始索引集`is`时，可以指定*任意*重叠量；`PCASMSetOverlap()`仅用于在需要时让PETSc进一步扩展重叠。

`PCGASM`是`PCASM`的推广，允许用户指定跨多个MPI进程的子域。这对小子域导致收敛性较差的问题可能有帮助。为了有效求解这些多进程子问题，必须使用足够强的子求解器，例如`PCLU`；可采用`SuperLU_DIST`等并行直接求解器，也可以选择在子域上使用多重网格求解器。

`PCGASM`的接口与`PCASM`类似。`PCGASMType`可取`PC_GASM_BASIC`、`PC_GASM_INTERPOLATE`、`PC_GASM_RESTRICT`或`PC_GASM_NONE`。这些选项的含义与`PCASM`中的相同，也可以通过选项数据库中的`-pc_gasm_type (basic|interpolate|restrict|none)`设置。

与`PCASM`不同，`PCGASM`允许用户定义跨多个MPI进程的子域。最简单的做法是调用`PCGASMSetTotalSubdomains(PC pc,PetscInt N)`，并将子域总数`N`设为小于MPI通信器大小`size`的值。此时，`PCGASM`会将`size/N`个连续的单进程子域合并为一个多进程子域。单进程子域包含用于计算预条件器的`PCGASM`矩阵中由本进程拥有的行所对应的自由度；这正是`PCASM`和`PCGASM`默认使用的子域。

每个多进程子域对应的子问题都定义在一个子通信器上，该子通信器包含合并形成该子域的`PCGASM`进程。一般而言，如果被合并进程对应的单进程子问题之间联系不够紧密，这种方式得到的子问题可能不理想。未来将通过分层划分器解决这一问题：先生成连接紧密的粗粒度子域，再将其细分为单进程子域。

目前，用户可以调用`PCGASMSetSubdomains(PC,IS[],IS[])`提供自己的多进程子域。列表中的每个`IS`对象都定义一个子域，并位于该`IS`对象所属的子通信器上；该子域可以是内部子域（不含重叠）或外部子域（含重叠）。辅助子例程`PCGASMCreateSubdomains2D()`与`PCASM`中的相应例程类似，但能够构造多进程子域，供`PCGASMSetSubdomains()`使用。另一种创建多进程子域的方法是使用底层的`DM`对象，前提是该对象能够通过`DMCreateDomainDecomposition()`生成此类分解。通常，`PCGASMSetSubdomains()`指定的分解优先；但如果调用`PCGASMSetUseDMSubdomains()`，则`PCGASM`会优先采用由`DM`生成的分解。

目前，`PCGASMSetOverlap()`不支持增加多进程子域的重叠；该功能仅适用于完全位于单个MPI进程内的子域，与`PCASM`中的情况相同。

有关上述`PCGASM`用法的示例，请参见<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex62.c.html">KSP Tutorial ex62</a>。其中，`runex62_superlu_dist`展示了如何在合并后的多进程子域上使用`SuperLU_DIST`作为子域求解器；`runex62_2D_*`示例则展示了`PCGASMCreateSubdomains2D()`的用法。

(sec_amg)=

### 代数多重网格（AMG）预条件器

PETSc 提供原生代数多重网格预条件器 `PCGAMG`（*gamg*），并提供四种外部 AMG 软件包的接口：*hypre*、*ML*、*AMGx*（仅适用于 CUDA 平台）和 *PFLARE*。这些软件包可在配置阶段下载（例如使用 `--download-hypre`），并通过相应的命令行选项启用（例如 `-pc_type hypre`）。

*Hypre* 的集成方式相对整体化：PETSc 会先将矩阵转换为 hypre 矩阵，再调用 *hypre* 求解整个问题。*ML* 的集成则更加模块化：PETSc 只调用 *ML* 生成粗网格空间（即延拓算子的列），这是 AMG 方法的核心；随后，PETSc 使用 Galerkin 方法构造粗网格算子，并据此创建 `PCMG`。*PFLARE* 提供 `PCAIR`，这是一种面向非对称系统、采用近似理想限制（AIR）的基于降阶的 AMG；还提供 `PCPFLAREINV`，用于通过多项式方法（GMRES/Neumann）或稀疏方法构造近似逆。

`PCGAMG` 从设计之初就采用模块化架构，便于添加新组件。它还会创建 `PCMG` 多重网格预条件器，使用户能够使用通用的多重网格参数（参见 {any}`sec_mg`）。PETSc 完整支持（平滑）聚合 AMG，也允许加入其他方法：例如，使用 `-pc_type gamg -pc_gamg_type agg`，或调用 `PCSetType(pc,PCGAMG)` 和 `PCGAMGSetType(pc, PCGAMGAGG)`。经典 AMG（`-pc_gamg_type classical`）和二维混合几何 AMG（`-pc_gamg_type geo`）是展示如何扩展的参考实现，但不受支持。2.5D AMG 方法 DofColumns {cite}`isaacstadlerghattas2015` 支持沿第三维挤出的二维粗化。

`PCGAMG` 要求使用 `MATAIJ` 矩阵，不支持 `MATBAIJ` 矩阵。将 `MATBAIJ` 改为 `MATAIJ` 时，只需更改矩阵构造函数，或在命令行中设置 `-mat_type`，无需改动其他代码。例如，`MatSetValuesBlocked` 也可用于 `MATAIJ` 矩阵。

**PCGAMGAGG**的重要参数

- 控制粗网格的生成

  > - `-pc_gamg_aggressive_coarsening n` 在最细的 `n` 层上进行激进粗化，以构造较粗的网格。默认情况下，仅在最细层上进行。参见 `PCGAMGAGGSetNSmooths()`。增大此值可缩短预条件器的构造和求解时间，但可能导致收敛变慢。
  > - `-pc_gamg_low_memory_threshold_filter (true|false)` 在网格粗化前过滤较小的矩阵项。参见 `PCGAMGSetLowMemoryFilter()`。
  > - `-pc_gamg_threshold tol` 使用 `-pc_gamg_low_memory_threshold_filter` 时，丢弃小值所用的阈值；该值必须小于 1。负值表示连值为 0.0 的位置也予以保留。参见 `PCGAMGSetThreshold()`。
  > - `-pc_gamg_threshold_scale scale` 使用 `-pc_gamg_low_memory_threshold_filter` 时，设置一个取值范围为 [0,1] 的比例因子，应用于每个较粗层。参见 `PCGAMGSetThresholdScale()`。
  > - `-pc_gamg_mat_coarsen_type (mis|hem|misk)` 设置矩阵图粗化算法。参见 `MatCoarsenSetType()`。
  > - `-pc_gamg_mat_coarsen_max_it it` 设置 HEM 算法的最大迭代次数。参见 `MatCoarsenSetMaximumIterations()`。
  > - `-pc_gamg_aggressive_mis_k k` 设置 MIS 粗化所用的距离 `k`（`k>2` 时为“激进”粗化）。参见 `PCGAMGMISkSetAggressive()`。增大此值可缩短预条件器的构造和求解时间，但可能导致收敛变慢。此选项与上一选项共同决定网格粗化的激进程度。
  > - `-pc_gamg_mis_k_minimum_degree_ordering (true|false)` 在用于粗化的贪心 MIS 算法中采用最小度排序。参见 `PCGAMGMISkSetMinDegreeOrdering()`。

- 控制 `PCGAMGAGG` 的延拓算子生成。

  > - `-pc_gamg_agg_nsmooths n` 构造延拓算子时使用的平滑步数。对于对称问题，通常使用一步或多步平滑效果较好；对于某些强非对称问题，使用0步可能效果更好。参见 `PCGAMGSetNSmooths()`。
  > - `-pc_gamg_prolongator_filter thr` 从（可选平滑的）延拓算子中滤除小条目，同时保留近零空间。将细节点与粗节点相连的条目构成小型稠密块；若某个块的 Frobenius 范数小于该细节点所在行中最大此类块范数的 `thr` 倍，则丢弃该块，随后校正每一行以维持约束 $P B_c = B$。值为0时禁用过滤（默认值）。典型值为0.01至0.1。此选项可以降低算子复杂度并缩短求解时间，而对收敛性的影响很小。对于未实现 `MatEliminateZeros()` 的矩阵类型，被丢弃的条目会置零，但仍保留在稀疏结构中，因此无法实现复杂度降低。参见 `PCGAMGSetProlongatorFilter()`。
  > - `-pc_gamg_prolongator_filter_scale scale` 在每个更粗层上将延拓算子的过滤阈值乘以 `scale`。第 $l$ 层的阈值为 `thr` 乘以 `scale` 的 $l$ 次幂，其中 $l=0$ 表示最细层。`scale` 小于1时，较粗层上的过滤会更宽松；这些层上的延拓算子更稠密。`scale` 不允许大于1。默认值为1。参见 `PCGAMGSetProlongatorFilterScale()`。

- 控制各层的并行度

  > - `-pc_gamg_process_eq_limit n` 设置粗化时每个进程允许的最小方程数；否则，较粗网格会使用更少的 MPI 进程。该值越大，较粗层问题使用的 MPI 进程越少，从而减少通信，并可能缩短求解时间。参见 `PCGAMGSetProcEqLim()`。
  >
  > - `-pc_gamg_rank_reduction_factors rn,rn-1,...,r1` 设置粗网格上的 MPI 进程缩减计划。参见 `PCGAMGSetRankReductionFactors()`。此选项会覆盖 `-pc_gamg_process_eq_limit` 所导致的进程缩减。
  >
  > - `-pc_gamg_repartition (true|false)` 在每个生成的较粗网格上运行分区器，而不使用由细网格继承的默认分区。参见 `PCGAMGSetRepartition()`。此选项会增加预条件器的设置时间，但可缩短求解器每次迭代所需的时间。
  >
  > - `-pc_gamg_parallel_coarse_grid_solver (true|false)` 根据 `-pc_gamg_coarse_eq_limit` 的值，允许并行执行粗网格求解。参见 `PCGAMGSetParallelCoarseGridSolve()`。如果粗网格问题较大，此选项可以缩短求解时间。
  >
  >   - `-pc_gamg_coarse_eq_limit n` 设置粗化时最粗层每个进程允许的最小方程数；否则，使用的 MPI 进程会更少。该值越大，粗网格问题使用的 MPI 进程越少。参见 `PCGAMGSetCoarseEqLim()`。

- 控制平滑器

  > - `-pc_mg_levels n` 设置使用的最大层数。
  > - `-mg_levels_ksp_type type` 如果不使用 `KSPCHEBYSHEV` 或 `KSPRICHARDSON`，整个多重网格求解所用的 Krylov 方法必须是柔性方法，例如 `KSPFGMRES`。通常，Krylov 方法越强，收敛越快，但每次迭代的开销也越大。参见 `KSPSetType()`。
  > - `-mg_levels_ksp_max_it maxit` 设置每层平滑器的迭代次数。通常，迭代次数越多，收敛越快，但每次多重网格迭代的开销也越大。参见 `PCMGSetNumberSmooth()`。
  > - `-mg_levels_ksp_xxx` 设置各层平滑器中 `KSP` 的选项。
  > - `-mg_levels_pc_type type` 设置各层使用的平滑器。参见 `PCSetType()`。通常，预条件器越强，收敛越快，但每次迭代的开销也越大。
  > - `-mg_levels_pc_xxx` 设置各层平滑器中 `PC` 的选项。
  > - `-mg_coarse_ksp_type type` 设置最粗层使用的求解器 `KSPType`。
  > - `-mg_coarse_pc_type type` 设置最粗层使用的求解器 `PCType`。
  > - `-pc_gamg_asm_use_agg (true|false)` 将 `PCASM` 用作各层的平滑器，并将粗化过程生成的聚集体作为子域。此选项会自动将各层平滑器设为 `PCASM`。
  > - `-mg_levels_pc_asm_overlap n` 与 `-pc_gamg_asm_use_agg` 配合使用非零重叠。参见 `PCASMSetOverlap()`。

- 控制多重网格算法

  > - `-pc_mg_type (additive|multiplicative|full|kaskade)` 设置多重网格类型。通常，乘性多重网格最快。
  > - `-pc_mg_cycle_type (v|w)` 在 `-pc_mg_type multiplicative` 时使用 V 循环或 W 循环。

`PCGAMG` 支持未平滑聚集（`-pc_gamg_agg_nsmooths 0`）和平滑聚集（`-pc_gamg_agg_nsmooths 1` 或 `PCGAMGSetNSmooths(pc,1)`）。对于对称正定系统，推荐使用平滑聚集（SA），{cite}`vanek1996algebraic`，{cite}`vanek2001convergence`。未平滑聚集适用于非对称问题，也可用于最高特征值估计存在困难的问题。如果使用平滑聚集时收敛较差，可以尝试未平滑聚集。

**特征值估计：** 对 SA 所用的 KSP 特征值估计器，可通过 `-pc_gamg_esteig_ksp_max_it` 和 `-pc_gamg_esteig_ksp_type` 设置参数。例如，对于对称正定问题，CG 通常比 GMRES（KSP 的默认类型）更快地收敛到最高特征值。可通过 `-pc_gamg_esteig_ksp_type cg` 指定使用 CG。`-pc_gamg_esteig_ksp_max_it` 的默认值为 10；我们发现，在默认安全因子 1.1 下，这个设置通常足够稳妥。与 Chebyshev KSP 求解器（平滑器）类似，也可以通过 `-pc_gamg_eigenvalues emin,emax` 指定实特征值的范围。GAMG 默认将 MG 平滑器设为 Chebyshev。默认情况下，如果 Chebyshev 平滑器使用 Jacobi 预条件，且 GAMG 已有特征值估计，便会使用该估计。可通过 `-pc_gamg_use_sa_esteig  (true|false)` 覆盖此行为。

AMG 方法需要知道每个顶点的自由度数；默认值为 1，即标量问题。对于弹性等向量问题，应通过 `-mat_block_size bs` 或 `MatSetBlockSize(mat,bs)` 正确设置矩阵的块大小。方程必须按“顶点主序”排列（例如，$x_1,y_1,z_1,x_2,y_2,...$）。

**近零空间：** 为获得最佳性能，平滑聚集需要显式表示算子的（近）零空间。可以通过 `MatSetNearNullSpace()` 提供一组正交归一的零空间向量。对于块大小所表示的每个变量，默认的零空间向量为全 1 向量（例如，平移刚体模态）。对于弹性问题，近零空间还需包含旋转刚体模态；可使用 `MatNullSpaceCreateRigidBody()` 创建零空间向量，再通过 `MatSetNearNullSpace()` 设置近零空间。

**粗网格数据模型：** GAMG 框架可以减少粗网格上的活动进程数，以降低通信成本，避免并行度不足时相对通信开销过高。大多数 AMG 求解器会在最粗网格上只保留一个活动进程；PETSc 的 MG 框架也支持由所有进程冗余地求解粗网格，从而有可能降低通信成本。不过，如果需要使用并行粗网格求解器，可以取消仅使用一个进程的限制。GAMG 将这一机制推广到其他粗网格，也会减少这些网格上的活动进程数。

GAMG 根据各层的规模，选择活动进程数，使每个活动进程上的方程数符合设定值；该值可通过 `-pc_gamg_process_eq_limit n` 设置。如果第 $i$ 层只需 $P_i < P$ 个进程，前 $P_i$ 个进程会承担该层的网格，其余进程在该层上不参与计算。可以（通常也建议）通过 `-pc_gamg_repartition true` 对粗网格重新分区；否则，GAMG 会选择一个整数进程缩减因子 $q$，将前 $q$ 个进程上的方程移至进程 0，依此类推。

如前所述，多重网格通常会持续粗化问题，直到规模足够小，可以用 LU 或 SVD 等精确求解器在相对较短的时间内求解。当某层上的方程数低于阈值时，GAMG 会停止粗化；该阈值由 `-pc_gamg_coarse_eq_limit 50` 设置。

**粗网格参数：** 可通过多个选项设置粗化算法和并行数据布局的参数。运行使用 `PCGAMG` 的程序并指定 `-help`，可查看 GAMG 参数及其简要说明。粗化速率对 AMG 性能至关重要：粗化过慢会使每次迭代的求解开销过大；粗化过快则会降低收敛率。`-pc_gamg_threshold -1` 和 `-pc_gamg_aggressive_coarsening N` 是控制粗化速率的主要参数。粗化采用贪心最大独立集（MIS）算法。将图平方可实现 MIS-2：在一个聚集体中，根顶点之间的距离会大于两条边；而在 MIS 中，根顶点之间的距离会大于一条边。阈值参数用于设置归一化阈值，据此从 MIS 图中移除边，从而减慢粗化。阈值为零时保留所有非零边；阈值为负时保留权重为零的边；阈值为正时则移除权重较小的边。常用的有限阈值在 $0.01 - 0.05$ 范围内。还有其他参数可用于调整粗网格上的权重。

并行 MIS 算法要求权重/矩阵对称。因此，如果图不对称，`PCGAMG` 会自动将其对称化。由于这会增加开销，用户应通过调用以下函数声明所提供矩阵的对称性：

```
MatSetOption(mat,MAT_SYMMETRIC,PETSC_TRUE (or PETSC_FALSE))
```

或

```
MatSetOption(mat,MAT_STRUCTURALLY_SYMMETRIC,PETSC_TRUE (or PETSC_FALSE)).
```

如果能够确定矩阵此后始终保持对称（例如，即使调用 `MatSetValues()` 修改矩阵后仍然如此），则还应调用

```
MatSetOption(mat,MAT_SYMMETRY_ETERNAL,PETSC_TRUE (or PETSC_FALSE))
```

或

```
MatSetOption(mat,MAT_STRUCTURAL_SYMMETRY_ETERNAL,PETSC_TRUE (or PETSC_FALSE)).
```

提供这些信息后，算法便可跳过不必要的计算。

**代数多重网格方法的故障排除：** 如果 `PCGAMG`、*ML*、*AMGx* 或 *hypre* 的性能不佳，首先可以尝试其他方法。通常，调整默认参数或改用另一种算法即可改善性能；即使未能解决问题，也有助于进一步排查。AMG 求解器性能不佳的原因有很多；要充分发挥多重网格方法的潜力，往往需要针对具体问题专门设计方法。以下只是一些可能导致性能下降、目前未必能通过 PETSc 参数解决的情况：非椭圆算子、旋度—旋度算子、高度拉伸的网格或强各向异性问题、材料系数在复杂几何区域内发生大幅跳变（AMG 特别适用于系数跳变问题，但并非总能有效处理）、高度不可压缩的弹性问题，以及各种不适定问题。对于 Grad-Div 和 Curl-Curl 算子，可以尝试辅助空间麦克斯韦求解器（AMS，`-pc_type hypre -pc_hypre_type ams`）或辅助空间散度求解器（ADS，`-pc_type hypre -pc_hypre_type ads`）。这些求解器需要提供底层网格的附加信息：AMS 需要离散梯度算子，可通过 `PCHYPRESetDiscreteGradient()` 指定；ADS 除离散梯度算子外，还需要离散旋度算子，可通过 `PCHYPRESetDiscreteCurl()` 指定。

**收敛缓慢怎么办？** AMG 方法对粗化率和粗化方法都很敏感。对于 GAMG，可使用 `-pc_gamg_threshold x` 或 `PCGAMGSetThreshold()` 调节粗化率；阈值越高，粗化率越低。阈值较高（如 $x=0.08$）时，预条件器的构造成本较高，但可能更有效；阈值较低（如 $x=0.0$）时，粗化更快、层级更少，求解成本也更低，但收敛性通常较差。

提高粗化率、降低粗网格成本（通常也会降低求解器的收敛率）的另一种方法是采用积极粗化。使用 `-pc_gamg_aggressive_coarsening N` 或 `PCGAMGSetAggressiveLevels(pc,N)`，可在最细的 $N$ 个层级对图进行积极粗化。默认值为 $N=1$。积极粗化有两种方式：1）默认方式是对图取平方，在 MIS 粗化算法中使用 $A^T A$；2）使用 MIS-2 粗化，而不是默认的 MIS-1。使用 `-pc_gamg_aggressive_square_graph false` 可改用 MIS-$k$ 粗化；使用 `-pc_gamg_aggressive_mis_k k` 可指定 MIS 的 $k$ 值，默认值为 $k=2$。

可以使用 `-info :pc` 运行程序，再筛选 `PCGAMG` 相关信息，以查看各层级的统计数据并判断粗化率是否合适。对于平滑聚合，通常希望每个维度上的粗化比例约为 3:1。粗化过慢会导致粗网格上每行的非零元数量过多；该数量会在统计信息中报告。在三维六面体网格上，每行非零元数量可能高达约 300（还需乘以每个顶点的自由度数）。统计信息还会报告网格复杂度，即所有层级的矩阵条目总数与最细层级矩阵条目数之比。网格复杂度应明显低于 2.0，最好约为 $1.3$ 或更低。如果收敛性较差，且构造 Galerkin 粗网格的时间远低于每次求解的时间，可以适当降低粗化率。
`-pc_gamg_threshold` 设为 $-1.0$ 是最简单、最稳健的选择；如果收敛率较差，建议先采用这一设置，直到找到问题根源。总之，收敛缓慢时，可以尝试降低粗化率（提高阈值）。

**关于 Chebyshev 平滑器的说明。** Chebyshev 方法适合作为多重网格平滑器，因为它可以针对谱的特定区间，而这正是平滑器所需要的。Chebyshev 方法的谱边界较容易计算，因为它依赖于对角预条件算子的最大特征值，而该特征值在概念上较易估计。不过，如果最大特征值估计不准确（尤其是估计值过低），求解可能失败，并提示预条件器不定。可以使用 `-info` 运行程序并筛选 `PCGAMG` 相关信息，或使用 `-ksp_view` 查看这些估计值。最大特征值通常在 1.5 到 3.0 之间。对于对称正定系统，CG 是更好的特征值估计方法，可通过 `-mg_levels_esteig_ksp_type cg` 指定。特征值估计不佳常会导致矩阵不定的提示。显式阻尼 Jacobi 或 Krylov 平滑器也可替代 Chebyshev；*hypre* 还提供其他平滑器。

**现在的求解效果如何？还能期望更好吗？** 如果每次迭代都能使残差约减少一个数量级，并且只需适量的点平滑步骤（例如 SOR 迭代 1–4 次），那么求解效率可能已经相当接近教科书中的多重网格效率。不过，还需要检查设置开销。运行时使用 `-log_view`，检查 Galerkin 粗网格构造（`MatPtAP()`）所花的时间是否远小于每次求解（`KSPSolve()`）所花的时间。如果 `MatPtAP()` 耗时过长，可以降低阈值、提高粗化率，并使用激进粗化（`-pc_gamg_aggressive_coarsening N`）；激进粗化可应用于最细的 N 层，并可选择对图求平方。反之，如果 `MatPtAP()` 耗时较短，但收敛速度不理想，可以降低粗化率。

PETSc 的 AMG 求解器采用框架设计，开发者可以方便地扩展其功能，例如加入新的 AMG 方法或矩阵三重积等 AMG 组件。欢迎有意参与贡献的开发者直接联系我们。

可以将代数多重网格用作独立求解器，但不推荐这样做，因为没有使用 Krylov 方法加速。要实现这一用法，可将 `KSPType` 设为 `KSPRICHARDSON`（或使用等价选项 `-ksp_type richardson`）。使用 `KSPPREONLY` 则不行，因为它只执行一次多重网格循环。

(sec_gamg_memory)=

#### 减少 PCGAMG 的内存使用量

`PCGAMG` 的内存峰值出现在 `PCSetUp()` 阶段，而不是求解阶段；其内存用量通常是细网格矩阵本身的数倍。在 GPU 上，这一点尤其重要，因为设备内存往往是瓶颈。内存不足通常会表现为 `MatProduct` 内部的分配失败，但错误信息不会指出算法中的哪个部分申请了内存。

**内存主要用在以下各处，按用量大致从高到低排列：**

> - *平方图。* 使用激进粗化时，`PCGAMG` 会在运行前构造 $G^T G$；这里的 $G$ 是最大独立集算法所用的强度图。平方图中每行的非零元数量约为原来的三到五倍，因此这个对象往往是整个求解过程中的内存峰值。$G$ 是标量图（每个节点对应一个顶点，而不是每个自由度对应一个顶点），所以平方图比对算子求平方得到的矩阵小得多。不过，对于 3D 问题，它仍可能是 PETSc 分配的最大矩阵。
> - *强度图及其阈值过滤副本。* 默认情况下，先构造未经筛选的图，再将阈值应用于该图的副本；因此，两个图会同时驻留在内存中。
> - *平滑延拓器。* 每次平滑都要通过 `MatMatMult()` 将算子与当前的 $P$ 相乘。因此在内存峰值处，旧的 $P$ 和新生成、非零元更多的 $P$ 会同时驻留在内存中。
> - *Galerkin 粗算子* $P^T A P$：包括粗算子本身（其规模可由 `-info :pc` 报告的算子复杂度概括），以及矩阵三重积所需的工作区。
> - *粗层上的各类对象*：包括填充最粗层直接求解器所需的内存、各层平滑器可能存储的因子，以及 `-pc_gamg_repartition` 所需的临时对象。

请注意，PETSc 在 GPU 上的日志统计只记录主机端的 `PetscMalloc()` 调用，不跟踪设备内存分配，因此 `-log_view_memory` 和 `-memory_view` 均不会报告设备内存用量。请使用 `nvidia-smi`、`rocm-smi` 或厂商提供的分析器，监测设备内存峰值。可用于估算的量包括每层的 `nnz/row (ave)` 和 `-info :pc` 报告的算子复杂度；设备端的算子、延拓器和图与其主机端副本大小相同。

**如何调整以节省内存。** 大致按节省内存的效果从大到小排列：

> - `-pc_gamg_aggressive_square_graph false` 使用 MIS-2 粗化，而不是对图求平方，从而完全移除占用峰值内存的图平方对象。这是单项设置中节省内存最多的选项。它的粗化速度更快，因此粗网格也更小，但收敛速度可能会有所下降。参见 `PCGAMGSetAggressiveSquareGraph()`。请注意，完全关闭激进粗化（设置 `-pc_gamg_aggressive_coarsening 0`）也会移除平方图，但粗化速度更慢，因而会增加层数和粗算子所占内存；MIS-2 通常是更好的折衷。
> - `-pc_gamg_prolongator_filter thr` 从平滑后的延拓器中丢弃弱耦合项，以缩小 $P$、Galerkin 乘积和各层粗算子。参见下文。
> - `-pc_gamg_low_memory_threshold_filter true` 在构造图时直接应用强度阈值，而不是复制图后再过滤，从而避免额外的图副本。参见 `PCGAMGSetLowMemoryFilter()`。
> - `-pc_gamg_threshold tol` 提高阈值会丢弃更多边，使图及其平方图更稀疏；但这会减慢粗化，增加层数和粗算子所占内存。两种效应彼此抵消，实际效果应通过测量确定。

**延拓算子过滤。** 平滑会使延拓算子变稠密，而新增的非零元会通过 Galerkin 乘积进一步增加粗算子的填充。因此，$P$ 中非零元的数量既决定形成 $P^T A P$ 的代价，也影响各层粗算子的大小。

`-pc_gamg_prolongator_filter thr` 会丢弃细节点与粗节点之间较弱的耦合块：如果某块的 Frobenius 范数小于该细节点所在行中最大块的 `thr` 倍，就会被丢弃。随后，程序会修正每一行，使 $P B_c = B$ 精确成立，从而保留近零空间（包括弹性问题中的旋转模态）。过滤默认关闭。

在三维弹性问题中，这种取舍往往很有效：阈值最高设为 0.05 时，迭代次数可以保持不变，同时细层 $P$ 的非零元约减少一半，Galerkin 乘积的计算时间约降至原来的三分之一。不过，实际效果取决于具体问题；阈值过大则会降低收敛性。可以先尝试 0.03，或从 0 开始逐步增大。

还需注意，并非所有矩阵类型都能因此降低复杂度：被丢弃的项会由 `MatEliminateZeros()` 置零并从稀疏模式中移除；若某种矩阵类型未实现此功能，零仍会保留在稀疏模式中。此时求解结果不变，但内存占用和 Galerkin 乘积的计算量不会减少。若跳过了零元消除，`-info :pc` 会报告这一情况。

#### 自适应插值

**插值**将函数从粗空间映射到细空间。我们希望插值对粗网格能够表示的函数足够准确，尤其是对粗网格上计算出的近似解。默认情况下，PETSc 通过将细网格的对偶基函数局部插值到粗基函数上来构造插值矩阵。自适应方法则可以调整插值矩阵的系数，使其准确重现粗、细网格函数对；这些函数对应于近似广义特征值问题的低频模态

$$
A x = \lambda M x
$$

其中，$A$ 是系统矩阵，$M$ 是平滑器。请注意，在缺陷校正多重网格中，从粗空间插值得到的解不必像细网格解那样精确；这与迭代精化中更新量可以采用较低精度的原因相同。不过，在 FAS 中，或在全多重网格各层的最后一次插值中，插值必须达到细网格解的精度，因为此时传递的是整个解，而不只是修正量。

**注入**应将细网格解准确地传递到粗网格。这里所说的准确，是指粗网格对偶函数分别作用于细网格解和注入后的粗网格解时，所得结果近似相同。对于结构化网格，这意味着只需在粗网格点上取细网格解的值。注入可能导致混叠。

**限制**用于将细网格残差传递到粗空间。通常采用平均（也就是插值算子的转置），以衰减细网格的贡献。因此，限制不像注入那样精确，但能避免高频模态发生混叠。

在多重网格循环中，插值算子 $P$ 的目标是在细空间中准确重现粗空间中的平滑函数，同时大致保持插值函数的能量。对于结构化网格上的拉普拉斯算子，低频函数容易确定：它们是傅里叶模态。但对于一般算子 $A$，粗模态会有所不同。我们希望插值算子能在细网格上准确表示这些模态，从而使粗网格求解为细网格问题提供良好的初始猜测。如何确保 $P$ 做到这一点？

首先需要明确，对某个函数进行准确插值究竟意味着什么。假设我们知道感兴趣的连续函数 $f$，并且只关心它在有限元离散空间中的表示。那么，$f$ 在粗网格上的表示为

$$
f^C = \sum_i f^C_i \phi^C_i,
$$

类似地，细网格形式为

$$
f^F = \sum_i f^F_i \phi^F_i.
$$

现在，我们希望将粗网格表示插值到细网格后得到的函数，在最小二乘意义下尽可能接近 $f$ 的细网格表示。因此，需要求解以下最小化问题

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

因此，离散优化问题可写为

$$
\min_{P_{ij}} \| f^F_i - \sum_j P_{ij} f^C_j \|_2
$$

我们将插值矩阵的每一行视为一个独立的优化问题。稀疏模式可以任意选取，也可以像构造稀疏近似逆预条件器时那样，通过自适应方法确定。对于有限元问题，我们已知基函数的支撑集，因此可以直接采用局部插值所对应的朴素稀疏模式。

这里需要指出，Brannick 等人提出的 BAMG 框架 {cite}`brandtbrannickkahllivshits2011` 不使用细、粗函数空间，而是采用细点与粗点的划分；本文不采用这种做法。PETSc 的通用例程应能同时处理这两种情况：输入包括检查集（细基函数系数或细空间中的点），以及近似集（支撑集中的粗基函数系数，或稀疏模式中的粗点）。

上述问题可以用 QR 分解轻松求解。不过，粗空间中有许多希望能够精确插值的平滑函数；仅凭单个 $f$，通常不足以充分约束 $P_{ij}$。因此，我们将在最小化问题中使用多个函数 $\{f_k\}$：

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

或者，

$$
\begin{aligned}
[W]_{kk}     &= w_k \\
[f^{F}_i]_k  &= f^{F,k}_i \\
[f^{C}]_{kj} &= f^{C,k}_j \\
[p_i]_j      &= P_{ij}
\end{aligned}
$$

由此可得标准最小二乘问题：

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

该问题可用 LAPACK 求解。

通常，当相邻多重网格层级 $l$ 和 $l+1$ 上的特征值相对变化较大时，我们会在层级 $l$ 上执行此优化，即

$$
\frac{|\lambda_l - \lambda_{l+1}|}{|\lambda_l|}.
$$

这表明，与该特征值对应的广义特征向量无法由 $P^l_{l+1}$ 充分表示，因此应重新计算插值算子。

```{raw} html
<hr>
```

(sec_bddc)=

### 基于约束的平衡区域分解（BDDC）

`PCBDDC` 实现了基于约束的平衡区域分解（BDDC），这是一种用于有限元问题的非重叠区域分解预条件器。PETSc 中的实现及其定制方法见 {cite}`zampini2016pcbddc`。默认方法包含两层：局部子域求解，以及由原始约束定义的全局粗问题。多层变体则递归地对粗问题应用 BDDC。

#### 矩阵表示与局部求解器

`PCBDDC` 要求预条件矩阵的类型为 `MATIS`。该格式保留各局部子域矩阵及其局部到全局映射；参见 `MatCreateIS()` 和 `MatISGetLocalMat()`。使用 `-pc_type bddc` 选择该预条件器。此实现支持实数和复数算术、非对称及不定方程组，也支持每个 MPI 进程包含多个子域。对于非对称方程组，构造原始基函数时应使用 `-pc_bddc_symmetric false`。如果局部矩阵包含不连通的子域，可使用 `-pc_bddc_detect_disconnected` 启用检测。当通过 `MatISSetAllowRepeated()` 允许 `MATIS` 的局部到全局映射包含重复条目时，系统会自动检测不连通子域。

应用预条件器时，会结合局部 Dirichlet 求解（消去子域内部未知量）、受约束的局部 Neumann 修正以及全局粗求解。底层 `KSP` 对象接受以下选项前缀；这些前缀前还可以加上在父级 `PC` 上设置的前缀：

| 求解器 | 前缀 |
| --- | --- |
| 局部 Dirichlet 问题 | `-pc_bddc_dirichlet_` |
| 局部 Neumann 修正 | `-pc_bddc_neumann_` |
| 粗问题 | `-pc_bddc_coarse_` |

局部求解器默认使用 `KSPPREONLY` 和直接分解。`PCBDDC` 作用于包括子域内部自由度在内的所有自由度，因此也可以使用近似局部求解器 {cite}`dohrmann2007approximate`。使用 `-pc_bddc_dirichlet_approximate` 或 `-pc_bddc_neumann_approximate`，可请求相应的零空间修正。例如：

```text
-pc_bddc_dirichlet_ksp_type richardson -pc_bddc_dirichlet_pc_type gamg -pc_bddc_dirichlet_approximate
```

此选项选择近似 Dirichlet 求解器。要提供相关的局部零空间或近零空间信息，可对通过 `MatISGetLocalMat()` 获取的局部矩阵调用 `MatSetNullSpace()` 或 `MatSetNearNullSpace()`。

#### 界面信息与原始约束

BDDC 根据局部到全局映射和局部连通图识别界面顶点、边和面；这些分别是由相同子域共享的自由度构成的代数等价类。可在调用 `PCSetUp()` 之前提供场信息和边界信息，编号可采用全局编号，也可采用 `MATIS` 内部局部矩阵的编号：

| 信息 | 全局编号 | 局部编号 |
| --- | --- | --- |
| 场 | `PCBDDCSetDofsSplitting()` | `PCBDDCSetDofsSplittingLocal()` |
| 原始顶点 | `PCBDDCSetPrimalVerticesIS()` | `PCBDDCSetPrimalVerticesLocalIS()` |
| Dirichlet 边界 | `PCBDDCSetDirichletBoundaries()` | `PCBDDCSetDirichletBoundariesLocal()` |
| Neumann 边界 | `PCBDDCSetNeumannBoundaries()` | `PCBDDCSetNeumannBoundariesLocal()` |

`PCBDDCSetLocalAdjacencyGraph()` 可用于提供自定义的局部编号图。
边界设置器用于描述离散化问题，不会对矩阵或右端项施加边界条件。

原始约束定义粗空间，对收敛至关重要。默认情况下，BDDC 在顶点处强制连续性，并使用边平均约束。可通过 `-pc_bddc_use_vertices (true|false)` 控制顶点约束，通过
`-pc_bddc_use_edges (true|false)` 和 `-pc_bddc_use_faces (true|false)` 控制边和面约束。
要自定义约束，可使用 `MatSetNearNullSpace()` 将一个 `MatNullSpace` 附加到预条件矩阵。其向量提供界面分量上的候选权重；一个向量可以包含多个分量的权重。BDDC 会将这些向量限制到各个分量，并通过奇异值分解保留线性独立的模态。对于弹性问题，刚体模态是合适的选择。设置 `-pc_bddc_use_nnsp_true` 可直接使用提供的向量，而不进行上述正交归一化。

基变换可将原始约束转换为显式自由度 {cite}`klawonn2006dual`。设置 `-pc_bddc_use_change_of_basis` 可启用边上的内部基变换；设置
`-pc_bddc_use_change_on_faces` 还可在面上启用基变换。应用程序也可以通过 `PCBDDCSetChangeOfBasisMat()` 提供自己的基变换矩阵。

对于 $H(\mathrm{curl})$ 问题中的 Nedelec 离散化，可通过
`PCBDDCSetDiscreteGradient()` 提供离散梯度矩阵，用于分析子域边并构造基变换。对于 $H(\mathrm{div})$ 问题和混合格式，可通过 `PCBDDCSetDivergenceMat()` 提供离散散度矩阵，以计算无净通量约束。该矩阵也必须为 `MATIS` 类型，且其局部速度编号必须与预条件矩阵一致；否则，必须提供显式的局部索引映射。对于压力空间不连续的鞍点问题，设置 `-pc_bddc_benign_trick` 可启用 {cite}`zampinitu2017` 所述的良性子空间方法。

#### 缩放与自适应粗空间

缩放决定如何在界面上平均子域修正。豪华缩放（通过 `-pc_bddc_use_deluxe_scaling` 启用）利用局部舒尔补信息，适用于系数变化剧烈的问题。也可以通过
`PCISSetSubdomainScalingFactor()`、`PCISSetSubdomainDiagonalScaling()` 和
`PCISSetUseStiffnessScaling()` 设置其他缩放方式。

当系数跳跃与子域界面不对齐时，可通过添加自适应约束来扩充粗空间，从而提高方法的鲁棒性。对于对称正定问题，常用配置如下：

```text
-pc_bddc_use_deluxe_scaling -pc_bddc_adaptive_threshold 5
```

阈值决定局部广义特征值问题中哪些模态会被保留。对于 SPD 问题，阈值大于 1 是常见选择；较小的阈值通常会增加约束、改善收敛性，但也会增大粗问题。所得条件数界取决于具体问题和分解；该阈值并非条件数的通用估计。Raviart–Thomas 场的自适应豪华方法见 {cite}`ohwidlundzampinidohrmann2017`，其向混合 Darcy 问题的多层扩展见 {cite}`zampinitu2017`。

自适应选择需要使用 MUMPS 或 MKL_PARDISO 形成显式舒尔补。使用选项
`-sub_schurs_mat_solver_type (mumps|mkl_pardiso)` 选择可用的后端。
选项 `-pc_bddc_adaptive_nmin count` 和
`-pc_bddc_adaptive_nmax count` 限制每个界面分量的约束数量。使用
`-pc_bddc_adaptive_userdefined` 可在自适应约束之外，保留用户提供的近零空间约束。经济型豪华方法选项
`-pc_bddc_schur_layers layers` 限制计算舒尔补主子块时纳入的层数；默认值 -1 表示使用全部内部自由度。

#### 多层方法和粗问题分布

当大量子域贡献原始约束时，粗问题求解可能成为瓶颈。`-pc_bddc_coarse_eqs_per_proc neq` 设置最粗层每个进程的目标方程数。增大该值会使粗问题集中到更少的进程上。此选项独立于粗求解器的选择；粗求解器通过 `-pc_bddc_coarse_` 前缀配置。

对于多层方法 {cite}`mandel2008multispace`，可使用
`-pc_bddc_levels levels` 或 `PCBDDCSetLevels()` 设置层数。该值表示最多增加的 BDDC 层数：0 表示默认的两层方法，1 表示可在第一个粗问题上再应用一层 BDDC。使用 `-pc_bddc_coarsening_ratio ratio` 或 `PCBDDCSetCoarseningRatio()` 设置目标聚合大小；默认值为 8。对于进程子域，该值表示每个粗聚合的目标子域数；对于局部 `MATIS` 矩阵中存储的多个单元，则表示每个聚合的目标局部单元数。该比率越大，聚合数量越少。`-pc_bddc_coarse_eqs_limit neq` 用于限制层数：当粗问题的方程数不超过指定值时，不再增加层。

进程子域的划分使用 `MatPartitioning`，局部单元的聚合使用 `PetscPartitioner`。第 `n` 层的聚合器选项前缀为 `-pc_bddc_aggregator_n_`。例如，
`-pc_bddc_aggregator_0_mat_partitioning_type parmetis` 为最细层的进程子域选择 ParMETIS 分区器（前提是 ParMETIS 可用）。不带层号的选项
`-pc_bddc_aggregator_mat_partitioning_type type` 和
`-pc_bddc_aggregator_petscpartitioner_type type` 用于设置所有层通用的选择；带层号的选项优先。

层 0 是最细的 BDDC 层。对于层 `N`（`N` > 0），其局部求解器和粗求解器分别使用 `-pc_bddc_dirichlet_lN_`、`-pc_bddc_neumann_lN_` 和
`-pc_bddc_coarse_lN_` 前缀。粗层 `PCBDDC` 自身的选项使用其
继承的粗求解器前缀。例如，

```text
-pc_bddc_levels 1 -pc_bddc_coarse_pc_bddc_use_deluxe_scaling -pc_bddc_coarse_pc_bddc_adaptive_threshold 5
```

此配置会额外增加一个 BDDC 层，并在该层使用自适应豪华约束。原始 `PC` 上设置的用户前缀会加在这些前缀之前。

使用 `-pc_bddc_check_level level` 检查设置，并参见
`PCBDDCSaveCustomization()` 和 `PCBDDCLoadCustomization()`，了解如何保存和
恢复自定义数据。更多选项见 `PCBDDC` 手册页。相关的对偶—原始 FETI-DP 求解器可通过 `KSPFETIDP` 使用。

### 壳预条件器

壳预条件器通过调用应用程序提供的例程来实现预条件操作。也就是说，用户可以将自定义预条件器编写成 `PC`，或将现有预条件器封装为 `PC`，再与 `KSP` 等组件配合使用。

要在应用程序中提供自定义预条件器，请使用

```
PCShellSetApply(PC pc,PetscErrorCode (*apply)(PC,Vec,Vec));
```

预条件器通常需要访问应用程序提供的数据结构。为此，请使用

```
PCShellSetContext(PC pc, PetscCtx ctx);
```

设置该数据结构，并使用

```
PCShellGetContext(PC pc, PetscCtxRt ctx);
```

在 `apply` 中取回它。`apply()` 的三个参数依次是 `PC`、输入向量和输出向量。

如果预条件器在使用前需要进行设置，且每次算子发生变化时都需要重新设置，可以提供一个相应的例程。该例程通常会在每次调用 `KSPSetOperators()` 时执行。

```
PCShellSetSetUp(PC pc,PetscErrorCode (*setup)(PC));
```

`setup` 例程接收同一个 `PC` 对象作为参数。可通过 `PCGetOperators()` 获取算子，也可通过 `PCShellSetContext()` 获取应用程序设置的用户数据结构。

(sec_combining_pcs)=

### 组合预条件器

`PCCOMPOSITE` 类型的 `PC` 可将已有的预条件器组合起来，构造新的预条件器。组合预条件器通常需要反复试验，才能找到比任何单一方法都更有效的组合。这个过程并不简单，因此建议等应用程序代码完整并能正常运行后，再尝试通过组合预条件器提升性能。许多情况下，单个预条件器的效果更好；多重网格/多层级预条件器（求解器）是一个例外，它们总是以某种形式组合而成，参见 {any}`sec_mg`。

设 $B_1$ 和 $B_2$ 分别表示类型为 `type1` 和 `type2` 的两个预条件器的作用。可以按以下方式构造预条件器 $B = B_1 + B_2$：

```
PCSetType(pc,PCCOMPOSITE);
PCCompositeAddPCType(pc,type1);
PCCompositeAddPCType(pc,type2);
```

可以按这种方式添加任意数量的预条件器。

这种组合方式称为加法式，即将各预条件器的作用相加。这也是默认方式。还可以通过以下设置选择乘法式组合：

```
PCCompositeSetType(pc,PC_COMPOSITE_MULTIPLICATIVE);
```

乘法式组合中，每应用一个预条件器，就会更新一次残差；下一个预条件器作用于更新后的残差。例如，组合两个预条件器 $B_1$ 和 $B_2$ 时，可按以下步骤计算 $y = B x$：

$$
\begin{aligned}
y    = B_1 x \\
w_1  = x - A y \\
y    = y + B_2 w_1\end{aligned}
$$

粗略地说，乘法式组合对应 Gauss-Seidel 迭代，加法式组合对应 Jacobi 迭代。

在大多数情况下，乘法式组合的迭代次数约为加法式的一半；不过，乘法式组合需要在预条件器内部应用 $A$。

乘法组合预条件器内部计算残差时，可以使用原始线性方程组矩阵，也可以使用构造预条件器所用的矩阵（如 $B_1$、$B_2$ 等）。默认使用预条件器矩阵；若要改用 `Amat`，请调用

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

也可以更改组合 `PC` 中某个子 `PC` 所用的构造矩阵，方法是对获取的子 `PC` 调用 `PCSetOperators()`。`PCFIELDSPLIT`（见 {any}`sec_block_matrices`）则提供了另一种定义组合预条件器的方法，并支持多种预定义组合。

这些选项也可以通过选项数据库设置。例如，`-pc_type composite -pc_composite_pcs jacobi,ilu` 会创建包含 Jacobi 和 ILU 两个子预条件器的组合预条件器。使用 `-pc_composite_type multiplicative` 可选择乘法组合，使用 `-pc_composite_type additive` 可选择加法组合。使用 `-pc_use_amat` 可令其使用 `Amat` 矩阵。子预条件器的选项使用前缀 `-sub_N_` 设置，其中 `N` 是子预条件器的编号。例如，`-sub_0_pc_ifactor_fill 0`。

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

当然，也可以在组合预条件器中使用 `PCKSP`。例如，
`-pc_type composite -pc_composite_pcs ilu,ksp -sub_1_pc_type jacobi -sub_1_ksp_max_it 10`
会组合两个预条件器：ILU(0) 和经过 Jacobi 预条件的 GMRES，后者最多迭代 10 次。不过，这种组合是否有实际用途尚不明确。

(sec_mg)=

### 多重网格预条件器

PETSc 提供了大量例程，可将几何多重网格用作预条件器 [^id3]。使用 `PCMG` 框架时，用户需要提供粗网格求解器、平滑器、限制算子和插值算子，以及计算残差的代码。`PCMG` 可将这些组件封装为符合 PETSc 接口的预条件器。PETSc 完全支持无矩阵和基于矩阵的多重网格求解器。

通过以下四个调用创建多重网格预条件器：

```
KSPCreate(MPI_Comm comm,KSP *ksp);
KSPGetPC(KSP ksp,PC *pc);
PCSetType(PC pc,PCMG);
PCMGSetLevels(pc,PetscInt levels,MPI_Comm *comms);
```

如果既没有通过 `PCMGSetLevels()` 或 `-pc_mg_levels` 设置层数，也没有通过 `KSPSetDM()`（或 `SNESSetDM()`、`TSSetDM()`）将 `DM` 附加到 `PCMG`，那么 `PCMG` 只会使用一层。这一点不同于 `PCGAMG`、`PCML` 和 `PCHYPRE` 等代数多重网格方法；这些方法会在内部确定所用的层数。

多重网格的行为受多个参数影响。调用以下函数：

```
PCMGSetType(PC pc,PCMGType mode);
```

可指定要采用的多重网格形式 {cite}`1sbg`。

对于标准的 V 循环或 W 循环多重网格，将 `mode` 设为 `PC_MG_MULTIPLICATIVE`。对于加性形式，将 `mode` 设为 `PC_MG_ADDITIVE`；在某些情况下，加性形式可归约为 BPX 方法、加性多层次 Schwarz 方法或多层次对角缩放。完全多重网格的一种变体可通过 `PC_MG_FULL` 选择，Kaskade 算法则使用 `PC_MG_KASKADE`。对于乘性多重网格和完全多重网格，可以调用以下函数，将 `ctype` 设为 `PC_MG_CYCLE_W`，以使用 W 循环：

```
PCMGSetCycleType(PC pc,PCMGCycleType ctype);
```

也可以通过选项数据库设置上述参数。选项名为
`-pc_mg_type (multiplicative|additive|full|kaskade)` 和
`-pc_mg_cycle_type ctype`。

用户可以通过设置各层的求解器来控制平滑过程。默认情况下，上行平滑器和下行平滑器相同。若要分别配置二者，可通过选项`-pc_mg_distinct_smoothup`或调用以下例程：

```
PCMGSetDistinctSmoothUp(PC pc);
```

必须设置多重网格求解器，并指定插值算子和限制算子。要设置粗网格求解器，调用

```
PCMGGetCoarseSolve(PC pc,KSP *ksp);
```

然后设置`ksp`的相应选项来配置平滑器。例如：

```
PCMGGetSmoother(PC pc,PetscInt level,KSP *ksp);
```

然后设置`ksp`的相应选项。例如：

```
PCMGGetSmoother(pc,1,&ksp);
KSPSetOperators(ksp,A1,A1);
```

用于设置多重网格第1层平滑器所用的矩阵。而

```
PCMGGetSmoother(pc,1,&ksp);
KSPGetPC(ksp,&pc);
PCSetType(pc,PCSOR);
```

用于将SOR设置为第1层的平滑器。

若要使用不同的预平滑器和后平滑器，则应调用以下例程：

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

用于设置网格间的传递算子。若只设置其中一个，另一个将取其转置。

插值算子也可以是无矩阵的（参见 {any}`sec_matrixfree`），但必须确保这些算子已针对传入的无矩阵算子定义。若插值算子是限制算子的转置，则可以在调用 `PCMGSetRestriction()` 和 `PCMGSetInterpolation()` 时传入同一个 `mat` 参数。

除最粗层外，每一层都必须设置用于计算残差的例程。可使用以下命令：

```
PCMGSetResidual(PC pc,PetscInt level,PetscErrorCode (*residual)(Mat,Vec,Vec,Vec),Mat mat);
```

如果算子以 `Mat` 格式存储，通常无需设置 `residual()` 函数。不过，有时直接计算残差比按通常的公式 $b - Ax$ 计算更高效；此时用户可以提供自定义函数。

最后，用户可以为各层提供三个工作向量；最细层只需提供残差工作向量。可通过以下命令设置：

```
PCMGSetRhs(PC pc,PetscInt level,Vec b);
PCMGSetX(PC pc,PetscInt level,Vec x);
PCMGSetR(PC pc,PetscInt level,Vec r);
```

`PC` 会引用这些向量，因此使用完毕后应调用 `VecDestroy()` 释放它们。若未提供某个向量，预条件器会为其分配存储。

可以通过选项前缀设置各层（以及粗网格）所用的 `KSP` 和 `PC` 选项：各层使用 `mg_levels_`，粗网格使用 `mg_coarse_`。例如，`-mg_levels_ksp_type cg` 会在每一层使用 CG 作为 Krylov 方法；`-mg_levels_pc_type ilu -mg_levels_pc_factor_levels 2` 则会在每一层使用 ILU 预条件器，并将不完全分解的填充级别设为 2。

如果已调用 `KSPSetDM()`（或 `SNESSetDM()`、`TSSetDM()`），`PCMG` 会利用 `DM` 中的几何信息自动构造多重网格层次结构。此时无需调用上文列出的 `PCMGSet` 系列例程。

(sec_block_matrices)=

## 使用 `PCFIELDSPLIT` 求解块矩阵

块矩阵是数值线性代数中的一类重要问题。利用其结构，有望构造出比把整个矩阵视为黑箱更高效的迭代求解器。本节采用块矩阵的常见定义：矩阵被划分为少量（通常为两三个）大小随问题规模增长的块。这些块通常对应问题的物理量或离散化中的不同变量，例如速度和压力。在一种未知量编号方式下，矩阵可写为

$$
\left( \begin{array}{cccc}
A_{00}   & A_{01} & A_{02} & A_{03} \\
A_{10}   & A_{11} & A_{12} & A_{13} \\
A_{20}   & A_{21} & A_{22} & A_{23} \\
A_{30}   & A_{31} & A_{32} & A_{33} \\
\end{array} \right),
$$

其中，每个$A_{ij}$都是一个完整的块。在并行计算机上，矩阵通常不会按这种形式显式存储；相反，每个进程只拥有$A_{0*}$、$A_{1*}$等块行中的一部分行。在单个进程上，这些块可以按块依次存储：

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

也可以交错存储。以下以四个块为例：

$$
\left( \begin{array}{ccccc}
A_{{00}_{00}}   & A_{{01}_{00}} &  A_{{00}_{01}} & A_{{01}_{01}} &  ... \\
A_{{10}_{00}}   & A_{{11}_{00}} &  A_{{10}_{01}} & A_{{11}_{01}} &  ... \\
A_{{00}_{10}}   & A_{{01}_{10}} & A_{{00}_{11}} & A_{{01}_{11}} & ...\\
A_{{10}_{10}}   & A_{{11}_{10}} & A_{{10}_{11}} & A_{{11}_{11}} & ...\\
...
\end{array} \right).
$$

注意，采用交错存储时，每个块的行数和列数必须相同。对于 `DMDA`，通过 `DMCreateMatrix()` 创建的矩阵始终采用交错存储。块矩阵也可以采用 `MATNEST` 格式存储；这种格式将各个块分别组装，并将每个嵌套矩阵并行分布。与本节所述方法配合使用时，`MATNEST` 更高效，因为它能减少副本，也允许各个分量使用更合适的格式（例如 `MATBAIJ` 或 `MATSBAIJ`）。不过，许多其他方法无法与 `MATNEST` 配合使用。有关矩阵组装的更多信息，请参见 {any}`sec_matnest`。
块矩阵，而不依赖于特定的矩阵格式。

PETSc 的 `PCFIELDSPLIT` 预条件器实现了 PETSc 中的“块”求解器，{cite}`elman2008tcp`。可以通过三种方式提供块的划分信息。若矩阵采用交错存储，可多次调用 `PCFieldSplitSetFields()`，指定每个块包含哪些场。更一般地，可使用 `PCFieldSplitSetIS()` 明确指定矩阵中属于某个块（场）的行和列。通过这两类例程，都可以为每个块指定名称；若未指定，则从 0 开始编号。使用这两种方法时，各块可以重叠，但通常不会重叠。若只定义了一个块，则另一个块由矩阵中其余行和列构成。最后，设置选项 `-pc_fieldsplit_detect_saddle_point` 后，PETSc 会识别两个对角块：一个由对角线上为零的行和列构成，另一个由其余行和列构成。

**PCFIELDSPLIT 的重要参数**

- 控制所使用的场

  - `-pc_fieldsplit_detect_saddle_point (true|false)` 生成两个场：一个包含对角线上非零的所有行，另一个包含对角线上为零的所有行。参见 `PCFieldSplitSetDetectSaddlePoint()`。

  - `-pc_fieldsplit_dm_splits (true|false)` 使用附加到预条件器的 `DM` 来确定场。参见 `PCFieldSplitSetDMSplits()` 和 `DMCreateFieldDecomposition()`。

  - `-pc_fieldsplit_%d_fields f1,f2,...` 使用 `f1`、`f2` 等定义第 `d` 个场。各个 `fn` 的取值范围为 0 到 bs-1，其中 bs 是矩阵的块大小，或通过 `PCFieldSplitSetBlockSize()` 设置的块大小。参见 `PCFieldSplitSetFields()`。

    - `-pc_fieldsplit_default (true|false)` 自动添加尚未通过 `-pc_fieldsplit_%d_fields` 显式指定的必需场。

  - `PCFieldSplitSetIS()` 用于提供定义各个场的 `IS`。

- 设置块预条件器类型

  - `-pc_fieldsplit_type (additive|multiplicative|symmetric_multiplicative|schur|gkb)` 设置各场求解器的组合方式。
    对于使用 `KSPCG` 的对称问题，必须使用 `symmetric_multiplicative`，不能使用 `multiplicative`。`additive` 的开销最低，但收敛性最差。`schur` 需要为 Schur 补提供良好的预条件器，或要求 Schur 补本身具有良好的条件数；满足这些条件时，它的效果可能非常好。参见 `PCFieldSplitSetType()`。`gkb` 用于右下块为零的对称鞍点问题。

  - `-pc_fieldsplit_diag_use_amat (true|false)` 控制构造算法所用块对角子矩阵时，是否采用传递给 `KSPSetOperators()` 的第一个矩阵；默认使用第二个矩阵。

  - Schur 预条件器选项（`-pc_fieldsplit_type schur`）：

    - `-pc_fieldsplit_schur_fact_type (diag|lower|upper|full)` 参见 `PCFieldSplitSetSchurFactType()`。`full` 可以减少迭代次数，但每次迭代都需要额外进行一次场求解。

    - `-pc_fieldsplit_schur_precondition (self|selfp|user|a11|full:user)` 指定 Schur 补的预条件方式。参见 `PCFieldSplitSetSchurPre()`。

      - `-fieldsplit_1_mat_schur_complement_ainv_type (diag|lump)` 在 `-pc_fieldsplit_schur_precondition selfp` 时，使用 $A_{00}$ 的集总对角线。

    - `-pc_fieldsplit_schur_scale scale` 控制在 `-pc_fieldsplit_schur_fact_type diag` 下 Schur 补的符号翻转。参见 `PCFieldSplitSetSchurScale()`。

    - `fieldsplit_1_xxx` 用于设置 Schur 补系统的求解器。如果各场由 `DM` 提供，则这里的 `1` 应替换为 `DM` 中设置的第二个场名。

      - `-fieldsplit_1_pc_type` `lsc` `-fieldsplit_1_lsc_pc_xxx` 使用
        最小二乘交换子 {cite}`elmanhowleshadidshuttleworthtuminaro2006` {cite}`silvester2001efficient`
        作为 Schur 补预条件器，并可为最小二乘矩阵指定任意预条件器。参见 `PCLSC`。
        如果场由 `DM` 提供，则使用 `DM` 中设置的第二个场名，而不是 1。

    - `-fieldsplit_upper_xxx` 设置上层求解器的选项。仅当
      `-pc_fieldsplit_schur_fact_type` 设为 `upper` 或 `full` 时使用。
      默认使用通过 `-fieldsplit_0_xxx` 指定的求解器。

    - `-fieldsplit_1_inner_xxx` 设置应用 Schur 补时内部求解器的选项。
      默认使用通过 `-fieldsplit_0_xxx` 指定的求解器。如果场由 `DM` 提供，则使用
      `DM` 中设置的第二个场名，而不是 1。

  - GKB 预条件器的选项：`-pc_fieldsplit_type` gkb

    - `-pc_fieldsplit_gkb_tol tol` 参见 `PCFieldSplitSetGKBTol()`。
    - `-pc_fieldsplit_gkb_delay delay` 参见 `PCFieldSplitSetGKBDelay()`。
    - `-pc_fieldsplit_gkb_nu nu` 参见 `PCFieldSplitSetGKBNu()`。
    - `-pc_fieldsplit_gkb_maxit maxit` 参见 `PCFieldSplitSetGKBMaxit()`。
    - `-pc_fieldsplit_gkb_monitor (true|false)` 监控内层求解器的收敛。

- 加法和乘法场求解器的选项：

   - `-fieldsplit_%d_xxx` 设置场编号 `d` 对应求解器的选项。例如，`-fieldsplit_0_pc_type`
    `jacobi`。如果场由 `DM` 提供，则使用场名代替 `d`。

为简化讨论，本节余下部分仅考虑二乘二分块矩阵。因此，矩阵写作

$$
\left( \begin{array}{cc}
A_{00}   & A_{01} \\
A_{10}   & A_{11} \\
\end{array} \right).
$$

有时，用户还会提供另一个矩阵，用于构造预条件器的各个部分：

$$
\left( \begin{array}{cc}
Ap_{00}   & Ap_{01} \\
Ap_{10}   & Ap_{11} \\
\end{array} \right).
$$

为简洁起见，用 $\text{ksp}(A,Ap)$ 表示使用 `KSP` 近似求解算子为 $A$ 的线性方程组，并用矩阵 $Ap$ 构造预条件器。

对于分成任意数量块的矩阵，可使用三种“块”算法：块 Jacobi、

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
  0   & \text{ksp}(A_{11},Ap_{11}) \\
\end{array} \right)
$$

块 Gauss–Seidel，其实现为 [^id4]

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

以及对称块 Gauss–Seidel：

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

这些算法可通过选项 `-pc_fieldsplit_type (additive|multiplicative|symmetric_multiplicative)` 或函数 `PCFieldSplitSetType()` 选择。内部 KSP 的选项前缀为 `-fieldsplit_name_`。

默认情况下，块 $A_{00}, A_{01}$ 等从 `Pmat`（即 `KSP` 用于构造预条件器的矩阵）中提取，而不是从 `Amat`（即 $A$ 本身）中提取。不过，如 {any}`sec_combining_pcs` 所述，可以调用 `PCSetUseAmat(pc)`，或在命令行中指定 `-pc_use_amat`，让预条件器使用 `Amat` 而非 `Pmat`。此外，也可以单独指定从 `Amat` 中提取对角块 $A_{00}, A_{11}$ 等：调用 `PCFieldSplitSetDiagUseAmat(pc,PETSC_TRUE)`，或设置命令行选项 `-pc_fieldsplit_diag_use_amat`。类似地，调用 `PCFieldSplitSetOffDiagUseAmat(pc,PETSC_TRUE)`，或设置 `-pc_fieldsplit_off_diag_use_amat`，可让非对角块 $A_{01}, A_{10}$ 等从 `Amat` 中提取。

对于二乘二分块，还可以使用另一类基于舒尔补的求解器。舒尔补分解的逆为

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

舒尔补预条件器可通过选项 `-pc_fieldsplit_type schur` 启用，其实现形式为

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

其中，$\hat{S} = A_{11} - A_{10} \text{ksp}(A_{00},Ap_{00}) A_{01}$ 是舒尔补的近似。

舍去部分项可得到几种舒尔补预条件器的变体，可通过选项 `-pc_fieldsplit_schur_fact_type (diag|lower|upper|full)` 或函数 `PCFieldSplitSetSchurFactType()` 进行设置。注意，`diag` 形式使用预条件器

$$
\left( \begin{array}{cc}
  \text{ksp}(A_{00},Ap_{00})   & 0 \\
  0 & -\text{ksp}(\hat{S},\hat{S}p) \\
\end{array} \right).
$$

这样做是为了确保预条件器在一类常见问题中保持正定：对于 $A_{00}$ 正定的鞍点问题，舒尔补是负定的。

舒尔补预条件器的效果取决于能否为舒尔补矩阵提供良好的预条件矩阵 $\hat Sp$。通常需要由您通过
`PCFieldSplitSetSchurPre(pc,PC_FIELDSPLIT_SCHUR_PRE_USER,Sp)` 提供 $\hat Sp$。
如果没有适用于具体问题的良好 $\hat Sp$，也可以使用一些内置选项。

在命令行中指定 `-pc_fieldsplit_schur_precondition user`，即可启用上文通过程序提供的矩阵。

指定 `-pc_fieldsplit_schur_precondition a11`（默认选项）时，使用
$\hat Sp = A_{11}$ 为 $\hat S$ 构造预条件器。

指定 `-pc_fieldsplit_schur_precondition self` 时，则令
$\hat Sp = \hat S$，并使用舒尔补矩阵本身构造预条件器。

后一种方法的问题在于，$\hat S$ 以未组装的矩阵自由形式使用，而许多预条件器（例如 ILU）无法基于这种矩阵构造。另一种做法是通过对 $A_{00}$ 求逆来*组装* $\hat S$ 的近似，但只求一个近似逆，以尽量保证 $\hat Sp$ 的稀疏性。具体来说，指定
`-pc_fieldsplit_schur_precondition selfp` 将组装
$\hat Sp = A_{11} - A_{10} \text{inv}(A_{00}) A_{01}$。

默认情况下，$\text{inv}(A_{00})$ 是 $A_{00}$ 对角线的逆。指定
`-fieldsplit_1_mat_schur_complement_ainv_type lump`，则会先对
$A_{00}$ 进行集总处理；指定
`-fieldsplit_1_mat_schur_complement_ainv_type blockdiag`，则使用
$A_{00}$ 的块对角部分的逆。选项
`-mat_schur_complement_ainv_type` 适用于所有
`MatSchurComplement` 类型的矩阵；这里为第二个分裂中的线性方程组设置该选项时，需要加上前缀 `-fieldsplit_1`。

最后，也可以使用 `PCLSC` 作为舒尔补预条件器，指定
`-pc_fieldsplit_type schur -fieldsplit_1_pc_type lsc`。此时，算子被用作 $\hat{S}$ 的预条件器。

$$
\text{ksp}(A_{10} A_{01},A_{10} A_{01}) A_{10} A_{00} A_{01} \text{ksp}(A_{10} A_{01},A_{10} A_{01})
$$

当然，这会使每次应用舒尔补时都额外进行两次内部求解。该内部 `KSP` 的选项前缀为 `-fieldsplit_1_lsc_`。用户也可以不构造矩阵 $A_{10} A_{01}$，而是自行提供矩阵，并将其附加到所提供的 $Sp$ 矩阵上：

```
PetscObjectCompose((PetscObject)Sp,"LSC_L",(PetscObject)L);
PetscObjectCompose((PetscObject)Sp,"LSC_Lp",(PetscObject)Lp);
```

(sec_singular)=

## 求解奇异系统

有时需要求解奇异线性方程组，此时系统矩阵具有非平凡零空间。例如，带诺伊曼边界条件的拉普拉斯算子离散后，其零空间由常数函数构成。PETSc 提供了求解这类系统的工具。该方法仅保证在左预条件下有效（参见 `KSPSetPCSide()`）；例如，在某些情况下，它可能无法与 `KSPFGMRES` 配合使用。

首先，必须确定零空间，并用 PETSc `Vec` 数组中的一组标准正交基向量表示。常数函数是常见的零空间分量，因此可以单独处理。使用以下命令创建 `MatNullSpace` 对象：

```
MatNullSpaceCreate(MPI_Comm,PetscBool hasconstants,PetscInt dim,Vec *basis,MatNullSpace *nsp);
```

这里，`dim` 是 `basis` 中向量的数量，`hasconstants` 表示零空间是否包含常数函数。如果零空间包含常数函数，则无需将其放入 `basis`，也无需计入 `dim`。

然后，调用以下函数，将零空间信息告知所用的 `KSP` 对象：

```
MatSetNullSpace(Mat Amat,MatNullSpace nsp);
```

`Amat` 应是传递给 `KSPSetOperators()`、`SNESSetJacobian()` 或 `TSSetIJacobian()` 的*第一个*矩阵参数。此后，PETSc 求解器会在求解过程中处理该零空间。

如果线性方程组的右端项不属于 `Amat` 的值域，也就是说，它不与 `Amat` 转置矩阵的零空间正交，那么 Krylov 迭代的残差范数就不会收敛到零；当解收敛到该线性方程组的最小二乘解时，残差范数会趋于一个非零值。如有需要，可在调用 `KSPSolve()` 前，对右端项应用 `MatNullSpaceRemove()`，并传入 `Amat` 转置矩阵的零空间。这样，残差范数便会收敛到零。

如果选择直接求解器（或不完全分解），仍可能检测到零主元。可以使用以下选项防止出现零主元：
`-pc_factor_shift_type NONZERO`
`-pc_factor_shift_amount dampingfactor`
`dampingfactor` 可取 1.e-10。

如果矩阵是非对称的，且要解转置线性方程组，必须通过 `MatSetTransposeNullSpace()` 提供转置矩阵的零空间。

(sec_externalsol)=

## 使用外部线性求解器

PETSc 提供了与多种外部线性求解器的接口（另见 {any}`acknowledgements`）。使用这些求解器的步骤如下：

1. 使用附加选项运行 `configure`，例如：`--download-packagename`，如 `--download-superlu_dist`；SuperLU_DIST 需要 `--download-parmetis`，MUMPS 则需要 `--download-mumps` 和 `--download-scalapack`（MUMPS 依赖 ScaLAPACK）。
2. 构建 PETSc 库。
3. 设置运行时选项：`-ksp_type preonly`（或等价的 `-ksp_type none`）、`-pc_type type` 和 `-pc_factor_mat_solver_type packagename`。例如：
   `-ksp_type preonly -pc_type lu`
   `-pc_factor_mat_solver_type superlu_dist`。

```{list-table} 外部求解器选项
:name: tab-externaloptions
:header-rows: 1

* - 矩阵类型（MatType）
  - 预条件器类型（PCType）
  - 矩阵求解器类型（MatSolverType）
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

运行程序时指定 `-help`，即可查看各外部软件包的默认输入选项和可用输入选项。

除了通过运行时选项使用这些外部软件包，某些软件包也提供了相应的过程调用。例如，以下调用等价于指定运行时选项 `-ksp_type preonly`（或等价地指定 `-ksp_type none`）、`-pc_type lu`、`-pc_factor_mat_solver_type mumps` 和 `-mat_mumps_icntl_7 3`：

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

也可以先调用 `MatCreate()`，再调用 `MatSetType()` 并指定 {any}`tab-externaloptions` 中所需的矩阵类型，从而创建具备相应功能的矩阵。这些矩阵类型继承其 PETSc 父类型（如 `MATSEQAIJ`、`MATMPIAIJ`）的功能。因此，基类的预分配例程（如 `MatSeqAIJSetPreallocation()`、`MatMPIAIJSetPreallocation()`）以及其他类型专用例程均可使用。还可以原地调用 `MatConvert()`，在不进行昂贵数据复制的情况下，将矩阵转换为基类类型，或从基类类型转换回来。`MatConvert()` 不能用于已完成分解的矩阵。

在 {any}`tab-externaloptions` 中，基类 `aij` 表示：使用单进程通信器构造时，类型继承自 `MATSEQAIJ`；否则继承自 `MATMPIAIJ`。`baij` 和 `sbaij` 也遵循相同规则。对于可根据 `mpiexec` 命令以单进程或多进程运行的代码，建议对这些与通信器类型相适应的矩阵类型，分别调用两种预分配例程。与实际类型不符的调用会被忽略，不会造成影响，也不会产生提示。

(sec_multishift)=

## 求解多个移位线性方程组

某些应用需要求解一系列线性方程组：右端项保持不变，矩阵则随移位参数变化。更一般地，设某个离散化偏微分方程的刚度矩阵为 $K$、质量矩阵为 $M$，需要求解的线性方程组为

$$
(K + \sigma_i M) x_i = b, \qquad i=1,\dots,n_s,
$$ (eq_shiftedsys)

共有 $n_s$ 个移位 $\sigma_i$。如果未提供 $M$，则退化为求解移位矩阵 $K + \sigma_i I$ 对应的方程组。

PETSc 针对这种情况提供了专用的 `KSP` 求解器 `KSPEKSM`，可同时求解 {eq}`eq_shiftedsys` 中的所有线性方程组，并利用（扩展）Krylov 子空间具有移位不变性的性质。用户可以选择 `KSPEKSM`，也可以选择其他 `KSP` 求解器。数学上，我们将 {eq}`eq_shiftedsys` 中的所有线性方程组合并为一个线性方程组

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

首先，调用 `MatCreateNestFromMultipleShifts()` 和 `MatCreateVecNestFromMultipleShifts()`，分别将 {eq}`eq_shiftedsyssingle` 中的系数矩阵和右端项构建为 `MATNEST` 和 `VECNEST`。然后，像往常一样将这些对象传递给 `KSP`。只有 `KSPEKSM` 会利用这一结构，相比标准求解器更高效地计算解。

如果 PETSc 使用实数标量构建，移位 $\sigma_i$ 必须是实数，或成对出现且互为复共轭。在后一种情况下，可用实数构成的等价 $2\times 2$ 分块形式，将两个移位矩阵表示在一起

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

其中，上标 $R$ 和 $I$ 分别表示实部和虚部。因此，对于一对复共轭移位，对应的解为 $x_i^R \pm x_i^I\mathrm{i}$；其实部和虚部会分别存放在 $x$ 中两个连续的子向量里。

(sec_pcmpi)=

## 从非 MPI 程序使用 PETSc 的 MPI 并行线性求解器

使用 PETSc 的 MPI 线性求解器服务器，即使应用程序代码（包括矩阵生成）只在单个 MPI 进程上运行（可使用 OpenMP，也可不使用），也能利用多个 MPI 进程求解线性方程组。应用程序必须使用 MPI 构建，并在程序一开始调用 `PetscInitialize()`，最后调用 `PetscFinalize()`。应用程序可以使用 OpenMP。程序可以创建多个矩阵和 `KSP` 对象并调用 `KSPSolve()`；也可以使用 `SNES` 非线性求解器、`TS` 常微分方程积分器，以及使用 `KSP` 的 `Tao` 优化算法。

程序必须使用启动 MPI 程序的标准方式启动，并附加 PETSc 选项 `-mpi_linear_solver_server`。线性求解通过选项数据库按常规方式控制；例如，可以使用通过 `KSPSetOptionsPrefix()` 设置的选项前缀，并指定 `-ksp_type cg -ksp_monitor -pc_type bjacobi -ksp_view`。求解器选项不能通过函数接口设置，例如不能调用 `KSPSetType()` 等函数来设置。

选项 `-mpi_linear_solver_server_view` 会在程序结束时打印 MPI 线性求解器服务器所求解的所有系统的摘要。默认情况下，服务器只会在认为能够加速并行求解时才进行并行化。例如，对于一个有 1,000 行和 1,000 列的矩阵，默认不会并行求解。可以使用选项 `-mpi_linear_solver_server_minimum_count_per_rank 5000`，让服务器在并行求解时将每个 MPI 进程所需处理的未知数下限设为 5,000。

有关这些求解器的更多信息，请参见 `PCMPI`、`PCMPIServerBegin()` 和 `PCMPIServerEnd()`。

如果 MPI 线性求解器服务器出现问题，请参见 `PCMPIServerBegin()` 获取帮助。

阿姆达尔定律表明，只并行化数值程序的一部分，计算时间的改善幅度必然有限。因此，要想显著提升性能，就必须弄清楚计算中的哪些阶段需要通过 MPI、OpenMP 或其他并行模型实现并行化。矩阵元素的生成很可能就是其中一个关键阶段；在 OpenMP 程序中使用 `MatSetPreallocationCOO()` 和 `MatSetValuesCOO()`，可以并行生成矩阵。

请参见 {any}`sec_pcmpi_study`，了解在某个 PETSc 应用程序中使用 `PCMPI` 的案例研究。

```{rubric} 脚注
```

[^id3]: 有关代数多重网格的用法，请参见 {any}`sec_amg`。

[^id4]: 这种实现方式看起来有些奇怪，因为它需要额外计算一次与 $-A_{11}$ 的乘积。之所以采用这种方式，是因为该方法适用于任意数量的相互重叠的块。

```{rubric} 参考文献
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```
