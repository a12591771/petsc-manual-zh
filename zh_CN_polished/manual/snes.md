(ch_snes)=

# SNES：非线性求解器

大规模非线性问题广泛存在于计算科学的各个领域，需要稳健而灵活的求解策略。PETSc 的 `SNES` 库为这类问题提供了一套功能强大的数值例程，且不依赖特定的数据结构。`SNES` 建立在线性求解器和前面章节介绍的数据结构之上，用户可以根据具体应用轻松定制非线性求解器。此外，`SNES` 接口在单进程和并行环境下*完全相同*；并行版本唯一的区别是，通常每个进程只负责形成各个矩阵和向量的局部贡献。

`SNES` 类提供了求解以下形式的非线性方程组的方法

$$
\mathbf{F}(\mathbf{x}) = 0,
$$ (fx0)

其中 $\mathbf{F}: \, \Re^n \to \Re^n$。类牛顿方法是该软件包的核心，包括线搜索法和信赖域法。此外，软件包还提供了一系列非线性 Krylov 方法和基于问题分解的方法。有关这些求解器的进一步介绍，请参阅 {any}`sec_nlsolvers`。遵循 PETSc 的设计理念，各种求解器的接口几乎完全相同。`SNES` 也具有充分的灵活性，用户可以在运行时更改求解过程的任何方面。

PETSc 默认使用带线搜索的牛顿法 `SNESNEWTONLS` 求解非线性方程。求解 {math:numref}`fx0` 的 $n$ 维牛顿法一般写作

$$
\mathbf{x}_{k+1} = \mathbf{x}_k - \mathbf{J}(\mathbf{x}_k)^{-1} \mathbf{F}(\mathbf{x}_k), \;\; k=0,1, \ldots,
$$ (newton)

其中 $\mathbf{x}_0$ 是解的初始近似，$\mathbf{J}(\mathbf{x}_k) = \mathbf{F}'(\mathbf{x}_k)$ 是雅可比矩阵，且该矩阵在每次迭代时均非奇异。实践中，牛顿迭代 {math:numref}`newton` 分两步实现：

$$
\begin{aligned}
1. & \text{（近似）求解} & \mathbf{J}(\mathbf{x}_k) \Delta \mathbf{x}_k &= -\mathbf{F}(\mathbf{x}_k). \\
2. & \text{更新} & \mathbf{x}_{k+1} &\gets \mathbf{x}_k + \Delta \mathbf{x}_k.
\end{aligned}
$$

通过对 $J(\mathbf{x}_k)$ 采用不同的选取方式，还可以实现其他缺陷校正算法。

(sec_snesusage)=

## SNES基本用法

使用非线性求解器时，最简单的做法是由用户提供一个 C、C++、Fortran 或 Python 例程，用于计算非线性函数 {math:numref}`fx0`。相应的雅可比矩阵可以通过有限差分近似得到。为了获得通常更高的效率和精度，用户也可以提供计算雅可比矩阵的例程；下文将详细介绍这些由应用程序提供的例程。若想先了解非线性求解器的用法，可查看 {ref}`ex1.c <snes-ex1>` 中的具体示例，也可以跳至后文继续阅读。

(snes_ex1)=

:::{admonition} 代码清单：`src/snes/tutorials/ex1.c`
```{literalinclude} /../src/snes/tutorials/ex1.c
:end-before: /*TEST
```
:::

要创建`SNES`求解器，首先调用`SNESCreate()`：

```
SNESCreate(MPI_Comm comm, SNES *snes);
```

然后，用户必须设置用于计算残差函数{math:numref}`fx0`的例程，并可选择设置用于计算其雅可比矩阵的例程；相关内容见下文各节。

要选择非线性求解方法，用户可以调用：

```
SNESSetType(SNES snes, SNESType method);
```

也可以使用选项`-snes_type type`。可用方法详见{any}`sec_nlsolvers`。应用程序还可以调用以下例程，完全控制类牛顿方法中使用的线性和非线性算法：

```
SNESSetFromOptions(snes);
```

该例程提供了访问PETSc选项数据库的接口。用户可以在运行时选择特定的非线性求解器，设置各种参数和自定义例程（例如专用的线搜索变体），指定收敛容差，并设置监视例程。通过该例程，用户还可以控制`KSP`和`PC`模块中的所有线性求解器选项，详见{any}`ch_ksp`。

设置好这些例程和选项后，用户调用以下例程求解问题：

```
SNESSolve(SNES snes, Vec b, Vec x);
```

其中，调用前应将`x`初始化为初始解的近似值；例程返回时，`x`中保存求得的解。特别地，若要使用零初始值，用户应显式调用`VecZeroEntries(x)`将该向量置零。最后，求解完一个或多个非线性方程组后，用户应调用以下例程销毁`SNES`上下文：

```
SNESDestroy(SNES *snes);
```

(sec_snesfunction)=

### 非线性函数的计算

求解非线性方程组时，用户必须提供残差函数{math:numref}`fx0`，并通过以下例程设置：

```
SNESSetFunction(SNES snes, Vec f, PetscErrorCode (*FormFunction)(SNES snes, Vec x, Vec f, PetscCtx ctx), PetscCtx ctx);
```

参数`f`是用于存储残差的可选向量；传入`NULL`可由`SNES`负责分配。参数`ctx`是可选的用户自定义上下文，用于存储函数计算例程所需的应用专用数据；如果不需要此类信息，则传入`NULL`。在C和C++中，用户自定义上下文通常是一个可存放各种对象的结构体；在Fortran中，应用上下文可以是PETSc对象或派生类型。
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES Tutorial ex5</a>
和
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">SNES Tutorial ex5f90</a>
分别展示了在C和Fortran中使用用户自定义应用上下文的示例。

(sec_snesjacobian)=

### 雅可比矩阵的计算

用户还可以指定一个例程，在当前迭代点`x`处构造雅可比矩阵`A`的某种近似，通常通过以下调用完成：

```
SNESSetJacobian(SNES snes, Mat Amat, Mat Pmat, PetscErrorCode (*FormJacobian)(SNES snes, Vec x, Mat A, Mat B, PetscCtx ctx), PetscCtx ctx);
```

`FormJacobian()`例程的参数包括当前迭代点`x`、（近似）雅可比矩阵`Amat`、用于构造预条件器的矩阵`Pmat`（通常与`Amat`相同），以及用于存放应用专用数据的可选用户自定义雅可比上下文`ctx`。求解器仅在需要时调用`FormJacobian()`回调，并且一定会先在当前迭代点调用`FormFunction()`，然后才调用该回调。

`SNES`求解器均不依赖特定的数据结构，因此可以使用PETSc支持的各种矩阵格式，包括矩阵自由方法。{any}`ch_matrices`介绍了可用的矩阵格式及相关选项；{any}`sec_nlmatrixfree`则重点介绍`SNES`中的矩阵自由方法。下面简要说明矩阵使用中的几个要点，这些要点对高效使用非线性求解器尤为重要。

一种常见做法是在预条件矩阵 `B` 中组装问题的雅可比矩阵，而不是在 `A` 中组装。如果二者相同（许多模拟都是如此），这样做没有区别。不过，将雅可比矩阵组装在 `B` 中，可以通过传入 `-snes_mf_operator` 标志来检验 `FormJacobian()` 中构造的解析雅可比矩阵。此时，PETSc 使用函数求值的有限差分来近似雅可比矩阵（参见 {any}`sec_fdmatrix`），而解析雅可比矩阵仅用作预条件器。即使解析雅可比矩阵有误，有限差分近似通常仍能使迭代收敛，因此这是检验解析雅可比矩阵的有效方法。此外，如果解析雅可比矩阵不完整（缺少某些项，或某些项只是近似），也可以使用 `-snes_mf_operator` 求得精确解；此时，雅可比矩阵的近似被用于预条件器。

