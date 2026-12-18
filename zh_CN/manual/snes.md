(ch_snes)=

# SNES：非线性求解器

大规模非线性问题的求解遍及计算科学的许多方面，并需要稳健且灵活的求解策略。PETSc的`SNES`库为此类问题提供了一套强大的数据结构无关的数值例程。建立在前面章节讨论的线性求解器和数据结构之上，`SNES`使用户能够根据手头应用轻松定制非线性求解器。此外，`SNES`接口在单进程和并行情况下是*完全相同*的；并行版本的唯一区别在于每个进程通常只形成其对各种矩阵和向量的局部贡献。

`SNES`类包含求解如下形式的非线性方程组的方法

$$
\mathbf{F}(\mathbf{x}) = 0,
$$ (fx0)

其中$\mathbf{F}: \, \Re^n \to \Re^n$。类牛顿方法构成该软件包的核心，包括线搜索和信赖域技术。还包括一套非线性Krylov方法和基于问题分解的方法。求解器将在{any}`sec_nlsolvers`中进一步讨论。遵循PETSc设计理念，各种求解器的接口几乎完全相同。此外，`SNES`软件完全灵活，因此用户可以在运行时更改求解过程的任何方面。

PETSc求解非线性方程的默认方法是带线搜索的牛顿法，`SNESNEWTONLS`。$n$维牛顿法求解{math:numref}`fx0`的一般形式为

$$
\mathbf{x}_{k+1} = \mathbf{x}_k - \mathbf{J}(\mathbf{x}_k)^{-1} \mathbf{F}(\mathbf{x}_k), \;\; k=0,1, \ldots,
$$ (newton)

其中$\mathbf{x}_0$是解的初始近似，并且
$\mathbf{J}(\mathbf{x}_k) = \mathbf{F}'(\mathbf{x}_k)$，即雅可比矩阵，在每次迭代处非奇异。
实践中，牛顿迭代{math:numref}`newton`通过以下两个步骤实现：

$$
\begin{aligned}
1. & \text{(Approximately) solve} & \mathbf{J}(\mathbf{x}_k) \Delta \mathbf{x}_k &= -\mathbf{F}(\mathbf{x}_k). \\
2. & \text{Update} & \mathbf{x}_{k+1} &\gets \mathbf{x}_k + \Delta \mathbf{x}_k.
\end{aligned}
$$

通过为$J(\mathbf{x}_k)$选择不同方案，可以实现其他缺陷校正算法。

(sec_snesusage)=

## SNES基本用法

在最简单地使用非线性求解器时，用户只需提供一个C、C++、Fortran或Python例程来计算非线性函数{math:numref}`fx0`。相应的雅可比矩阵可以用有限差分近似。对于通常更高效且更精确的代码，用户可以提供一个例程来计算雅可比矩阵；关于这些应用提供的例程的细节将在下面讨论。为概述非线性求解器的使用，请浏览{ref}`ex1.c <snes-ex1>`中的具体示例，或跳到后面的讨论。

(snes_ex1)=

:::{admonition} 清单：`src/snes/tutorials/ex1.c`
```{literalinclude} /../src/snes/tutorials/ex1.c
:end-before: /*TEST
```
:::

要创建`SNES`求解器，必须首先如下调用`SNESCreate()`：

```
SNESCreate(MPI_Comm comm, SNES *snes);
```

然后用户必须设置用于计算残差函数{math:numref}`fx0`以及*可能*其关联雅可比矩阵的例程，如下面各节所讨论。

要选择非线性求解方法，用户可以调用

```
SNESSetType(SNES snes, SNESType method);
```

或使用选项`-snes_type type`，其中可用方法的细节在{any}`sec_nlsolvers`中给出。应用代码可以通过调用以下例程来完全控制类牛顿方法中使用的线性和非线性技术

```
SNESSetFromOptions(snes);
```

该例程提供到PETSc选项数据库的接口，因此用户可以在运行时选择特定的非线性求解器、设置各种参数和定制例程（例如专用线搜索变体）、指定收敛容差并设置监控例程。使用该例程，用户还可以控制`KSP`和`PC`模块中的所有线性求解器选项，如{any}`ch_ksp`中所讨论。

设置这些例程和选项后，用户通过调用以下例程来求解问题

```
SNESSolve(SNES snes, Vec b, Vec x);
```

其中`x`应在调用前初始化为初始猜测，并在返回时包含解。特别是，要采用零初始猜测，用户应通过调用以下例程显式地将该向量设为零
`VecZeroEntries(x)`。最后，在求解非线性方程组（或多个
方程组）后，用户应使用以下例程销毁`SNES`上下文

```
SNESDestroy(SNES *snes);
```

(sec_snesfunction)=

### 非线性函数计算

在求解非线性方程组时，用户必须提供一个残差函数{math:numref}`fx0`，它使用以下例程设置

```
SNESSetFunction(SNES snes, Vec f, PetscErrorCode (*FormFunction)(SNES snes, Vec x, Vec f, PetscCtx ctx), PetscCtx ctx);
```

参数`f`是用于存储解的可选向量；传递`NULL`可让`SNES`为你分配它。参数`ctx`是可选用户定义上下文，可存储函数计算例程所需的任何私有、应用特定数据；如果不需要此类信息，应使用`NULL`。在C和C++中，用户定义上下文只是一个结构，其中可以存放各种对象；在Fortran中，应用上下文可以是PETSc对象或派生类型。
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES Tutorial ex5</a>
和
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5f90.F90.html">SNES Tutorial ex5f90</a>
分别给出C和Fortran中用户定义应用上下文的示例。

(sec_snesjacobian)=

### 雅可比矩阵计算

用户还可以指定一个例程来形成雅可比矩阵`A`在当前迭代点`x`处的某种近似，这通常通过以下方式完成

```
SNESSetJacobian(SNES snes, Mat Amat, Mat Pmat, PetscErrorCode (*FormJacobian)(SNES snes, Vec x, Mat A, Mat B, PetscCtx ctx), PetscCtx ctx);
```

例程 `FormJacobian()` 的参数是当前迭代点，
`x`；（近似）雅可比矩阵 `Amat`；用于构造
预条件器的矩阵 `Pmat`（通常与 `Amat` 相同）；以及可选的用户定义雅可比上下文，
`ctx`，用于应用特定数据。`FormJacobian()`
回调函数仅在求解器需要时调用，且始终
在当前迭代点处调用 `FormFunction()` 的*之后*。

注意，`SNES` 求解器均为数据结构中立的，因此可以使用 PETSc 的全部矩阵格式（包括“无矩阵”方法）。{any}`ch_matrices` 讨论有关可用矩阵格式和选项的信息，而 {any}`sec_nlmatrixfree` 重点介绍
`SNES` 中的无矩阵方法。我们简要涉及矩阵使用的一些细节，这些细节
对于高效使用非线性求解器尤其重要。

一种常见的使用范式是在预条件器存储 `B` 中组装问题雅可比矩阵，而不是在 `A` 中。在二者相同的情况下（如许多模拟中），这没有区别。然而，它使我们能够检查我们在
`FormJacobian()` 中构造的解析雅可比矩阵，方法是传递 `-snes_mf_operator` 标志。这
会使 PETSc 使用函数求值的有限差分来近似雅可比矩阵（在 {any}`sec_fdmatrix` 中讨论），而解析雅可比矩阵仅成为预条件器。即使解析雅可比矩阵不正确，有限差分近似也很可能收敛，因此这是验证解析雅可比矩阵的极好方法。此外，如果解析雅可比矩阵不完整（缺少某些项或某些项为近似），
可使用 `-snes_mf_operator` 获得精确解，其中
雅可比近似已转移到预条件器。

