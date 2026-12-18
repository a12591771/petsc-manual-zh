(ch_tao)=

# TAO：优化求解器

高级优化工具包（TAO）专注于在高性能体系结构上求解大规模优化问题的算法。可用的方法包括

- {any}`sec_tao_leastsquares`
- {any}`sec_tao_quadratic`
- {any}`sec_tao_unconstrained`
- {any}`sec_tao_bound`
- {any}`sec_tao_constrained`
- {any}`sec_tao_complementary`
- {any}`sec_tao_pde_constrained`

(sec_tao_getting_started)=

## 入门：一个简单的 TAO 示例

为帮助立即开始使用 TAO，我们介绍一个简单的单处理器示例。请阅读 {any}`sec_tao_solvers` 以更深入地讨论 TAO 求解器的使用。{any}`below <tao_example1>` 中给出的代码最小化由下式定义的扩展 Rosenbrock 函数 $f: \mathbb R^n \to \mathbb R$

$$
f(x) = \sum_{i=0}^{m-1} \left( \alpha(x_{2i+1}-x_{2i}^2)^2 + (1-x_{2i})^2 \right),
$$

其中 $n = 2m$ 是变量个数。请注意，虽然我们使用 C 语言介绍 TAO 软件，但该软件包可用于 C++、Fortran 和 Python。{any}`ch_fortran` 讨论了有关 Fortran 使用的其他问题。

{any}`the example <tao_example1>` 中的代码包含编写大多数 TAO 程序所需的许多组件，因此展示了复杂优化问题中存在的特性。请注意，出于展示目的，我们省略了一些非必要的代码行，以及该例程所需的（必要）代码
`FormFunctionGradient`，它计算函数值和梯度，以及
`FormHessian` 的代码，它计算 Rosenbrock 函数的 Hessian 矩阵。完整代码可在
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/rosenbrock1.c.html">\$TAO_DIR/src/unconstrained/tutorials/rosenbrock1.c</a>.
以下各节注释 {any}`the example <tao_example1>` 中的代码行。

(tao_example1)=

:::{admonition} 清单：`src/tao/unconstrained/tutorials/rosenbrock1.c`
```{literalinclude} /../src/tao/unconstrained/tutorials/rosenbrock1.h
:prepend: '#include <petsctao.h>'
:start-at: typedef struct
:end-at: static PetscErrorCode AppCtxCreateHessianMatrices
```

```{literalinclude} /../src/tao/unconstrained/tutorials/rosenbrock1.c
:start-at: static PetscErrorCode FormFunctionGradient
:end-at: PetscFinalize
:append: return 0;}
```
:::

(sec_tao_workflow)=

## TAO 工作流程

许多 TAO 应用将遵循一组有序的过程来求解优化问题：用户创建一个 `Tao` 上下文并选择一个默认算法。随后设置回调例程以及向量
（`Vec`）和矩阵（`Mat`）数据结构。这些
回调例程将用于计算目标函数、梯度以及可能的 Hessian 矩阵。然后用户调用 TAO 求解优化问题，最后销毁 `Tao` 上下文。下面列出了使用 TAO 执行这些步骤所需的函数。

```
TaoCreate(MPI_Comm comm, Tao *tao);
TaoSetType(Tao tao, TaoType type);
TaoSetSolution(Tao tao, Vec x);
TaoSetObjectiveAndGradient(Tao tao, Vec g, PetscErrorCode (*FormFGradient)(Tao, Vec, PetscReal*, Vec, PetscCtx), PetscCtx ctx);
TaoSetHessian(Tao tao, Mat H, Mat Hpre, PetscErrorCode (*FormHessian)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx ctx);
TaoSolve(Tao tao);
TaoDestroy(Tao tao);
```
TAO 支持通过 `TaoTerm` 对象对若干不同函数（称为项）求和来构造目标函数。通过 `TaoTerm`，用户可以定义一个或多个目标函数“项”。例如，考虑一个数据失配项和一个正则化项，它们各自提供目标函数、梯度和可选的 Hessian 例程。TAO 在运行时自动组合（求和）这些项，以形成总体目标函数及其导数。这种方法促进代码复用，便于修改缩放参数，并简化了天然表示为各项贡献之和的复杂问题。此外，它还允许轻松实现利用目标函数求和结构的高效优化算法。请参见 {any}`sec_tao_term` 以获取有关 `TaoTerm` 对象的更多信息。

请注意，通过函数所选的求解器算法
`TaoSetType()` 可以在运行时通过使用选项
数据库覆盖。通过此数据库，用户不仅可以选择最小化方法（例如，有限内存变尺度法、共轭梯度法、带线搜索或信赖域的牛顿法），还可以规定收敛容差、设置各种监视例程、设置求解线性方程组的迭代方法和预条件器，等等。有关 TAO 中可用的求解器方法的更多信息，请参见 {any}`sec_tao_solvers`。

### 头文件

用 C/C++ 编写的 TAO 应用应包含语句

```
#include <petsctao.h>
```

在每个使用 TAO 库中例程的文件中。

### 创建与销毁

可以通过调用

```
TaoCreate(MPI_Comm, Tao*);
```

例程来创建 TAO 求解器。与创建 PETSc 向量和矩阵对象非常相似，第一个参数是 MPI *通信器*。MPI [^mpi] 通信器表示一组处理器，将用于计算目标函数、计算约束并提供导数信息。当只使用一个处理器时，可以在不了解 MPI 的情况下使用通信器 `PETSC_COMM_SELF`。即使是并行用户也只需熟悉消息传递和分布式内存计算的基本概念。大多数在并行环境中运行 TAO 的应用可以使用通信器 `PETSC_COMM_WORLD` 来表示一次运行中 PETSc 已知的所有进程。

例程

```
TaoSetType(Tao, TaoType);
```

可用于设置 TAO 用来求解应用的算法。以下各节将讨论各种类型的 TAO 求解器以及标识它们的标志。应根据所求解的问题仔细选择求解方法。例如，一些求解器适用于无约束问题，而另一些求解器则识别问题中的约束并相应处理。用户还必须了解可用的导数信息。一些求解器需要二阶信息，而另一些求解器只需要梯度或函数信息。命令行选项 `-tao_type` 后跟 TAO 方法将覆盖由第二个参数指定的任何方法。例如，命令行选项 `-tao_type bqnls` 将为有界约束问题指定有限内存拟牛顿线搜索方法。请注意，`TaoType` 变量是一个字符串，在应用程序中需要引号，但在命令行上不需要引号。

每个已创建的 TAO 求解器也应被销毁，方法是使用

```
TaoDestroy(Tao tao);
```

该命令。该例程释放求解器使用的内部数据结构。

### 命令行选项

TAO 求解器的附加选项可从命令行通过使用

```
TaoSetFromOptions(Tao)
```

该例程进行设置。当用户在命令行中包含 `-help` 选项时，该命令还提供有关运行时选项的信息。

除了所有 TAO 求解器共有的通用命令行选项外，每个 TAO 方法还实现其自身的专用选项。有关更多详细信息，请参阅各个方法的文档。

### 定义变量

在所有优化求解器中，应用程序必须提供适当维度的 `Vec` 对象来表示变量。求解器将克隆此向量，以在求解器内创建额外的工作空间。如果此向量分布在多个处理器上，则它应具有能够高效进行缩放、内积和函数求值的并行分布。可通过使用

```
TaoSetSolution(Tao, Vec);
```

该例程将此向量传递给应用程序对象。使用该例程时，应用程序应在调用 TAO 求解器之前，用优化问题的近似解初始化该向量。此向量将由 TAO 求解器用于存储解。在应用程序的其他位置，可通过使用

```
TaoGetSolution(Tao, Vec*);
```

该例程从应用程序对象中获取此解向量。该例程在第二个参数中接收一个 `Vec` 的地址，并将其设置为应用程序中使用的解向量。

(sec_tao_callbacks)=

### 用户定义的回调例程

一个 `Tao` 必须能够对一个函数求值以便优化它；取决于所选的求解器，它还可能需要对梯度向量和 Hessian 矩阵求值。TAO 为用户提供两种指定此信息的方式：使用用于求值操作的回调函数
（本节中描述）直接提供给 `Tao` 对象，或使用 `TaoTerm` 对象，
这些对象封装函数和导数（见 {any}`sec_tao_term`）。

#### 应用上下文

编写 TAO 应用程序可能需要使用*应用上下文*。应用上下文是由应用程序开发人员定义的结构或对象，被传递到同样由应用程序开发人员编写的例程中，并在该例程内用于执行其所述任务。

例如，一个用于计算目标函数的例程可能需要参数、工作向量和其他信息。此信息可能特定于某个应用程序并且是计算目标所必需的，可以收集到单个结构中，并用作该例程的一个参数。此结构的地址将被强制转换为 `(void*)` 类型，并在最后一个参数中传递给该例程。TAO 发行版中包含这些结构的许多示例。

此技术提供了若干优点。特别是，它允许 TAO 与应用程序之间采用统一接口。TAO 所需的基本信息出现在例程的参数中，而特定于某个应用程序及其实现的数据则限于一个不透明指针。例程可以访问在局部作用域之外创建的信息，而无需使用全局变量。TAO 求解器和应用程序对象绝不会访问此结构，因此应用程序开发人员可以完全自由地定义它。如果应用程序不需要此类结构，则可以使用 NULL 指针。

(sec_tao_fghj)=

#### 目标函数和梯度例程

最小化目标函数的 TAO 求解器要求应用程序计算目标函数。某些求解器还可能要求应用程序计算目标函数的导数。执行这些计算的例程必须向应用程序对象标识，并且必须遵循严格的调用顺序。

例程应遵循以下形式

```
PetscErrorCode EvaluateObjective(Tao, Vec, PetscReal*, PetscCtx);
```

以便计算目标函数
$f: \, \mathbb R^n \to \mathbb R$。第一个参数是 TAO
求解器对象，第二个参数是标识应在何处计算目标的 $n$ 维向量，第四个参数是应用程序上下文。此例程应使用第三个参数返回在第二个参数中的向量所指定的点处计算得到的目标值。

此例程和应用程序上下文应通过使用

```
TaoSetObjective(Tao, PetscErrorCode(*)(Tao, Vec, PetscReal*, PetscCtx), PetscCtx);
```

该例程传递给应用程序对象。此例程中的第一个参数是 TAO 求解器对象，第二个参数是指向计算目标的例程的函数指针，第三个参数是指向适当应用程序上下文的指针。尽管最后一个参数可以指向任何内容，但它必须强制转换为 `(void*)` 类型。此指针将在计算目标的例程的第四个参数中传递回开发人员。在此例程中，可以将该指针强制转换回适当的类型。发行版中提供了这些结构及其用法的示例。

许多TAO求解器还要求应用程序提供梯度信息 目标函数的梯度以类似方式指定。计算梯度的例程应具有如下调用序列

```
PetscErrorCode EvaluateGradient(Tao, Vec, Vec, PetscCtx);
```

其中第一个参数是TAO求解器对象，第二个参数是变量向量，第三个参数是梯度向量，第四个参数是用户定义的应用上下文。此例程中只有第三个参数与计算目标函数的例程中的参数不同。传入此例程时，梯度向量中的数值没有意义，但在例程结束时，它们应表示指定点处目标的梯度。此例程以及用户定义的指针可以通过使用以下内容传递给应用对象

```
TaoSetGradient(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

例程。在此例程中，第一个参数是Tao对象，第二个参数是用于保存计算所得梯度的可选向量，第三个参数是函数指针，第四个对象是应用上下文，强制转换为`(void*)`。

TAO还允许用户在同一例程中计算函数和梯度，而不是在单独的例程中计算目标及其梯度。事实上，当函数和梯度信息可以在同一例程中计算时，一些求解器效率更高。这些例程应遵循如下形式

```
PetscErrorCode EvaluateFunctionAndGradient(Tao, Vec, PetscReal*, Vec, PetscCtx);
```

其中第一个参数是TAO求解器，第二个参数指向用于计算函数和梯度的输入向量。第三个参数应返回函数值，第四个参数应返回梯度向量。第五个参数是指向用户定义上下文的指针。此上下文和例程名称应通过以下调用设置

```
TaoSetObjectiveAndGradient(Tao, Vec PetscErrorCode (*)(Tao, Vec, PetscReal*, Vec, PetscCtx), PetscCtx);
```

其中参数是TAO应用、用于保存计算所得梯度的可选向量、函数指针以及指向用户定义上下文的指针。

TAO示例问题演示了这些应用上下文的使用，以及函数、梯度和Hessian计算例程的具体实例。所有这些例程在成功完成后应返回`PETSC_SUCCESS`；如果函数在该点未定义或发生错误，则应返回非零整数。

(sec_tao_matrixfree)=

#### Hessian计算

一些优化算法还要求用户提供Hessian矩阵。计算Hessian的例程应具有如下形式

```
PetscErrorCode EvaluateHessian(Tao, Vec, Mat, Mat, PetscCtx);
```

其中此例程的第一个参数是TAO求解器对象。第二个参数是应计算Hessian的点。第三个参数是Hessian矩阵，第六个参数是用户定义的上下文。由于Hessian矩阵通常用于求解线性方程组，因此通常需要该矩阵的预条件器。第四个参数是将用于预条件线性方程组的矩阵；在大多数情况下，此矩阵将与Hessian矩阵相同。第五个参数是用于在例程中设置Hessian矩阵和线性求解器的标志
`KSPSetOperators()`.

可以通过调用以下例程来设置Hessian计算例程

```
TaoSetHessian(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx);
```

例程。第一个参数是TAO求解器对象。第二个和第三个参数分别是将存储Hessian的Mat对象以及将用于预条件的Mat对象
（它们可以相同）。第四个参数是用于
计算Hessian的函数，第五个参数是指向用户定义上下文的指针，强制转换为`(void*)`。

##### 有限差分

有限差分近似可用于计算目标函数的梯度和Hessian。这些近似会显著减慢求解速度，主要推荐用于检查手写梯度和Hessian的准确性。这些例程是

```
TaoDefaultComputeGradient(Tao, Vec, Vec, PetscCtx);
```

和

```
TaoDefaultComputeHessian(Tao, Vec, Mat, Mat, PetscCtx);
```

分别。它们可以通过使用`TaoSetGradient()`和
`TaoSetHessian()`来设置，或通过选项数据库使用
选项`-tao_fdgrad`和`-tao_fd`分别设置。

如果已知矩阵的着色，则可以提高有限差分Hessian的效率。如果应用程序员创建PETSc `MatFDColoring`对象，则可以通过将Hessian计算例程设置为以下内容将其应用于有限差分近似

```
TaoDefaultComputeHessianColor(Tao, Vec, Mat, Mat, PetscCtx);
```

并将`MatFDColoring`对象作为最后一个（`void *`）参数传给`TaoSetHessian()`。

还可以使用有限差分近似直接检查梯度和/或Hessian计算例程的正确性。此过程可以通过在命令行中使用特殊的TAO求解器`tao_fd_test`以及选项`-tao_test_gradient`或`-tao_test_hessian`来启动。

##### 无矩阵方法

TAO还支持无矩阵方法。Hessian计算例程中指定的矩阵不必是常规矩阵；相反，它们可以指向实现特定无矩阵方法所需的数据。无矩阵变体*仅*在以下情况下允许：线性方程组通过迭代方法结合以下方式求解：无预条件（`PCNONE`或`-pc_type none`）、用户提供的用于构造预条件器的矩阵，或用户提供的预条件器外壳
(`PCSHELL`)。换句话说，无矩阵方法不能使用，如果
要采用直接求解器。有关使用无矩阵方法的详细信息见 {doc}`/manual/index`。

:::{figure} /images/manual/taofig.svg
:name: fig_taocallbacks

Tao 对 PETSc 的使用和回调
:::

(sec_tao_bounds)=

#### 约束

一些优化问题还会对变量或中间应用状态施加约束。用户通过适当的 TAO 接口函数和必要的回调例程来定义这些约束。

##### 变量边界

优化问题中最简单的一类约束是对变量施加下界或上界。表示每个变量下界和上界的向量可通过

```
TaoSetVariableBounds(Tao, Vec, Vec);
```

命令设置。第一个向量和第二个向量应分别包含下界和上界。当某个变量不存在上界或下界时，可将该边界设为 `PETSC_INFINITY` 或 `PETSC_NINFINITY`。设置两个边界向量后，可通过命令 `TaoGetVariableBounds()` 访问它们。

由于并非所有求解器都能识别变量上的边界约束，用户必须谨慎选择能够识别这些边界的求解器。

(sec_tao_programming)=

##### 一般约束

一些 TAO 算法还支持将一般约束表示为优化变量的线性或非线性函数。这些约束既可以作为等式施加，也可以作为不等式施加。TAO 目前不区分线性约束和非线性约束，并通过相同的软件接口实现它们。

在等式约束情形下，TAO 假定约束形式为 $c_e(x) = 0$，并要求用户实现一个回调例程，用于在给定的优化变量向量处计算 $c_e(x)$，

```
PetscErrorCode EvaluateEqualityConstraints(Tao, Vec, Vec, PetscCtx);
```

与之前的回调例程一样，第一个参数是 TAO 求解器对象。第二个和第三个参数分别是优化变量向量
（输入）和等式约束向量（输出）。最后一个
参数是指向用户定义应用程序上下文的指针，强制转换为
`(void*)`.

一般约束 TAO 算法还要求第二个用户回调函数来计算约束雅可比矩阵 $\nabla_x c_e(x)$，

```
PetscErrorCode EvaluateEqualityJacobian(Tao, Vec, Mat, Mat, PetscCtx);
```

其中第一个和最后一个参数与之前一样，是 TAO 求解器对象和应用程序上下文指针。第二个参数是进行计算时所处的优化变量向量。第三个和第四个参数分别是约束雅可比及其伪逆（可选）。伪逆是可选的；如果不可用，用户只需将其设置为约束雅可比本身即可。

然后使用以下接口函数将这些回调函数提供给 TAO 求解器

```
TaoSetEqualityConstraintsRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