皮卡尔线性化是构造近似雅可比矩阵的一种方法，可通过 `SNESSetPicard()` 使用。它将非线性系统写为

$$
\mathbf{F}(\mathbf{x}) := \mathbf{A}(\mathbf{x}) \mathbf{x} - \mathbf{b} = 0
$$

其中，$\mathbf{A}(\mathbf{x})$ 通常包含方程中导数阶数较低的部分。例如，非线性扩散问题

$$
- \nabla\cdot(\kappa(u) \nabla u) = 0
$$

可线性化为

$$
A(u) v \simeq -\nabla\cdot(\kappa(u) \nabla v).
$$

通常，这种线性化比牛顿法更容易实现，所得线性问题也相对容易求解。除了对这种雅可比近似使用 `-snes_mf_operator` 外，还可以令 $\mathbf{J}(\mathbf{x})=\mathbf{A}(\mathbf{x})$，以此执行皮卡尔迭代。有时，这种迭代比牛顿线性化具有更好的全局收敛性。

多次调用 `FormJacobian()` 时，用户可以根据应用需求创建新的矩阵对象，也可以复用已有对象。对于许多稀疏矩阵格式，复用已有存储、仅更新矩阵元素会更高效；但如果矩阵的非零结构完全改变，创建新的矩阵对象可能更合适。后续调用 `FormJacobian()` 时，用户可能需要调用 `MatZeroEntries()`，将矩阵元素重新置零。有关复用矩阵对象的详细信息，请参见 {any}`sec_othermat`。

目录 `$PETSC_DIR/src/snes/tutorials` 中提供了多种示例。

有时，非线性求解器产生的步长可能使迭代点落在某个函数的定义域之外，例如导致压力为负。发生这种情况时，可以调用 `SNESSetFunctionDomainError()` 或 `SNESSetJacobianDomainError()`，告知 `SNES` 该步无效。还应调用 `SNESGetConvergedReason()` 并检查返回的原因，以确认求解器是否成功。有关如何向 `SNES` 提供变量边界以求解（微分）变分不等式，以及如何控制线搜索步的性质，请参见 {any}`sec_vi`。

## 函数定义域错误、无穷大或 NaN

有时，非线性求解器提出的解 $u$ 会使函数值（或通过 `SNESSetObjective()` 设置的目标函数值）包含无穷大或 NaN。这可能是应用代码中的错误所致，也可能是因为所提出的解不在函数的定义域内。应用函数可以调用 `SNESSetFunctionDomainError()` 或
`SNESSetObjectiveDomainError()`，以指明 $u$ 不在函数的定义域内。

某些 `SNESSolve()` 实现（以及相关的 `SNESLineSearchApply()` 例程）会尝试处理无穷大或 NaN，通常的做法是缩小步长。如果仍无法恢复，返回的 `SNESConvergedReason` 将是 `SNES_DIVERGED_FUNCTION_DOMAIN`、`SNES_DIVERGED_OJECTIVE_DOMAIN`、`SNES_DIVERGED_FUNCTION_NANORINF` 或 `SNES_DIVERGED_OJECTIVE_NANORINF`。


(sec_nlsolvers)=

## 非线性求解器

如表 {any}`tab-snesdefaults` 所示，`SNES` 提供了若干类牛顿非线性求解器，采用线搜索或信赖域方法；此外还提供了若干非线性 Krylov 方法，以及基于问题分解的非线性方法。

每种求解器都可能有一组选项，可通过相应的例程或选项数据库命令进行设置。完整列表请查阅手册页，或使用 `-help` 选项运行程序。下面各节仅介绍其中少数选项。

```{list-table} PETSc 非线性求解器
:name: tab-snesdefaults
:header-rows: 1

* - 方法
  - SNESType
  - 选项名称
  - 默认线搜索
* - 线搜索牛顿法
  - `SNESNEWTONLS`
  - `newtonls`
  - `SNESLINESEARCHBT`
* - 信赖域牛顿法
  - `SNESNEWTONTR`
  - `newtontr`
  - —
* - 弧长延拓牛顿法
  - `SNESNEWTONAL`
  - `newtonal`
  - —
* - 非线性 Richardson 法
  - `SNESNRICHARDSON`
  - `nrichardson`
  - `SNESLINESEARCHSECANT`
* - 非线性 CG 法
  - `SNESNCG`
  - `ncg`
  - `SNESLINESEARCHCP`
* - 非线性 GMRES 法
  - `SNESNGMRES`
  - `ngmres`
  - `SNESLINESEARCHSECANT`
* - 拟牛顿法
  - `SNESQN`
  - `qn`
  - 见 {any}`tab-qndefaults`
* - 全近似格式
  - `SNESFAS`
  - `fas`
  - —
* - 非线性 ASM
  - `SNESNASM`
  - `nasm`
  - –
* - ASPIN
  - `SNESASPIN`
  - `aspin`
  - `SNESLINESEARCHBT`
* - 非线性 Gauss–Seidel 法
  - `SNESNGS`
  - `ngs`
  - –
* - Anderson 混合法
  - `SNESANDERSON`
  - `anderson`
  - –
* - 约束牛顿法（1）
  - `SNESVINEWTONRSLS`
  - `vinewtonrsls`
  - `SNESLINESEARCHBT`
* - 约束牛顿法（2）
  - `SNESVINEWTONSSLS`
  - `vinewtonssls`
  - `SNESLINESEARCHBT`
* - 多阶段平滑器
  - `SNESMS`
  - `ms`
  - –
* - 复合方法
  - `SNESCOMPOSITE`
  - `composite`
  - –
* - 仅线性求解
  - `SNESKSPONLY`
  - `ksponly`
  - –
* - Python Shell
  - `SNESPYTHON`
  - `python`
  - –
* - 用户自定义 Shell
  - `SNESSHELL`
  - `shell`
  - –
```

### 线搜索牛顿法

`SNESNEWTONLS`（`-snes_type newtonls`）提供了一种用于求解非线性方程组的线搜索牛顿法。默认采用三次回溯{cite}`dennis:83`。其他线搜索方法见表{any}`tab-linesearches`。

```{list-table} PETSc 线搜索方法
:name: tab-linesearches
:header-rows: 1

* - 线搜索方法
  - SNESLineSearchType
  - 选项名称
* - 回溯
  - `SNESLINESEARCHBT`
  - `bt`
* - （阻尼）步长
  - `SNESLINESEARCHNONE`
  - `none`
* - 割线法
  - `SNESLINESEARCHSECANT`
  - `secant`
* - 临界点
  - `SNESLINESEARCHCP`
  - `cp`
* - 面向误差
  - `SNESLINESEARCHNLEQERR`
  - `nleqerr`
* - 二分法
  - `SNESLINESEARCHBISECTION`
  - `bisection`
* - Shell
  - `SNESLINESEARCHSHELL`
  - `shell`
```

每个`SNES`对象都有一个类型为`SNESLineSearch`的线搜索上下文，可通过以下函数获取：

```
SNESGetLineSearch(SNES snes, SNESLineSearch *ls);.
```

线搜索有若干默认选项。可通过选项`-snes_linesearch_order`或以下函数设置多项式逼近的阶数：