一种这样的近似雅可比矩阵来自“Picard线性化”，使用 `SNESSetPicard()`，它将非线性系统写为

$$
\mathbf{F}(\mathbf{x}) := \mathbf{A}(\mathbf{x}) \mathbf{x} - \mathbf{b} = 0
$$

其中 $\mathbf{A}(\mathbf{x})$ 通常包含方程中低阶导数的部分。例如，非线性扩散问题

$$
- \nabla\cdot(\kappa(u) \nabla u) = 0
$$

可线性化为

$$
A(u) v \simeq -\nabla\cdot(\kappa(u) \nabla v).
$$

通常这种线性化比牛顿法更容易实现，并且线性问题也更容易求解。除了使用
`-snes_mf_operator` 采用这一雅可比近似外，
Picard 迭代过程可以通过将 $\mathbf{J}(\mathbf{x})$ 定义为 $\mathbf{A}(\mathbf{x})$ 来执行。有时这种迭代表现出比牛顿线性化更好的全局收敛性。

在连续调用 `FormJacobian()` 期间，用户可以根据应用需求插入新的矩阵上下文或重用旧的矩阵上下文。对于许多稀疏矩阵格式，重用旧空间（仅更改矩阵元素）更高效；然而，如果矩阵非零结构完全改变，创建全新的矩阵上下文可能更可取。在随后调用 `FormJacobian()` 例程时，用户可能希望通过调用 `MatZeroEntries()` 将矩阵元素重新初始化为零。有关矩阵上下文重用的详细信息，请参见 {any}`sec_othermat`。

目录 `$PETSC_DIR/src/snes/tutorials` 提供了各种示例。

有时非线性求解器可能产生不在给定函数定义域内的步长，例如负压力。发生这种情况时，可以调用 `SNESSetFunctionDomainError()` 或 `SNESSetJacobianDomainError()` 来向 `SNES` 表明该步长无效。还必须使用 `SNESGetConvergedReason()` 并检查原因以确认求解器是否成功。请参见 {any}`sec_vi`，了解如何为 `SNES` 提供变量边界以求解（微分）变分不等式，以及如何控制所计算的线步的性质。

## 函数定义域错误以及无穷大或 NaN

有时非线性求解器会提出解 $u$，其中函数值（或通过 `SNESSetObjective()` 设置的目标函数）包含无穷大或 NaN。这可能是由于应用代码中的错误，或者所提出的解不在函数定义域内。应用函数可以调用 `SNESSetFunctionDomainError()` 或
`SNESSetObjectiveDomainError()` 来表明 $u$ 不在函数的定义域内。

某些 `SNESSolve()` 实现（以及相关的 `SNESLineSearchApply()` 例程）会尝试从无穷大或 NaN 中恢复；通常通过缩小步长。如果无法恢复，返回的 `SNESConvergedReason` 将是 `SNES_DIVERGED_FUNCTION_DOMAIN`、`SNES_DIVERGED_OJECTIVE_DOMAIN`、`SNES_DIVERGED_FUNCTION_NANORINF` 或 `SNES_DIVERGED_OJECTIVE_NANORINF`。


(sec_nlsolvers)=

## 非线性求解器

如表 {any}`tab-snesdefaults` 所述，`SNES` 包括若干基于线搜索技术和信赖域方法的类牛顿非线性求解器。还提供了若干非线性 Krylov 方法，以及涉及问题分解的非线性方法。

每个求解器可能都有一组与之关联的选项，可以通过为此提供的例程和选项数据库命令进行设置。完整列表可通过查阅手册页或使用 `-help` 选项运行程序来找到；我们将在下面各节中只讨论少数几个选项。

```{list-table} PETSc非线性求解器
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
* - 带弧长延拓的牛顿法
  - `SNESNEWTONAL`
  - `newtonal`
  - —
* - 非线性Richardson
  - `SNESNRICHARDSON`
  - `nrichardson`
  - `SNESLINESEARCHSECANT`
* - 非线性CG
  - `SNESNCG`
  - `ncg`
  - `SNESLINESEARCHCP`
* - 非线性GMRES
  - `SNESNGMRES`
  - `ngmres`
  - `SNESLINESEARCHSECANT`
* - 拟牛顿法
  - `SNESQN`
  - `qn`
  - 见{any}`tab-qndefaults`
* - 全近似格式
  - `SNESFAS`
  - `fas`
  - —
* - 非线性ASM
  - `SNESNASM`
  - `nasm`
  - –
* - ASPIN
  - `SNESASPIN`
  - `aspin`
  - `SNESLINESEARCHBT`
* - 非线性Gauss-Seidel
  - `SNESNGS`
  - `ngs`
  - –
* - Anderson混合
  - `SNESANDERSON`
  - `anderson`
  - –
* - 带约束的牛顿法 (1)
  - `SNESVINEWTONRSLS`
  - `vinewtonrsls`
  - `SNESLINESEARCHBT`
* - 带约束的牛顿法 (2)
  - `SNESVINEWTONSSLS`
  - `vinewtonssls`
  - `SNESLINESEARCHBT`
* - 多阶段平滑器
  - `SNESMS`
  - `ms`
  - –
* - 复合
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
* - Shell（用户定义）
  - `SNESSHELL`
  - `shell`
  - –
```

### 线搜索牛顿法

方法`SNESNEWTONLS` (`-snes_type newtonls`) 提供了一种用于求解非线性方程组的线搜索牛顿法。默认情况下，该技术采用三次回溯{cite}`dennis:83`。其他线搜索技术列于表{any}`tab-linesearches`。

```{list-table} PETSc线搜索方法
:name: tab-linesearches
:header-rows: 1

* - 线搜索
  - SNESLineSearchType
  - 选项名称
* - 回溯
  - `SNESLINESEARCHBT`
  - `bt`
* - （阻尼）步
  - `SNESLINESEARCHNONE`
  - `none`
* - 割线法
  - `SNESLINESEARCHSECANT`
  - `secant`
* - 临界点
  - `SNESLINESEARCHCP`
  - `cp`
* - 面向误差的
  - `SNESLINESEARCHNLEQERR`
  - `nleqerr`
* - 二分法
  - `SNESLINESEARCHBISECTION`
  - `bisection`
* - Shell
  - `SNESLINESEARCHSHELL`
  - `shell`
```

每个`SNES`都有一个类型为`SNESLineSearch`的线搜索上下文，可使用以下方式获取

```
SNESGetLineSearch(SNES snes, SNESLineSearch *ls);.
```

线搜索有若干默认选项。多项式逼近的阶数可通过`-snes_linesearch_order`或设置

```
SNESLineSearchSetOrder(SNESLineSearch ls, PetscInt order);
```

例如，2表示二次，3表示三次。有时可能不需要监视非线性迭代的进展。在这种情况下，可使用`-snes_linesearch_norms`或

```
SNESLineSearchSetComputeNorms(SNESLineSearch ls, PetscBool norms);
```

来关闭线搜索结束时对函数、步长和解范数的计算。