和

```
TaoSetJacobianEqualityRoutine(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx, PetscCtx);
```

不等式约束假定形式为 $c_i(x) \geq 0$，并遵循与等式约束相同的工作流程，使用
`TaoSetInequalityConstraintsRoutine()` 和 `TaoSetJacobianInequalityRoutine()`
接口。

一些 TAO 算法可能采用另一种双侧
$c_l \leq c_i(x) \leq c_u$ 形式，并要求下界和上界
边界 $c_l$ 和 $c_u$ 通过
`TaoSetInequalityBounds(Tao, Vec, Vec)` 接口设置。请参阅
每个 TAO 算法的文档以了解更多详细信息。

(sec_tao_term)=

### TaoTerm：可组合的目标函数项

由 `Tao` 优化的目标函数可以是一个或多个项之和，其中每一项都提供各种评估例程，例如该项的目标值、梯度或 Hessian。在这里，我们将 `term` 定义为用于构成目标函数的基本可加单元，并配备适当的评估例程
（目标值、梯度和/或 Hessian）。

例如，Tikhonov 正则化（也称为岭回归）可以表示为 $f(x) + \beta \|x\|_2^2$。这可以看作两个项 $f(x)$ 和
$\beta \|x\|_2^2$.

每个 `TaoTerm` 封装了评估其自身贡献所需的例程；`Tao` 自动管理跨所有 `TaoTerm` 对象（位于 `Tao` 对象中）聚合（求和）值、梯度和/或 Hessian。这使用户能够修改项而不更改其基础 $f(x)$ 函数代码；例如，添加正则化。

每个 `TaoTerm` 表示一个参数化实值函数 $f(x; p)$，其解变量为 $x$，参数为 $p$。该接口包含用于评估 $f(x; p)$（`TaoTermComputeObjective()`）的方法，
$\nabla_x f(x; p)$（`TaoTermComputeGradient()` 和
`TaoTermComputeObjectiveAndGradient()`），以及 $\nabla_x^2 f(x; p)$
(`TaoTermComputeHessian()`).

#### 添加项、解空间、参数空间和映射矩阵

可以通过调用以下例程将 `TaoTerm` 添加到 `Tao` 对象：

```
TaoAddTerm(Tao, const char[], PetscReal, TaoTerm, Vec, Mat);
```

例程。第一个参数是 `Tao` 对象。第二个参数是 `TaoTerm` 的可选前缀。第三个参数是缩放系数 $\alpha$，第四个参数是 `TaoTerm`，用于添加到 `Tao` 对象。第五个和第六个参数分别是可选参数向量和可选映射矩阵。

如果 `Tao` 的当前目标函数为 $f(x)$，那么在调用 `TaoAddTerm()` 并传入缩放系数 $\alpha$、项 $g$、参数 $p$ 和映射 $A$ 后，目标函数变为

$$
f(x) + \alpha g(Ax; p).
$$

映射矩阵 $A$ 在求值前将 `Tao` 解向量 $x$ 变换到该项的解空间。例如，如果 `Tao` 解向量为
$x \in \mathbb{R}^n$ 和 $A \in \mathbb{R}^{m \times n}$，则 $Ax \in \mathbb{R}^m$
因此该项的解空间为 $\mathbb{R}^m$。如果未提供映射矩阵，则假定为单位矩阵，并且该项的解空间必须与 `Tao` 解空间匹配。使用映射矩阵时，参数空间可能取决于 $A$ 的行空间或列空间；参见每个 `TaoTermType` 的文档。

`Tao` 自动应用缩放和链式法则变换，对象为
梯度和 Hessian：

* 映射后的梯度：$\alpha A^T \nabla g(Ax; p)$

* 映射后的 Hessian：$\alpha A^T \nabla^2 g(Ax; p) A$

##### TaoTerm 的空间

每个 `TaoTerm` 都有两个向量空间：

* **解空间**——优化变量 $x$ 在 $f(x; p)$ 中的向量空间。
  其大小通过 `TaoTermSetSolutionSizes()` 设置，
  `TaoTermSetSolutionLayout()`，或 `TaoTermSetSolutionTemplate()`，并报告
  为 $N$（在 `TaoTermView()` 中）。

  如果使用映射矩阵 $A \in \mathbb{R}^{m \times n}$，则 $n$ 必须匹配
  `Tao` 解空间的维度，且 $m$ 必须匹配以下解空间：
  `TaoTerm`.

* **参数空间**——参数向量 $p$ 在 $f(x; p)$ 中的向量空间。
  参数是固定数据，*不*参与优化；它们被传递给
  求值例程（例如 `TaoTermComputeObjective()`）。其大小通过以下方式设置：
  `TaoTermSetParametersSizes()`、`TaoTermSetParametersLayout()`，或
  `TaoTermSetParametersTemplate()`，并报告为 $K$（在 `TaoTermView()` 中）。
  项是接受、要求还是忽略参数，由以下内容决定：
  `TaoTermSetParametersMode()`.
  某些 `TaoTermType`s 要求解空间和参数空间相关
  （例如，具有相同大小）；参见每种类型的文档。
  对于用户，为内置 `TaoTermType`s 设置参数空间通常
  不需要，除非针对 `TAOTERMSHELL`。

有关将映射矩阵与 `TaoTerm` 一起使用的示例，参见 {any}`the elastic net regularization example <tao_example2>`，其中演示了使用 `TAOTERMHALFL2SQUARED` 和映射矩阵来表示数据失配项。

#### 内置 TaoTerm 实现

TAO 提供了若干针对 `TaoTerm` 的内置实现：

* `TAOTERMCALLBACKS`：包装通过 `TaoSetObjective()`、`TaoSetGradient()`、`TaoSetObjectiveAndGradient()` 和 `TaoSetHessian()` 设置的回调函数。此类型在需要时于内部自动创建。它不接受参数，并且始终具有 `TAOTERM_PARAMETERS_NONE`。
* `TAOTERMHALFL2SQUARED`：$f(x;p) = \tfrac{1}{2} \|x - p\|_2^2$（参见 `TaoTermCreateHalfL2Squared()`。）
* `TAOTERML1`：$f(x;p) = \|x - p\|_1$（参见 `TaoTermCreateL1()`。）
* `TAOTERMQUADRATIC`：$f(x;p) = \tfrac{1}{2}(x - p)^T A (x - p)$，用于矩阵 $A$（参见 `TaoTermCreateQuadratic()`。）
* `TAOTERMSUM`：由 `TaoTerm`、$f(x;p) = \sum_i \alpha_i f(A_i x; p_i)$ 实现的其他项之和。
* `TAOTERMSHELL`：用户定义项的接口，参见 {any}`sec_tao_term_shell`。

#### 指定 TaoTerm 参数

$p$ 是参数函数 $f(x;p)$（由 `TaoTerm` 实现）的参数，在求值例程中作为参数传递。然而，对于某些项，省略参数会导致使用默认值 $p$。对于 `TAOTERMHALFL2SQUARED`，
`TAOTERML1` 和 `TAOTERMQUADRATIC`，默认值为 $p = 0$。通常，
`TaoTerm` 的参数行为由 `TaoTermSetParametersMode()` 决定：

* `TAOTERM_PARAMETERS_OPTIONAL`：如果为参数实参传递 `NULL`，则使用默认参数
* `TAOTERM_PARAMETERS_NONE`：该项不是参数化的，`NULL` 是唯一有效的参数实参
* `TAOTERM_PARAMETERS_REQUIRED`：参数是必需的，为参数实参传递 `NULL` 是错误的

#### 在 Tao 求解器中使用 TaoTerm

`TaoTerm` 可以设置为空的 `Tao` 对象，或添加到现有的
`Tao` 使用 `TaoAddTerm()`。`Tao` 对象的整个目标函数可以作为单个 `TaoTerm` 使用 `TaoGetTerm()` 检索，该函数返回该项及其缩放、参数和映射矩阵（如果有）。

目前，`TaoAddTerm()` 不支持有界 Newton 求解器（`TAOBNK`、`TAOBNLS`、`TAOBNTL`、`TAOBNTR` 和 `TAOBQNK`）。对于这些求解器，只能使用函数回调——`TaoSetObjective()`、`TaoSetGradient()`、`TaoSetObjectiveAndGradient()` 或 `TaoSetHessian()`。

例如：如果您已使用以下内容指定目标函数 $f(x)$：
`TaoSetObjectiveAndGradient()`，并且正则化器 $g(x;p)$ 由 `TaoTerm` 指定，
您可以使用以下方式创建目标函数 $f(x) + \alpha g(Ax; p)$：

```
PetscErrorCode (*f_obj_grad)(Tao, Vec, PetscReal *, Vec, void *);
void            *f_ctx;
PetscReal        alpha;
Mat              A;
TaoTerm          g;
Vec              gradient, p;
Tao              tao;

TaoSetObjectiveAndGradient(tao, gradient, f_obj_grad, f_ctx); // f(x)
TaoAddTerm(tao, "regularizer_", alpha, g, p, A);     // + alpha * g(A x ; p)
```

示例
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/elastic_net_regularization.c.html">\$TAO_DIR/src/unconstrained/tutorials/elastic_net_regularization.c</a>
使用此接口定义优化问题 $\min_x \tfrac{1}{2} \|Ax - b\|_W^2 + \lambda_2 \tfrac{1}{2}\|x\|_2^2 + \lambda_1 \|D x - y\|_1$：

(tao_example2)=

:::{admonition} 清单：`src/tao/unconstrained/tutorials/elastic_net_regularization.c`
```{literalinclude} /../src/tao/unconstrained/tutorials/elastic_net_regularization.c
:start-at: // the model term
:end-at: TaoSolve
```
:::

也可以从命令行向 `Tao` 求解器的目标函数添加正则化项。例如，弹性网络正则化器
$\frac{0.4}{2} \|x\|_2^2 + 0.7 \|x\|_1$ 可以通过以下选项添加：

```
-tao_add_terms ridge_,lasso_
-ridge_tao_term_type halfl2squared
-lasso_tao_term_type l1
-tao_term_sum_ridge_scale 0.4
-tao_term_sum_lasso_scale 0.7
```

在上文中，`ridge_` 和 `lasso_` 是 PETSc 选项前缀，并且可以是每个待添加项的任何唯一字符串。

当不止一个 `TaoTerm` 对象被设置为 `Tao`（或同时使用 `TaoSetObjective()` 和 `TaoAddTerm()`）时，内部会创建 `TaoTerm`（类型为 `TAOTERMSUM`），并且所有随后添加的 `TaoTerm` 对象都会存储在其中。考虑到这种结构，用户可以通过以下命令行选项逐步控制每个项：

```
// If you want to control how callbacks behave
-callbacks_tao_term_{hessian_mat_type, ...}

// If you want to control regularizers
-ridge_tao_term_{hessian_mat_type, ...}
-lasso_tao_term_{hessian_mat_type, ...}

// If you want to control scaling of each part
-tao_term_sum_{callbacks, ridge, lasso}_scale {number}
```

(sec_tao_term_shell)=

#### 用户定义的 TaoTerm 实现

用户定义的 `TaoTerm` 可以从函数回调定义，使用
`TAOTERMSHELL` 类型。此接口与 `TAOSHELL` 非常相似：
有一个单一的应用上下文，通过 `TaoTermShellSetContext()` 设置并通过 `TaoTermShellGetContext()` 获取，求值例程通过传递与它们所实现例程具有相同签名的函数回调来设置
（例如参见 `TaoTermShellSetObjectiveAndGradient()`）。
作为示例，
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c.html">\$TAO_DIR/src/unconstrained/tutorials/rosenbrock1_taoterm.c</a>
{any}`the example below <tao_example3>` 中演示了与 {any}`the first example <tao_example1>` 相同的 Rosenbrock 示例。

(tao_example3)=

:::{admonition} 清单：``src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c``
```{literalinclude} /../src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c
:start-at: static PetscErrorCode FormFunctionGradient
:end-at: PetscFinalize
:append: return 0;}
```
:::

#### 屏蔽 TaoTerm 求值

在某些情况下，对于给定的 `TAOTERMSUM`，用户可能只想要特定 `TaoTerm` 的某些求值（而不是计算所有求值并求和结果）。例如，在 `TAOTERMSUM` 由 `TAOTERMHALFL2SQUARED` 和 `TAOTERML1` 组成的情况下，
 但用户只需要对 `TAOTERML1` 进行目标函数求值，而不需要其梯度和 Hessian 求值。
在这种情况下，用户可对所需的求值操作进行 `mask`，通过 `TaoTermSumSetTermMask()`。屏蔽也可以通过命令行完成。例如，对于上述弹性网络正则化示例，用户可以使用以下选项屏蔽 `TAOTERML1` 的梯度和 Hessian 求值：

```
-tao_term_sum_lasso_mask gradient,hessian
```

### 求解

一旦应用程序和求解器设置完毕，求解通过调用

```
TaoSolve(Tao);
```

例程进行。下面我们讨论若干通用选项。

(sec_tao_customize)=

#### 收敛性

尽管 TAO 及其求解器设置了对许多问题有用的默认参数，但用户可能需要修改这些参数，以改变各种算法的行为和收敛性。

大多数算法的一个收敛准则涉及解中所需的精度位数。特别是，TAO 采用的收敛测试试图在约束误差小于 $\epsilon_{crtol}$ 且满足以下任一条件时停止

$$
\begin{array}{lcl}
\|g(X)\| &\leq& \epsilon_{gatol}, \\
\|g(X)\|/|f(X)| &\leq& \epsilon_{grtol}, \quad \text{or} \\
\|g(X)\|/|g(X_0)| &\leq& \epsilon_{gttol},
\end{array}
$$

其中 $X$ 是真实解的当前近似
$X^*$ 而 $X_0$ 是初始猜测。$X^*$ 是
未知的，因此 TAO 用梯度范数的平方或对偶间隙来估计 $f(X) - f(X^*)$。相对容差为
$\epsilon_{frtol}=0.01$ 表示两位有效数字是
目标函数中所期望的。每个求解器设置自己的收敛容差，但可以通过使用例程来更改
`TaoSetTolerances()`。另一组收敛容差会在以下情况下终止
求解器：当梯度函数（对于有界约束问题则为拉格朗日函数）的范数足够接近零时。

其他停止准则包括最大迭代次数，通过
`TaoSetMaximumIterations()` 或 `-tao_max_it` 设置，以及最大函数
求值次数，通过 `TaoSetMaximumFunctionEvaluations()` 或 `-tao_max_funcs` 设置。

#### 查看状态

要查看求解器的参数和性能统计信息，例程

```
TaoView(Tao tao)
```

可使用。该例程将向标准输出显示求解器所需的函数求值次数以及特定于求解器的其他信息。使用命令行选项 `-tao_view` 也可以产生相同的输出。

优化求解器的进度可以通过运行时选项 `-tao_monitor` 进行监控。尽管监控例程可以自定义，默认监控例程会将若干相关统计信息打印到屏幕。

用户还可以访问有关当前解的信息。当前迭代次数、目标函数值、梯度范数、不可行性范数和步长可以通过以下命令检索。

```
TaoGetSolutionStatus(Tao tao, PetscInt* iterate, PetscReal* f,
                  PetscReal* gnorm, PetscReal* cnorm, PetscReal* xdiff,
                  TaoConvergedReason* reason)
```

最后一个参数返回一个代码，指示求解器终止的原因。正数表示已找到解，而负数表示失败。原因列表可在 `TaoGetConvergedReason()` 的手册页中找到。

#### 获取解

退出 `TaoSolve()` 函数后，可以使用以下例程恢复解和梯度。

```
TaoGetSolution(Tao, Vec*);
TaoGetGradient(Tao, Vec*, NULL, NULL);
```

注意，`Vec` 由 `TaoGetSolution()` 返回，并且将是将传递给 `TaoSetSolution()` 的同一向量。此信息可以在用户定义的例程（如函数求值和自定义监控例程）期间或求解器终止后获得。

### 特殊问题结构

使用 TAO 求解的某些特殊类别的问题利用专用代码接口，下文按问题类型分别描述。

(sec_tao_pde_constrained)=

#### PDE 约束优化

TAO 求解以下形式的 PDE 约束优化问题

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & f(u,v) \\
\text{subject to} & g(u,v) = 0,
\end{array}
$$

其中状态变量 $u$ 是由 $g$ 定义并由设计变量 $v$ 参数化的离散偏微分方程的解，$f$ 是目标函数。约束上的拉格朗日乘子记为 $y$。该方法通过使用线性约束增广拉格朗日 TAO 求解器 `tao_lcl` 设置。

求解这些问题时，我们作两个主要假设：目标函数和 PDE 约束已被离散化，以便我们可以将该优化问题视为有限维问题，并且
$\nabla_u g(u,v)$ 对所有 $u$ 和 $v$ 均可逆。

与其他解向量仅包含优化变量的 TAO 求解器不同，使用 `tao_lcl` 求解的 PDE 约束问题将设计变量和状态变量组合在一个整体解向量中
$x^T = [u^T, v^T]$ 中。因此，用户必须提供索引集来
将二者分开，

```
TaoSetStateDesignIS(Tao, IS, IS);
```