```
SNESLineSearchSetOrder(SNESLineSearch ls, PetscInt order);
```

例如，阶数为2时采用二次逼近，阶数为3时采用三次逼近。有时无需监视非线性迭代的进展。此时，可通过选项`-snes_linesearch_norms`或以下函数

```
SNESLineSearchSetComputeNorms(SNESLineSearch ls, PetscBool norms);
```

关闭线搜索结束时对函数范数、步长范数和解范数的计算。

线搜索牛顿法默认使用`SNESLINESEARCHBT`。该回溯线搜索包含若干参数，其默认值适用于许多应用。用户可通过以下选项覆盖默认值：

- `-snes_linesearch_alpha alpha`
- `-snes_linesearch_maxstep max`
- `-snes_linesearch_minlambda tol`

除回溯线搜索外，还有`SNESLINESEARCHSECANT`和`SNESLINESEARCHCP`。前者通过多项式割线法最小化$\|F(x)\|_2$；如果设置了目标函数，则最小化该目标函数。后者则最小化$F(x) \cdot Y$，其中$Y$为搜索方向。这两种线搜索都可能需要多次迭代；当单次割线搜索不足以找到合适的步长时，可继续迭代。迭代次数可通过`-snes_linesearch_max_it`设置。此外，可通过函数容差`-snes_linesearch_rtol`和`-snes_linesearch_atol`，以及步长容差`snes_linesearch_ltol`，设置迭代线搜索的收敛准则。

对于高度非线性问题，二分线搜索`SNESLINESEARCHBISECTION`凭借其鲁棒性可能很有用。它与临界点线搜索`SNESLINESEARCHCP`类似，目标都是求解$F(x) \cdot Y=0$。后者使用割线法求根，而二分线搜索则通过反复对步长区间进行二分来求根。其步骤如下（为简洁起见，令$f(\lambda)=F(x-\lambda Y) \cdot Y / \|Y\|$）：

1. 初始化：令$j=1$、$\lambda_0 = \lambda_{\text{left}} = 0.0$、$\lambda_j = \lambda_{\text{right}} = \alpha$，并计算$f(\lambda_0)$和$f(\lambda_j)$

2. 检查区间内是否发生符号变化：$f(\lambda_{\text{left}}) f(\lambda_j) \leq 0$。若没有符号变化，则接受完整步长$\lambda_1$

3. 若发生符号变化，则进入迭代二分过程

   1. 检查收敛条件和退出条件：

      - 绝对容差：$f(\lambda_j) < \mathtt{atol}$
      - 相对容差：$f(\lambda_j) < \mathtt{rtol} \cdot f(\lambda_0)$
      - 步长变化：$\lambda_j - \lambda_{j-1} < \mathtt{ltol}$
      - 迭代次数：$j < \mathtt{max\_it}$

   2. 若$j > 1$，确定二分方向

   $$
   \begin{aligned}\lambda_{\text{left}} &= \begin{cases}\lambda_{\text{left}} &f(\lambda_{\text{left}}) f(\lambda_j) \leq 0\\\lambda_{j} &\text{else}\\ \end{cases}\\ \lambda_{\text{right}} &= \begin{cases} \lambda_j &f(\lambda_{\text{left}}) f(\lambda_j) \leq 0\\\lambda_{\text{right}} &\text{else}\\ \end{cases}\\\end{aligned}
   $$

   3. 将区间二分：$\lambda_{j+1} = (\lambda_{\text{left}} + \lambda_{\text{right}})/2$，并计算$f(\lambda_{j+1})$
   4. 更新变量以供下一次迭代使用：$\lambda_j \gets \lambda_{j+1}$、$f(\lambda_j) \gets f(\lambda_{j+1})$、$j \gets j+1$

自定义线搜索类型有两种定义方式：使用 `SNESLineSearchShell`，或参照现有类型创建自定义线搜索类型，再通过以下函数注册：

```
SNESLineSearchRegister(const char sname[], PetscErrorCode (*function)(SNESLineSearch));.
```

### 信赖域方法

`SNES` 中用于求解非线性方程组的信赖域方法 `SNESNEWTONTR`（`-snes_type newtontr`）与 MINPACK 项目 {cite}`more84` 开发的方法类似。可设置若干参数来控制求解过程中信赖域大小的变化。特别是，用户可以设置初始信赖域半径的计算系数 $\Delta_0$。初始信赖域半径按下式计算：

$$
\Delta = \Delta_0 \| F_0 \|_2,
$$

可通过选项 `-snes_tr_delta0 delta0` 设置 $\Delta_0$。

### 带弧长延拓的牛顿法

带弧长延拓的牛顿法通过引入载荷参数 $\lambda$，并将残差拆分为两个分量，来重新表述线性化方程组 $K\delta \mathbf x = -\mathbf F(\mathbf x)$。这两个分量通常分别对应内力和外力：

$$
\mathbf F(x, \lambda) = \mathbf F^{\mathrm{int}}(\mathbf x) - \mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)
$$

通常，$\mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)$ 关于 $\lambda$ 呈线性关系，这相当于按比例逐步施加外载荷。默认情况下，所实现的方法以这种方式处理右端向量。不过，一般而言，$\mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)$ 也可能非线性地依赖于 $\lambda$、$\mathbf x$，或同时依赖于两者。为处理这种情况，我们提供了 `SNESNewtonALGetLoadParameter()` 函数，供传递给 `SNESSetFunction()` 和 `SNESSetJacobian()` 的函数查询当前的 $\lambda$ 值。

此外，我们将解更新拆分为两个分量：

$$
\delta \mathbf x = \delta s\delta\mathbf x^F + \delta\lambda\delta\mathbf x^Q,
$$

其中，除非使用部分修正（下文将进一步讨论），否则 $\delta s = 1$。$\delta \mathbf x^F$ 和 $\delta \mathbf x^Q$ 分别通过求解以雅可比矩阵 $K$ 为系数矩阵的线性方程组得到：

- $\delta \mathbf x^F$ 是给定 $\lambda$ 时的完整牛顿步，满足 $K \delta \mathbf x^F = -\mathbf F(\mathbf x, \lambda)$。
- $\delta \mathbf x^Q$ 表示 $\mathbf x$ 随 $\lambda$ 的变化，由 $K \delta\mathbf x^Q = \mathbf Q(\mathbf x, \lambda)$ 求得。其中，$\mathbf Q(\mathbf x, \lambda) = -\partial \mathbf F (\mathbf x, \lambda) / \partial \lambda$ 称为切向载荷向量。

通常，在一个载荷增量内，切向载荷向量 $\mathbf Q$ 保持不变，这对应于上文讨论的比例加载情形。默认情况下，如果用户提供了完整的右端向量，则将其用作 $\mathbf Q$。
用户也可以向 `SNESNewtonALSetFunction()` 传入一个计算 $\mathbf Q$ 的函数。该函数的签名应与 `SNESSetFunction` 的相同；如果需要获取 $\lambda$，应调用 `SNESNewtonALGetLoadParameter()`。

**约束曲面。** 在由 $\mathbf x$ 和 $\lambda$ 构成的 $n+1$ 维空间中，我们将满足线性化平衡方程的点集称为线性化平衡线。给定前一迭代解
$\mathbf t^{(j-1)} = [\mathbf x^{(j-1)}, \lambda^{(j-1)}]$，
这条直线由点 $\mathbf t^{(j-1)} + [\delta\mathbf x^F, 0]$ 和向量 $\mathbf t^Q [\delta\mathbf x^Q, 1]$ 确定。弧长法求这条线与二次约束曲面的交点。该曲面定义为