线搜索牛顿法的默认线搜索是
`SNESLINESEARCHBT`涉及若干参数，这些参数被设置为
对许多应用而言合理的默认值。用户可通过以下选项覆盖默认值：

- `-snes_linesearch_alpha alpha`
- `-snes_linesearch_maxstep max`
- `-snes_linesearch_minlambda tol`

除回溯线搜索外，还有`SNESLINESEARCHSECANT`，它使用$\|F(x)\|_2$或目标函数（若已设置）的多项式割线最小化，以及`SNESLINESEARCHCP`，它最小化$F(x) \cdot Y$，其中
$Y$是搜索方向。这两者都可能是迭代式
线搜索，可在单次割线搜索不足时用于寻找更合适的步长。迭代次数可通过`-snes_linesearch_max_it`设置。此外，迭代线搜索的收敛准则可使用函数容差`-snes_linesearch_rtol`和
`-snes_linesearch_atol`，以及步长容差
`snes_linesearch_ltol`.

对于高度非线性问题，二分法线搜索`SNESLINESEARCHBISECTION`因其鲁棒性而可能有用。类似于临界点线搜索
`SNESLINESEARCHCP`，它试图寻找$F(x) \cdot Y$的根。
后者通过割线法实现，而二分法线搜索则通过迭代二分步长区间来实现。其工作方式如下（为简洁起见，使用$f(\lambda)=F(x-\lambda Y) \cdot Y / \|Y\|$）：

1. 初始化：$j=1$、$\lambda_0 = \lambda_{\text{left}} = 0.0$、$\lambda_j = \lambda_{\text{right}} = \alpha$，计算$f(\lambda_0)$和$f(\lambda_j)$

2. 检查区间内是否存在符号变化：$f(\lambda_{\text{left}}) f(\lambda_j) \leq 0$；若不存在，则接受完整步长$\lambda_1$

3. 若存在符号变化，则进入迭代二分过程

   1. 检查收敛/退出准则：

      - 绝对容差$f(\lambda_j) < \mathtt{atol}$
      - 相对容差$f(\lambda_j) < \mathtt{rtol} \cdot f(\lambda_0)$
      - 步长变化$\lambda_j - \lambda_{j-1} < \mathtt{ltol}$
      - 迭代次数$j < \mathtt{max\_it}$

   2. 若$j > 1$，确定二分方向

   $$
   \begin{aligned}\lambda_{\text{left}} &= \begin{cases}\lambda_{\text{left}} &f(\lambda_{\text{left}}) f(\lambda_j) \leq 0\\\lambda_{j} &\text{else}\\ \end{cases}\\ \lambda_{\text{right}} &= \begin{cases} \lambda_j &f(\lambda_{\text{left}}) f(\lambda_j) \leq 0\\\lambda_{\text{right}} &\text{else}\\ \end{cases}\\\end{aligned}
   $$

   3. 二分区间：$\lambda_{j+1} = (\lambda_{\text{left}} + \lambda_{\text{right}})/2$，计算$f(\lambda_{j+1})$
   4. 为下一次迭代更新变量：$\lambda_j \gets \lambda_{j+1}$、$f(\lambda_j) \gets f(\lambda_{j+1})$、$j \gets j+1$

自定义线搜索类型可通过以下方式之一定义：
`SNESLineSearchShell`，或通过创建自定义用户线搜索类型
参照现有类型建模，并使用以下方式注册

```
SNESLineSearchRegister(const char sname[], PetscErrorCode (*function)(SNESLineSearch));.
```

### 信赖域方法

`SNES`中用于求解非线性方程组的信赖域方法`SNESNEWTONTR` (`-snes_type newtontr`) 类似于MINPACK项目{cite}`more84`中开发的方法。可设置若干参数来控制求解过程中信赖域大小的变化。特别地，用户可以控制初始信赖域半径，其计算方式为

$$
\Delta = \Delta_0 \| F_0 \|_2,
$$

通过设置$\Delta_0$，经由选项`-snes_tr_delta0 delta0`。

### 带弧长延拓的牛顿法

带弧长延拓的牛顿法重新表述线性化方程组
$K\delta \mathbf x = -\mathbf F(\mathbf x)$，通过引入载荷参数
$\lambda$并将残差拆分为两个分量，通常
对应于内力和外力：

$$
\mathbf F(x, \lambda) = \mathbf F^{\mathrm{int}}(\mathbf x) - \mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)
$$

通常，$\mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)$关于$\lambda$是线性的，这可以视为按比例载荷增量施加外力。默认情况下，所实现的方法就是这样处理右端向量的。然而，一般而言，$\mathbf F^{\mathrm{ext}}(\mathbf x, \lambda)$可能非线性地依赖于$\lambda$或$\mathbf x$，或同时依赖于两者。为适应这种可能性，我们提供了`SNESNewtonALGetLoadParameter()`函数，它允许查询$\lambda$的当前值，该查询可在提供给`SNESSetFunction()`和`SNESSetJacobian()`的函数中进行。

此外，我们将解更新拆分为两个分量：

$$
\delta \mathbf x = \delta s\delta\mathbf x^F + \delta\lambda\delta\mathbf x^Q,
$$

其中$\delta s = 1$，除非使用部分修正（下文将进一步讨论）。$\delta \mathbf x^F$和$\delta \mathbf x^Q$各自通过求解以雅可比矩阵$K$构成的线性方程组得到：

- $\delta \mathbf x^F$是给定$\lambda$值下的完整牛顿步：$K \delta \mathbf x^F = -\mathbf F(\mathbf x, \lambda)$
- $\delta \mathbf x^Q$是$\mathbf x$关于$\lambda$的变化，由$K \delta\mathbf x^Q = \mathbf Q(\mathbf x, \lambda)$计算，其中$\mathbf Q(\mathbf x, \lambda) = -\partial \mathbf F (\mathbf x, \lambda) / \partial \lambda$是切向载荷向量。

通常，切向载荷向量$\mathbf Q$在一个载荷增量内是常数，这对应于上文讨论的比例加载情形。默认情况下，
$\mathbf Q$ 是完整的右端向量（如果提供了的话）。
用户还可以提供一个函数，该函数计算 $\mathbf Q$ 到
`SNESNewtonALSetFunction()`。此函数应具有与
`SNESSetFunction`，并且用户应使用 `SNESNewtonALGetLoadParameter()` 来获取
$\lambda$（如果需要）。

**约束曲面。** 考虑 $n+1$ 维空间
$\mathbf x$ 和 $\lambda$，我们将线性化平衡线定义为
满足线性化平衡方程的点集。给定先前的迭代解
$\mathbf t^{(j-1)} = [\mathbf x^{(j-1)}, \lambda^{(j-1)}]$,
该线由点 $\mathbf t^{(j-1)} + [\delta\mathbf x^F, 0]$ 和向量 $\mathbf t^Q [\delta\mathbf x^Q, 1]$ 定义。弧长法寻求此线性化平衡线与二次约束曲面的交点，该曲面定义为

% math::L^2 = \|\Delta x\|^2 + \psi^2 (\Delta\lambda)^2,

其中 $L$ 是用户提供的步长，对应于约束曲面的半径，$\Delta\mathbf x$ 和 $\Delta\lambda$ 是当前载荷步上的累积更新，$\psi^2$ 是用户提供的一致性参数，决定约束曲面的形状。通常，$\psi^2 > 0$ 导致超球面约束曲面，而
$\psi^2 = 0$ 导致超圆柱面约束曲面。