其中第一个 IS 是包含状态变量索引的 PETSc IndexSet，第二个 IS 是设计变量。

PDE 约束具有一般形式 $g(x) = 0$，其中 $c: \mathbb R^n \to \mathbb R^m$。这些约束应在用户编写的、用于求值的例程中指定
$g(x)$。用于求值约束方程的例程
应具有以下形式

```
PetscErrorCode EvaluateConstraints(Tao, Vec, Vec, PetscCtx);
```

此例程的第一个参数是 TAO 求解器对象。第二个参数是应计算约束函数的变量向量。第三个参数是函数值向量
$g(x)$，第四个参数是指向用户定义的
上下文的指针。此例程和用户定义的上下文应在 TAO 求解器中使用

```
TaoSetConstraintsRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

命令设置。在此函数中，第一个参数是 TAO 求解器对象，第二个参数是用于存储约束的向量，第三个参数是指向用于计算约束的例程的函数指针，第四个参数是指向用户定义的上下文的指针。

$g(x)$ 的雅可比是
$\mathbb R^{m \times n}$ 中的矩阵，使得每一列包含
$g(x)$ 对一个变量的偏导数。$g$ 的雅可比的求值应通过调用

```
PetscErrorCode JacobianState(Tao, Vec, Mat, Mat, Mat, PetscCtx);
PetscErrorCode JacobianDesign(Tao, Vec, Mat*, PetscCtx);
```

例程。在这些函数中，第一个参数是 TAO 求解器对象。第二个参数是用于计算雅可比矩阵的变量向量，第三个参数是雅可比矩阵，最后一个参数是指向用户定义的上下文的指针。关于状态变量的雅可比求值的第四和第五个参数分别用于提供预条件器的 PETSc 矩阵对象以及应用状态雅可比的逆。此逆矩阵可以是 `PETSC_NULL`，在这种情况下，TAO 将使用 PETSc Krylov子空间求解器来求解状态系统。这些求值例程应通过使用

```
TaoSetJacobianStateRoutine(Tao, Mat, Mat, Mat,
                        PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx),
                        PetscCtx);
TaoSetJacobianDesignRoutine(Tao, Mat,
                        PetscErrorCode (*)(Tao, Vec, Mat*, PetscCtx),
                        PetscCtx);