% math::L^2 = \|\Delta x\|^2 + \psi^2 (\Delta\lambda)^2,

其中 $L$ 是用户提供的步长，对应于约束曲面的半径，$\Delta\mathbf x$ 和 $\Delta\lambda$ 是当前载荷步上的累积更新，$\psi^2$ 是用户提供的一致性参数，决定约束曲面的形状。通常，$\psi^2 > 0$ 导致超球面约束曲面，而
$\psi^2 = 0$ 导致超圆柱面约束曲面。

由于解总是落在约束曲面上，该方法通常需要多个增量步才能完全求解非线性问题。这对于准确追踪平衡路径是必要的。重要的是，这与时间步进有根本不同。虽然类似过程可以实现为 `TS`，但该方法特别设计用作 SNES，无论是独立使用还是在 `TS` 内使用。

为此，默认情况下使用载荷参数，使得完整外力在 $\lambda = 1$ 处施加，尽管我们允许用户通过 `-snes_newtonal_lambda_max` 指定不同的值。为确保解与用户规定的外力完全对应，即在 SNES 求解结束时载荷参数恰好为 $\lambda_{max}$，我们在计算解更新之前钳制该值。因此，最终增量很可能是弧长延拓与普通牛顿迭代的混合。

**选择延拓步长。** 从平衡点开始的第一次迭代中，$\delta\lambda$ 只有一种正确的选取方式，由约束方程确定。具体而言，约束方程可写成二次方程 $a\delta\lambda^2 + b\delta\lambda + c = 0$，其中

$$
\begin{aligned}
a &= \|\delta\mathbf x^Q\|^2 + \psi^2,\\
b &= 2\delta\mathbf x^Q\cdot (\Delta\mathbf x + \delta s\delta\mathbf x^F) + 2\psi^2 \Delta\lambda,\\
c &= \|\Delta\mathbf x + \delta s\delta\mathbf x^F\|^2 + \psi^2 \Delta\lambda^2 - L^2.
\end{aligned}
$$

由于第一次迭代时 $\Delta\mathbf x = \delta\mathbf x^F = \mathbf 0$ 且
$\Delta\lambda = 0$，因此 $b = 0$，方程简化为一对实根：

$$
\delta\lambda = \pm\frac{L}{\sqrt{\|\delta\mathbf x^Q\|^2 + \psi^2}},
$$

第一个增量取正号；此后的符号则根据前一个增量按下式确定：

$$
\text{sign}(\delta\lambda) = \text{sign}\big(\delta\mathbf x^Q \cdot (\Delta\mathbf x)_{i-1} + \psi^2(\Delta\lambda)_{i-1}\big),
$$

其中，$(\Delta\mathbf x)_{i-1}$ 和 $(\Delta\lambda)_{i-1}$ 分别表示前一个载荷步中的累积更新。

后续迭代中，$\delta\lambda$ 有多种选取方法，各有利弊。主要区别在于：迭代解是在每次迭代时都位于约束曲面上，还是仅在完全收敛后才位于约束曲面上。PETSc 提供两种方法，可通过 `SNESNewtonALSetCorrectionType()` 设置，也可在命令行中使用 `-snes_newtonal_correction_type (normal|exact)` 进行设置。

**法向超平面修正。** `SNES_NEWTONAL_CORRECTION_NORMAL` 选项较简单，计算开销也较小，但可能无法收敛，因为约束方程并非在每次迭代中都得到满足。该方法选择 $\delta \lambda$，使更新位于二次约束曲面的法向超平面内。数学表达式为

$$
\delta \lambda = -\frac{\Delta \mathbf x \cdot \delta \mathbf x^F}{\Delta\mathbf x \cdot \delta\mathbf x^Q + \psi^2 \Delta\lambda}.
$$

该实现基于 {cite}`LeonPaulinoPereiraMenezesLages_2011`。

**精确修正。** `SNES_NEWTONAL_CORRECTION_EXACT` 选项更复杂，但能确保每次牛顿迭代都精确满足约束，因此通常更稳健。该方法在每次迭代时求约束曲面与平衡线的交点，并将 $\delta\lambda$ 选为上述二次方程 $a\delta\lambda^2 + b\delta\lambda + c = 0$ 的一个根。不过，如果线性化误差特别大，线性化平衡线可能与约束曲面不相交，此时方程的根为复数。为继续向解推进，该方法会采用部分修正，选择 $\delta s$，使二次方程恰有一个实根。从几何上看，这相当于在约束曲面上选取离线性化平衡线最近的点。部分修正的数学描述见代码或 {cite}`Ritto-CorreaCamotim2008`。

### 非线性 Krylov 方法

PETSc 提供多种非线性 Krylov 方法，包括非线性 Richardson（`SNESNRICHARDSON`）、非线性共轭梯度（`SNESNCG`）、非线性 GMRES（`SNESNGMRES`）和 Anderson 混合（`SNESANDERSON`）。下文将分别介绍这些方法。它们都是 PETSc 非线性预条件的重要组成部分。

**非线性 Richardson。** 非线性 Richardson 迭代 `SNESNRICHARDSON` 是一种带线搜索阻尼的定点迭代，其形式为

$$
\mathbf{x}_{k+1} = \mathbf{x}_k - \lambda \mathbf{F}(\mathbf{x}_k), \;\; k=0,1, \ldots,
$$

默认线搜索为 `SNESLINESEARCHSECANT`。这个简单的求解器主要用作非线性平滑器，或为内层方法提供线搜索稳定化。

**非线性共轭梯度法。** 非线性 CG（`SNESNCG`）与线性 CG 类似，但步长由线搜索确定（默认使用 `SNESLINESEARCHCP`）。PETSc 实现了五种变体：Fletcher–Reeves、Hestenes–Stiefel、Polak–Ribière–Polyak、Dai–Yuan 和 Conjugate Descent。可通过以下接口选择变体：

```
SNESNCGSetType(SNES snes, SNESNCGType btype);
```

**Anderson 混合与非线性 GMRES 方法。** 非线性 GMRES（`SNESNGMRES`）和 Anderson 混合（`SNESANDERSON`）方法会将最近 $m$ 次迭代的结果与一次新的定点迭代结果组合起来，生成一个近似的残差最小化新迭代值。

上述所有方法都支持使用非线性预条件器计算初步更新步，默认情况下则使用非线性函数残差 $\mathbf{F}(\mathbf{x}_k)$。要采用非线性预条件器计算更新步，需要求解相应的非线性问题。该预条件器有自己的 `SNES` 对象，可通过 `SNESGetNPC()` 获取。

### 拟牛顿方法

拟牛顿方法通过存储雅可比矩阵的秩一迭代更新来近似雅可比矩阵，而不直接计算它。PETSc 提供了三种有限内存拟牛顿方法，如表 {any}`tab-qndefaults` 所示。这些方法统一由 `-snes_type qn` 实现，可通过 `snes_qn_type` 选择。默认方法为 L-BFGS，它对近似雅可比矩阵进行对称更新。该迭代方法与线搜索牛顿方法类似。

拟牛顿方法支持使用非线性预条件器。可通过 `SNESGetNPC()` 获取并配置该预条件器，也可通过选项数据库中的 `-npc_` 前缀设置 `SNES`、`KSP` 和 `PC` 选项。