由于解总是落在约束曲面上，该方法通常需要多个增量步才能完全求解非线性问题。这对于准确追踪平衡路径是必要的。重要的是，这与时间步进有根本不同。虽然类似过程可以实现为 `TS`，但该方法特别设计用作 SNES，无论是独立使用还是在 `TS` 内使用。

为此，默认情况下使用载荷参数，使得完整外力在 $\lambda = 1$ 处施加，尽管我们允许用户通过 `-snes_newtonal_lambda_max` 指定不同的值。为确保解与用户规定的外力完全对应，即在 SNES 求解结束时载荷参数恰好为 $\lambda_{max}$，我们在计算解更新之前钳制该值。因此，最终增量很可能是弧长延拓与普通牛顿迭代的混合。

**选择延拓步。** 对于从平衡点开始的第一次迭代
只有一个正确的方法来选择 $\delta\lambda$，这由约束方程得出。具体而言，约束方程给出二次方程 $a\delta\lambda^2 + b\delta\lambda + c = 0$，其中

$$
\begin{aligned}
a &= \|\delta\mathbf x^Q\|^2 + \psi^2,\\
b &= 2\delta\mathbf x^Q\cdot (\Delta\mathbf x + \delta s\delta\mathbf x^F) + 2\psi^2 \Delta\lambda,\\
c &= \|\Delta\mathbf x + \delta s\delta\mathbf x^F\|^2 + \psi^2 \Delta\lambda^2 - L^2.
\end{aligned}
$$

由于在第一次迭代中，$\Delta\mathbf x = \delta\mathbf x^F = \mathbf 0$ 和
$\Delta\lambda = 0$，$b = 0$，并且方程简化为
一对实根：

$$
\delta\lambda = \pm\frac{L}{\sqrt{\|\delta\mathbf x^Q\|^2 + \psi^2}},
$$

其中对于第一个增量符号为正，否则由前一个增量确定如下

$$
\text{sign}(\delta\lambda) = \text{sign}\big(\delta\mathbf x^Q \cdot (\Delta\mathbf x)_{i-1} + \psi^2(\Delta\lambda)_{i-1}\big),
$$

其中 $(\Delta\mathbf x)_{i-1}$ 和 $(\Delta\lambda)_{i-1}$ 是前一个载荷步上的累积更新。

在后续迭代中，有多种选择方法
$\delta\lambda$，所有这些方法都有权衡。
主要区别在于迭代解是每次迭代都落在约束曲面上，还是仅在完全收敛时落在约束曲面上。PETSc 实现了两种方法，通过以下方式设置
`SNESNewtonALSetCorrectionType()` 或
在命令行上使用 `-snes_newtonal_correction_type (normal|exact)`。

**法向超平面中的修正。** `SNES_NEWTONAL_CORRECTION_NORMAL`
选项更简单且计算成本更低，但可能无法收敛，因为约束方程并非每次迭代都满足。更新 $\delta \lambda$ 的选择使得更新位于二次约束曲面的法向超曲面内。数学上，即

$$
\delta \lambda = -\frac{\Delta \mathbf x \cdot \delta \mathbf x^F}{\Delta\mathbf x \cdot \delta\mathbf x^Q + \psi^2 \Delta\lambda}.
$$

该实现基于 {cite}`LeonPaulinoPereiraMenezesLages_2011`。

**精确修正。** `SNES_NEWTONAL_CORRECTION_EXACT` 选项要
复杂得多，但确保每次牛顿迭代时约束都精确满足。因此，它通常更稳健。通过在每次迭代时评估约束曲面与平衡线的交点，$\delta\lambda$ 被选为上述二次方程 $a\delta\lambda^2 + b\delta\lambda + c = 0$ 的根之一。然而，如果由于线性化误差特别大而导致线性化平衡线与约束曲面不相交，该方法就会遇到问题。在这种情况下，根为复数。为了继续向解推进，该方法使用部分修正，选择 $\delta s$ 使得二次方程具有单个实根。几何上，这是在约束曲面上选择最接近线性化平衡线的点。有关这些部分修正的数学描述，请参见代码或 {cite}`Ritto-CorreaCamotim2008`。

### 非线性 Krylov 方法

提供了多种非线性 Krylov 方法，包括非线性 Richardson（`SNESNRICHARDSON`）、非线性共轭梯度（`SNESNCG`）、非线性 GMRES（`SNESNGMRES`）和 Anderson 混合（`SNESANDERSON`）。这些方法将在下面分别描述。它们都对 PETSc 的非线性预条件至关重要。

**非线性Richardson。** 非线性Richardson迭代，`SNESNRICHARDSON`，仅仅
采用如下形式的线搜索阻尼不动点迭代

$$
\mathbf{x}_{k+1} = \mathbf{x}_k - \lambda \mathbf{F}(\mathbf{x}_k), \;\; k=0,1, \ldots,
$$

其中默认线搜索为 `SNESLINESEARCHSECANT`。这个简单求解器主要用作非线性光滑器，或为内层方法提供线搜索稳定化。

**非线性共轭梯度法。** 非线性 CG，`SNESNCG`，等价于线性
CG，但步长由线搜索确定
（默认 `SNESLINESEARCHCP`）。五种变体（Fletcher-Reed、
Hestenes-Steifel、Polak-Ribiere-Polyak、Dai-Yuan 和 Conjugate Descent）已在 PETSc 中实现，并可使用以下选项选择

```
SNESNCGSetType(SNES snes, SNESNCGType btype);
```

**Anderson 混合与非线性 GMRES 方法。** 非线性 GMRES（`SNESNGMRES`）和
Anderson 混合（`SNESANDERSON`）方法将最后 $m$ 次迭代值，加上一个新的不动点迭代值，组合成一个近似使残差最小化的新迭代值。

上述所有方法都支持使用非线性预条件器来计算初步更新步，而不是使用默认的非线性函数残差 $\mathbf{F}(\mathbf{x}_k)$。不同的更新通过求解一个非线性预条件器非线性问题获得，该问题有其自己的
`SNES` 对象，可通过 `SNESGetNPC()` 获得。

### 拟牛顿方法

拟牛顿方法存储对雅可比矩阵的迭代秩一更新，而不是直接计算雅可比矩阵。提供了三种有限内存拟牛顿方法，L-BFGS，在表 {any}`tab-qndefaults` 中描述。这些方法都封装在
`-snes_type qn` 下，并可通过 `snes_qn_type` 更改。默认
为 L-BFGS，它对近似雅可比矩阵提供对称更新。该迭代类似于线搜索牛顿方法。

拟牛顿方法支持使用非线性预条件器，该预条件器可通过 `SNESGetNPC()` 获得并随后配置；也可通过以下选项配置：
`SNES`、`KSP` 和 `PC` 选项，使用选项数据库前缀 `-npc_`。

```{list-table} PETSc 拟牛顿求解器
:name: tab-qndefaults
:header-rows: 1

* - QN 方法
  - `SNESQNType`
  - 选项名称
  - 默认线搜索
* - L-BFGS
  - `SNES_QN_LBFGS`
  - `lbfgs`
  - `SNESLINESEARCHCP`
* - “Good” Broyden
  - `SNES_QN_BROYDEN`
  - `broyden`
  - `SNESLINESEARCHNONE`
* - “Bad” Broyden
  - `SNES_QN_BADBROYDEN`
  - `badbroyden`
  - `SNESLINESEARCHSECANT`
```