```

例程注册到 TAO。第一个参数是 TAO 求解器对象，第二个参数是可用于存储雅可比信息的矩阵。对于状态雅可比，第三个参数是用于预条件处理的矩阵，第四个参数是可选矩阵，用于状态雅可比的逆。可以将 `PETSC_NULL` 用于此逆参数，并让 PETSc 使用 KSP 方法应用逆，但通过操纵雅可比的结构并提供逆，可以获得更快的结果。第五个参数是函数指针，第六个参数是可选用户定义的上下文。由于设计雅可比不执行求解，因此无需提供预条件器矩阵或逆矩阵。

(sec_tao_evalsof)=

#### 非线性最小二乘

对于非线性最小二乘应用，我们求解优化问题

$$
\min_{x} \;\frac{1}{2}\|r(x)\|_2^2.
$$

对于这些问题，目标函数值应计算为残差向量 $r(x)$，由以下形式的函数计算

```
PetscErrorCode EvaluateResidual(Tao, Vec, Vec, PetscCtx);
```

并使用

```
TaoSetResidualRoutine(Tao, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

例程设置。如果算法需要，残差的雅可比，
$J = \partial r(x) / \partial x$，应使用以下
形式的函数计算

```
PetscErrorCode EvaluateJacobian(Tao, Vec, Mat, PetscCtx;
```

并使用

```
TaoSetJacobianResidualRoutine(Tao, PetscErrorCode (*)(Tao, Vec, Mat, PetscCtx), PetscCtx);
```

例程设置。

(sec_tao_complementary)=

#### 互补性

互补性应用具有非线性方程 $C(X) = 0$ 形式的等式约束，其中
$C: \mathbb R^n \to \mathbb R^m$。这些约束应
在用户编写的以下形式的例程中指定

```
PetscErrorCode EqualityConstraints(Tao, Vec, Vec, PetscCtx);
```

该例程计算 $C(X)$。此例程的第一个参数是 TAO Solver 对象。第二个参数是应在其中计算约束函数的变量向量 $X$。第三个参数是函数值的输出向量 $C(X)$，第四个参数是指向用户定义的上下文的指针。

此例程和用户定义的上下文必须通过使用

```
TaoSetConstraintRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

命令注册到 TAO。在此命令中，第一个参数是 TAO Solver 对象，第二个参数是用于存储函数值的向量，第三个参数是计算 $C(X)$ 的用户定义例程，第四个参数是指向将传回给用户的用户定义上下文的指针。

函数的雅可比是
$\mathbb R^{m \times n}$ 中的矩阵，使得每一列包含
$f$ 对一个变量的偏导数。$C$ 的雅可比的求值应在以下形式的例程中执行

```
PetscErrorCode EvaluateJacobian(Tao, Vec, Mat, Mat, PetscCtx);
```

在此函数中，第一个参数是 TAO Solver 对象，第二个参数是用于计算雅可比矩阵的变量向量。第三个参数是雅可比矩阵，第六个参数是指向用户定义的上下文的指针。由于雅可比矩阵可用于求解线性方程组，因此可能需要该矩阵的预条件器。第四个参数是用于对线性方程组进行预条件处理的矩阵；在大多数情况下，此矩阵将与 Hessian 矩阵相同。第五个参数是用于在例程 `KSPSetOperators()` 中设置雅可比矩阵和线性求解器的标志。

此例程应通过使用

```
TaoSetJacobianRoutine(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx);
```

命令向 TAO 指定。第一个参数是 TAO Solver 对象；第二和第三个参数分别是将存储雅可比的 Mat 对象和将用于预条件处理的 Mat 对象（它们可以相同）。第四个参数是函数指针；第五个参数是可选用户定义的上下文。雅可比矩阵的创建方式应使其与变量向量的乘积可以存储在约束向量中。

(sec_tao_solvers)=

## TAO算法

TAO包含用于几类问题的多种优化算法（无约束、有界约束和PDE约束最小化、非线性最小二乘及互补问题）。本节详细讨论用于求解这些问题的TAO算法，可通过使用`TaoSetType()`函数或使用命令行参数`-tao_type name`选择特定算法。对于有兴趣扩展这些算法或使用新算法者，请参阅{any}`sec_tao_addsolver`了解更多信息。

(sec_tao_unconstrained)=

### 无约束最小化

无约束最小化用于在变量没有任何约束（如边界）的情况下最小化多变量函数。TAO中可用于求解这些问题的方法可根据所需导数信息量分类：

1. 仅函数求值——Nelder-Mead方法（`tao_nm`）
2. 函数和梯度求值——有限内存、变度量
   方法（`tao_lmvm`）及非线性共轭梯度法
   (`tao_cg`)
3. 函数、梯度和Hessian求值——Newton Krylov方法：
   Newton线搜索（`tao_nls`）、Newton信赖域（`tao_ntr`），
   以及Newton信赖域线搜索（`tao_ntl`）

最佳方法取决于所求解的具体问题及解的精度要求。若有Hessian求值例程，则Newton线搜索和Newton信赖域方法可能表现最佳。若没有Hessian求值例程，则有限内存变度量方法可能表现最佳。Nelder-Mead方法应仅在没有梯度信息时作为最后手段使用。

每个求解器都有一组与其关联的选项，可通过命令行参数设置。本节简要讨论这些算法及相关选项。

#### Newton-Krylov方法

TAO提供三种Newton-Krylov算法，按无约束优化的全局化方法区分：线搜索（NLS）、信赖域（NTR）和带线搜索的信赖域（NTL）。它们可通过TAO求解器
`TAONLS`、`TAONTR`和`TAONTL`分别提供，或通过`-tao_type`
`nls`/`ntr`/`ntl`标志提供。

##### Newton线搜索方法（NLS）

Newton线搜索方法求解对称方程组

$$
H_k d_k = -g_k
$$

以获得步长 $d_k$，其中 $H_k$ 是目标函数在 $x_k$ 处的 Hessian 矩阵，$g_k$ 是目标函数在 $x_k$ 处的梯度。对于 Hessian 矩阵不定的问题，扰动后的方程组

$$
(H_k + \rho_k I) d_k = -g_k
$$

被求解以获得方向，其中 $\rho_k$ 是正常数。若计算出的方向不是下降方向，则
（缩放后的）最速下降方向被改用。在获得
方向后，应用 Moré-Thuente 线搜索来获得步长 $\tau_k$，该步长近似求解一维优化问题

$$
\min_\tau f(x_k + \tau d_k).
$$

可通过使用 TAO 求解器选择 Newton 线搜索方法
`tao_nls`。此求解器可用的选项列于
{numref}`table_nlsoptions`。为获得最佳效率，使用此算法时应同时进行函数和梯度计算。

> :::{list-table} `nls` 选项摘要
> :name: table_nlsoptions
> :header-rows: 1
>
> * - 名称 `-tao_nls_`
>   - 值
>   - 默认值
>   - 描述
> * - `ksp_type`
>   - cg, nash, stcg, gltr
>   - stcg
>   - 线性方程组的 KSPType
> * - `pc_type`
>   - none, jacobi
>   - lmvm
>   - 线性方程组的 PCType
> * - `sval`
>   - real
>   - $0$
>   - 初始扰动值
> * - `imin`
>   - 最小初始扰动值
>   - $10^{-4}$
>   - 最大初始扰动值
> * - `imax`
>   - real
>   - $100$
>   - 初始化扰动时的梯度范数因子
> * - `imfac`
>   - real
>   - $0.1$
>   - 增大值时的最大扰动
> * - `pmax`
>   - real
>   - $100$
>   - 增大值时的扰动增长
> * - `pgfac`
>   - real
>   - $10$
>   - 增大扰动时的梯度范数因子
> * - `pmgfac`
>   - real
>   - $0.1$
>   - 减小值时的最小非零扰动
> * - `pmin`
>   - real
>   - $10^{-12}$
>   - 减小值时的扰动收缩因子
> * - `psfac`
>   - real
>   - $0.4$
>   - 减小扰动时的梯度范数因子
> * - `pmsfac`
>   - real
>   - $0.1$
>   - 减小扰动时的梯度范数因子
> * - `nu1`
>   - real
>   - 0.25
>   - $\nu_1$ 在 `step` 更新中
> * - `nu2`
>   - real
>   - 0.50
>   - $\nu_2$ 在 `step` 更新中
> * - `nu3`
>   - real
>   - 1.00
>   - $\nu_3$ 在 `step` 更新中
> * - `nu4`
>   - real
>   - 1.25
>   - $\nu_4$ 在 `step` 更新中
> * - `omega1`
>   - real
>   - 0.25
>   - $\omega_1$ 在 `step` 更新中
> * - `omega2`
>   - real
>   - 0.50
>   - $\omega_2$ 在 `step` 更新中
> * - `omega3`
>   - real
>   - 1.00
>   - $\omega_3$ 在 `step` 更新中
> * - `omega4`
>   - real
>   - 2.00
>   - $\omega_4$ 在 `step` 更新中
> * - `omega5`
>   - real
>   - 4.00
>   - $\omega_5$ 在 `step` 更新中
> * - `eta1`
>   - real
>   - $10^{-4}$
>   - $\eta_1$ 在 `reduction` 更新中
> * - `eta2`
>   - real
>   - 0.25
>   - $\eta_2$ 在 `reduction` 更新中
> * - `eta3`
>   - real
>   - 0.50
>   - $\eta_3$ 在 `reduction` 更新中
> * - `eta4`
>   - real
>   - 0.90
>   - $\eta_4$ 在 `reduction` 更新中
> * - `alpha1`
>   - real
>   - 0.25
>   - $\alpha_1$ 在 `reduction` 更新中
> * - `alpha2`
>   - real
>   - 0.50
>   - $\alpha_2$ 在 `reduction` 更新中
> * - `alpha3`
>   - real
>   - 1.00
>   - $\alpha_3$ 在 `reduction` 更新中
> * - `alpha4`
>   - real
>   - 2.00
>   - $\alpha_4$ 在 `reduction` 更新中
> * - `alpha5`
>   - real
>   - 4.00
>   - $\alpha_5$ 在 `reduction` 更新中
> * - `mu1`
>   - real
>   - 0.10
>   - $\mu_1$ 在 `interpolation` 更新中
> * - `mu2`
>   - real
>   - 0.50
>   - $\mu_2$ 在 `interpolation` 更新中
> * - `gamma1`
>   - real
>   - 0.25
>   - $\gamma_1$ 在 `interpolation` 更新中
> * - `gamma2`
>   - real
>   - 0.50
>   - $\gamma_2$ 在 `interpolation` 更新中
> * - `gamma3`
>   - real
>   - 2.00
>   - $\gamma_3$ 在 `interpolation` 更新中
> * - `gamma4`
>   - real
>   - 4.00
>   - $\gamma_4$ 在 `interpolation` 更新中
> * - `theta`
>   - real
>   - 0.05
>   - $\theta$ 在 `interpolation` 更新中
> :::

方程组通过应用共轭梯度法、Nash 共轭梯度法、Steihaug-Toint 共轭梯度法、广义 Lanczos 方法或 PETSc 提供的替代 Krylov 子空间方法进行近似求解。用于求解方程组的方法由命令行参数 `-tao_nls_ksp_type (cg|nash|stcg|gltr|gmres)` 指定，其中 `stcg` 为默认值。有关更改线性方程组求解器行为的更多信息，请参阅 PETSc 手册。

一个好的预条件器可以减少求解线性方程组所需的迭代次数。对于共轭梯度法和广义Lanczos方法，该预条件器必须是对称正定的。可用的选项包括不使用预条件器、Hessian矩阵对角线的绝对值、Hessian矩阵的有限内存BFGS近似，或PETSc包提供的其他预条件器之一。这些预条件器由命令行参数指定
分别为`-tao_nls_pc_type (none|jacobi|icc|ilu|lmvm)`。该
默认是`lmvm`预条件器，它使用逆Hessian的BFGS近似。有关更改预条件器行为的更多信息，请参阅PETSc手册。

当Krylov子空间方法返回的方向不是下降方向、Krylov方法因预条件器或矩阵不定而发散，或发现负曲率方向时，会添加扰动$\rho_k$。在后两种情况下，如果返回的步长是下降方向，则在线搜索期间使用它。否则，在线搜索期间使用最速下降方向。只要Krylov子空间方法报告成功，扰动就减小；如果遇到进一步问题，则增大。有三种情况：初始化、增大和减小扰动。这些情况如下所述。

1. 如果$\rho_k$为零，并且检测到以下任一问题：
   方向或Krylov子空间方法，则扰动
   初始化为

   $$
   \rho_{k+1} = \text{median}\left\{\text{imin}, \text{imfac} \|g(x_k)\|, \text{imax}\right\},
   $$

   其中$g(x_k)$是目标函数的梯度，并且
   `imin`由命令行参数设置
   `-tao_nls_imin imin`，默认值为$10^{-4}$，
   `imfac`由`-tao_nls_imfac`设置，默认值为0.1，并且
   `imax`由`-tao_nls_imax`设置，默认值为100。当使用
   使用`gltr`方法求解方程组时，对
   Hessian矩阵的最小特征值$\lambda_1$的估计是
   可用的。该值用于将扰动初始化为
   $\rho_{k+1} = \max\left\{\rho_{k+1}, -\lambda_1\right\}$，在
   这种情况下。

2. 如果$\rho_k$非零，并且检测到以下任一问题：
   方向或Krylov子空间方法，则扰动
   增大到

   $$
   \rho_{k+1} = \min\left\{\text{pmax}, \max\left\{\text{pgfac} \rho_k, \text{pmgfac} \|g(x_k)\|\right\}\right\},
   $$

   其中$g(x_k)$是目标函数的梯度，并且
   `pgfac`由命令行参数`-tao_nls_pgfac`设置
   默认值为10，`pmgfac`由`-tao_nls_pmgfac`设置，并具有
   默认值0.1，并且`pmax`由`-tao_nls_pmax`设置，并具有
   默认值100。

3. 如果$\rho_k$非零且未检测到以下问题：
   方向或Krylov子空间方法，则扰动
   减小到

   $$
   \rho_{k+1} = \min\left\{\text{psfac} \rho_k, \text{pmsfac} \|g(x_k)\|\right\},
   $$

   其中$g(x_k)$是目标函数的梯度，
   `psfac`由命令行参数`-tao_nls_psfac`设置
   默认值为0.4，并且`pmsfac`由
   `-tao_nls_pmsfac`设置，默认值为0.1。此外，如果
   $\rho_{k+1} < \text{pmin}$，则$\rho_{k+1} = 0$，其中
   `pmin`由命令行参数`-tao_nls_pmin`设置，并且
   默认值为$10^{-12}$。

在无约束优化问题的局部极小值点附近，Hessian矩阵将是半正定的；扰动将向零收缩，最终会观察到超线性收敛速率。

当使用`nash`、`stcg`或`gltr`求解线性方程组时，需要初始化和更新信赖域半径。该信赖域半径同时限制所计算步长的大小，并减少共轭梯度法的迭代次数。初始化信赖域半径的方法由命令行参数设置
`-tao_nls_init_type (constant|direction|interpolation)`;
`interpolation`，它根据以下内容选择初始值：
{cite}`cgt`中的插值方案，是默认方法。该方案执行若干函数和梯度评估，以确定一个半径，使得二次模型沿梯度方向预测的下降量与非线性函数中的实际下降量一致。获得最佳目标函数值的迭代点用作主线搜索算法的起点。`constant`方法通过使用由`-tao_trust0 radius`命令行参数指定的值来初始化信赖域半径，其中默认值为100。`direction`技术通过使用标准共轭梯度法求解第一个二次优化问题，并将信赖域初始化为
$\|s_0\|$.

更新信赖域半径的方法由命令行参数`-tao_nls_update_type (step|reduction|interpolation)`设置；
`step`是默认方法。`step`方法更新信赖域
半径基于$\tau_k$的值。具体而言，

$$
\Delta_{k+1} = \left\{\begin{array}{ll}
\omega_1 \text{min}(\Delta_k, \|d_k\|) & \text{if } \tau_k \in [0, \nu_1) \\
\omega_2 \text{min}(\Delta_k, \|d_k\|) & \text{if } \tau_k \in [\nu_1, \nu_2) \\
\omega_3 \Delta_k & \text{if } \tau_k \in [\nu_2, \nu_3) \\
\text{max}(\Delta_k, \omega_4 \|d_k\|) & \text{if } \tau_k \in [\nu_3, \nu_4) \\
\text{max}(\Delta_k, \omega_5 \|d_k\|) & \text{if } \tau_k \in [\nu_4, \infty),
\end{array}
\right.
$$

其中
$0 < \omega_1 < \omega_2 < \omega_3 = 1 < \omega_4 < \omega_5$和
$0 < \nu_1 < \nu_2 < \nu_3 < \nu_4$是常数。该
`reduction`方法计算以下比值：
目标函数的实际下降量与二次模型对完整步长预测的下降量之比，
$\kappa_k = \frac{f(x_k) - f(x_k + d_k)}{q(x_k) - q(x_k + d_k)}$,
其中$q_k$是二次模型。然后半径更新为

$$
\Delta_{k+1} = \left\{\begin{array}{ll}
\alpha_1 \text{min}(\Delta_k, \|d_k\|) & \text{if } \kappa_k \in (-\infty, \eta_1) \\
\alpha_2 \text{min}(\Delta_k, \|d_k\|) & \text{if } \kappa_k \in [\eta_1, \eta_2) \\
\alpha_3 \Delta_k & \text{if } \kappa_k \in [\eta_2, \eta_3) \\
\text{max}(\Delta_k, \alpha_4 \|d_k\|) & \text{if } \kappa_k \in [\eta_3, \eta_4) \\
\text{max}(\Delta_k, \alpha_5 \|d_k\|) & \text{if } \kappa_k \in [\eta_4, \infty),
\end{array}
\right.
$$

其中
$0 < \alpha_1 < \alpha_2 < \alpha_3 = 1 < \alpha_4 < \alpha_5$和
$0 < \eta_1 < \eta_2 < \eta_3 < \eta_4$是常数。该
`interpolation` 方法使用与
初始化中相同的插值机制来计算信赖域半径的新值。

该算法将在下一版本中弃用，并由有界牛顿线搜索（BNLS）算法替代，该算法可求解有界约束和无约束问题。

##### 牛顿信赖域方法（NTR）

牛顿信赖域方法求解约束二次规划问题

$$
\begin{array}{ll}
\min_d  & \frac{1}{2}d^T H_k d  + g_k^T d \\
\text{subject to} & \|d\| \leq \Delta_k
\end{array}
$$

以获得方向 $d_k$，其中 $H_k$ 是目标函数在 $x_k$ 处的 Hessian 矩阵，$g_k$ 是目标函数在 $x_k$ 处的梯度，$\Delta_k$ 是信赖域半径。如果 $x_k + d_k$ 充分降低非线性目标函数，则接受该步，并更新信赖域半径。然而，如果 $x_k + d_k$ 未能充分降低非线性目标函数，则拒绝该步，减小信赖域半径，并使用更新后的信赖域半径重新求解二次规划。牛顿信赖域方法可通过使用 TAO 求解器 `tao_ntr` 来设置。该求解器可用的选项列于 {numref}`table_ntroptions`。为获得最佳效率，使用该算法时应分别执行函数和梯度评估。

> :::{list-table} `ntr` 选项摘要
> :name: table_ntroptions
> :header-rows: 1
>
> * - 名称 `-tao_ntr_`
>   - 值
>   - 默认值
>   - 描述
> * - `ksp_type`
>   - nash, stcg, gltr
>   - stcg
>   - 线性方程组的 KSPType
> * - `pc_type`
>   - none, jacobi
>   - lmvm
>   - 线性方程组的 PCType
> * - `init_type`
>   - constant, direction, interpolation
>   - interpolation
>   - 半径初始化方法
> * - `mu1_i`
>   - real
>   - 0.35
>   - $\mu_1$ 在 `interpolation` 初始化中
> * - `mu2_i`
>   - 实数
>   - 0.50
>   - $\mu_2$ 在 `interpolation` 初始化中
> * - `gamma1_i`
>   - 实数
>   - 0.0625
>   - $\gamma_1$ 在 `interpolation` 初始化中
> * - `gamma2_i`
>   - 实数
>   - 0.50
>   - $\gamma_2$ 在 `interpolation` 初始化中
> * - `gamma3_i`
>   - 实数
>   - 2.00
>   - $\gamma_3$ 在 `interpolation` 初始化中
> * - `gamma4_i`
>   - 实数
>   - 5.00
>   - $\gamma_4$ 在 `interpolation` 初始化中
> * - `theta_i`
>   - 实数
>   - 0.25
>   - $\theta$ 在 `interpolation` 初始化中
> * - `update_type`
>   - step, reduction, interpolation
>   - step
>   - 半径更新方法
> * - `mu1_i`
>   - real
>   - 0.35
>   - $\mu_1$ 在 `interpolation` 初始化中
> * - `mu2_i`
>   - real
>   - 0.50
>   - $\mu_2$ 在 `interpolation` 初始化中
> * - `gamma1_i`
>   - real
>   - 0.0625
>   - $\gamma_1$ 在 `interpolation` 初始化中
> * - `gamma2_i`
>   - real
>   - 0.50
>   - $\gamma_2$ 在 `interpolation` 初始化中
> * - `gamma3_i`
>   - real
>   - 2.00
>   - $\gamma_3$ 在 `interpolation` 初始化中
> * - `gamma4_i`
>   - real
>   - 5.00
>   - $\gamma_4$ 在 `interpolation` 初始化中
> * - `theta_i`
>   - real
>   - 0.25
>   - $\theta$ 在 `interpolation` 初始化中
> * - `eta1`
>   - real
>   - $10^{-4}$
>   - $\eta_1$ 在 `reduction` 更新中
> * - `eta2`
>   - real
>   - 0.25
>   - $\eta_2$ 在 `reduction` 更新中
> * - `eta3`
>   - real
>   - 0.50
>   - $\eta_3$ 在 `reduction` 更新中
> * - `eta4`
>   - real
>   - 0.90
>   - $\eta_4$ 在 `reduction` 更新中
> * - `alpha1`
>   - real
>   - 0.25
>   - $\alpha_1$ 在 `reduction` 更新中
> * - `alpha2`
>   - real
>   - 0.50
>   - $\alpha_2$ 在 `reduction` 更新中
> * - `alpha3`
>   - real
>   - 1.00
>   - $\alpha_3$ 在 `reduction` 更新中
> * - `alpha4`
>   - real
>   - 2.00
>   - $\alpha_4$ 在 `reduction` 更新中
> * - `alpha5`
>   - real
>   - 4.00
>   - $\alpha_5$ 在 `reduction` 更新中
> * - `mu1`
>   - real
>   - 0.10
>   - $\mu_1$ 在 `interpolation` 更新中
> * - `mu2`
>   - real
>   - 0.50
>   - $\mu_2$ 在 `interpolation` 更新中
> * - `gamma1`
>   - real
>   - 0.25
>   - $\gamma_1$ 在 `interpolation` 更新中
> * - `gamma2`
>   - real
>   - 0.50
>   - $\gamma_2$ 在 `interpolation` 更新中
> * - `gamma3`
>   - real
>   - 2.00
>   - $\gamma_3$ 在 `interpolation` 更新中
> * - `gamma4`
>   - real
>   - 4.00
>   - $\gamma_4$ 在 `interpolation` 更新中
> * - `theta`
>   - real
>   - 0.05
>   - $\theta$ 在 `interpolation` 更新中
> :::

二次优化问题通过将 Nash 或 Steihaug-Toint 共轭梯度法或广义 Lanczos 方法应用于对称方程组来近似求解
$H_k d = -g_k$。用于求解方程组的方法
由命令行参数指定
`-tao_ntr_ksp_type (nash|stcg|gltr)`，其中 `stcg` 是默认值。参见
PETSc 手册以了解有关更改这些线性方程组求解器行为的更多信息。

好的预条件器可减少计算方向所需的迭代次数。对于 Nash 和 Steihaug-Toint 共轭梯度法以及广义 Lanczos 方法，该预条件器必须是对称正定的。可用选项包括不使用预条件器、Hessian 矩阵对角线的绝对值、Hessian 矩阵的有限内存 BFGS 近似，或 PETSc 包提供的其他预条件器之一。这些预条件器由命令行参数指定
`-tao_ntr_pc_type (none|jacobi|icc|ilu|lmvm)`，分别指定。该
默认是 `lmvm` 预条件器。有关更改预条件器行为的更多信息，请参见 PETSc 手册。

计算初始信赖域半径的方法由命令行参数设置
`-tao_ntr_init_type (constant|direction|interpolation)`;
`interpolation`，它基于
在 {cite}`cgt` 中找到的插值方案选择初始值，是默认方法。该方案执行若干次函数和梯度评估，以确定一个半径，使得二次模型沿梯度方向预测的下降量与非线性函数中的实际下降量一致。获得最佳目标函数值的迭代点被用作主信赖域算法的起点。`constant` 方法通过使用由 `-tao_trust0 radius` 命令行参数指定的值来初始化信赖域半径，其中默认值为 100。`direction` 技术通过使用标准共轭梯度法求解第一个二次优化问题，并将信赖域初始化为
$\|s_0\|$.

更新信赖域半径的方法由命令行参数 `-tao_ntr_update_type (reduction|interpolation)` 设置；
`reduction` 是默认值。`reduction` 方法计算
目标函数实际下降量与二次模型对全步长预测的下降量之比，
$\kappa_k = \frac{f(x_k) - f(x_k + d_k)}{q(x_k) - q(x_k + d_k)}$,
其中$q_k$是二次模型。然后半径更新为

$$
\Delta_{k+1} = \left\{\begin{array}{ll}
\alpha_1 \text{min}(\Delta_k, \|d_k\|) & \text{if } \kappa_k \in (-\infty, \eta_1) \\
\alpha_2 \text{min}(\Delta_k, \|d_k\|) & \text{if } \kappa_k \in [\eta_1, \eta_2) \\
\alpha_3 \Delta_k & \text{if } \kappa_k \in [\eta_2, \eta_3) \\
\text{max}(\Delta_k, \alpha_4 \|d_k\|) & \text{if } \kappa_k \in [\eta_3, \eta_4) \\
\text{max}(\Delta_k, \alpha_5 \|d_k\|) & \text{if } \kappa_k \in [\eta_4, \infty),
\end{array}
\right.
$$

其中
$0 < \alpha_1 < \alpha_2 < \alpha_3 = 1 < \alpha_4 < \alpha_5$和
$0 < \eta_1 < \eta_2 < \eta_3 < \eta_4$是常数。该
`interpolation`方法使用与
初始化中相同的插值机制来计算信赖域半径的新值。

该算法将在下一版本中弃用，并由有界牛顿信赖域（BNTR）算法替代，该算法可求解有界约束和无约束问题。

##### 带线搜索的牛顿信赖域（NTL）

NTL保障信赖域全局化，使得当步长最初因预测下降与实际下降比较而被拒绝时使用线搜索。如果线搜索未能为牛顿步找到可行步长，则回退到缩放梯度或梯度下降步。然后根据线搜索步长修改信赖半径。

该算法将在下一版本中弃用，并由带线搜索的有界牛顿信赖域（BNTL）算法替代，该算法可求解有界约束和无约束问题。

#### 有限内存变度量方法（LMVM）

有限内存变度量方法（LMVM）根据有限数量的先前迭代点和梯度评估计算Hessian矩阵的正定近似。然后通过求解方程组获得方向

$$
H_k d_k = -\nabla f(x_k),
$$

其中$H_k$是使用BFGS更新公式获得的Hessian近似。$H_k$的逆可容易地应用以获得方向$d_k$。获得方向后，应用Moré-Thuente线搜索计算步长，
$\tau_k$，其近似求解一维
优化问题

$$
\min_\tau f(x_k + \tau d_k).
$$

更新当前迭代点和Hessian近似，并重复该过程直到方法收敛。该算法是默认的无约束最小化求解器，可通过使用TAO求解器`tao_lmvm`选择。为获得最佳效率，使用该算法时应同时执行函数和梯度评估。

决定该算法行为的主要因素是所使用的Hessian近似类型、为该近似存储的向量数量以及近似的初始化/缩放。这些选项可使用`-tao_lmvm_mat_lmvm`前缀配置。有关更多细节，请读者参阅PETSc手册中的`MATLMVM`矩阵类型定义。

LMVM算法还允许用户通过接口函数定义自定义初始Hessian矩阵$H_{0,k}$
`TaoLMVMSetH0()`。该用户提供的初始化覆盖任何
其他LMVM近似固有的标量或对角初始化。提供的$H_{0,k}$必须是表示正定矩阵的PETSc `Mat`类型对象。该近似优先使用`MatSolve()`，如果提供的矩阵实现了`MATOP_SOLVE`。否则，在KSP求解中使用`MatMult()`来执行用户提供的初始Hessian的求逆。

在应用中，如果反复调用LMVM算法上的`TaoSolve()`来求解相似或相关问题，可使用`-tao_lmvm_recycle`标志来防止在后续解之间重置LMVM近似。这种回收还避免了一次额外的函数和梯度评估，而是重用上一次解结束时已计算的值。

该算法将在下一版本中弃用，并由有界拟牛顿线搜索（BQNLS）算法替代，该算法可求解有界约束和无约束问题。

#### 非线性共轭梯度法（CG）

非线性共轭梯度法可视为用于求解对称正定线性方程组的共轭梯度法的扩展。该算法仅需要函数和梯度评估以及线搜索。TAO实现使用Moré-Thuente线搜索来获得步长。可通过使用TAO求解器选择非线性共轭梯度法
`tao_cg`。为获得最佳效率，函数和梯度评估
使用该算法时应同时执行。

TAO实现目前支持五种变体：Fletcher-Reeves方法、Polak-Ribiére方法、Polak-Ribiére-Plus方法{cite}`nocedal2006numerical`、Hestenes-Stiefel方法和Dai-Yuan方法。这些共轭梯度方法可分别通过使用命令行参数`-tao_cg_type (fr|pr|prp|hs|dy)`指定。默认值为`prp`。

共轭梯度法在连续梯度不够正交时包含自动重启。TAO通过将当前点梯度与先前点梯度的内积除以当前点梯度的欧几里得范数的平方来度量正交性。当该比值的绝对值大于$\eta$时，算法使用梯度方向重启。参数$\eta$可通过使用命令行参数`-tao_cg_eta eta`设置；其中0.1是默认值。

该算法将在下一版本中弃用，并由可求解有界约束和无约束问题的有界非线性共轭梯度（BNCG）算法替代。

#### Nelder-Mead单纯形法（NM）

Nelder-Mead算法{cite}`nelder.mead:simplex`是一种用于寻找函数局部极小值的直接搜索方法
$f(x)$。该算法不需要任何梯度或Hessian
$f$信息，因此与其他TAO求解器相比具有一些预期优缺点。明显优势是无需计算导数时更容易编写应用程序。缺点是该算法可能收敛缓慢甚至停滞，并且对于大量变量表现不佳。

该求解器维护一组$N+1$个已排序向量
${x_1,x_2,\ldots,x_{N+1}}$及其对应的目标
函数值$f_1 \leq f_2 \leq \ldots \leq f_{N+1}$。每次迭代时，从集合中移除$x_{N+1}$并替换为

$$
x(\mu) = (1+\mu) \frac{1}{N} \sum_{i=1}^N x_i - \mu x_{N+1},
$$

其中$\mu$可以是以下之一
${\mu_0,2\mu_0,\frac{1}{2}\mu_0,-\frac{1}{2}\mu_0}$，取决于
每个可能$f(x(\mu))$的值。

当残差$f_{N+1} - f_1$足够小时算法终止。由于新向量可以按这种方式加入已排序集合，最小函数值和/或残差在每次迭代时可能不会受到影响。

可为Nelder-Mead算法专门设置两个选项：

`-tao_nm_lambda min_lambda`

：设置初始向量集（$x_0$加上`value`，在每个
  坐标方向）；默认值为$1$。

`-tao_nm_mu mu`

：设置$\mu_0$的值；默认为$\mu_0=1$。

(sec_tao_bound)=

### 有界约束优化

有界约束优化算法求解如下形式的优化问题

$$
\begin{array}{ll} \displaystyle
\min_{x} & f(x) \\
\text{subject to} & l \leq x \leq u.
\end{array}
$$

这些求解器使用变量边界以及目标函数、梯度和可能的Hessian信息。

对于任何无界变量，相关索引的边界值可设为上界`PETSC_INFINITY`，并
下界`PETSC_NINFINITY`。如果所有边界都设置为
无穷大，则有界算法等价于其无约束对应算法。

在介绍具体方法之前，我们将首先定义所有有界约束算法使用的两种投影操作。

- 梯度投影：

  $$
  \mathfrak{P}(g) = \left\{\begin{array}{ll}
  0 & \text{if} \; (x \leq l_i \land g_i > 0) \lor (x \geq u_i \land g_i < 0) \\
  g_i & \text{otherwise}
  \end{array}
  \right.
  $$

- 边界投影：

  $$
  \mathfrak{B}(x) = \left\{\begin{array}{ll}
  l_i & \text{if} \; x_i < l_i \\
  u_i & \text{if} \; x_i > u_i \\
  x_i & \text{otherwise}
  \end{array}
  \right.
  $$

(sec_tao_bnk)=

#### 有界Newton-Krylov方法

TAO提供三类有界Newton-Krylov（BNK）算法，按其全局化方法区分：投影线搜索（BNLS）、信赖域（BNTR）以及带投影线搜索回退的信赖域（BNTL）。它们可通过TAO求解器`TAOBNLS`、
`TAOBNTR`和`TAOBNTL`（分别），或`-tao_type`
`bnls`/`bntr`/`bntl`标志使用。

BNK类方法使用活动集方法求解对称方程组，

$$
H_k p_k = -g_k,
$$

仅针对边界内部的非活动变量。活动集估计基于Bertsekas {cite}`bertsekas:projected`，具有以下变量索引类别：

$$
\begin{array}{rlll} \displaystyle
\text{lower bounded}: & \mathcal{L}(x) & = & \{ i \; : \; x_i \leq l_i + \epsilon \; \land \; g(x)_i > 0 \}, \\
\text{upper bounded}: & \mathcal{U}(x) & = & \{ i \; : \; x_i \geq u_i + \epsilon \; \land \; g(x)_i < 0 \}, \\
\text{fixed}: & \mathcal{F}(x) & = & \{ i \; : \; l_i = u_i \}, \\
\text{active-set}: & \mathcal{A}(x) & = & \{ \mathcal{L}(x) \; \bigcup \; \mathcal{U}(x) \; \bigcup \; \mathcal{F}(x) \}, \\
\text{inactive-set}: & \mathcal{I}(x) & = & \{ 1,2,\ldots,n \} \; \backslash \; \mathcal{A}(x).
\end{array}
$$

在每次迭代中，边界容差估计为
$\epsilon_{k+1} = \text{min}(\epsilon_k, \|w_k\|_2)$，配合
$w_k = x_k - \mathfrak{B}(x_k - \beta D_k g_k)$，其中
对角矩阵$D_k$是Hessian逆的近似
$H_k^{-1}$。初始边界容差$\epsilon_0$和
步长$\beta$的默认值为$0.001$，可分别使用`-tao_bnk_as_tol`和`-tao_bnk_as_step`标志调整。可使用选项禁用活动集估计
`-tao_bnk_as_type none`，在这种情况下算法仅使用
当前迭代点且不设置边界容差，以确定哪些变量处于活动边界，哪些变量是自由的。

BNK算法使用Krylov迭代方法求约化Hessian的逆。信赖域共轭梯度方法（`KSPNASH`、
`KSPSTCG`和`KSPGLTR`）是BNTR和BNTL所必需的，
算法，并推荐用于BNLS算法。可使用`-tao_bnk_pc_type`更改预条件器类型
`none`/`ilu`/`icc`/`jacobi`/`lmvm`。`lmvm`选项
也是默认选项，用一个
`MATLMVM`矩阵对Krylov解进行预条件。其余支持的预条件器类型为
默认PETSc类型。如果选择Jacobi，则对角值会被保护为正。`icc`和`ilu`选项对于稠密Hessian问题可产生良好结果。LMVM和Jacobi预条件器也用作活动集估计中的近似逆Hessian。如果两者都不可用，或Hessian矩阵未定义`MATOP_GET_DIAGONAL`，则活动集估计回退为使用单位矩阵代替
$D_k$（这等价于估计活动集时使用一个
梯度下降步）。

有一个特殊选项可用于*加速*BNK算法的收敛，方法是在每个Newton迭代中执行有限次BNCG迭代。默认情况下，BNCG迭代次数设为零，算法不执行任何BNCG步。可使用选项标志`-tao_bnk_max_cg_its its`更改。虽然这减少了Newton迭代次数，但实际上只是用BNK求解器中的Hessian计算换取BNCG求解器中更多的函数和梯度计算。然而，对于Hessian计算比目标函数或其梯度昂贵得不成比例的某些类型问题，它可能有用。

(sec_tao_bnls)=

##### 有界牛顿线搜索 (BNLS)

BNLS通过基于下降方向验证回退到BFGS、缩放梯度或梯度步来保障牛顿步。对于具有不定Hessian矩阵的问题，步方向使用扰动方程组计算，

$$
(H_k + \rho_k I)p_k = -g_k,
$$

其中$\rho_k$是动态调整的正数常数。该步使用投影Moré-Thuente线搜索进行全局化。如果使用信赖域共轭梯度法进行Hessian求逆，则信赖半径根据线搜索步长进行修改。

(sec_tao_bntr)=

##### 有界牛顿信赖域 (BNTR)

BNTR使用基于代价函数预测下降量与实际下降量比较的信赖域方法全局化牛顿步。仅当接受的步位于信赖域边界时，才增大信赖半径。下降量检查具有针对低于机器epsilon的数值的保护措施，该数值按最新函数值缩放，此时完整牛顿步被接受而不作修改。

(sec_tao_bntl)=

##### 带线搜索的有界牛顿信赖域 (BNTL)

BNTL对信赖域全局化进行保护，使得当步最初被预测下降量与实际下降量比较拒绝时使用线搜索。如果线搜索未能为牛顿步找到可行步长，则回退到缩放梯度或梯度下降步。然后根据线搜索步长修改信赖半径。

(sec_tao_bqnls)=

#### 有界拟牛顿线搜索 (BQNLS)

BQNLS算法使用BNLS基础设施，但将步计算替换为基于拟牛顿更新公式的近似Hessian的直接逆应用。求解中不使用Krylov求解器，因此所选的拟牛顿方法必须保证正定Hessian近似。该算法可通过
`tao_type bqnls`.

(sec_tao_bqnk)=

#### 有界拟牛顿-Krylov

BQNK算法使用BNK基础设施，但用拟牛顿近似替换精确Hessian。基于拟牛顿更新公式的无矩阵前向乘积操作与Krylov求解器结合使用来计算步方向。拟牛顿逆应用用于对Krylov解进行预条件，并且通常有助于收敛到步方向，在
$\mathcal{O}(10)$次迭代内。这种方法最适用于
诸如对称秩-1等不能严格保证正定性的拟牛顿更新类型。带Hessian平移的BNLS框架，或带信赖域保护措施的BNTR框架，能够成功补偿Hessian近似变为不定。

与完整牛顿-Krylov对应方法类似，BQNK算法有三种形式，按全局化技术区分：线搜索
(BQNKLS)、信赖域 (BQNKTR) 以及带线搜索的信赖域
回退 (BQNKTL)。这些算法可通过
`tao_type (bqnkls|bqnktr|bqnktl)`.

(sec_tao_bncg)=

#### 有界非线性共轭梯度 (BNCG)

BNCG通过梯度投影和有界Moré-Thuente线搜索，将无约束非线性共轭梯度算法扩展到有界约束。

与其无约束对应方法一样，BNCG提供梯度下降和多种CG更新：Fletcher-Reeves、Polak-Ribiére、Polak-Ribiére-Plus、Hestenes-Stiefel、Dai-Yuan、Hager-Zhang、Dai-Kou、Kou-Dai，以及自缩放无记忆 (SSML) BFGS、DFP和Broyden方法。这些方法可通过使用命令行参数指定
`-tao_bncg_type (gd|fr|pr|prp|hs|dy|hz|dk|kd|ssml_bfgs|ssml_dfp|ssml_brdn)`,
分别。默认值为`ssml_bfgs`。我们为这些方法提供标量预条件，并由标志控制
`tao_bncg_alpha`。要禁用重新缩放，使用$\alpha = -1.0$，
否则$\alpha \in [0, 1]$。BNCG可通过TAO求解器`TAOBNCG`或`-tao_type bncg`标志使用。

一些单独方法还包含自己的参数。Hager-Zhang和Dou-Kai方法有一个参数，决定前一个搜索方向对下一个搜索方向的最小贡献量。标志为`-tao_bncg_hz_eta`和
`-tao_bncg_dk_eta`，默认设置为$0.4$和
$0.5$分别。Kou-Dai方法有多个参数。
`-tao_bncg_zeta`与前两个用途相同；设置为
$0.1$（默认）。还有一个参数用于缩放
搜索方向更新中$y_k \equiv \nabla f(x_k) - \nabla f(x_{k-1})$的贡献。它由`-tao_bncg_xi`控制，默认等于$1.0$。有时我们希望最大化由$\nabla f(x_k)^T d_k$度量的下降量，这可以通过使用$\xi$的负值来实现；当不使用接下来描述的对角预条件器时，这可获得更好的性能。此功能默认启用，并由
`-tao_bncg_neg_xi`。最后，Broyden方法有其凸
组合参数，用`-tao_bncg_theta`设置。我们默认将其设为1.0，即默认是BFGS方法。还可以使用乘法常数`-tao_bncg_scale`分别调整BFGS和DFP的贡献；两者默认都设为$1$。

所有方法都可以使用参数`-tao_bncg_alpha`进行缩放，该参数在$[0, 1]$中连续变化。默认值根据初始测试中的方法设定。

BNCG还提供一种特殊的方法缩放类型。它采用Broyden对角缩放作为其CG方法的一个选项，通过标志`-tao_bncg_diag_scaling`开启。前向
（正则）和逆Broyden方法的公式被开发出来，由
标志`-tao_bncg_mat_lmvm_forward`控制。默认设置为True。使用前向还是逆公式取决于所使用的方法。例如，在我们初步计算中，前向公式对SSML_BFGS方法效果更好，但逆公式对Hestenes-Stiefel方法效果更好。Broyden缩放的凸组合参数由
`-tao_bncg_mat_lmvm_theta`控制，默认值为0。我们还采用
Broyden对角的重缩放，这极大地帮助了线搜索。重缩放参数由`-tao_bncg_mat_lmvm_alpha`控制，并且应为$\in [0, 1]$。可以通过设置
`-tao_bncg_mat_lmvm_sigma_hist 0`.

也可以提供自己的预条件器，作为上述对角缩放的Hessian初始化。代码中适当的用户函数是`TaoBNCGSetH0(tao, H0)`，其中`H0`是用户定义的`Mat`对象，用作预条件器。类似用法示例见`tao/tutorials/ex3.c`。

活动集估计使用{any}`sec_tao_bnk`中描述的基于Bertsekas的方法，可以使用
`-tao_bncg_as_type none`停用，在这种情况下算法将使用
当前迭代点来确定有界变量，不使用容差且不使用前瞻步。与BNK算法一样，Bertsekas方法中使用的初始边界容差和估计步长可以分别通过`-tao_bncg_as_tol`和`-tao_bncg_as_step`设置。

除了在某些局部曲率条件下自动进行缩放梯度下降重启之外，我们还采用基于下降方向检查的重启，使得
$\nabla f(x_k)^T d_k \in [-10^{11}, -10^{-9}]$。此外，我们
允许各种替代重启策略，默认全部禁用。`-tao_bncg_unscaled_restart`标志允许禁用梯度下降步骤中梯度的重缩放。该
`-tao_bncg_spaced_restart`标志告诉求解器每
$Mn$次迭代重启，其中$n$是问题维度，且
$M$是由`-tao_bncg_min_restart_num`确定的常数，且
默认值为6。我们还有动态重启策略，基于检查函数是否局部二次；如果是，则进行梯度下降步骤。该标志为`-tao_bncg_dynamic_restart`，默认禁用，因为在这些情况下CG求解器通常无论如何都表现更好。重启前类似二次步骤的最小数量使用
`-tao_bncg_min_quad`设置，默认值为6。

(sec_tao_constrained)=

### 一般约束求解器

约束求解器求解包含等式约束或不等式约束中的一种或两种的优化问题，并且可以可选地包括解变量的边界。

#### 交替方向乘子法（ADMM）

TAOADMM算法旨在将对偶上升的可分解性与乘子法的优越收敛性质融合起来。{cite}`boyd` 该算法求解以下形式的问题

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) + g(z) \\
\text{subject to} & Ax + Bz = c
\end{array}
$$

其中$x \in \mathbb R^n$，$z \in \mathbb R^m$，
$A \in \mathbb R^{p \times n}$,
$B \in \mathbb R^{p \times m}$，以及$c \in \mathbb R^p$。
本质上，ADMM是两个TAO求解器的封装，一个用于
$f(x)$，另一个用于$g(z)$。使用乘子法，可以
形成增广拉格朗日

$$
L_{\rho}(x,z,y) = f(x) + g(z) + y^T(Ax+Bz-c) + (\rho/2)\|Ax+Bz-c\|_2^2
$$

然后，ADMM由以下迭代组成

$$
x^{k+1} := \text{argmin}L_{\rho}(x,z^k,y^k)
$$

$$
z^{k+1} := \text{argmin}L_{\rho}(x^{k+1},z,y^k)
$$

$$
y^{k+1} := y^k + \rho(Ax^{k+1}+Bz^{k+1}-c)
$$

在ADMM的某些形式中，$z^{k+1}$的解可能具有闭式解。目前ADMM为$z^{k+1}$提供一种默认实现，即软阈值。它可以与
`TaoADMMSetRegularizerType()`或
`-tao_admm_regularizer_type regularizer_soft_thresh`一起使用。用户还可以
传递谱罚值$\rho$，与
`TaoADMMSetSpectralPenalty()`或`-tao_admm_spectral_penalty`一起使用。
目前，用户可以使用

- `TaoADMMSetMisfitObjectiveAndGradientRoutine()`
- `TaoADMMSetRegularizerObjectiveAndGradientRoutine()`
- `TaoADMMSetMisfitHessianRoutine()`
- `TaoADMMSetRegularizerHessianRoutine()`

目前不支持例程的任何其他组合。Hessian矩阵可以是常数或非常数，这一事实可以通过`TaoADMMSetMisfitHessianChangeStatus()`设置，并且
`TaoADMMSetRegHessianChangeStatus()`。此外，它可能出现在
某些情况下，增广拉格朗日的Hessian可能根据$\rho$变得接近奇异，这可能在以下情况下改变：
`-tao_admm_dual_update (update_basic|update_adaptive|update_adaptive_relaxed)`.
这个问题可以通过`TaoADMMSetMinimumSpectralPenalty()`防止。

#### 增广拉格朗日乘子法（ALMM）

TAOALMM方法求解以下形式的一般约束问题

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) \\
\text{subject to} & g(x) = 0\\
                  & h(x) \geq 0 \\
                  & l \leq x \leq u
\end{array}
$$

其中$g(x)$是等式约束，$h(x)$是不等式约束，$l$和$u$分别是优化变量的下界和上界。

TAOALMM在每个外迭代中将上述一般约束问题转化为一系列有界约束问题
$k = 1,2,\dots$

$$
\begin{array}{ll}
\displaystyle \min_{x} & L(x, \lambda_k) \\
\text{subject to} & l \leq x \leq u
\end{array}
$$

其中$L(x, \lambda_k)$是增广拉格朗日价值函数，$\lambda_k$是外迭代$k$处的拉格朗日乘子估计。

TAOALMM提供两种版本的增广拉格朗日公式：经典的Hestenes-Powell增广拉格朗日{cite}`hestenes1969multiplier` {cite}`powell1969method`，通过松弛变量将不等式约束转换为等式约束；以及无松弛变量的Powell-Hestenes-Rockafellar公式{cite}`rockafellar1974augmented`，它对不等式约束使用逐点`max()`。对于大多数应用，经典的Hestenes-Powell公式可能表现更好。然而，对于具有极大量不等式约束的问题，PHR公式可能更可取，因为它避免了用松弛变量增大子问题的维度。

内层子问题使用嵌套的带边界约束的一阶TAO求解器求解。默认情况下，TAOALM使用拟牛顿-Krylov信赖域方法（TAOBQNKTR）。其他一阶方法（如TAOBNCG和TAOBQNLS）也适用，但对大多数应用强烈建议使用信赖域全局化。

#### 原始-对偶内点法（PDIPM）

TAOPDIPM方法（`-tao_type pdipm`）实现了一种原始-对偶内点法，用于求解如下形式的一般非线性规划问题

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) \\
\text{subject to} & g(x) = 0 \\
                  & h(x) \geq 0 \\
                  & x^- \leq x \leq x^+
\end{array}
$$ (eq_nlp_gen1)

此处，$f(x)$是非线性目标函数，$g(x)$，
$h(x)$是等式和不等式约束，并且
$x^-$和$x^+$是决策
变量$x$的下界和上界。

PDIPM使用松弛变量将不等式约束转换为等式
$z$和对数障碍项，将{eq}`eq_nlp_gen1`转换为

$$
\begin{aligned}
    \text{min}~&f(x) - \mu\sum_{i=1}^{nci}\ln z_i\\
    \text{s.t.}& \\
        &ce(x) = 0 \\
        &ci(x) - z = 0 \\
    \end{aligned}
$$ (eq_nlp_gen2)

此处，$ce(x)$是一组等式约束，包括
$g(x)$和固定决策变量，即$x^- = x = x^+$。
类似地，$ci(x)$是不等式约束，包括
$h(x)$以及$x$上的下界/上界/箱式约束。$\mu$
是一个随着优化推进而被驱动至零的参数。

{eq}`eq_nlp_gen2`）的拉格朗日函数为

$$
L_{\mu}(x,\lambda_{ce},\lambda_{ci},z) = f(x) + \lambda_{ce}^Tce(x) - \lambda_{ci}^T(ci(x) - z) - \mu\sum_{i=1}^{nci}\ln z_i
$$ (eq_lagrangian)

其中，$\lambda_{ce}$和$\lambda_{ci}$分别是等式约束和不等式约束的拉格朗日乘子。

最优性的一阶KKT条件如下

$$
\nabla L_{\mu}(x,\lambda_{ce},\lambda_{ci},z)    =
    \begin{bmatrix}
        \nabla f(x) + \nabla ce(x)^T\lambda_{ce} -  \nabla ci(x)^T \lambda_{ci} \\
        ce(x) \\
        ci(x) - z \\
        Z\Lambda_{ci}e - \mu e
    \end{bmatrix}
= 0
$$ (eq_nlp_kkt)

{eq}`eq_nlp_kkt`使用PETSc的SNES对象通过Newton法迭代求解。每次Newton迭代后，执行线搜索以更新$x$并强制满足
$z,\lambda_{ci} \geq 0$。障碍参数$\mu$也
在每次Newton迭代后更新。Newton更新通过求解二阶KKT系统$Hd = -\nabla L_{\mu}$获得。此处，$H$是KKT系统的Hessian矩阵。对于PDIPM等内点法，Hessian矩阵往往病态，因此需要使用直接求解器。我们建议使用LU预条件器`-pc_type lu`，并使用诸如`SuperLU_Dist`或`MUMPS`的直接线性求解器软件包。

### PDE约束优化

TAO求解如下形式的PDE约束优化问题

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & f(u,v) \\
\text{subject to} & g(u,v) = 0,
\end{array}
$$

其中，状态变量$u$是由$g$定义并由设计变量$v$参数化的离散化偏微分方程的解，$f$是目标函数。约束上的拉格朗日乘子记为$y$。该方法通过使用线性约束增广拉格朗日TAO求解器`tao_lcl`来设置。

求解这些问题时，我们作出两个主要假设：目标函数和PDE约束已被离散化，以便我们可以将优化问题视为有限维的，并且
$\nabla_u g(u,v)$对于所有$u$和$v$是可逆的。

(sec_tao_lcl)=

#### 线性约束增广拉格朗日方法（LCL）

给定当前迭代点$(u_k, v_k, y_k)$，线性约束增广拉格朗日方法近似求解优化问题

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & \tilde{f}_k(u, v) \\
\text{subject to} & A_k (u-u_k) + B_k (v-v_k) + g_k = 0,
\end{array}
$$

其中$A_k = \nabla_u g(u_k,v_k)$，
$B_k = \nabla_v g(u_k,v_k)$，以及$g_k = g(u_k, v_k)$和

$$
\tilde{f}_k(u,v) = f(u,v) - g(u,v)^T y^k + \frac{\rho_k}{2} \| g(u,v) \|^2
$$

是增广拉格朗日函数。该优化问题分两个阶段求解。第一阶段计算Newton方向并找到线性约束的可行点。第二阶段计算约化空间方向，该方向保持关于线性化约束的可行性并改进增广拉格朗日评价函数。

##### Newton步

Newton方向通过将设计变量固定在其当前值并针对状态变量求解线性化约束来获得。具体而言，我们求解方程组

$$
A_k du = -g_k
$$

以获得方向$du$。我们需要一个能为评价函数提供充分下降的方向

$$
\frac{1}{2} \|g(u,v)\|^2.
$$

即，我们要求$g_k^T A_k du < 0$。

如果Newton方向是下降方向，则我们选择罚参数$\rho_k$，使得$du$也是增广拉格朗日评价函数的充分下降方向。然后我们求
$\alpha$以近似最小化增广拉格朗日评价
函数沿Newton方向的取值。

$$
\displaystyle \min_{\alpha \geq 0} \; \tilde{f}_k(u_k + \alpha du, v_k).
$$

在搜索过程中，我们可以强制满足充分下降条件或Wolfe条件。新点

$$
\begin{array}{lcl}
u_{k+\frac{1}{2}} & = & u_k + \alpha_k du \\
v_{k+\frac{1}{2}} & = & v_k,
\end{array}
$$

满足线性约束

$$
A_k (u_{k+\frac{1}{2}} - u_k) + B_k (v_{k+\frac{1}{2}} - v_k) + \alpha_k g_k = 0.
$$

如果计算出的Newton方向不能为评价函数提供下降，则我们可以使用最速下降方向
在搜索过程中使用$du = -A_k^T g_k$。然而，
中间点近似满足线性约束这一推论不再成立。

##### 修正的约化空间步

现在，我们准备为修正后的优化问题计算约化空间步：

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & \tilde{f}_k(u, v) \\
\text{subject to} & A_k (u-u_k) + B_k (v-v_k) + \alpha_k g_k = 0.
\end{array}
$$

我们从变量替换开始

$$
\begin{array}{ll}
\displaystyle \min_{du,dv} & \tilde{f}_k(u_k+du, v_k+dv) \\
\text{subject to} & A_k du + B_k dv + \alpha_k g_k = 0
\end{array}
$$

并进行代换

$$
du = -A_k^{-1}(B_k dv + \alpha_k g_k).
$$

因此，我们需要求解的无约束优化问题是

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \tilde{f}_k(u_k-A_k^{-1}(B_k dv + \alpha_k g_k), v_k+dv), \\
\end{array}
$$

其等价于

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \tilde{f}_k(u_{k+\frac{1}{2}} - A_k^{-1} B_k dv, v_{k+\frac{1}{2}}+dv). \\
\end{array}
$$

我们对此问题应用一步有限内存拟牛顿法。该方向通过求解二次问题获得

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \frac{1}{2} dv^T \tilde{H}_k dv + \tilde{g}_{k+\frac{1}{2}}^T dv,
\end{array}
$$

其中$\tilde{H}_k$是约化Hessian矩阵的有限内存拟牛顿近似，一个正定矩阵，而$\tilde{g}_{k+\frac{1}{2}}$是约化梯度。

$$
\begin{array}{lcl}
\tilde{g}_{k+\frac{1}{2}} & = & \nabla_v \tilde{f}_k(u_{k+\frac{1}{2}}, v_{k+\frac{1}{2}}) -
          \nabla_u \tilde{f}_k(u_{k+\frac{1}{2}}, v_{k+\frac{1}{2}}) A_k^{-1} B_k \\
       & = & d_{k+\frac{1}{2}} + c_{k+\frac{1}{2}} A_k^{-1} B_k
\end{array}
$$

约化梯度通过一次线性化伴随求解获得

$$
y_{k+\frac{1}{2}} = A_k^{-T}c_{k+\frac{1}{2}}
$$

以及一些线性代数运算

$$
\tilde{g}_{k+\frac{1}{2}} = d_{k+\frac{1}{2}} + y_{k+\frac{1}{2}}^T B_k.
$$

由于Hessian近似是正定的且我们知道其逆，我们得到方向

$$
dv = -H_k^{-1} \tilde{g}_{k+\frac{1}{2}}
$$

并从一次线性化前向求解中恢复全空间方向，

$$
du = -A_k^{-1} B_k dv.
$$

得到满足线性约束的全空间方向后，我们现在沿该方向近似最小化增广拉格朗日价值函数。

$$
\begin{array}{lcl}
\displaystyle \min_{\beta \geq 0} & \tilde{f_k}(u_{k+\frac{1}{2}} + \beta du, v_{k+\frac{1}{2}} + \beta dv)
\end{array}
$$

我们在搜索过程中强制执行Wolfe条件。新点为

$$
\begin{array}{lcl}
u_{k+1} & = & u_{k+\frac{1}{2}} + \beta_k du \\
v_{k+1} & = & v_{k+\frac{1}{2}} + \beta_k dv.
\end{array}
$$

新点处的约化梯度由下式计算：

$$
\begin{array}{lcl}
y_{k+1} & = & A_k^{-T}c_{k+1} \\
\tilde{g}_{k+1} & = & d_{k+1} - y_{k+1}^T B_k,
\end{array}
$$

其中$c_{k+1} = \nabla_u \tilde{f}_k (u_{k+1},v_{k+1})$和
$d_{k+1} = \nabla_v \tilde{f}_k (u_{k+1},v_{k+1})$。这些
乘子$y_{k+1}$成为代码下一次迭代中使用的乘子。量$v_{k+\frac{1}{2}}$，
$v_{k+1}$、$\tilde{g}_{k+\frac{1}{2}}$和
$\tilde{g}_{k+1}$用于更新$H_k$以获得
代码下一次迭代中使用的约化Hessian矩阵的有限内存拟牛顿近似。如果无法执行更新，则跳过该更新。

(sec_tao_leastsquares)=

### 非线性最小二乘

给定函数$F: \mathbb R^n \to \mathbb R^m$，非线性最小二乘问题最小化

$$
f(x)= \| F(x) \|_2^2 = \sum_{i=1}^m F_i(x)^2.
$$ (eq_nlsf)

非线性方程$F$应使用函数指定
`TaoSetResidualRoutine()`.

(sec_tao_pounders)=

#### 有界约束正则化Gauss-Newton（BRGN）

TAOBRGN算法是一种Gauss-Newton方法，用于迭代求解非线性最小二乘问题，其迭代为

$$
x_{k+1} = x_k - \alpha_k(J_k^T J_k)^{-1} J_k^T r(x_k)
$$

其中$r(x)$是最小二乘残差向量，
$J_k = \partial r(x_k)/\partial x$是
残差的Jacobian，且$\alpha_k$是步长参数。换句话说，Gauss-Newton方法将目标函数的Hessian近似为$H_k \approx (J_k^T J_k)$，并将目标函数的梯度近似为
$g_k \approx -J_k r(x_k)$。最小二乘Jacobian，$J$，
应使用`TaoSetJacobianResidual()`例程提供给Tao。

BRGN（`-tao_type brgn`）实现添加正则化项$\beta(x)$，使得

$$
\min_{x} \; \frac{1}{2}\|R(x)\|_2^2 + \lambda\beta(x),
$$

其中$\lambda$是正则化器的标量权重。BRGN为$\beta(x)$提供两种默认实现：

- **L2范数** - $\beta(x) = \frac{1}{2}\|x_k\|_2^2$
- **L2范数近端点** -
  $\beta(x) = \frac{1}{2}\|x_k - x_{k-1}\|_2^2$
- **带字典的L1范数** -
  $\beta(x) = \|Dx\|_1 \approx \sum_{i} \sqrt{y_i^2 + \epsilon^2}-\epsilon$
  其中$y = Dx$和$\epsilon$是平滑近似
  参数。

正则化器权重可通过以下任一方式控制：
`TaoBRGNSetRegularizerWeight()`或`-tao_brgn_regularizer_weight`
命令行选项，而平滑近似参数可通过`TaoBRGNSetL1SmoothEpsilon()`或
`-tao_brgn_l1_smooth_epsilon`设置。对于L1范数项，用户可
使用`TaoBRGNSetDictionaryMatrix()`提供字典矩阵。如果未提供字典，则假定字典为单位矩阵，正则化器退化为稀疏解项。

正则化选择可使用命令行选项进行
`-tao_brgn_regularization_type (l2pure|l2prox|l1dict|user)`，其中`user`选项允许
用户定义自定义的$\mathcal{C}2$-连续正则化项。该自定义项可通过使用接口函数定义：

- `TaoBRGNSetRegularizerObjectiveAndGradientRoutine()` - 提供
  用于计算函数值和梯度的用户回调
  用于正则化项评估。
- `TaoBRGNSetRegularizerHessianRoutine()` - 提供用户回调
  用于计算正则化项的Hessian。

#### POUNDERS

求解最小二乘问题的一种算法
（{eq}`eq_nlsf`），当残差向量的Jacobian
$F$不可用时，是基于模型的POUNDERS（使用无导数
优化平方和）算法
（`tao_pounders`）。POUNDERS采用无导数信赖域
框架，如{cite}`dfobook`所述，以收敛到局部极小点。这种版本的POUNDERS应用于实际最小二乘问题的示例可在{cite}`unedf0`中找到。

##### 无导数信赖域算法

在每次迭代$k$中，算法维护一个模型
$m_k(x)$，如下所述，属于非线性最小二乘函数
$f$，以当前迭代点$x_k$为中心。

如果假设最大函数评估次数尚未达到且$\|\nabla m_k(x_k)\|_2>$`gtol`，则通过求解信赖域子问题获得下一个待评估点$x_+$。

$$
\min\left\{
 m_k(x) :
 \|x-x_k\|_{p} \leq \Delta_k,
 \right \},
$$ (eq_poundersp)

其中$\Delta_k$是当前信赖域半径。默认情况下我们使用带$p=\infty$的信赖域范数并求解
（{eq}`eq_poundersp`），使用BLMVM方法，如
{any}`sec_tao_blmvm`所述。虽然子问题是有界约束二次规划，但它可能不是凸的，BQPIP和GPCG方法可能无法求解该子问题。因此，应使用有界Newton-Krylov方法；默认是BNTR算法。注意：BNTR使用其自己的内部信赖域，这可能与模型问题（{eq}`eq_poundersp`）中使用的无穷范数信赖域冲突。

然后评估残差向量以获得$F(x_+)$，从而
$f(x_+)$。实际下降量与预测下降量之比，

$$
\rho_k = \frac{f(x_k)-f(x_+)}{m_k(x_k)-m_k(x_+)},
$$

以及模型在信赖域上的近似质量指标`valid`，随后用于更新迭代点，

$$
x_{k+1} = \left\{\begin{array}{ll}
x_+ & \text{if } \rho_k \geq \eta_1 \\
x_+ & \text{if } 0<\rho_k <\eta_1  \text{ and \texttt{valid}=\texttt{true}}
\\
x_k & \text{else},
\end{array}
\right.
$$

以及信赖域半径，

$$
\Delta_{k+1} = \left\{\begin{array}{ll}
 \text{min}(\gamma_1\Delta_k, \Delta_{\max}) & \text{if } \rho_k \geq
\eta_1 \text{ and } \|x_+-x_k\|_p\geq \omega_1\Delta_k \\
\gamma_0\Delta_k & \text{if } \rho_k < \eta_1 \text{ and
\texttt{valid}=\texttt{true}} \\
\Delta_k &  \text{else,}
\end{array}
\right.
$$

其中$0 < \eta_1 < 1$、$0 < \gamma_0 < 1 < \gamma_1$，
$0<\omega_1<1$和$\Delta_{\max}$是常数。

如果$\rho_k\leq 0$且`valid`为`false`，在上述更新后迭代点和信赖域半径保持不变，算法测试方向$x_+-x_k$是否改进模型。若不是，算法执行额外评估以获得
$F(x_k+d_k)$，其中$d_k$是改进模型的方向。

然后更新迭代计数器，并如下文所述获得下一个模型$m_{k}$。

##### 构建信赖域模型

在每次迭代中，POUNDERS使用可用已评估残差向量$\{ F(y_1), F(y_2), \cdots \}$的子集，为每个残差分量构建插值二次模型。这$m$个二次模型

$$
q_k^{(i)}(x) =
 F_i(x_k) + (x-x_k)^T g_k^{(i)} + \frac{1}{2} (x-x_k)^T H_k^{(i)} (x-x_k),
 \qquad i = 1, \ldots, m
$$ (eq_models)

因而满足插值条件

$$
q_k^{(i)}(y_j) = F_i(y_j), \qquad i=1, \ldots, m; \, j=1,\ldots , l_k
$$

在公共插值集$\{y_1, \cdots , y_{l_k}\}$上，其大小为
$l_k\in[n+1,$`npmax`$]$.

然后使用{any}`eq_models`中模型的梯度和Hessian构造主模型，

$$
m_k(x) = f(x_k) +
$$ (eq_newton2)

$$
2(x-x_k)^T \sum_{i=1}^{m} F_i(x_k) g_k^{(i)} + (x-x_k)^T \sum_{i=1}^{m} \left( g_k^{(i)} \left(g_k^{(i)}\right)^T +  F_i(x_k) H_k^{(i)}\right) (x-x_k).
$$

构建这些模型的过程还计算指标
`valid`，表示模型的局部质量。

##### 参数

POUNDERS支持以下可从命令行或PETSc选项文件设置的参数：

`-tao_pounders_delta delta`

：初始信赖域半径（$>0$，实数）。它用于
  确定初始邻域的大小，在该邻域内
  算法应进行搜索。

`-tao_pounders_npmax npmax`

：使用的最大插值点数（$n+2\leq$
  `npmax` $\leq 0.5(n+1)(n+2)$）。此输入提供给
  高级用户。我们建议默认值
  （`npmax`$=2n+1$）供其他人使用。

`-tao_pounders_gqt`

：使用gqt算法求解
  子问题（{eq}`eq_poundersp`）（使用$p=2$）
  而不是BQPIP。

`-pounders_subsolver`

：如果使用默认的BQPIP算法求解
  子问题（{eq}`eq_poundersp`），则
  子问题求解器的参数可通过命令行选项访问
  前缀`-pounders_subsolver_`。例如，

  ```
  -pounders_subsolver_tao_gatol 1.0e-5
  ```

  将子问题求解器的梯度容差设置为
  $10^{-5}$.

此外，用户提供初始解向量、用于存储可分离目标函数的向量，以及用于评估残差向量$F$的例程。这些在{any}`sec_tao_fghj`和{any}`sec_tao_evalsof`中详细描述。这里我们指出，由于没有梯度信息用于缩放，确保问题具有合理良好的缩放可能是有用的。一个简单的方法是重新缩放决策变量$x$，使其典型值预期位于单位超立方体$[0,1]^n$内。

##### 收敛说明

由于未向POUNDERS提供梯度函数，目标函数梯度的范数不可用。因此，对于收敛准则，该范数由模型梯度的范数近似，并且仅在模型梯度被认为是目标函数梯度的合理近似时使用。在实践中，对于昂贵的无导数问题，典型的终止依据是允许的最大函数评估次数。

(sec_tao_complementarity)=

### 互补性

混合互补问题，或箱约束变分不等式，与非线性方程组相关。它们由连续可微函数定义，
$F:\mathbb R^n \to \mathbb R^n$，以及边界，
$\ell \in \{\mathbb R\cup \{-\infty\}\}^n$和
$u \in \{\mathbb R\cup \{\infty\}\}^n$，作用于变量，使得
$\ell \leq u$。给定此信息，
$\mathbf{x}^* \in [\ell,u]$是以下问题的解
MCP($F$, $\ell$, $u$)，如果对每个
$i \in \{1, \ldots, n\}$，我们至少满足以下之一：

$$
\begin{aligned}
\begin{array}{ll}
F_i(x^*) \geq 0 & \text{if } x^*_i = \ell_i \\
F_i(x^*) = 0 & \text{if } \ell_i < x^*_i < u_i \\
F_i(x^*) \leq 0 & \text{if } x^*_i = u_i.
\end{array}\end{aligned}
$$

注意，当$\ell = \{-\infty\}^n$和
$u = \{\infty\}^n$时，我们得到非线性方程组，并且
$\ell = \{0\}^n$和$u = \{\infty\}^n$对应于
非线性互补问题{cite}`cottle:nonlinear`。

简单的互补条件来自优化{cite}`karush:minima` {cite}`kuhn.tucker:nonlinear`的一阶最优性条件。在简单的边界约束优化情形中，这些条件对应于MCP($\nabla f$, $\ell$, $u$)，其中
$f: \mathbb R^n \to \mathbb R$是目标函数。在
一维情形下，这些条件是直观的。如果解位于下界，则函数必须是递增的，并且
$\nabla f \geq 0$。如果解位于上界，则
函数必须是递减的，并且$\nabla f \leq 0$。如果解严格位于边界之间，则必须处于驻点，并且
$\nabla f = 0$。其他互补问题出现在经济学
和工程{cite}`ferris.pang:engineering`、博弈论{cite}`nash:equilibrium`以及金融{cite}`huang.pang:option`。

在求解应用之前，必须提供用于评估$F$及其雅可比矩阵的例程。还必须提供变量的边界$[\ell,u]$。如果未提供起始点，则使用全零的默认起始点。

#### 半光滑方法

TAO有两种用于求解混合互补问题的半光滑算法实现{cite}`munson.facchinei.ea:semismooth` {cite}`deluca.facchinei.ea:semismooth` {cite}`facchinei.fischer.ea:semismooth`。两者都基于使用Fischer-Burmeister函数{cite}`fischer:special`将混合互补问题重新表述为非光滑方程组。对重新表述后的系统应用非光滑牛顿法以计算解。此类方法的理论性质在上述参考文献中详细说明。

Fischer-Burmeister函数$\phi:\mathbb R^2 \to \mathbb R$定义为

$$
\begin{aligned}
\phi(a,b) := \sqrt{a^2 + b^2} - a - b.\end{aligned}
$$

该函数具有以下关键性质，

$$
\begin{aligned}
\begin{array}{lcr}
        \phi(a,b) = 0 & \Leftrightarrow & a \geq 0,\; b \geq 0,\; ab = 0,
\end{array}\end{aligned}
$$

在将混合互补问题重新表述为方程组$\Phi(x) = 0$时使用，其中
$\Phi:\mathbb R^n \to \mathbb R^n$。重新表述定义为
按分量定义为

$$
\begin{aligned}
\Phi_i(x) := \left\{ \begin{array}{ll}
   \phi(x_i - l_i, F_i(x)) & \text{if } -\infty < l_i < u_i = \infty, \\
   -\phi(u_i-x_i, -F_i(x)) & \text{if } -\infty = l_i < u_i < \infty, \\
   \phi(x_i - l_i, \phi(u_i - x_i, - F_i(x))) & \text{if } -\infty < l_i < u_i < \infty, \\
   -F_i(x) & \text{if } -\infty = l_i < u_i = \infty, \\
   l_i - x_i & \text{if } -\infty < l_i = u_i < \infty.
   \end{array} \right.\end{aligned}
$$

我们注意到$\Phi$并非处处可微，但满足半光滑性质{cite}`mifflin:semismooth` {cite}`qi:convergence` {cite}`qi.sun:nonsmooth`。此外，自然优值函数，
$\Psi(x) := \frac{1}{2} \| \Phi(x) \|_2^2$，是连续
可微的。

两个半光滑 TAO 求解器均通过应用带线搜索的非光滑牛顿法求解方程组 $\Phi(x) = 0$。我们通过求解方程组计算方向 $d^k$，
$H^kd^k = -\Phi(x^k)$，其中 $H^k$ 是
$B$-次微分 {cite}`qi.sun:nonsmooth`，属于
$\Phi$ 在 $x^k$ 处。如果计算出的方向不
满足合适的下降条件，则我们使用价值函数的负梯度 $-\nabla \Psi(x^k)$ 作为搜索方向。使用标准 Armijo 搜索 {cite}`armijo:minimization` 来寻找新的迭代。通过设置适当的运行时选项也可使用非单调搜索 {cite}`grippo.lampariello.ea:nonmonotone`。更多细节请参见 {any}`sec_tao_linesearch`。

TAO 中可用的第一个半光滑算法不保证相对于边界 $[\ell, u]$ 保持可行，称为不可行半光滑法。该方法可通过使用 `tao_ssils` 求解器指定。在这种情况下，使用的下降检验是

$$
\begin{aligned}
\nabla \Psi(x^k)^Td^k \leq -\delta\| d^k \|^\rho.\end{aligned}
$$

$\delta > 0$ 和 $\rho > 2$ 均可通过使用运行时选项 `-tao_ssils_delta delta` 和
`-tao_ssils_rho rho` 分别修改。默认情况下，
$\delta = 10^{-10}$ 和 $\rho = 2.1$。

另一种替代方法是使用投影 Armijo 线搜索来相对于边界保持可行。该方法可通过使用 `tao_ssfls` 求解器指定。所使用的下降检验与上述相同，其中此情况下的方向对应于投影线搜索所搜索的分段线性弧的第一部分。两者
$\delta > 0$ 和 $\rho > 2$ 可通过使用
运行时选项 `-tao_ssfls_delta delta` 和
`-tao_ssfls_rho rho` 分别修改。默认情况下，
$\delta = 10^{-10}$ 和 $\rho = 2.1$。

推荐的算法是不可行半光滑法，
`tao_ssils`，因为其具有很强的全局和局部收敛
性质。然而，如果已知 $F$ 在盒 $[\ell,u]$ 外未定义，可能是因为存在
$\log$ 函数，则强制可行版本的
算法 `tao_ssfls` 是一个合理的替代方案。

#### 活动集方法

TAO 还包含两种用于求解互补问题的活动集半光滑方法。这些方法求解通过活动约束的块消元构建的约化系统。在这些情况下，次微分使这种块消元成为可能。

TAO 中可用的第一个活动集半光滑算法不保证相对于边界 $[\ell, u]$ 保持可行，称为不可行活动集半光滑法。该方法可通过使用 `tao_asils` 求解器指定。

另一种替代方法是使用投影 Armijo 线搜索来相对于边界保持可行。该方法可通过使用 `tao_asfls` 求解器指定。

(sec_tao_quadratic)=

### 二次求解器

二次求解器求解如下形式的优化问题

$$
\begin{array}{ll}
\displaystyle \min_{x} & \frac{1}{2}x^T Q x + c^T x \\
\text{subject to} & l \geq x \geq u
\end{array}
$$

其中目标函数的梯度和 Hessian 均为常数。

#### 梯度投影共轭梯度法（GPCG）

GPCG {cite}`more-toraldo` 算法与第 {any}`sec_tao_tron` 节讨论的 TRON 算法非常相似，不同之处在于它假设目标函数是二次且凸的。因此，它仅计算一次函数、梯度和 Hessian。由于目标函数是二次的，该算法不使用信赖域。适用于 TRON 的所有选项（信赖域选项除外）也适用于 GPCG。它可通过使用 TAO 求解器设置
`tao_gpcg` 或通过选项标志 `-tao_type gpcg` 设置。

(sec_tao_bqpip)=

#### 内点牛顿法（BQPIP）

BQPIP 算法是一种用于有界约束二次优化的内点法。它可通过使用
`tao_bqpip` 的 TAO 求解器或通过选项标志 `-tao_type bgpip` 设置。由于它
假设目标函数是二次的，它仅计算一次函数、梯度和 Hessian。该方法还需要求解线性方程组，其求解器可通过命令 `TaoGetKSP()` 访问和修改。

### 遗留和贡献求解器

#### 正则化风险最小化的束方法（BMRM）

BMRM 是一种优化如下形式的无约束目标的数值方法
$f(x) + 0.5 \lambda \| x \|^2$。这里 $f$ 是一个凸
函数，且在整个空间上有限。$\lambda$ 是一个正权重参数，而 $\| x \|$ 是
$x$ 的欧几里得范数。该算法仅需要一个例程，给定一个
$x$，返回 $f(x)$ 的值以及
$f$ 在 $x$ 处的梯度。

#### 象限方向有限内存拟牛顿法（OWLQN）

OWLQN {cite}`owlqn` 是一种优化如下形式的无约束目标的数值方法
$f(x) + \lambda \|x\|_1$。这里 f 是一个凸且可微的
函数，$\lambda$ 是一个正权重参数，并且
$\| x \|_1$ 是 $\ell_1$ 范数（针对 $x$）：
$\sum_i |x_i|$。该算法仅需要计算
$f$ 的值及其梯度。

(sec_tao_tron)=

#### 信赖域牛顿法（TRON）

TRON {cite}`lin_c3` 算法是一种活动集方法，它结合梯度投影和预条件共轭梯度法来最小化目标函数。TRON 算法的每次迭代都需要函数、梯度和 Hessian 计算。在每次迭代中，算法首先应用若干次共轭梯度迭代。在这些迭代之后，TRON 求解器暂时忽略等于其某个边界的变量，并对剩余 *自由* 变量集合的二次模型应用预条件共轭梯度法。

TRON 算法求解一个约化线性方程组，该方程组由对应于位于上下界之间的变量的行和列定义。TRON 算法对共轭梯度应用信赖域以确保收敛。初始信赖域半径可通过以下命令设置
`TaoSetInitialTrustRegionRadius()`，而当前信赖域大小
可通过使用命令 `TaoGetCurrentTrustRegionRadius()` 找到。初始信赖域会显著改变算法的收敛速度，应针对最佳性能进行调优和调整。

此算法将在下一版本中弃用，取而代之的是有界牛顿信赖域（BNTR）算法。

(sec_tao_blmvm)=

#### 有界约束有限内存变度量方法（BLMVM）

BLMVM 是一种有限内存变度量方法，是用于无约束优化的 LMVM 方法的有界约束变体。它使用投影梯度来近似 Hessian，从而无需进行 Hessian 评估。该方法可通过 TAO 求解器 `tao_blmvm` 设置。有关更多详细信息，请参见无约束算法中的 LMVM 部分以及 PETSc 手册中的 LMVM 矩阵文档。

此算法将在下一版本中弃用，取而代之的是有界拟牛顿线搜索（BQNLS）算法。

## 高级选项

本节讨论适用于大多数 TAO 求解器和问题类的选项与例程。特别地，我们重点关注线性求解器、收敛测试和线搜索。

(sec_tao_linearsolvers)=

### 线性求解器

许多优化算法中计算量最大的阶段之一涉及求解线性方程组。线性求解器的性能对于高效计算解可能至关重要。由于线性方程求解器通常具有多种相关选项，TAO 允许用户使用以下命令访问线性求解器

```
TaoGetKSP(Tao, KSP *);
```

命令。借助对 KSP 对象的访问，用户可针对其应用对其进行定制，以实现性能提升。有关 PETSc 中 KSP 选项的更多详细信息，可在 {doc}`/manual/index` 中找到。

### 监视器

默认情况下，TAO 求解器静默运行，不显示有关迭代的信息。用户可通过以下命令启动监视

```
TaoMonitorSet(Tao, PetscErrorCode (*mon)(Tao,void*), void*);
```

例程 `mon` 表示用户定义的监视例程，而
`void*` 表示用于私有数据的可选用户定义上下文，该私有数据供
监视例程使用。

由 `TaoMonitorSet()` 设置的例程在优化求解器的每次迭代期间被调用一次。因此，用户可以将此例程用于任何应在解更新后完成的应用特定计算。

(sec_tao_convergence)=

### 收敛测试

求解器的收敛可以多种方式定义。TAO 默认使用的方法在 {any}`sec_tao_customize` 中提及。这些方法包括绝对和相对收敛容差，以及函数评估的最大迭代次数。如果这些选择不够充分，用户可以指定自定义测试

用户可以设置形式如下的自定义收敛测试

```
PetscErrorCode  conv(Tao, void*);
```

第二个参数是指向用户定义结构的指针。在该例程内，可通过诸如 `TaoGetSolutionStatus()` 和 `TaoGetTolerances()` 之类的例程查询求解器在当前迭代的解向量、梯度向量或其他统计量。

要在 TAO 求解器中使用此收敛测试，可使用以下命令

```
TaoSetConvergenceTest(Tao, PetscErrorCode (*conv)(Tao,void*), void*);
```

此命令的第二个参数是收敛例程，而收敛测试例程的最后一个参数表示用于私有数据的可选用户定义上下文。收敛例程接收 TAO 求解器和此私有数据结构。终止标志可通过使用以下例程设置

```
TaoSetConvergedReason(Tao, TaoConvergedReason);
```

(sec_tao_linesearch)=

### 线搜索

通过使用命令行选项 `-tao_ls_type`。可用的线搜索包括 Moré-Thuente {cite}`more:92`、Armijo、gpcg 和 unit。

线搜索例程涉及若干参数，这些参数设为对许多应用而言合理的默认值。用户可通过以下选项覆盖默认值

- `-tao_ls_max_funcs max`
- `-tao_ls_stepmin min`
- `-tao_ls_stepmax max`
- `-tao_ls_ftol ftol`
- `-tao_ls_gtol gtol`
- `-tao_ls_rtol rtol`

应使用选项 `-help` 运行 TAO 程序以获取详细信息。用户可以模仿所提供的某个默认实现来编写自己的定制线搜索代码。

(sec_tao_recyclehistory)=

### 历史信息回收

某些 TAO 算法可以重用先前
`TaoSolve()` 调用中积累的信息，以热启动新解。这可以通过以下方式启用
使用 `-tao_recycle_history` 标志，或在代码中通过
`TaoSetRecycleHistory()` 接口。

对于非线性共轭梯度求解器（`TAOBNCG`），此选项重用先前 `TaoSolve()` 调用中的最新搜索方向，以计算新的 `TaoSolve()` 的初始搜索方向。默认情况下，该功能处于禁用状态，算法将初始方向设为负梯度。

对于拟牛顿方法族（`TAOBQNLS`、`TAOBQNKLS`，
`TAOBQNKTR`、`TAOBQNKTL`），该选项重用累积的
来自上一次 `TaoSolve()` 调用的拟牛顿 Hessian 近似。默认情况下，该功能被禁用，算法会在每次新的 `TaoSolve()` 开始时将拟牛顿近似重置为单位矩阵。

该选项标志对其他 TAO 求解器没有影响。

(sec_tao_addsolver)=

## 添加求解器

TAO 和 PETSc 的优势之一是能够允许用户用新的用户定义算法扩展内置求解器。当然可以在 TAO 框架之外开发新的优化算法，但使用 TAO 实现求解器具有许多优势，

1. TAO 包含具有相同接口的其他优化求解器，
   因此应用问题可以方便地切换求解器以比较
   它们的有效性。
2. TAO 提供对函数求值和导数
   信息的支持。它允许直接求值这些信息
   由应用开发者进行，包含对有限
   差分近似的有限支持，并允许使用无矩阵
   方法。求解器可以获取该函数和导数
   信息通过一个简单接口，而其
   计算细节在工具包内处理。
3. TAO 提供线搜索、收敛测试、监控例程，
   以及其他有助于优化算法的工具。该
   工具的可用性意味着优化求解器的开发者
   不必编写这些实用工具。
4. PETSc 提供向量、矩阵、索引集和线性求解器，这些
   可供求解器使用。这些对象是标准数学
   构造，具有许多不同的实现。这些对象
   可以分布在多个处理器上，限制在单个
   处理器上，具有稠密表示，使用稀疏数据结构，
   或以许多其他方式变化。TAO 求解器不需要知道这些
   对象如何表示，或者定义在它们上的操作如何
   实现。相反，求解器通过
   一个抽象接口应用这些操作，将细节留给 PETSc 和外部
   库。这种抽象允许求解器无缝地使用
   各种数据结构，同时允许应用开发者
   选择为其目的量身定制的数据结构。
5. PETSc 为用户提供了一种方便的方法，用于在
   运行时设置选项、性能分析和调试。

(header_file_1)=

### 头文件

TAO 求解器实现文件必须包含 TAO 实现文件
`taoimpl.h`:

```
#include "petsc/private/taoimpl.h"
```

该文件包含通常对应用程序员隐藏、但求解器实现可能需要访问的数据元素。

### TAO 与求解器的接口

TAO 求解器必须用 C 或 C++ 编写，并包含若干具有特定调用序列的例程。其中两个例程是必需的：一个用适当信息初始化 TAO 结构，另一个将算法应用于问题实例。还可以编写其他例程来设置求解器内的选项、查看求解器、建立适当的数据结构并销毁这些数据结构。例如，为了实现共轭梯度算法，以下结构很有用。

```
typedef struct{

  PetscReal beta;
  PetscReal eta;
  PetscInt  ngradtseps;
  PetscInt  nresetsteps;
  Vec X_old;
  Vec G_old;

} TAO_CG;
```

该结构包含两个参数、两个计数器和两个工作向量。这里不需要解向量和梯度向量，因为 TAO 结构具有指向它们的指针。

#### 求解器例程

所有 TAO 求解器都有一个接受 TAO 结构并计算解的例程。当应用程序使用例程 `TaoSolve()` 时，TAO 将调用该例程，并向求解器传递有关目标函数和约束的信息、指向变量向量和梯度向量的指针，以及对线搜索、线性求解器和收敛监控的支持。例如，考虑以下使用共轭梯度法求解无约束最小化问题的代码。

```
PetscErrorCode TaoSolve_CG(Tao tao)
{
  TAO_CG  *cg = (TAO_CG *) tao->data;
  Vec x = tao->solution;
  Vec g = tao->gradient;
  Vec s = tao->stepdirection;
  PetscInt     iter=0;
  PetscReal  gnormPrev,gdx,f,gnorm,steplength=0;
  TaoLineSearchConvergedReason lsflag=TAO_LINESEARCH_CONTINUE_ITERATING;
  TaoConvergedReason reason=TAO_CONTINUE_ITERATING;

  PetscFunctionBegin;

  PetscCall(TaoComputeObjectiveAndGradient(tao,x,&f,g));
  PetscCall(VecNorm(g,NORM_2,&gnorm));

  PetscCall(VecSet(s,0));

  cg->beta=0;
  gnormPrev = gnorm;

  /* Enter loop */
  while (1){

    /* Test for convergence */
    PetscCall(TaoMonitor(tao,iter,f,gnorm,0.0,step,&reason));
    if (reason!=TAO_CONTINUE_ITERATING) break;

    cg->beta=(gnorm*gnorm)/(gnormPrev*gnormPrev);
    PetscCall(VecScale(s,cg->beta));
    PetscCall(VecAXPY(s,-1.0,g));

    PetscCall(VecDot(s,g,&gdx));
    if (gdx>=0){     /* If not a descent direction, use gradient */
      PetscCall(VecCopy(g,s));
      PetscCall(VecScale(s,-1.0));
      gdx=-gnorm*gnorm;
    }

    /* Line Search */
    gnormPrev = gnorm;  step=1.0;
    PetscCall(TaoLineSearchSetInitialStepLength(tao->linesearch,1.0));
    PetscCall(TaoLineSearchApply(tao->linesearch,x,&f,g,s,&steplength,&lsflag));
    PetscCall(TaoAddLineSearchCounts(tao));
    PetscCall(VecNorm(g,NORM_2,&gnorm));
    iter++;
  }

  PetscFunctionReturn(PETSC_SUCCESS);
}
```

该例程的第一行将第二个参数转换为指向 `TAO_CG` 数据结构的指针。该结构包含指向三个向量和一个标量的指针，这些将在算法中需要。

在声明并初始化若干变量后，求解器使用例程 `TaoComputeObjectiveAndGradient()` 让 TAO 在当前点计算函数和梯度。其他例程可用于计算 Hessian 矩阵或计算约束。TAO 可以通过直接求值或其他方式获取这些信息，但这些细节不影响我们对该算法的实现。

梯度的范数是无约束最小化求解器用来定义收敛的标准度量。该量始终非负，并在解处等于零。求解器将把该量、当前函数值、当前迭代次数以及不可行性度量通过例程传递给 TAO

```
PetscErrorCode TaoMonitor(Tao tao, PetscInt iter, PetscReal f,
               PetscReal res, PetscReal cnorm, PetscReal steplength,
               TaoConvergedReason *reason);
```

大多数优化算法都是迭代的，求解器应在每次迭代的某处包含此命令。此例程记录此信息，并应用任何由默认或用户设置的监控例程和收敛测试。在此例程中，第二个参数是当前迭代次数，第三个参数是当前函数值。第四个参数是与当前解和最优解之间距离相关的非负误差度量。此度量的示例包括梯度的范数或对偶间隙的平方根。第五个参数是非负误差，通常表示不可行性的度量，例如约束的范数或违反边界。对于无约束求解器，此数值应为零。第六个参数是非负步长，或者是加到前一次迭代点上的步方向的倍数。收敛测试的结果在最后一个参数中返回。如果终止原因是 `TAO_CONTINUE_ITERATING`，算法应继续。

在此监控例程之后，求解器使用共轭梯度算法并使用 Vec 对象进行计算，计算出一个步方向。这些方法包括将向量相加和计算内积。这些方法的完整列表可在手册页中找到。

非线性共轭梯度算法还需要线搜索。TAO 提供了若干线搜索以及对其使用的支持。该例程

```
TaoLineSearchApply(TaoLineSearch ls, Vec x, PetscReal *f, Vec g,
                       TaoVec *s, PetscReal *steplength,
                       TaoLineSearchConvergedReason *lsflag)
```

将当前解、梯度和目标值传递给线搜索，并返回新的解、梯度和目标值。有关线搜索的更多细节可在 {any}`sec_tao_linesearch` 中找到。所应用线搜索的细节在创建线搜索时于其他地方指定。

TAO 还包括对使用 PETSc KSP 对象的线性求解器的支持。尽管此算法不需要线性求解器，但线性求解器是许多算法的重要组成部分。有关这些求解器使用的详细信息可在 PETSc 用户手册中找到。

#### 创建例程

TAO 求解器在单独的例程中针对特定算法进行初始化。此例程设置默认收敛容差，根据需要创建线搜索或线性求解器，并创建此求解器所需的结构。例如，创建上述非线性共轭梯度算法的例程可按如下方式实现。

```
PETSC_EXTERN PetscErrorCode TaoCreate_CG(Tao tao)
{
  TAO_CG *cg = (TAO_CG*)tao->data;
  const char *morethuente_type = TAOLINESEARCH_MT;

  PetscFunctionBegin;

  PetscCall(PetscNew(&cg));
  tao->data = (void*)cg;
  cg->eta = 0.1;
  cg->delta_min = 1e-7;
  cg->delta_max = 100;
  cg->cg_type = CG_PolakRibierePlus;

  tao->max_it = 2000;
  tao->max_funcs = 4000;

  tao->ops->setup = TaoSetUp_CG;
  tao->ops->solve = TaoSolve_CG;
  tao->ops->view = TaoView_CG;
  tao->ops->setfromoptions = TaoSetFromOptions_CG;
  tao->ops->destroy = TaoDestroy_CG;

  PetscCall(TaoLineSearchCreate(((PetscObject)tao)->comm, &tao->linesearch));
  PetscCall(TaoLineSearchSetType(tao->linesearch, morethuente_type));
  PetscCall(TaoLineSearchUseTaoRoutines(tao->linesearch, tao));

  PetscFunctionReturn(PETSC_SUCCESS);
}
EXTERN_C_END
```

此例程声明一些变量，然后为
`TAO_CG` 数据结构。注意 `Tao` 对象现在有一个
指向此数据结构的指针（`tao->data`），以便为此求解器实现编写的其他函数可以访问它。

最后，此求解器将所有其他例程的名称传递给 TAO。

最后，此求解器将求解器使用的所有其他例程的名称传递给 TAO。

注意，行 `EXTERN_C_BEGIN` 和 `EXTERN_C_END` 包围此例程。需要这些宏来保留此函数的名称，而不受 C++ 编译器（如果使用）的任何名称修饰。

#### 销毁例程

大多数求解器需要的另一个例程销毁由先前例程创建的数据结构。对于前面讨论的非线性共轭梯度法，以下例程销毁两个工作向量和 `TAO_CG` 结构。

```
PetscErrorCode TaoDestroy_CG(TAO_SOLVER tao)
{
  TAO_CG *cg = (TAO_CG *) tao->data;

  PetscFunctionBegin;

  PetscCall(VecDestroy(&cg->X_old));
  PetscCall(VecDestroy(&cg->G_old));

  PetscFree(tao->data);
  tao->data = NULL;

  PetscFunctionReturn(PETSC_SUCCESS);
}
```

此例程从 `TaoDestroy()` 例程内部调用。此例程中仅销毁特定于算法的数据对象；任何由 TAO 索引的对象（`tao->linesearch`、`tao->ksp`、
`tao->gradient` 等）将由 TAO 在紧接着
SetUp 例程

#### SetUp 例程

如果设置例程已由初始化例程设置，TAO 将在执行 `TaoSolve()` 期间调用它。虽然此例程是可选的，但通常提供它来分配梯度向量、工作向量以及求解器所需的其他数据结构。它应具有以下形式。

```
PetscErrorCode TaoSetUp_CG(Tao tao)
{
  TAO_CG *cg = (TAO_CG*)tao->data;
  PetscFunctionBegin;

  PetscCall(VecDuplicate(tao->solution,&tao->gradient));
  PetscCall(VecDuplicate(tao->solution,&tao->stepdirection));
  PetscCall(VecDuplicate(tao->solution,&cg->X_old));
  PetscCall(VecDuplicate(tao->solution,&cg->G_old));

  PetscFunctionReturn(PETSC_SUCCESS);
}
```

#### SetFromOptions 例程

SetFromOptions 例程应用于检查用户设置的任何特定于算法的选项，并将在应用程序调用 `TaoSetFromOptions()` 时被调用。它应具有以下形式。

```
PetscErrorCode TaoSetFromOptions_CG(Tao tao, void *solver);
{
  TAO_CG *cg = (TAO_CG*)solver;
  PetscFunctionBegin;
  PetscCall(PetscOptionsReal("-tao_cg_eta","restart tolerance","",cg->eta,&cg->eta,0));
  PetscCall(PetscOptionsReal("-tao_cg_delta_min","minimum delta value","",cg->delta_min,&cg->delta_min,0));
  PetscCall(PetscOptionsReal("-tao_cg_delta_max","maximum delta value","",cg->delta_max,&cg->delta_max,0));
  PetscFunctionReturn(PETSC_SUCCESS);
}
```

#### View 例程

View 例程应用于在求解结束时输出任何特定于算法的信息或统计信息。当应用程序调用 `TaoView()` 或使用命令行选项 `-tao_view` 时，将调用此例程。它应具有以下形式。

```
PetscErrorCode TaoView_CG(Tao tao, PetscViewer viewer)
{
  TAO_CG *cg = (TAO_CG*)tao->data;

  PetscFunctionBegin;
  PetscCall(PetscViewerASCIIPushTab(viewer));
  PetscCall(PetscViewerASCIIPrintf(viewer,"Grad. steps: %d\n",cg->ngradsteps));
  PetscCall(PetscViewerASCIIPrintf(viewer,"Reset steps: %d\n",cg->nresetsteps));
  PetscCall(PetscViewerASCIIPopTab(viewer));
  PetscFunctionReturn(PETSC_SUCCESS);
}
```

#### 注册求解器

一旦实现了新求解器，TAO需要知道求解器的名称以及使用哪个函数来创建求解器。为此，可以使用例程

```
TaoRegister(const char *name,
                const char *path,
                const char *cname,
                PetscErrorCode (*create) (Tao));
```

其中`name`是求解器的名称（即`tao_blmvm`），`path`是包含该求解器的库的路径，`cname`是创建该求解器的例程名称（在我们的情况下为`TaoCreate_CG`），而`create`是指向该创建例程的指针。如果使用动态加载，则第四个参数将被忽略。

求解器注册后，可以通过使用`TaoSetType()`函数或使用
`-tao_type`命令行选项来选择新求解器。

(sec_tao_cutest)=

## 使用TAO求解无约束CUTEst问题

<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/cutest.c.html">
<code>src/tao/unconstrained/tutorials/cutest.c</code></a> solves continuous,
使用TAO求解无约束CUTEst问题，使用CUTEst的起始点和回调。尚不支持有限变量边界和一般约束。PETSc必须配置为支持cutest和sifdecode，即使用

```console
--download-cutest --download-sifdecode --with-meson --with-ninja
```

CUTEst和SIFDecode需要Fortran编译器和Meson来构建。Meson需要Python 3。Configure不会自行搜索Meson及其Ninja后端：对于现有安装，使用`--with-meson`和`--with-ninja`，或者
使用`--download-meson`和`--download-ninja`来构建它们。
预安装的CUTEst和SIFDecode不需要Meson或Ninja。

`--download-cutest`安装单精度、双精度和四精度库
无论PETSc索引宽度如何，均使用32位CUTEst整数。问题规模和CUTEst索引必须适合32位整数。构建全部三种精度需要支持四精度的Fortran编译器和quadmath库。

对于现有安装，使用`--with-cutest-dir=/path/to/cutest`和
`--with-sifdecode-dir=/path/to/sifdecode`。或者指定
`--with-sifdecode=1 --with-sifdecode-exec=/path/to/sifdecoder`.
Configure会检查所选精度的CUTEst库及所需符号。对于这些示例，现有CUTEst库必须支持运行时问题加载（2.5.1或更高版本）、与PETSc相同的精度以及32位CUTEst整数。CUTEst直接链接到教程和Hessian检查器中。对于解码后的问题，使用兼容的Fortran编译器。教程和Hessian检查器要求实数、双精度PETSc标量以及动态库支持。

提供的SIF文件位于`share/petsc/datafiles/cutest`，解码makefile和运行器位于`share/petsc/cutest`。教程和Hessian检查器共享`include/petsc/private/taocutestimpl.h`中的回调。解码运行器需要Python 3，并且仅使用其标准库。

以下命令假设您位于`src/tao/unconstrained/tutorials`，并且已为您的PETSc构建设置`PETSC_DIR`和`PETSC_ARCH`。

### 求解Rosenbrock示例

文件`share/petsc/datafiles/cutest/ROSENBR.SIF`包含双变量Rosenbrock问题，起始点为$(-1.2, 1)$，最小值位于$(1, 1)$。

1. 构建TAO示例：

   ```sh
   make cutest
   ```

2. 为该问题创建一个目录，并使用提供的makefile来解码
   并编译它：

   ```sh
   mkdir rosenbrock
   cd rosenbrock
   make -f "$PETSC_DIR/share/petsc/cutest/makefile" \
     SIF="$PETSC_DIR/share/petsc/datafiles/cutest/ROSENBR.SIF"
   ```

   makefile以PETSc配置的精度运行SIFDecode，编译生成的
   Fortran例程，并将它们链接到`libcutest_ROSENBR.so`。该库
   名称使用不带目录或扩展名的SIF文件名。它使用
   PETSc配置的解码器、编译器和共享库标志。在具有
   不同共享库后缀的平台上，请使用由
   makefile生成的库文件名，用于下面的命令。

   SIFDecode还会创建`OUTSDIF.d`，其中包含解码后的问题数据。
   将此文件与库放在一起。

3. 从同一个`rosenbrock`目录运行求解器：

   ```sh
   ../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
     -tao_type ntr
   ```

这会从CUTEst的起始点运行TAO的Newton信赖域方法，并打印可读的摘要。添加`-cutest_solution_view`以打印最终解向量。

解码后的问题可以重用，无需再次解码或编译。仍在`rosenbrock`中时，运行TAO的有限内存变度量方法：

```sh
../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -tao_type lmvm
```

或使用带线搜索的SNES不精确Newton：

```sh
../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -tao_type snes -snes_type newtonls
```

驱动程序默认组装稀疏Hessian。使用`-cutest_hessian shell`可获得精确的Hessian-向量乘积，而无需组装Hessian。通常的TAO、SNES、KSP和PC选项可配置所选求解器。

对于另一个SIF文件，创建一个单独的问题目录，并将`SIF`设置为该文件的完整路径，重复makefile命令。更多无约束问题可从[CUTEst SIF集合](https://github.com/ralna/SIF)获得。

选项`-cutest_result result.csv`用CSV文件替换屏幕摘要，该文件包含初始和最终目标函数值和梯度范数、终止原因、迭代次数、回调评估次数以及Hessian-向量乘积次数。

### 检查问题的Hessian

仍在`rosenbrock`中时，使用相同的库和`OUTSDIF.d`构建并运行Hessian检查器：

```sh
make -C ../../../tests cutest
../../../tests/cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -cutest_check_type matrix -info :mat | grep CheckHessian
```

`matrix`检查会在五个点比较组装Hessian和shell Hessian及其转置，包括在试验点进行目标函数和梯度评估之后以及重置求解器移位之后。由于每个Hessian都是对称的，两个乘法方向必须与同一参考一致。使用`-info :mat`时，检查器报告相对差异。要使用随机向量比较正向和转置乘积，请运行：

```sh
../../../tests/cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -cutest_check_type mult
```

使用 `-cutest_check_vectors n` 设置每个乘法方向的随机向量数量（默认 8）。测试使用 `ROSENBR.SIF` 以及来自同一数据目录的多项式问题 `COOHESS.SIF` 来检验两种比较方法。

```{rubric} 脚注
```

[^mpi]: 有关 MPI 和 PETSc 的更多信息，请参见 {any}`sec_running`。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