```{list-table} PETSc 拟牛顿求解器
:name: tab-qndefaults
:header-rows: 1

* - 拟牛顿方法
  - `SNESQNType`
  - 选项名称
  - 默认线搜索
* - L-BFGS
  - `SNES_QN_LBFGS`
  - `lbfgs`
  - `SNESLINESEARCHCP`
* - 好 Broyden
  - `SNES_QN_BROYDEN`
  - `broyden`
  - `SNESLINESEARCHNONE`
* - 坏 Broyden
  - `SNES_QN_BADBROYDEN`
  - `badbroyden`
  - `SNESLINESEARCHSECANT`
```

可使用以下函数控制初始雅可比近似的形式：

```
SNESQNSetScaleType(SNES snes, SNESQNScaleType stype);
```

可使用以下函数设置重启类型：

```
SNESQNSetRestartType(SNES snes, SNESQNRestartType rtype);
```

### 全近似格式

非线性全近似格式（FAS）`SNESFAS` 是一种非线性多重网格方法。每一层都有一个用于递归控制循环的 `SNES` 实例，以及一个或两个充当上行和下行平滑器的非线性求解器。通过 `SNES` 的 `DMDA` 接口设置的问题会自动进行粗化。FAS（`SNESFAS`）与线性多重网格方法 `PCMG` 略有不同：它以递归方式构造层级。不过，两者的大部分接口一一对应。下面介绍各项“get”操作；每项操作都可以认为有对应的“set”操作。例如，可使用以下函数获取层级中的层数：

```
SNESFASGetLevels(SNES snes, PetscInt *levels);
```

`SNESFAS` 支持四种循环类型：`SNES_FAS_MULTIPLICATIVE`、
`SNES_FAS_ADDITIVE`、`SNES_FAS_FULL` 和 `SNES_FAS_KASKADE`。可通过以下方式设置类型

```
SNESFASSetType(SNES snes, SNESFASType fastype);.
```

可通过以下方式设置循环类型，其中 1 表示 V 循环，2 表示 W 循环

```
SNESFASSetCycles(SNES snes, PetscInt cycles);.
```

与 {any}`sec_mg` 中介绍的 `PCMG` 接口类似，`SNESFAS` 也提供了用于获取各层循环和光滑器的接口。可通过以下方式获取各层光滑器

```
SNESFASGetSmoother(SNES snes, PetscInt level, SNES *smooth);
SNESFASGetSmootherUp(SNES snes, PetscInt level, SNES *smooth);
SNESFASGetSmootherDown(SNES snes, PetscInt level, SNES *smooth);
```

可通过以下方式获取各层的循环

```
SNESFASGetCycleSNES(SNES snes, PetscInt level, SNES *lsnes);.
```

与 `PCMG` 类似，可通过以下方式获取某一层上的限制算子和延拓算子

```
SNESFASGetInterpolation(SNES snes, PetscInt level, Mat *mat);
SNESFASGetRestriction(SNES snes, PetscInt level, Mat *mat);
```

此外，FAS 还需要对解类变量进行特殊的限制操作，称为注入。可通过以下方式获取注入算子

```
SNESFASGetInjection(SNES snes, PetscInt level, Mat *mat);.
```

可通过以下方式获取粗网格求解器上下文

```
SNESFASGetCoarseSolve(SNES snes, SNES *smooth);
```

`SNESFASSetUseCoarseCorrectionLineSearch()` 或选项数据库键 `-snes_fas_use_coarse_correction_linesearch`，可在某些情况下通过启用线搜索（而非默认的全粗网格校正）改善 `SNES_FAS_MULTIPLICATIVE` 循环的收敛性。可使用选项前缀 `-fas_coarse_correction_` 控制线搜索；也可调用 `SNESFASGetCoarseCorrectionLineSearch()` 获取线搜索对象，再通过 `SNESLineSearch` API 对其进行调整。

### 非线性加性 Schwarz

非线性加性 Schwarz 方法（NASM）将问题分解为若干局部非线性子问题，在并行环境中独立求解这些子问题，再将所得解组合成新的近似解。

```
SNESNASMSetSubdomains(SNES snes, PetscInt n, SNES subsnes[], VecScatter iscatter[], VecScatter oscatter[], VecScatter gscatter[]);
```

用户可通过该例程创建局部子域。通过 `SNES` 的 `DMDA` 接口设置的问题会自动分解。子域对整体解的更新方式目前仅支持两种，均借鉴自 `PCASM`：`PC_ASM_RESTRICT` 以非重叠方式更新，`PC_ASM_BASIC` 则将重叠区域上的更新相加。可通过以下例程设置更新类型：

```
SNESNASMSetType(SNES snes, PCASMType type);.
```

`SNESASPIN` 是一种辅助 `SNES` 类型，可设置以 NASM 为预条件器的非线性预条件牛顿法。

## 通用选项

本节介绍适用于所有 `SNES` 求解器和问题类型的选项与例程，重点讨论收敛测试、监视例程以及检查导数计算的工具。

(sec_snesconvergence)=

### 收敛测试

非线性求解器可通过多种方式判断是否收敛；用户也可以指定自定义测试，详见下文。大多数非线性求解器使用 `SNESConvergedDefault()`，而 `SNESNEWTONTR` 还会进行一种特定于该方法的附加收敛测试。收敛测试涉及若干参数，这些参数的默认值适用于多种问题。用户可通过以下例程和选项，根据具体问题调整这些参数。

一种收敛判据是：相邻迭代的解之差的范数小于容差 `stol` 时，即认为已收敛。也可根据函数范数判断收敛，例如要求其绝对值小于 `atol`，或相对于初始猜测的函数范数下降达到 `rtol`。以下例程用于设置这些参数，许多默认的 `SNES` 收敛测试都会使用它们：

```
SNESSetTolerances(SNES snes, PetscReal atol, PetscReal rtol, PetscReal stol, PetscInt its, PetscInt fcts);
```

该例程还可设置非线性迭代的最大次数 `its` 和函数求值的最大次数 `fcts`。设置这些参数的选项数据库命令如下：

- `-snes_atol atol`
- `-snes_rtol rtol`
- `-snes_stol stol`
- `-snes_max_it its`
- `-snes_max_funcs fcts`（使用 `unlimited` 表示不设最大值）

相关例程还有 `SNESGetTolerances()`。对任一参数使用 `PETSC_CURRENT`，表示保留其当前值；使用 `PETSC_DETERMINE`，则恢复为创建对象时采用的默认值。

用户可以通过以下命令为 `SNES` 设置自定义收敛测试：

```
SNESSetConvergenceTest(SNES snes, PetscErrorCode (*test)(SNES snes, PetscInt it, PetscReal xnorm, PetscReal gnorm, PetscReal f, SNESConvergedReason reason, PetscCtx cctx), PetscCtx cctx, PetscCtxDestroyFn *destroy);
```

收敛测试例程的最后一个参数 `cctx` 是可选的用户自定义上下文，可用于存放私有数据。求解非线性方程组时，参数 `xnorm`、`gnorm` 和 `f` 分别表示当前迭代点的范数、当前步长的范数和函数范数。`SNESConvergedReason` 应设为正值表示收敛，设为负值表示发散。`SNESConvergedReason` 的取值列表见 `include/petscsnes.h`。

(sec_snesmonitor)=

### 收敛监控

默认情况下，`SNES` 求解器静默运行，不显示迭代信息。用户可以使用以下命令启用监控：

```
SNESMonitorSet(SNES snes, PetscErrorCode (*mon)(SNES snes, PetscInt its, PetscReal norm, PetscCtx mctx), PetscCtx mctx, (PetscCtxDestroyFn *)*monitordestroy);
```