还可以使用以下方式控制初始雅可比近似的形式

```
SNESQNSetScaleType(SNES snes, SNESQNScaleType stype);
```

并使用以下方式控制重启类型

```
SNESQNSetRestartType(SNES snes, SNESQNRestartType rtype);
```

### 全近似格式

非线性全近似格式（FAS）`SNESFAS`，是一种非线性多重网格方法。在每一层，有一个递归循环控制 `SNES` 实例，以及一个或两个充当（向上和向下）光滑器的非线性求解器。使用 `SNES` `DMDA` 接口设置的问题会自动粗化。FAS，`SNESFAS`，与线性多重网格 `PCMG` 略有不同，因为层级是递归构造的。然而，大部分接口是一一映射。此处我们描述“get”操作，并且可以假定每个操作都有对应的“set”操作。例如，层级中的层数可使用以下方式获取

```
SNESFASGetLevels(SNES snes, PetscInt *levels);
```

有四种 `SNESFAS` 循环类型：`SNES_FAS_MULTIPLICATIVE`、
`SNES_FAS_ADDITIVE`、`SNES_FAS_FULL` 和 `SNES_FAS_KASKADE`。该
类型可使用以下方式设置

```
SNESFASSetType(SNES snes, SNESFASType fastype);.
```

循环类型（V 为 1，W 为 2）可使用以下方式设置

```
SNESFASSetCycles(SNES snes, PetscInt cycles);.
```

与 `PCMG` 接口（如 {any}`sec_mg` 所述）非常相似，也有接口可用于获取各级的循环和光滑器。各级光滑器可通过以下方式访问

```
SNESFASGetSmoother(SNES snes, PetscInt level, SNES *smooth);
SNESFASGetSmootherUp(SNES snes, PetscInt level, SNES *smooth);
SNESFASGetSmootherDown(SNES snes, PetscInt level, SNES *smooth);
```

各级循环可通过以下方式访问

```
SNESFASGetCycleSNES(SNES snes, PetscInt level, SNES *lsnes);.
```

同样类似于 `PCMG`，某一层上的限制和延拓可通过以下方式获取

```
SNESFASGetInterpolation(SNES snes, PetscInt level, Mat *mat);
SNESFASGetRestriction(SNES snes, PetscInt level, Mat *mat);
```

此外，FAS 需要对类解变量进行特殊限制，称为注入。这可通过以下方式设置

```
SNESFASGetInjection(SNES snes, PetscInt level, Mat *mat);.
```

粗求解上下文可通过以下方式获取

```
SNESFASGetCoarseSolve(SNES snes, SNES *smooth);
```

`SNESFASSetUseCoarseCorrectionLineSearch()`，或选项
数据库键 `-snes_fas_use_coarse_correction_linesearch`，可用于在某些情况下改善 `SNESFAS` 对 `SNES_FAS_MULTIPLICATIVE` 循环的收敛性，而不是使用默认的全粗网格校正。选项前缀 `-fas_coarse_correction_` 可用于控制线搜索，或者可调用 `SNESFASGetCoarseCorrectionLineSearch()`，然后使用 `SNESLineSearch` API 更改线搜索。

### 非线性加性 Schwarz

非线性加性 Schwarz 方法（NASM）取若干局部非线性子问题，并行独立求解它们，并将这些解组合成一个新的近似解。

```
SNESNASMSetSubdomains(SNES snes, PetscInt n, SNES subsnes[], VecScatter iscatter[], VecScatter oscatter[], VecScatter gscatter[]);
```

允许用户创建这些局部子域。使用 `SNES` `DMDA` 接口设置的问题会自动分解。首先，对整个解的子域更新类型仅限于借用自 `PCASM` 的两种类型：`PC_ASM_RESTRICT`，以非重叠方式更新；以及 `PC_ASM_BASIC`，其中重叠更新被相加。这可通过以下方式设置

```
SNESNASMSetType(SNES snes, PCASMType type);.
```

`SNESASPIN` 是一种辅助 `SNES` 类型，用于设置一个非线性
预条件牛顿法，使用 NASM 作为预条件器。

## 通用选项

本节讨论适用于所有 `SNES` 求解器和问题类的选项与例程。我们特别关注收敛测试、监视例程以及用于检查导数计算的工具。

(sec_snesconvergence)=

### 收敛测试

非线性求解器的收敛可通过多种方式检测；如下文所述，用户甚至可以指定自定义测试。大多数非线性求解器使用 `SNESConvergedDefault()`，然而，`SNESNEWTONTR` 还使用特定于方法的附加收敛测试。收敛测试涉及若干参数，默认情况下这些参数被设置为应对广泛问题应合理的值。用户可使用以下一些例程和选项，针对手头问题自定义这些参数。

一种收敛性测试方法是当相邻迭代之间解的范数变化小于某个容差 `stol` 时宣布收敛。也可以根据函数的范数确定收敛。此类测试可以使用范数的绝对大小 `atol`，或相对于初始猜测的相对下降量 `rtol`。以下例程设置这些参数，这些参数用于许多默认的 `SNES` 收敛测试：

```
SNESSetTolerances(SNES snes, PetscReal atol, PetscReal rtol, PetscReal stol, PetscInt its, PetscInt fcts);
```

该例程还设置允许的非线性迭代最大次数 `its` 和函数求值最大次数 `fcts`。用于设置这些参数的相应选项数据库命令为：

- `-snes_atol atol`
- `-snes_rtol rtol`
- `-snes_stol stol`
- `-snes_max_it its`
- `-snes_max_funcs fcts`（使用 `unlimited` 表示不设最大值）

一个相关例程是 `SNESGetTolerances()`。`PETSC_CURRENT` 可用于任何参数，以表示应保留当前值；使用 `PETSC_DETERMINE` 恢复到创建对象时的默认值。

用户可以通过使用命令在 `SNES` 中设置自己的定制收敛测试

```
SNESSetConvergenceTest(SNES snes, PetscErrorCode (*test)(SNES snes, PetscInt it, PetscReal xnorm, PetscReal gnorm, PetscReal f, SNESConvergedReason reason, PetscCtx cctx), PetscCtx cctx, PetscCtxDestroyFn *destroy);
```

收敛测试例程的最后一个参数 `cctx` 表示可选的用户定义私有数据上下文。求解非线性方程组时，参数 `xnorm`、`gnorm` 和 `f` 分别是当前迭代点范数、当前步长范数和函数范数。`SNESConvergedReason` 应设置为正数表示收敛，负数表示发散。请参见 `include/petscsnes.h`，了解 `SNESConvergedReason` 的取值列表。

(sec_snesmonitor)=

### 收敛监控

默认情况下，`SNES` 求解器静默运行，不显示迭代信息。用户可以使用以下命令启动监控

```
SNESMonitorSet(SNES snes, PetscErrorCode (*mon)(SNES snes, PetscInt its, PetscReal norm, PetscCtx mctx), PetscCtx mctx, (PetscCtxDestroyFn *)*monitordestroy);
```

例程 `mon` 指定用户定义的监控例程，其中
`its` 和 `mctx` 分别表示迭代次数和一个
可选的用户定义上下文，用于监控例程的私有数据。参数 `norm` 是函数范数。