`mon` 是用户定义的监控例程。参数 `its` 表示迭代次数，`mctx` 是可选的用户自定义上下文，可用于存放监控例程所需的私有数据；`norm` 表示函数范数。

由 `SNESMonitorSet()` 设置的监控例程会在非线性求解器每次成功完成一步计算后调用一次。因此，用户可以在此例程中执行任何需要在解更新后进行的应用特定计算。选项 `-snes_monitor` 会启用默认的 `SNES` 监控例程 `SNESMonitorDefault()`；选项 `-snes_monitor_lg_residualnorm` 则会绘制残差范数收敛过程的简单折线图。

运行时可使用 `-snes_monitor_cancel` 取消预先设置的 `SNES` 监控例程。

这些例程

```
SNESGetSolution(SNES snes, Vec *x);
SNESGetFunction(SNES snes, Vec *r, PetscCtxRt ctx, int(**func)(SNES, Vec, Vec, PetscCtx));
```

这些例程会从 `SNES` 对象中返回解向量和函数向量。例如，若收敛测试需要使用解或函数的某些属性，而这些属性未通过例程参数传入，就可以调用这些例程。

(sec_snesderivs)=

### 检查导数的准确性

手工编写雅可比矩阵计算例程容易出错。为此，`SNES` 提供了便捷的工具，可将这些矩阵与有限差分近似进行比较。最简单的比较方法是使用选项 `-snes_test_jacobian`，在多个点比较矩阵。虽然这种测试并不全面，但通常足以发现明显的问题。使用选项 `-snes_test_jacobian_view` 可以将两个矩阵打印出来，以便比较其元素。

验证雅可比矩阵计算代码正确性的另一种方法，是使用有限差分或无矩阵变体 `-snes_fd` 或 `-snes_mf` 运行问题；参见 {any}`sec_fdmatrix` 或 {any}`sec_nlmatrixfree`。如果使用这些矩阵近似时问题收敛良好，而使用用户提供的例程时却不收敛，那么问题很可能出在手工编写的矩阵上。有关在“预条件器”槽位 `Pmat` 中组装雅可比矩阵的说明，请参见 {any}`sec_snesjacobian`。

一般而言，用户提供的 `MATSHELL` 雅可比矩阵的正确性可以用 `MatShellTestMultTranspose()` 和 `MatShellTestMult()` 检查。

通过 `TSSetRHSJacobian()` 提供的 `MATSHELL` 雅可比矩阵，其正确性可用 `TSRHSJacobianTestTranspose()` 和 `TSRHSJacobianTest()` 检查。这些例程分别检查矩阵转置向量乘积和矩阵向量乘积是否正确。也可以在命令行使用以下选项进行检查：

- `-ts_rhs_jacobian_test_mult_transpose`
- `-mat_shell_test_mult_transpose_view`
- `-ts_rhs_jacobian_test_mult`
- `-mat_shell_test_mult_view`

## 不精确牛顿类方法

由于在 {math:numref}`newton` 中每次迭代都精确求解线性牛顿方程组可能代价高昂，因此通常会对求解过程作出调整，以显著降低开销，同时保留牛顿法的快速收敛性。不精确牛顿法或截断牛顿法采用迭代方法近似求解线性方程组。与直接法相比，迭代法求解牛顿方程组所需的矩阵存储空间较少，也可能节省大量计算开销。在不精确牛顿法中，尤其值得关注的是牛顿-Krylov 方法：它采用 Krylov 子空间投影方法求解牛顿方程组。运行时，用户可以设置 {any}`ch_ksp` 中介绍的任意线性求解器选项，例如 `-ksp_type ksp_type` 和
`-pc_type pc_method`，以指定 Krylov 子空间方法和预条件方法。

不精确方法涉及两层迭代：每次全局（外层）牛顿迭代中，线性求解器都会执行一系列辅助的内层迭代。必须适当控制辅助迭代方法在每次全局迭代中求解牛顿方程组的精度，因为内层迭代决定了不精确牛顿法的渐近收敛速率。牛顿方程组必须得到充分求解，才能保持牛顿迭代的快速局部收敛；但内层迭代过多，尤其是在 $\| \mathbf{x}_k - \mathbf{x}_* \|$ 较大时，既无必要，也不经济。因此，所需的内层迭代次数通常会随着牛顿过程的推进而增加，使截断迭代逐渐逼近精确的牛顿迭代。

可以用一列非负数 $\{\eta_k\}$ 表示可变的收敛准则。求解非线性方程组时，牛顿过程的更新步骤保持不变，但线性方程组不再直接求解，而是通过迭代求解，直到残差

$$
\mathbf{r}_k^{(i)} =  \mathbf{F}'(\mathbf{x}_k) \Delta \mathbf{x}_k + \mathbf{F}(\mathbf{x}_k)
$$

满足

$$
\frac{ \| \mathbf{r}_k^{(i)} \| }{ \| \mathbf{F}(\mathbf{x}_k) \| } \leq \eta_k \leq \eta < 1.
$$

这里，$\mathbf{x}_0$ 是解的初始近似，$\| \cdot \|$ 表示 $\Re^n$ 上的任意范数。

默认情况下，`SNES` 中的牛顿类方法采用固定的相对收敛容差来求解辅助线性方程组。求解非线性方程组时，也可以采用 Eisenstat 和 Walker {cite}`ew96` 提出的方法，在非线性求解器的每一步计算 $\eta_k$；使用选项 `-snes_ksp_ew` 即可启用该方法。此外，用户还可以编写自己的 `KSP` 收敛检验（见 {any}`sec_convergencetests`），轻松实现依赖于具体问题的内层收敛检验。

(sec_nlmatrixfree)=

## 无矩阵方法

`SNES` 类完全支持无矩阵方法。Jacobian 求值例程中指定的矩阵不必是常规矩阵；它们也可以指向实现特定无矩阵方法所需的数据。只有在线性方程组使用迭代方法求解，且不进行预条件（`PCNONE` 或 `-pc_type` `none`）、使用用户提供的矩阵构造预条件器，或使用用户提供的预条件器外壳（`PCSHELL`，见 {any}`sec_pc`）时，才能采用无矩阵方法。因此，无矩阵方法不能与直接求解器、近似因子分解，或其他需要访问显式矩阵元素的预条件器搭配使用。

用户可以调用以下例程，创建供 `SNES` 使用的无矩阵上下文：

```
MatCreateSNESMF(SNES snes, Mat *mat);
```

该例程会创建 Krylov 子空间迭代方法中矩阵－向量乘积所需的数据结构 {cite}`brownsaad:90`。也可以通过命令行选项 `-snes_mf` 启用 `SNES` 默认的无矩阵近似。若要保留用户提供的 Jacobian 预条件器，同时将用户提供的 Jacobian 矩阵替换为默认的无矩阵版本，可使用选项 `-snes_mf_operator`。

`MatCreateSNESMF()` 使用以下例程：

```
MatCreateMFFD(Vec x, Mat *mat);
```

不使用 `SNES`、但需要无矩阵的用户也可以直接调用此例程。

用户可以通过以下例程设置一个参数，以控制 Jacobian－向量积的近似：

```
MatMFFDSetFunctionError(Mat mat, PetscReal rerror);
```

参数 `rerror` 应设为函数求值相对误差 $e_{rel}$ 的平方根。默认值为机器精度的平方根（双精度下约为 $10^{-8}$），这相当于假设函数求值达到机器精度。也可以通过选项数据库中的 `-mat_mffd_err err` 设置该参数。

此外，PETSc 提供了注册新例程以计算差分参数 $h$ 的机制；详见 `MatMFFDSetType()` 和 `MatMFFDRegister()` 手册页。目前提供两种默认例程，可通过选项 `-mat_mffd_type (ds|wp)` 选择。对于默认方法，还可以通过以下例程设置一个“调优”参数：

```
MatMFFDDSSetUmin(Mat mat, PetscReal umin);
```

参数`umin`（或$u_{min}$）的含义较为复杂，默认值为$10^{-6}$。可通过命令行选项`-mat_mffd_umin umin`设置。

Jacobian-向量乘积按以下公式近似：

$$
F'(u) a \approx \frac{F(u + h \, a) - F(u)}{h}
$$

其中，$h$按以下公式计算：

$$
h = e_{\text{rel}} \cdot \begin{cases}
u^{T}a/\lVert a \rVert^2_2                                 & \text{if $|u^T a| > u_{\min} \lVert a \rVert_{1}$} \\
u_{\min} \operatorname{sign}(u^{T}a) \lVert a \rVert_{1}/\lVert a\rVert^2_2  & \text{otherwise}.
\end{cases}
$$

该方法出自Brown和Saad {cite}`brownsaad:90`。Walker和Pernice提出的第二种方法{cite}`pw98`则按以下公式计算$h$：

$$
\begin{aligned}
        h = \frac{\sqrt{1 + \|u\|}e_{rel}}{\|a\|}\end{aligned}
$$

此方法没有可调参数。但在非线性求解过程中，整个*线性*迭代期间$u$保持不变，因此$\sqrt{1 + \|u\|}$只需计算一次。可通过以下选项设置是否计算该范数：

```
MatMFFDWPSetComputeNormU(Mat, PetscBool);
```

也可通过选项`-mat_mffd_compute_normu (true|false)`设置。利用此信息可以避免重复计算这些参数，减少集合通信操作，从而提高应用程序的效率。对于采用左预条件的PETSc GMRES求解器，这项优化会自动启用。

还可以监控这些例程计算得到的差分参数$h$：

```
MatMFFDSetHHistory(Mat, PetscScalar *, int);
MatMFFDResetHHistory(Mat, PetscScalar *, int);
MatMFFDGetH(Mat, PetscScalar *);
```

我们在{any}`ex3.c <snes_ex3>`中给出了使用无矩阵方法的示例。使用选项`-snes_mf`，即可轻松地将任何`SNES`代码改为采用无矩阵Newton-Krylov方法。如本例所示，要在运行时切换用户提供的Jacobian与`SNES`默认的无矩阵近似，必须在`SNESSetJacobian()`*之后*调用`SNESSetFromOptions()`。

(snes_ex3)=

:::{admonition} 程序清单：`src/snes/tutorials/ex3.c`
```{literalinclude} /../src/snes/tutorials/ex3.c
:end-before: /*TEST
```
:::

表{any}`tab-jacobians`汇总了`SNES`支持的各种矩阵配置。线性系统矩阵和预条件矩阵可以不同；预条件器既可以采用无矩阵形式，也可以由应用程序提供。如果使用选项`-snes_mf`和`-user_precond`运行{any}`ex3.c <snes_ex3>`，矩阵-向量乘法将以无矩阵方式计算，预条件器则使用用户提供的无矩阵雅可比矩阵。

```{list-table} 雅可比矩阵选项
:name: tab-jacobians

* - 矩阵用途
  - 常规矩阵格式
  - 无矩阵形式
* - 雅可比矩阵
  - 使用`MatCreate()`$^*$创建矩阵，并通过用户定义的例程$^\dagger$组装矩阵
  - 使用`MatCreateShell()`创建矩阵，再通过`MatShellSetOperation()`设置各种矩阵操作；也可以使用`MatCreateMFFD()`或`MatCreateSNESMF()`。
* - 用于构造预条件器的矩阵
  - 使用`MatCreate()`$^*$创建矩阵，并通过用户定义的例程$^\dagger$组装矩阵
  - 使用`SNESGetKSP()`和`KSPGetPC()`获取`PC`，然后调用`PCSetType(pc, PCSHELL)`设置其类型，再调用`PCShellSetApply()`。 
```

$^*$ 可以使用通用的`MatCreate()`，也可以使用特定矩阵格式的函数，例如`MatCreateAIJ()`。

$^\dagger$ 使用`SNESSetJacobian()`设置用户定义的矩阵构造例程，也可以使用`DM`相关函数，例如`DMDASNESSetJacobianLocal()`。

SNES还提供了一套集成度较低的代码，可根据自动估计的函数噪声水平进行无矩阵有限差分。使用`-snes_mf_version 2`选项即可启用此功能。它不使用`MatCreateMFFD()`，但提供了类似的选项，选项名前缀为`-snes_mf_`，而不是`-mat_mffd_`。注意，只有版本 2 的差分方法支持这一替代前缀。

(sec_fdmatrix)=

## 有限差分雅可比矩阵近似

PETSc提供了一些工具，可通过有限差分高效地近似雅可比矩阵。这些工具适用于某些情形：无法解析地计算雅可比矩阵，且由于条件数很差，无矩阵方法在没有预条件器时效果不佳。近似过程包括以下几个步骤：

- 首先，对尚未构造的雅可比矩阵的列进行着色，确保同一颜色的列不共享任何行。
- 接着，创建`MatFDColoring`数据结构，供后续计算雅可比矩阵时使用。
- 最后，告知`SNES`非线性求解器使用`SNESComputeJacobianDefaultColor()`例程计算雅可比矩阵。

下面给出了一个演示此过程的代码片段。

```
ISColoring    iscoloring;
MatFDColoring fdcoloring;
MatColoring   coloring;

/*
  初始化雅可比矩阵的非零结构。这里的做法并不实际：显然，如果已有
  计算雅可比矩阵的例程，就无需使用有限差分。
*/
FormJacobian(snes, x, &J, &J, &user);

/*
   对矩阵进行着色，即确定互不共享行的列组。雅可比矩阵中同一组的列
   可以同时计算。
*/
MatColoringCreate(J, &coloring);
MatColoringSetType(coloring, MATCOLORINGSL);
MatColoringSetFromOptions(coloring);
MatColoringApply(coloring, &iscoloring);
MatColoringDestroy(&coloring);
/*
   创建数据结构，供 SNESComputeJacobianDefaultColor() 使用，
   以通过有限差分计算雅可比矩阵。
*/
MatFDColoringCreate(J, iscoloring, &fdcoloring);
ISColoringDestroy(&iscoloring);
MatFDColoringSetFunction(fdcoloring, (MatFDColoringFn *)FormFunction, &user);
MatFDColoringSetFromOptions(fdcoloring);

/*
  指定 SNES 使用 SNESComputeJacobianDefaultColor() 例程
  计算雅可比矩阵。
*/
SNESSetJacobian(snes, J, J, SNESComputeJacobianDefaultColor, fdcoloring);
```

当然，这里多少有些“作弊”：如果没有计算雅可比的解析公式，我们又如何知道其非零结构，以便进行着色？非零结构的确定取决于具体问题。幸运的是，对于大多数结构化网格问题（PETSc 最初就是为这类问题设计的），只要知道非线性函数采用的模板，通常就能较容易地估计矩阵非零元的位置。对于非结构化问题，这项工作更难；不过，通常可以根据网格拓扑和自由度的分布确定非零元的位置。若使用 `DMPlex`（{any}`ch_unstructured`）处理非结构化网格，`DMCreateMatrix()` 会确定非零元的位置，因此可以采用上述流程。大多数用于非结构化网格的外部软件包也提供类似功能。