由 `SNESMonitorSet()` 设置的例程在非线性求解器内每次成功计算步长后调用一次。因此，用户可以将此例程用于任何应在解更新后完成的应用特定计算。选项 `-snes_monitor` 激活默认的 `SNES` 监控例程，
`SNESMonitorDefault()`，而 `-snes_monitor_lg_residualnorm` 绘制
残差范数收敛的简单折线图。

在运行时可以取消 `SNES` 的硬编码监控例程，方法是使用 `-snes_monitor_cancel`。

这些例程

```
SNESGetSolution(SNES snes, Vec *x);
SNESGetFunction(SNES snes, Vec *r, PetscCtxRt ctx, int(**func)(SNES, Vec, Vec, PetscCtx));
```

从 `SNES` 上下文中返回解向量和函数向量。例如，如果收敛测试需要解或函数的某些属性，而这些属性不是通过例程参数传入的，则这些例程很有用。

(sec_snesderivs)=

### 检查导数的准确性

由于手工编写用于雅可比矩阵求值的例程容易出错，`SNES` 提供了易于使用的支持，可将这些矩阵与有限差分版本进行检查。在最简单的比较形式中，用户可以使用选项 `-snes_test_jacobian` 在多个点比较矩阵。尽管并不详尽，该测试通常能发现明显问题。可以使用选项 `-snes_test_jacobian_view` 比较两个矩阵的元素，这会将两个矩阵打印到屏幕。

验证雅可比计算代码正确性的另一种方法是用有限差分或无矩阵变体 `-snes_fd` 或 `-snes_mf` 运行问题；参见 {any}`sec_fdmatrix` 或 {any}`sec_nlmatrixfree`。如果问题在这些矩阵近似下收敛良好，但在用户提供的例程下不收敛，则问题可能出在手工编码的矩阵上。请参见 {any}`sec_snesjacobian` 中关于在“预条件器”槽位 `Pmat` 中组装雅可比矩阵的说明。

一般而言，用户提供的 `MATSHELL` 雅可比矩阵的正确性可以用 `MatShellTestMultTranspose()` 和 `MatShellTestMult()` 检查。

用户提供的 `MATSHELL` 雅可比矩阵（通过 `TSSetRHSJacobian()`）的正确性可以用 `TSRHSJacobianTestTranspose()` 和 `TSRHSJacobianTest()` 检查，这些检查会检查矩阵转置向量乘积和矩阵乘积的正确性。从命令行，可以用以下方式检查这些：

- `-ts_rhs_jacobian_test_mult_transpose`
- `-mat_shell_test_mult_transpose_view`
- `-ts_rhs_jacobian_test_mult`
- `-mat_shell_test_mult_view`

## 不精确类牛顿方法

由于在 {math:numref}`newton` 内每次迭代精确求解线性牛顿方程组可能代价高昂，通常会引入修改，以显著降低这些开销，同时保留牛顿法的快速收敛性。不精确或截断牛顿技术使用迭代方案近似求解线性方程组。与使用直接法求解牛顿方程组相比，迭代方法的优点是需要较少的矩阵存储空间，并可能节省大量计算工作。在不精确牛顿方法类中，特别值得关注的是牛顿-Krylov 方法，其中用于求解牛顿方程组的辅助迭代技术选自 Krylov 子空间投影方法类。注意，在运行时用户可以设置 {any}`ch_ksp` 中讨论的任何线性求解器选项，例如 `-ksp_type ksp_type` 和
`-pc_type pc_method`，用于设置Krylov子空间和预条件器
方法。

对于非精确技术，会出现两级迭代，其中在每个全局或外层Newton迭代期间，执行线性求解器的一系列辅助内迭代。对辅助迭代方法在每个全局迭代中求解Newton系统的精度进行适当控制至关重要，因为这些内迭代决定了非精确Newton技术的渐近收敛速率。虽然必须充分求解Newton系统以保持Newton迭代的快速局部收敛，但使用过多的内迭代，尤其是当$\| \mathbf{x}_k - \mathbf{x}_* \|$较大时，既不必要也不经济。因此，所需内迭代次数通常随着Newton过程的推进而增加，从而使截断迭代逼近真实的Newton迭代。

一列非负数$\{\eta_k\}$可用于指示可变的收敛准则。在这种情况下，求解非线性方程组时，Newton过程的更新步骤保持不变，而线性方程组的直接求解被对该系统的迭代所取代，直到残差

$$
\mathbf{r}_k^{(i)} =  \mathbf{F}'(\mathbf{x}_k) \Delta \mathbf{x}_k + \mathbf{F}(\mathbf{x}_k)
$$

满足

$$
\frac{ \| \mathbf{r}_k^{(i)} \| }{ \| \mathbf{F}(\mathbf{x}_k) \| } \leq \eta_k \leq \eta < 1.
$$

这里$\mathbf{x}_0$是解的初始近似，并且
$\| \cdot \|$表示$\Re^n$中的任意范数。

默认情况下，使用恒定的相对收敛容差来求解以下类Newton方法中的辅助线性方程组：
`SNES`。在求解非线性方程组时，可以改为
采用Eisenstat和Walker {cite}`ew96`的技术，在每个非线性求解器步骤计算$\eta_k$，通过使用选项`-snes_ksp_ew`。此外，通过添加自己的
`KSP`收敛检验（见{any}`sec_convergencetests`），就可以轻松创建自己的、
依赖于问题的内收敛检验。

(sec_nlmatrixfree)=

## 无矩阵方法

`SNES`类完全支持无矩阵方法。Jacobian求值例程中指定的矩阵不必是常规矩阵；相反，它们可以指向实现特定无矩阵方法所需的数据。*仅*当线性方程组由迭代方法求解并结合无预条件（`PCNONE`或`-pc_type` `none`）、用于构造预条件器的用户提供矩阵，或用户提供的预条件器外壳（`PCSHELL`，在{any}`sec_pc`中讨论）时，才允许无矩阵变体；也就是说，显然无矩阵方法不能与直接求解器、近似因子分解或需要访问显式矩阵元素的其他预条件器一起使用。

用户可以使用以下例程创建供`SNES`内使用的无矩阵上下文：

```
MatCreateSNESMF(SNES snes, Mat *mat);
```

该例程创建Krylov空间迭代方法{cite}`brownsaad:90`中出现的矩阵-向量乘积所需的数据结构。默认的`SNES`无矩阵近似也可以通过以下命令调用：
`-snes_mf`。或者，可以保留用户提供的Jacobian
预条件器，但使用选项`-snes_mf_operator`将用户提供的Jacobian矩阵替换为默认的无矩阵变体。

`MatCreateSNESMF()`使用

```
MatCreateMFFD(Vec x, Mat *mat);
```

它也可以直接用于需要无矩阵矩阵但未使用`SNES`的用户。

用户可以使用以下命令设置一个参数来控制Jacobian-向量乘积近似：

```
MatMFFDSetFunctionError(Mat mat, PetscReal rerror);
```

参数`rerror`应设置为函数求值中相对误差的平方根，$e_{rel}$；默认值是机器epsilon的平方根（双精度下约为$10^{-8}$），这假定函数按完整浮点精度求值。该参数也可以通过`-mat_mffd_err err`从选项数据库设置。