确定着色不一定要使用 `MatColoring` 对象。例如，如果可以直接对网格着色（而不借助关联矩阵），就可以将得到的着色传给 `MatFDColoringCreate()`。无论采用哪种着色方法，用户都必须预先设置矩阵的非零结构。

PETSc 提供以下着色算法，可通过 `MatColoringSetType()` 或命令行参数 `-mat_coloring_type` 选择。

```{list-table}
:header-rows: 1

* - 算法
  - `MatColoringType`
  - `-mat_coloring_type`
  - 是否支持并行
* - 最后着色（smallest-last）{cite}`more84`
  - `MATCOLORINGSL`
  - `sl`
  - 否
* - 最大优先（largest-first）{cite}`more84`
  - `MATCOLORINGLF`
  - `lf`
  - 否
* - 关联度（incidence-degree）{cite}`more84`
  - `MATCOLORINGID`
  - `id`
  - 否
* - Jones–Plassmann {cite}`jp:pcolor`
  - `MATCOLORINGJP`
  - `jp`
  - 是
* - 贪心（Greedy）
  - `MATCOLORINGGREEDY`
  - `greedy`
  - 是
* - 自然着色（每列一种颜色）
  - `MATCOLORINGNATURAL`
  - `natural`
  - 是
* - 幂着色（对 $A^k$ 着色，每列一种颜色）
  - `MATCOLORINGPOWER`
  - `power`
  - 是
```

至于雅可比的无矩阵计算（{any}`sec_nlmatrixfree`），有两个参数影响

```
MatFDColoringSetParameters(MatFDColoring fdcoloring, PetscReal rerror, PetscReal umin);
```

参数 `rerror` 是函数求值相对误差 $e_{rel}$ 的平方根。默认值为机器精度的平方根（双精度下约为 $10^{-8}$），这相当于假设函数求值的精度接近浮点数精度。第二个参数 `umin` 的含义稍复杂，默认值为 $10^{-6}$。雅可比矩阵的第 $i$ 列（记作 $F_{:i}$）近似计算为：

$$
F'_{:i} \approx \frac{F(u + h \, dx_{i}) - F(u)}{h}
$$

其中，$h$ 按以下方式计算：

$$
h = e_{\text{rel}} \cdot \begin{cases}
u_{i}             &    \text{if $|u_{i}| > u_{\min}$} \\
u_{\min} \cdot \operatorname{sign}(u_{i})  & \text{otherwise}.
\end{cases}
$$

对于 `MATMFFD_DS`，$h$ 按以下方式计算；

$$
h = e_{\text{rel}} \sqrt{\|u\|}
$$

对于 `MATMFFD_WP`（默认类型），$h$ 按以下方式计算。这些参数可通过选项数据库设置：

```
-mat_fd_coloring_err err
-mat_fd_coloring_umin umin
-mat_fd_type htype
```

注意，`MatColoring` 类型 `MATCOLORINGSL`、`MATCOLORINGLF` 和 `MATCOLORINGID` 对应串行算法；`MATCOLORINGJP` 和 `MATCOLORINGGREEDY` 对应并行算法，但实际使用时，它们生成的颜色数可能多于串行算法。只要通过并行算法或利用离散化信息合理地生成着色 `iscoloring`，例程 `MatFDColoringCreate()` 就具有良好的可扩展性。下面的二维分布式数组示例使用工具例程 `DMCreateColoring()`。

```
DMCreateColoring(dm, IS_COLORING_GHOSTED, &iscoloring);
MatFDColoringCreate(J, iscoloring, &fdcoloring);
MatFDColoringSetFromOptions(fdcoloring);
ISColoringDestroy(&iscoloring);
```

注意，例程 `MatFDColoringCreate()` 目前仅支持 AIJ 和 BAIJ 矩阵格式。

(sec_vi)=

## 变分不等式

`SNES` 还可以求解带盒式（边界）约束的（微分）变分不等式。这类问题是在非线性代数方程组上附加了部分或全部变量的不等式约束：$L_i \le u_i \le H_i$。例如，压力变量不能为负。部分或全部下界可以是负无穷（通过 `SNES_VI_NINF` 告知 PETSc），部分或全部上界可以是正无穷（通过 `SNES_VI_INF` 告知 PETSc）。以下命令

```
SNESVISetVariableBounds(SNES snes, Vec L, Vec H);
SNESVISetComputeVariableBounds(SNES snes, PetscErrorCode (*compute)(SNES, Vec, Vec))
```

这两个命令用于指定要求解变分不等式。带盒式约束的问题可使用缩减空间求解器 `SNESVINEWTONRSLS` 或半光滑求解器 `SNESVINEWTONSSLS`。

缩减空间方法也称为活动集方法：在每个牛顿步中，该方法在缩减空间（即非活动变量集，其中的变量未被活动约束固定在边界上）上求解线性问题，以生成更新。算法所用（非）活动集的简明定义见 `SNESVINEWTONRSLS`。

选项 `-snes_vi_monitor`、`-snes_vi_monitor_residual` 和 `-snes_vi_monitor_active` 可启用额外监控，查看边界约束对应的活动集。

选项 `-snes_vi_type` 可用于选择 VI 求解器；建议使用默认求解器。

还可使用 `SNESLineSearchSetPreCheck()` 和 `SNESLineSearchSetPostCheck()` 控制 `SNES` 所选步的属性。

(sec_snespc)=

## 非线性预条件

非线性预条件的数学框架详见 {cite}`bruneknepleysmithtu15`。在 PETSc 中，非线性预条件通过内层 `SNES` 实例为外层 `SNES` 实例定义步。可使用以下接口获取内层实例：

```
SNESGetNPC(SNES snes, SNES *npc);
```

并可通过 `-npc_` 前缀为其传递运行时选项。非线性预条件分为左预条件和右预条件两种形式，可通过 `-snes_npc_side` 或 `SNESSetNPCSide()` 选择。左非线性预条件将非线性函数重新定义为非线性预条件器 $\mathbf{M}$ 的作用：

$$
\mathbf{F}_{M}(x) = \mathbf{M}(\mathbf{x},\mathbf{b}) - \mathbf{x}.
$$

右非线性预条件则将非线性函数重新定义为作用于非线性预条件器结果的函数：

$$
\mathbf{F}(\mathbf{M}(\mathbf{x},\mathbf{b})) = \mathbf{b},
$$

这可以理解为：通过外层加速，使预条件器作用后的迭代点进入解的“触手可及”范围。

此外，`SNESType` `SNESCOMPOSITE` 支持求解器组合的基本模式，可将两个或更多 `SNES`
实例按加法或乘法方式组合。也可以在命令行中通过 `-snes_composite_sneses`
选项传入以逗号分隔的 `SNES` 类型列表。组合方式包括加法
（`SNES_COMPOSITE_ADDITIVE`）、带最优阻尼的加法
（`SNES_COMPOSITE_ADDITIVEOPTIMAL`）和乘法
（`SNES_COMPOSITE_MULTIPLICATIVE`），可通过以下函数设置：

```
SNESCompositeSetType(SNES, SNESCompositeType);
```

可通过以下函数向复合求解器添加子求解器：

```
SNESCompositeAddSNES(SNES, SNESType);
```

并可通过以下函数访问子求解器：

```
SNESCompositeGetSNES(SNES, PetscInt, SNES *);
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```