此外，PETSc提供了注册新例程以计算差分参数（$h$）的方法；参见以下手册页：
`MatMFFDSetType()`和`MatMFFDRegister()`。我们目前提供两种
可通过`-mat_mffd_type (ds|wp)`访问的默认例程。对于默认方法，有一个“调优”参数，通过以下方式设置：

```
MatMFFDDSSetUmin(Mat mat, PetscReal umin);
```

该参数`umin`（或$u_{min}$）有点复杂；其默认值为$10^{-6}$。其命令行形式为`-mat_mffd_umin umin`。

Jacobian-向量乘积通过以下公式近似：

$$
F'(u) a \approx \frac{F(u + h \, a) - F(u)}{h}
$$

其中$h$通过以下方式计算：

$$
h = e_{\text{rel}} \cdot \begin{cases}
u^{T}a/\lVert a \rVert^2_2                                 & \text{if $|u^T a| > u_{\min} \lVert a \rVert_{1}$} \\
u_{\min} \operatorname{sign}(u^{T}a) \lVert a \rVert_{1}/\lVert a\rVert^2_2  & \text{otherwise}.
\end{cases}
$$

该方法取自Brown和Saad {cite}`brownsaad:90`。第二种方法取自Walker和Pernice，{cite}`pw98`，通过以下方式计算$h$：

$$
\begin{aligned}
        h = \frac{\sqrt{1 + \|u\|}e_{rel}}{\|a\|}\end{aligned}
$$

它没有可调参数，但请注意，在非线性求解内部，对于整个*线性*迭代过程，$u$不会改变，因此$\sqrt{1 + \|u\|}$只需计算一次。该信息可以通过以下选项设置：

```
MatMFFDWPSetComputeNormU(Mat, PetscBool);
```

或`-mat_mffd_compute_normu (true|false)`。该信息用于消除这些参数的冗余计算，从而减少集合操作数量并提高应用程序代码的效率。对于带左预条件器的PETSc GMRES求解器，这会自动进行。

还可以监控通过例程计算得到的差分参数 h

```
MatMFFDSetHHistory(Mat, PetscScalar *, int);
MatMFFDResetHHistory(Mat, PetscScalar *, int);
MatMFFDGetH(Mat, PetscScalar *);
```

我们在{any}`ex3.c <snes_ex3>`中给出了使用无矩阵方法的明确示例。注意，通过使用选项`-snes_mf`，可以轻松地将任何`SNES`代码转换为使用不带预条件器的无矩阵 Newton-Krylov 方法。如本例所示，
`SNESSetFromOptions()`必须在`SNESSetJacobian()`*之后*被调用，以
启用用户指定雅可比与默认`SNES`无矩阵形式之间的运行时切换。

(snes_ex3)=

:::{admonition} 清单：`src/snes/tutorials/ex3.c`
```{literalinclude} /../src/snes/tutorials/ex3.c
:end-before: /*TEST
```
:::

表{any}`tab-jacobians`总结了`SNES`支持的各种矩阵情形。特别地，允许不同的线性方程组矩阵和预条件矩阵，以及无矩阵预条件器和应用程序提供的预条件器。如果{any}`ex3.c <snes_ex3>`以选项`-snes_mf`和`-user_precond`运行，则它使用矩阵-向量乘法的无矩阵应用以及用户提供的无矩阵雅可比。

```{list-table} 雅可比选项
:name: tab-jacobians

* - 矩阵用途
  - 常规矩阵格式
  - 无矩阵版本
* - 雅可比矩阵
  - 使用`MatCreate()`$^*$创建矩阵。使用用户定义的例程$^\dagger$组装矩阵
  - 使用`MatCreateShell()`创建矩阵。使用`MatShellSetOperation()`设置各种矩阵操作，或使用`MatCreateMFFD()`或`MatCreateSNESMF()`。
* - 用于构造预条件器的矩阵
  - 使用`MatCreate()`$^*$创建矩阵。使用用户定义的例程$^\dagger$组装矩阵
  - 使用`SNESGetKSP()`和`KSPGetPC()`访问`PC`，然后使用`PCSetType(pc, PCSHELL)`，随后使用`PCShellSetApply()`。
```

$^*$ 使用通用`MatCreate()`或特定于格式的变体，例如`MatCreateAIJ()`。

$^\dagger$ 使用`SNESSetJacobian()`或使用`DM`变体（例如`DMDASNESSetJacobianLocal()`）设置用户定义的矩阵构造例程

SNES还提供了一些集成度较低的代码，用于利用自动计算的函数噪声度量来应用无矩阵有限差分。这可以通过`-snes_mf_version 2`选择；它不使用`MatCreateMFFD()`，但具有类似的选项，这些选项以
`-snes_mf_`而不是`-mat_mffd_`开头。注意，这个替代前缀**only**适用于版本 2 差分。

(sec_fdmatrix)=

## 有限差分雅可比近似

PETSc提供了一些工具，用于帮助通过有限差分高效地近似雅可比矩阵。这些工具旨在用于某些情形：无法解析地计算雅可比矩阵，并且由于条件数非常差，无矩阵方法在没有预条件器时效果不佳。该近似需要几个步骤：

- 首先，对（尚未构建的）雅可比矩阵的列进行着色，
  使得相同颜色的列不共享任何公共行。
- 接下来，创建一个`MatFDColoring`数据结构，该结构将
  稍后用于实际计算雅可比。
- 最后，告诉`SNES`的非线性求解器使用
  `SNESComputeJacobianDefaultColor()`例程来计算
  雅可比。

下面给出了一个演示此过程的代码片段。

```
ISColoring    iscoloring;
MatFDColoring fdcoloring;
MatColoring   coloring;

/*
  This initializes the nonzero structure of the Jacobian. This is artificial
  because clearly if we had a routine to compute the Jacobian we wouldn't
  need to use finite differences.
*/
FormJacobian(snes, x, &J, &J, &user);

/*
   Color the matrix, i.e. determine groups of columns that share no common
  rows. These columns in the Jacobian can all be computed simultaneously.
*/
MatColoringCreate(J, &coloring);
MatColoringSetType(coloring, MATCOLORINGSL);
MatColoringSetFromOptions(coloring);
MatColoringApply(coloring, &iscoloring);
MatColoringDestroy(&coloring);
/*
   Create the data structure that SNESComputeJacobianDefaultColor() uses
   to compute the actual Jacobians via finite differences.
*/
MatFDColoringCreate(J, iscoloring, &fdcoloring);
ISColoringDestroy(&iscoloring);
MatFDColoringSetFunction(fdcoloring, (MatFDColoringFn *)FormFunction, &user);
MatFDColoringSetFromOptions(fdcoloring);

/*
  Tell SNES to use the routine SNESComputeJacobianDefaultColor()
  to compute Jacobians.
*/
SNESSetJacobian(snes, J, J, SNESComputeJacobianDefaultColor, fdcoloring);
```

当然，我们有点作弊。如果我们没有用于计算雅可比的解析公式，那么我们如何知道其非零结构以便对其进行着色？确定该结构取决于问题，但幸运的是，对于大多数结构化网格问题
（PETSc最初就是为这类问题设计的）如果人们
知道用于非线性函数的模板，通常就可以相当容易地获得矩阵中非零元位置的估计。在非结构化情形中这更难，但通常可以根据网格拓扑和自由度分布知道非零项所在位置。如果对非结构化网格使用`DMPlex`（{any}`ch_unstructured`），则非零位置将在`DMCreateMatrix()`中被标识，并且可以使用上述过程。大多数用于非结构化网格的外部软件包都具有类似功能。

不一定需要使用`MatColoring`对象来确定着色。例如，如果可以直接对网格进行着色（不使用关联矩阵），那么该着色可以提供给
`MatFDColoringCreate()`。注意，用户必须始终预设
矩阵中的非零结构，无论使用哪种着色例程。

PETSc提供了以下着色算法，可以使用`MatColoringSetType()`或通过命令行参数`-mat_coloring_type`选择。

```{list-table}
:header-rows: 1

* - 算法
  - `MatColoringType`
  - `-mat_coloring_type`
  - 并行
* - smallest-last {cite}`more84`
  - `MATCOLORINGSL`
  - `sl`
  - 否
* - largest-first {cite}`more84`
  - `MATCOLORINGLF`
  - `lf`
  - 否
* - incidence-degree {cite}`more84`
  - `MATCOLORINGID`
  - `id`
  - 否
* - Jones-Plassmann {cite}`jp:pcolor`
  - `MATCOLORINGJP`
  - `jp`
  - 是
* - Greedy
  - `MATCOLORINGGREEDY`
  - `greedy`
  - 是
* - Natural（每列1种颜色）
  - `MATCOLORINGNATURAL`
  - `natural`
  - 是
* - Power（$A^k$后接1着色）
  - `MATCOLORINGPOWER`
  - `power`
  - 是
```

至于雅可比的无矩阵计算（{any}`sec_nlmatrixfree`），有两个参数影响

```
MatFDColoringSetParameters(MatFDColoring fdcoloring, PetscReal rerror, PetscReal umin);
```

参数`rerror`是函数求值中相对误差$e_{rel}$的平方根；默认值是机器epsilon的平方根（双精度下约为$10^{-8}$），这假定函数求值近似达到浮点精度。第二个参数`umin`稍复杂；其默认值为$10^{-6}$。雅可比矩阵的第$i$列（记作$F_{:i}$）由以下公式近似：

$$
F'_{:i} \approx \frac{F(u + h \, dx_{i}) - F(u)}{h}
$$

其中 $h$ 通过以下方式计算：

$$
h = e_{\text{rel}} \cdot \begin{cases}
u_{i}             &    \text{if $|u_{i}| > u_{\min}$} \\
u_{\min} \cdot \operatorname{sign}(u_{i})  & \text{otherwise}.
\end{cases}
$$

用于 `MATMFFD_DS`，或：

$$
h = e_{\text{rel}} \sqrt{\|u\|}
$$

用于 `MATMFFD_WP`（默认）。这些参数可通过选项数据库使用以下方式设置

```
-mat_fd_coloring_err err
-mat_fd_coloring_umin umin
-mat_fd_type htype
```

注意，`MatColoring` 类型 `MATCOLORINGSL`、`MATCOLORINGLF` 和
`MATCOLORINGID` 是串行算法。`MATCOLORINGJP` 和
`MATCOLORINGGREEDY` 是并行算法，尽管在实践中它们
可能比串行算法创建更多颜色。如果通过并行算法或对离散化的了解合理地计算着色 `iscoloring`，则例程 `MatFDColoringCreate()` 是可扩展的。下面给出了针对二维分布式数组的示例，该示例使用工具例程 `DMCreateColoring()`。

```
DMCreateColoring(dm, IS_COLORING_GHOSTED, &iscoloring);
MatFDColoringCreate(J, iscoloring, &fdcoloring);
MatFDColoringSetFromOptions(fdcoloring);
ISColoringDestroy(&iscoloring);
```

注意，例程 `MatFDColoringCreate()` 目前仅支持 AIJ 和 BAIJ 矩阵格式。

(sec_vi)=

## 变分不等式

`SNES` 还可以求解带有盒式（边界）约束的（微分）变分不等式。
这些是带有对部分或全部变量的附加不等式约束的非线性代数方程组：
$L_i \le u_i \le H_i$。例如，压力变量不能为负。
部分或全部下界可以是负无穷（用 `SNES_VI_NINF` 向 PETSc 表示），部分或全部上界可以是无穷（用 `SNES_VI_INF` 表示）。这些命令

```
SNESVISetVariableBounds(SNES snes, Vec L, Vec H);
SNESVISetComputeVariableBounds(SNES snes, PetscErrorCode (*compute)(SNES, Vec, Vec))
```

用于表明正在求解变分不等式。带有盒式约束的问题可以用缩减空间、`SNESVINEWTONRSLS` 和半光滑 `SNESVINEWTONSSLS` 求解器求解。

缩减空间方法也称为活动集方法，以体现这样的思想：在每个牛顿步中，求解缩减空间（非活动变量集，即未被活动约束保持在边界上的变量）上的一个线性问题以产生更新。关于算法所使用的（非）活动集的简明定义，参见 `SNESVINEWTONRSLS`。

选项 `-snes_vi_monitor`、`-snes_vi_monitor_residual` 和 `-snes_vi_monitor_active` 可开启对与边界相关的活动集的额外监控。

选项 `-snes_vi_type` 允许从多个 VI 求解器中进行选择，默认求解器是首选。

`SNESLineSearchSetPreCheck()` 和 `SNESLineSearchSetPostCheck()` 也可用于控制属性
用于由 `SNES` 选择的步。

(sec_snespc)=

## 非线性预条件

非线性预条件的数学框架在 {cite}`bruneknepleysmithtu15` 中有详细说明。PETSc 中的非线性预条件涉及使用内部 `SNES` 实例来定义外部 `SNES` 实例的步。内部实例可使用以下方式提取

```
SNESGetNPC(SNES snes, SNES *npc);
```

并可使用 `-npc_` 前缀传递运行时选项。非线性预条件有两种形式：左和右。可通过 `-snes_npc_side` 或 `SNESSetNPCSide()` 更改侧。左非线性预条件将非线性函数重新定义为非线性预条件器 $\mathbf{M}$ 的作用；

$$
\mathbf{F}_{M}(x) = \mathbf{M}(\mathbf{x},\mathbf{b}) - \mathbf{x}.
$$

右非线性预条件将非线性函数重新定义为作用于非线性预条件器作用上的函数；

$$
\mathbf{F}(\mathbf{M}(\mathbf{x},\mathbf{b})) = \mathbf{b},
$$

这可以解释为通过外部加速使预条件器进入解的“触手可及之处”。

此外，求解器组合的基本模式可通过以下方式使用
`SNESType` `SNESCOMPOSITE`。这允许两个或更多 `SNES`
实例可通过加法或乘法组合。通过命令行，一组`SNES`类型可作为逗号分隔列表参数传给`-snes_composite_sneses`。有加法
（`SNES_COMPOSITE_ADDITIVE`）、带最优阻尼的加法
（`SNES_COMPOSITE_ADDITIVEOPTIMAL`）和乘法
（`SNES_COMPOSITE_MULTIPLICATIVE`）变体，可通过以下方式设置

```
SNESCompositeSetType(SNES, SNESCompositeType);
```

可使用以下方式向复合求解器添加新的子求解器

```
SNESCompositeAddSNES(SNES, SNESType);
```

并可使用以下方式访问

```
SNESCompositeGetSNES(SNES, PetscInt, SNES *);
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```
