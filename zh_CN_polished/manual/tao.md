(ch_tao)=

# TAO：优化求解器

高级优化工具包（TAO）专注于开发适用于高性能计算架构的大规模优化问题求解算法。TAO 提供了以下类型问题的求解方法：

- {any}`sec_tao_leastsquares`
- {any}`sec_tao_quadratic`
- {any}`sec_tao_unconstrained`
- {any}`sec_tao_bound`
- {any}`sec_tao_constrained`
- {any}`sec_tao_complementary`
- {any}`sec_tao_pde_constrained`

(sec_tao_getting_started)=

## 快速入门：一个简单的 TAO 示例

为帮助读者快速上手 TAO，我们先介绍一个简单的单处理器示例。有关如何使用 TAO 求解器的详细讨论，请参阅 {any}`sec_tao_solvers`。{any}`below <tao_example1>` 中的代码用于最小化扩展 Rosenbrock 函数 $f: \mathbb R^n \to \mathbb R$，其定义如下：

$$
f(x) = \sum_{i=0}^{m-1} \left( \alpha(x_{2i+1}-x_{2i}^2)^2 + (1-x_{2i})^2 \right),
$$

其中 $n = 2m$ 为变量个数。虽然这里使用 C 语言介绍 TAO，但 TAO 也可用于 C++、Fortran 和 Python。有关使用 Fortran 的其他注意事项，请参阅 {any}`ch_fortran`。

{any}`the example <tao_example1>` 中的代码包含了编写大多数 TAO 程序所需的许多组成部分，有助于说明复杂优化问题中涉及的功能。为便于展示，示例省略了一些非必要代码行，也省略了两个必要的例程实现：`FormFunctionGradient` 用于计算函数值和梯度，`FormHessian` 用于计算 Rosenbrock 函数的 Hessian 矩阵。完整代码见 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/rosenbrock1.c.html">\$TAO_DIR/src/unconstrained/tutorials/rosenbrock1.c</a>。以下各节将逐行讲解 {any}`the example <tao_example1>` 中的代码。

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

许多 TAO 应用会按一系列步骤求解优化问题：首先，用户创建 `Tao` 上下文并选择默认算法；随后设置回调例程以及向量（`Vec`）和矩阵（`Mat`）数据结构。回调例程用于计算目标函数、梯度以及（可选的）Hessian 矩阵。接着，用户调用 TAO 求解优化问题，最后销毁 `Tao` 上下文。下面列出了使用 TAO 完成这些步骤所需的函数。

```
TaoCreate(MPI_Comm comm, Tao *tao);
TaoSetType(Tao tao, TaoType type);
TaoSetSolution(Tao tao, Vec x);
TaoSetObjectiveAndGradient(Tao tao, Vec g, PetscErrorCode (*FormFGradient)(Tao, Vec, PetscReal*, Vec, PetscCtx), PetscCtx ctx);
TaoSetHessian(Tao tao, Mat H, Mat Hpre, PetscErrorCode (*FormHessian)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx ctx);
TaoSolve(Tao tao);
TaoDestroy(Tao tao);
```
TAO 支持通过 `TaoTerm` 对象将多个不同函数（称为“项”）相加，从而构造目标函数。用户可以借助 `TaoTerm` 定义一个或多个目标函数项。例如，可以将数据失配项和正则化项相加；每一项都可以提供目标函数、梯度以及可选的 Hessian 例程。TAO 会在运行时自动组合（求和）这些项，得到完整的目标函数及其导数。这种做法有助于复用代码、调整缩放参数，也能简化那些自然表示为多个贡献项之和的复杂问题。此外，利用目标函数的求和结构，还可以方便地实现高效的优化算法。有关 `TaoTerm` 对象的更多信息，请参见 {any}`sec_tao_term`。

通过 `TaoSetType()` 选择的求解算法可以在运行时由选项数据库中的设置覆盖。用户不仅可以通过该数据库选择最小化方法（例如有限内存变尺度法、共轭梯度法、采用线搜索或信赖域的牛顿法），还可以设置收敛容差和监视例程，指定求解线性系统所用的迭代方法及预条件器等。有关 TAO 支持的求解方法，请参见 {any}`sec_tao_solvers`。

### 头文件

用 C/C++ 编写的 TAO 应用程序应在每个调用 TAO 库例程的文件中包含以下语句：

```
#include <petsctao.h>
```



### 创建与销毁

调用以下例程可以创建 TAO 求解器：

```
TaoCreate(MPI_Comm, Tao*);
```

与创建 PETSc 向量和矩阵对象类似，第一个参数是 MPI *通信器*。MPI [^mpi] 通信器表示一组处理器，这些处理器将用于计算目标函数、计算约束并提供导数信息。只使用一个处理器时，可以使用通信器 `PETSC_COMM_SELF`，无需了解 MPI。即使是并行用户，也只需掌握消息传递和分布式内存计算的基本概念。在并行环境中运行 TAO 的大多数应用程序都可以使用 `PETSC_COMM_WORLD`，表示本次运行中 PETSc 所知的所有进程。

可以使用例程

```
TaoSetType(Tao, TaoType);
```

设置 TAO 用于求解问题的算法。以下各节将介绍 TAO 求解器的不同类型及其标识符。应根据待求解问题慎重选择求解方法。例如，有些求解器适用于无约束问题，另一些则能够识别并处理问题中的约束。用户还需了解可用的导数信息：有些求解器需要二阶信息，另一些只需要梯度或函数信息。命令行选项 `-tao_type` 后跟 TAO 方法名称，可以覆盖第二个参数指定的方法。例如，命令行选项 `-tao_type bqnls` 会为有界约束问题指定有限内存拟牛顿线搜索方法。请注意，`TaoType` 变量是字符串，在应用程序中必须用引号括起；在命令行中则无需引号。

创建 TAO 求解器后，也应调用以下例程将其销毁：

```
TaoDestroy(Tao tao);
```

该例程会释放求解器使用的内部数据结构。

### 命令行选项

可通过以下例程从命令行设置 TAO 求解器的附加选项：

```
TaoSetFromOptions(Tao)
```

该例程进行设置。当用户在命令行中包含 `-help` 选项时，该命令还提供有关运行时选项的信息。

除了所有 TAO 求解器共有的通用命令行选项外，每个 TAO 方法还实现其自身的专用选项。有关更多详细信息，请参阅各个方法的文档。

### 定义变量

在所有优化求解器中，应用程序都必须提供维度合适的 `Vec` 对象来表示变量。求解器会克隆该向量，以在内部创建额外的工作空间。如果该向量分布在多个处理器上，其并行布局应便于高效执行缩放、内积计算和函数求值。可使用

```
TaoSetSolution(Tao, Vec);
```

该例程将此向量设置为应用程序对象中的解向量。调用该例程前，应用程序应先用优化问题的近似解初始化此向量。TAO 求解器会用此向量存储解。在应用程序的其他位置，可使用

```
TaoGetSolution(Tao, Vec*);
```

该例程从应用程序对象中获取解向量。它接收第二个参数中 `Vec` 的地址，并将该参数设置为应用程序使用的解向量。

(sec_tao_callbacks)=

### 用户定义的回调例程

`Tao` 必须能够对函数求值，才能对其进行优化；根据所选求解器，它还可能需要计算梯度向量和 Hessian 矩阵。TAO 提供两种方式来指定这些信息：一是将用于求值操作的回调函数（本节将对此进行介绍）直接提供给 `Tao` 对象；二是使用封装函数及其导数的 `TaoTerm` 对象（见 {any}`sec_tao_term`）。

#### 应用程序上下文

编写 TAO 应用程序时，可能需要使用*应用程序上下文*。应用程序上下文是由应用程序开发人员定义的结构或对象，传递给开发人员编写的例程，并在该例程中用于完成指定任务。

例如，计算目标函数的例程可能需要参数、工作向量和其他信息。这些信息可能是特定于某个应用程序且计算目标函数所必需的，可以集中存放在一个结构中，并作为该例程的一个参数。该结构的地址会被强制转换为 `(void*)` 类型，并作为最后一个参数传入例程。TAO 发行版中包含许多使用此类结构的示例。

这种做法有若干优点，尤其是能让 TAO 与应用程序之间采用统一的接口。TAO 所需的基本信息通过例程的参数传递；特定于应用程序及其实现的数据则封装在一个不透明指针中。这样，例程无需使用全局变量，也能访问局部作用域之外创建的信息。TAO 求解器和应用程序对象不会访问该结构，因此应用程序开发人员可以完全自由地定义它。如果应用程序不需要此类结构，可以使用 NULL 指针。

(sec_tao_fghj)=

#### 目标函数和梯度例程

用于最小化目标函数的 TAO 求解器要求应用程序计算目标函数。某些求解器还可能要求应用程序计算目标函数的导数。必须将执行这些计算的例程注册到应用程序对象，并且这些例程必须遵循严格的调用约定。

例程应采用以下形式：

```
PetscErrorCode EvaluateObjective(Tao, Vec, PetscReal*, PetscCtx);
```

此例程用于计算目标函数
$f: \, \mathbb R^n \to \mathbb R$。第一个参数是 TAO 求解器对象，第二个参数是一个 $n$ 维向量，用于指定计算目标函数的位置，第四个参数是应用程序上下文。例程应通过第三个参数返回在第二个参数所指定向量对应的位置计算得到的目标函数值。

应使用以下例程将该回调函数及应用程序上下文

```
TaoSetObjective(Tao, PetscErrorCode(*)(Tao, Vec, PetscReal*, PetscCtx), PetscCtx);
```

注册到应用程序对象。该例程的第一个参数是 TAO 求解器对象，第二个参数是用于计算目标函数的例程的函数指针，第三个参数是指向相应应用程序上下文的指针。最后一个参数可以指向任意数据，但必须强制转换为 `(void*)` 类型。计算目标函数的例程会将此指针作为第四个参数传回。该例程可以将指针强制转换回相应的类型。发行版中提供了这类结构及其用法的示例。

许多 TAO 求解器还要求应用程序提供目标函数的梯度信息。梯度的计算例程也以类似方式指定，其调用形式应如下：

```
PetscErrorCode EvaluateGradient(Tao, Vec, Vec, PetscCtx);
```

第一个参数是 TAO 求解器对象，第二个参数是变量向量，第三个参数是梯度向量，第四个参数是用户定义的应用上下文。与目标函数计算例程相比，此例程只有第三个参数不同。调用时，梯度向量中的值没有意义；例程返回时，该向量应包含指定点处的目标函数梯度。可通过以下例程将此计算例程和用户定义的上下文传递给应用对象：

```
TaoSetGradient(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

该例程中，第一个参数是 TAO 对象，第二个参数是用于存放计算所得梯度的可选向量，第三个参数是函数指针，第四个参数是应用上下文指针，并强制转换为 `(void*)`。

除了分别计算目标函数和梯度，用户也可以在同一个例程中计算二者。事实上，如果能够在同一例程中计算函数值和梯度信息，某些求解器的效率会更高。此类例程应采用以下形式：

```
PetscErrorCode EvaluateFunctionAndGradient(Tao, Vec, PetscReal*, Vec, PetscCtx);
```

第一个参数是 TAO 求解器对象，第二个参数是输入向量，例程根据该向量计算函数值和梯度。第三个参数用于返回函数值，第四个参数用于返回梯度向量，第五个参数是指向用户定义上下文的指针。可通过以下调用设置此上下文和例程：

```
TaoSetObjectiveAndGradient(Tao, Vec PetscErrorCode (*)(Tao, Vec, PetscReal*, Vec, PetscCtx), PetscCtx);
```

参数依次为 TAO 应用对象、用于存放计算所得梯度的可选向量、函数指针，以及指向用户定义上下文的指针。

TAO 示例问题展示了这些应用上下文的用法，并给出了函数、梯度和 Hessian 计算例程的具体示例。所有这些例程成功完成时都应返回 `PETSC_SUCCESS`；如果函数在指定点未定义或发生错误，则应返回非零整数。

(sec_tao_matrixfree)=

#### Hessian 矩阵计算

某些优化算法还需要用户提供 Hessian 矩阵。计算 Hessian 矩阵的例程应采用以下形式：

```
PetscErrorCode EvaluateHessian(Tao, Vec, Mat, Mat, PetscCtx);
```

此例程的第一个参数是 TAO 求解器对象，第二个参数是计算 Hessian 的点，第三个参数是 Hessian 矩阵，第四个参数是用于预条件的矩阵。通常，求解线性方程组时需要预条件器；多数情况下，预条件矩阵与 Hessian 矩阵相同。调用 `KSPSetOperators()` 时，还需指定用于设置 Hessian 矩阵和线性求解器的标志。第五个参数是用户定义的上下文。

可通过调用以下例程设置 Hessian 计算例程：

```
TaoSetHessian(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx);
```

其中，第一个参数是 TAO 求解器对象；第二个和第三个参数分别是用于存储 Hessian 的 `Mat` 对象和用于预条件的 `Mat` 对象（两者可以相同）；第四个参数是计算 Hessian 的函数指针；第五个参数是用户定义的上下文指针，需转换为 `(void*)`。

##### 有限差分近似

可以用有限差分近似计算目标函数的梯度和 Hessian。这种方法会显著降低求解速度，因此主要用于检查手动实现的梯度和 Hessian 是否正确。相应的例程为：

```
TaoDefaultComputeGradient(Tao, Vec, Vec, PetscCtx);
```

以及

```
TaoDefaultComputeHessian(Tao, Vec, Mat, Mat, PetscCtx);
```

分别用于计算梯度和 Hessian。可以通过 `TaoSetGradient()` 和 `TaoSetHessian()` 设置这些例程，也可以分别通过选项数据库中的 `-tao_fdgrad` 和 `-tao_fd` 选项启用。

如果已知矩阵的着色信息，可以更高效地用有限差分计算 Hessian。应用程序可以创建 PETSc `MatFDColoring` 对象，并将 Hessian 计算例程设为：

```
TaoDefaultComputeHessianColor(Tao, Vec, Mat, Mat, PetscCtx);
```

然后将 `MatFDColoring` 对象作为 `TaoSetHessian()` 的最后一个参数（`void *`）传入。

也可以用有限差分近似直接检查梯度和/或 Hessian 计算例程是否正确。要执行此检查，可在命令行中指定 TAO 特殊求解器 `tao_fd_test`，并使用 `-tao_test_gradient` 或 `-tao_test_hessian` 选项。

##### 无矩阵方法

TAO 也支持无矩阵方法。Hessian 计算例程中指定的矩阵不必是常规矩阵；它们可以指向实现特定无矩阵方法所需的数据。只有在线性方程组使用迭代方法求解，且采用以下任一方式时，才允许使用无矩阵方法：不使用预条件器（`PCNONE` 或 `-pc_type none`）；使用用户提供的矩阵构造预条件器；或使用用户提供的预条件器外壳（`PCSHELL`）。因此，使用直接求解器时不能采用无矩阵方法。有关无矩阵方法的详细信息，见 {doc}`/manual/index`。

:::{figure} /images/manual/taofig.svg
:name: fig_taocallbacks

TAO 中 PETSc 的使用及回调函数
:::

(sec_tao_bounds)=

#### 约束

有些优化问题还对变量或应用状态施加约束。用户可通过相应的 TAO 接口函数和必要的回调例程定义这些约束。

##### 变量边界

优化问题中最简单的一类约束是变量的下界和上界。表示各变量下界和上界的向量可通过

```
TaoSetVariableBounds(Tao, Vec, Vec);
```

命令设置。第一个向量和第二个向量应分别包含下界和上界。当某个变量不存在上界或下界时，可将该边界设为 `PETSC_INFINITY` 或 `PETSC_NINFINITY`。设置两个边界向量后，可通过命令 `TaoGetVariableBounds()` 访问它们。

并非所有求解器都支持变量边界约束，因此用户应选择能够处理这类约束的求解器。

(sec_tao_programming)=

##### 一般约束

一些 TAO 算法还支持将优化变量的线性或非线性函数作为一般约束。这些约束可以是等式，也可以是不等式。TAO 目前不区分线性约束和非线性约束，两者使用相同的软件接口。

对于等式约束，TAO 假定约束形式为 $c_e(x) = 0$。用户需要实现一个回调例程，在给定优化变量向量时计算 $c_e(x)$：

```
PetscErrorCode EvaluateEqualityConstraints(Tao, Vec, Vec, PetscCtx);
```

与前面的回调例程一样，第一个参数是 TAO 求解器对象。第二个参数是输入的优化变量向量，第三个参数是输出的等式约束向量。最后一个参数是指向用户定义的应用程序上下文的指针，类型转换为 `(void*)`。

一般约束类 TAO 算法还要求用户提供另一个回调函数，用于计算约束雅可比矩阵 $\nabla_x c_e(x)$：

```
PetscErrorCode EvaluateEqualityJacobian(Tao, Vec, Mat, Mat, PetscCtx);
```

第一个和最后一个参数与前面相同，分别是 TAO 求解器对象和应用程序上下文指针。第二个参数是用于计算的优化变量向量。第三个和第四个参数分别是约束雅可比矩阵及其伪逆（可选）。如果不提供伪逆，用户只需将第四个参数设为约束雅可比矩阵本身。

然后，通过以下接口函数将这些回调函数注册到 TAO 求解器中：

```
TaoSetEqualityConstraintsRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

和

```
TaoSetJacobianEqualityRoutine(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx, PetscCtx);
```

不等式约束的形式为 $c_i(x) \geq 0$，其处理流程与等式约束相同，使用接口 `TaoSetInequalityConstraintsRoutine()` 和 `TaoSetJacobianInequalityRoutine()`。

一些 TAO 算法也支持双侧不等式约束 $c_l \leq c_i(x) \leq c_u$。此时，需通过 `TaoSetInequalityBounds(Tao, Vec, Vec)` 接口设置约束下界 $c_l$ 和上界 $c_u$。更多信息请参阅相应 TAO 算法的文档。

(sec_tao_term)=

### TaoTerm：可组合的目标函数项

由 `Tao` 优化的目标函数可以由一个或多个项相加构成。每一项都可以提供相应的评估例程，用于计算该项的目标值、梯度和/或 Hessian。这里将 `term` 定义为构成目标函数的基本可加单元，并为其配备相应的评估例程。

例如，Tikhonov 正则化（也称岭回归）可表示为 $f(x) + \beta \|x\|_2^2$，即由 $f(x)$ 和 $\beta \|x\|_2^2$ 两项构成。

每个 `TaoTerm` 都封装了计算自身贡献所需的例程。`Tao` 会自动汇总其包含的所有 `TaoTerm` 对象所提供的函数值、梯度和/或 Hessian。这样，用户无需修改基础函数 $f(x)$ 的代码，就可以调整目标函数中的项，例如添加正则化项。

每个 `TaoTerm` 表示一个参数化的实值函数 $f(x; p)$，其中 $x$ 是解变量，$p$ 是参数。该接口提供相应的方法，用于计算 $f(x; p)$（`TaoTermComputeObjective()`）、$\nabla_x f(x; p)$（`TaoTermComputeGradient()` 和 `TaoTermComputeObjectiveAndGradient()`），以及 $\nabla_x^2 f(x; p)$（`TaoTermComputeHessian()`）。

#### 添加项、解空间、参数空间与映射矩阵

可以通过调用以下例程将 `TaoTerm` 添加到 `Tao` 对象：

```
TaoAddTerm(Tao, const char[], PetscReal, TaoTerm, Vec, Mat);
```

第一个参数是 `Tao` 对象，第二个参数是 `TaoTerm` 的可选前缀，第三个参数是缩放系数 $\alpha$，第四个参数是要添加到 `Tao` 对象的 `TaoTerm`。第五个和第六个参数分别是可选的参数向量和映射矩阵。

如果 `Tao` 的当前目标函数为 $f(x)$，那么在调用 `TaoAddTerm()` 并传入缩放系数 $\alpha$、项 $g$、参数 $p$ 和映射 $A$ 后，目标函数变为

$$
f(x) + \alpha g(Ax; p).
$$

映射矩阵 $A$ 用于在求值前将 `Tao` 的解向量 $x$ 映射到该项的解空间。例如，若 `Tao` 的解向量 $x \in \mathbb{R}^n$，且 $A \in \mathbb{R}^{m \times n}$，则 $Ax \in \mathbb{R}^m$，因此该项的解空间为 $\mathbb{R}^m$。如果未提供映射矩阵，则默认使用单位矩阵，此时该项的解空间必须与 `Tao` 的解空间一致。使用映射矩阵时，参数空间可能取决于 $A$ 的行空间或列空间；具体请参阅相应 `TaoTermType` 的文档。

`Tao` 会自动应用缩放，并通过链式法则变换梯度和 Hessian：

* 映射后的梯度：$\alpha A^T \nabla g(Ax; p)$

* 映射后的 Hessian：$\alpha A^T \nabla^2 g(Ax; p) A$

##### TaoTerm 的空间

每个 `TaoTerm` 都有两个向量空间：

* **解空间**——$f(x; p)$ 中优化变量 $x$ 所属的向量空间。
  可通过 `TaoTermSetSolutionSizes()`、`TaoTermSetSolutionLayout()` 或
  `TaoTermSetSolutionTemplate()` 设置其大小，并在 `TaoTermView()` 中
  显示为 $N$。

  如果使用映射矩阵 $A \in \mathbb{R}^{m \times n}$，则 $n$ 必须与
  `Tao` 解空间的维度一致，$m$ 必须与 `TaoTerm` 的解空间维度一致。

* **参数空间**——$f(x; p)$ 中参数向量 $p$ 所属的向量空间。
  参数是固定数据，*不*参与优化，而是传递给求值例程（例如
  `TaoTermComputeObjective()`）。可通过 `TaoTermSetParametersSizes()`、
  `TaoTermSetParametersLayout()` 或 `TaoTermSetParametersTemplate()` 设置
  参数空间的大小，并在 `TaoTermView()` 中显示为 $K$。该项是否接受、
  要求或忽略参数，由 `TaoTermSetParametersMode()` 指定。
  某些 `TaoTermType` 要求解空间与参数空间满足特定关系
  （例如大小相同）；具体要求参见相应类型的文档。用户通常无需为内置
  `TaoTermType` 设置参数空间，`TAOTERMSHELL` 除外。

有关将映射矩阵用于 `TaoTerm` 的示例，参见 {any}`弹性网正则化示例 <tao_example2>`。该示例使用 `TAOTERMHALFL2SQUARED` 和映射矩阵表示数据失配项。

#### 内置的 TaoTerm 实现

TAO 提供了若干针对 `TaoTerm` 的内置实现：

* `TAOTERMCALLBACKS`：封装通过 `TaoSetObjective()`、`TaoSetGradient()`、`TaoSetObjectiveAndGradient()` 和 `TaoSetHessian()` 设置的回调函数。需要时会自动在内部创建。此类型不接受参数，且始终使用 `TAOTERM_PARAMETERS_NONE`。
* `TAOTERMHALFL2SQUARED`：$f(x;p) = \tfrac{1}{2} \|x - p\|_2^2$（参见 `TaoTermCreateHalfL2Squared()`。）
* `TAOTERML1`：$f(x;p) = \|x - p\|_1$（参见 `TaoTermCreateL1()`。）
* `TAOTERMQUADRATIC`：对于矩阵 $A$，$f(x;p) = \tfrac{1}{2}(x - p)^T A (x - p)$（参见 `TaoTermCreateQuadratic()`。）
* `TAOTERMSUM`：由其他 `TaoTerm` 组成的和，$f(x;p) = \sum_i \alpha_i f(A_i x; p_i)$。
* `TAOTERMSHELL`：用于定义用户自定义项的接口，参见 {any}`sec_tao_term_shell`。

#### 指定 `TaoTerm` 参数

参数向量 $p$ 用于定义 `TaoTerm` 实现的参数化函数 $f(x;p)$，并作为实参传递给求值例程。对于某些项，省略参数时会使用默认值。`TAOTERMHALFL2SQUARED`、
`TAOTERML1` 和 `TAOTERMQUADRATIC` 的默认参数为 $p = 0$。通常，
`TaoTerm` 是否接受或要求参数，由 `TaoTermSetParametersMode()` 设置：

* `TAOTERM_PARAMETERS_OPTIONAL`：参数可选；参数实参为 `NULL` 时使用默认参数
* `TAOTERM_PARAMETERS_NONE`：该项不接受参数；参数实参只能是 `NULL`
* `TAOTERM_PARAMETERS_REQUIRED`：必须提供参数；参数实参为 `NULL` 时会报错

#### 在 Tao 求解器中使用 `TaoTerm`

可以将 `TaoTerm` 设置为 `Tao` 对象的目标函数，也可以使用 `TaoAddTerm()` 将其添加到现有目标函数中。`TaoGetTerm()` 可以将 `Tao` 对象的整个目标函数作为单个 `TaoTerm` 返回；返回结果还包含该项的缩放系数、参数和映射矩阵（如有）。

目前，`TaoAddTerm()` 不支持有界 Newton 求解器（`TAOBNK`、`TAOBNLS`、`TAOBNTL`、`TAOBNTR` 和 `TAOBQNK`）。使用这些求解器时，只能通过函数回调指定目标函数、梯度或 Hessian：`TaoSetObjective()`、`TaoSetGradient()`、`TaoSetObjectiveAndGradient()` 或 `TaoSetHessian()`。

例如，若已通过 `TaoSetObjectiveAndGradient()` 指定目标函数 $f(x)$，并用 `TaoTerm` 表示正则项 $g(x;p)$，则可按如下方式构造目标函数 $f(x) + \alpha g(Ax; p)$：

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
采用此接口定义优化问题 $\min_x \tfrac{1}{2} \|Ax - b\|_W^2 + \lambda_2 \tfrac{1}{2}\|x\|_2^2 + \lambda_1 \|D x - y\|_1$：

(tao_example2)=

:::{admonition} 代码清单：`src/tao/unconstrained/tutorials/elastic_net_regularization.c`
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

上例中的 `ridge_` 和 `lasso_` 是 PETSc 选项前缀；对于每个要添加的项，前缀都可以是任意唯一字符串。

如果向一个 `Tao` 对象设置多个 `TaoTerm`，或者同时调用 `TaoSetObjective()` 和 `TaoAddTerm()`，PETSc 会在内部创建一个类型为 `TAOTERMSUM` 的 `TaoTerm`，并将之后添加的所有 `TaoTerm` 对象存入其中。用户可以通过以下命令行选项，分别控制各项的行为：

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

#### 用户自定义的 TaoTerm 实现

用户可以通过函数回调定义自定义 `TaoTerm`，并将其类型设为 `TAOTERMSHELL`。此接口与 `TAOSHELL` 非常相似：应用上下文通过 `TaoTermShellSetContext()` 设置，通过 `TaoTermShellGetContext()` 获取；求值例程则通过函数回调设置，回调的签名与其实现的例程相同（例如，参见 `TaoTermShellSetObjectiveAndGradient()`）。
例如，
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c.html">\$TAO_DIR/src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c</a>
中的 {any}`示例 <tao_example3>` 展示了与 {any}`第一个示例 <tao_example1>` 相同的 Rosenbrock 问题。

(tao_example3)=

:::{admonition} 清单：``src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c``
```{literalinclude} /../src/tao/unconstrained/tutorials/rosenbrock1_taoterm.c
:start-at: static PetscErrorCode FormFunctionGradient
:end-at: PetscFinalize
:append: return 0;}
```
:::

#### 屏蔽 TaoTerm 求值

在某些情况下，对于给定的 `TAOTERMSUM`，用户可能只希望计算其中某个 `TaoTerm` 的部分结果，而不是计算所有结果后再求和。例如，`TAOTERMSUM` 由 `TAOTERMHALFL2SQUARED` 和 `TAOTERML1` 组成时，用户可能只需要计算 `TAOTERML1` 的目标函数值，而不需要计算其梯度和 Hessian。
此时，用户可以通过 `TaoTermSumSetTermMask()` 屏蔽不需要的求值操作。也可以通过命令行设置屏蔽选项。例如，对于上述弹性网络正则化示例，用户可以使用以下选项屏蔽 `TAOTERML1` 的梯度和 Hessian 求值：

```
-tao_term_sum_lasso_mask gradient,hessian
```

### 求解

应用程序和求解器设置完成后，调用以下例程开始求解：

```
TaoSolve(Tao);
```

下面介绍若干通用选项。

(sec_tao_customize)=

#### 收敛性

TAO 及其求解器为许多问题设置了实用的默认参数，但用户可能需要调整这些参数，以改变算法的行为或收敛表现。

大多数算法的收敛准则之一与解的精度要求有关。具体而言，TAO 会在约束误差小于 $\epsilon_{crtol}$，且满足以下任一条件时尝试停止：

$$
\begin{array}{lcl}
\|g(X)\| &\leq& \epsilon_{gatol}, \\
\|g(X)\|/|f(X)| &\leq& \epsilon_{grtol}, \quad \text{or} \\
\|g(X)\|/|g(X_0)| &\leq& \epsilon_{gttol},
\end{array}
$$

其中，$X$ 是对真实解 $X^*$ 的当前近似，$X_0$ 是初始猜测。由于 $X^*$ 未知，TAO 使用梯度范数的平方或对偶间隙来估计 $f(X) - f(X^*)$。相对容差 $\epsilon_{frtol}=0.01$ 表示目标函数的精度要求约为两位有效数字。各求解器都设有自己的收敛容差，可通过例程 `TaoSetTolerances()` 修改。还有一组收敛容差，用于在梯度函数的范数（对于有界约束问题，则为拉格朗日函数的范数）达到相应条件时终止求解器。

其他停止准则包括最大迭代次数和最大函数求值次数。前者可通过 `TaoSetMaximumIterations()` 或 `-tao_max_it` 设置；后者可通过 `TaoSetMaximumFunctionEvaluations()` 或 `-tao_max_funcs` 设置。

#### 查看状态

要查看求解器的参数和性能统计信息，可调用例程

```
TaoView(Tao tao)
```

可使用该例程。它会在标准输出中显示求解器进行函数求值的次数，以及其他特定于该求解器的信息。使用命令行选项 `-tao_view` 也可以显示相同的信息。

可以使用运行时选项 `-tao_monitor` 监控优化求解器的进度。监控例程可以自定义；默认例程会在屏幕上输出若干相关统计信息。

用户还可以获取当前解的相关信息。以下命令可检索当前迭代次数、目标函数值、梯度范数、约束违反范数和步长。

```
TaoGetSolutionStatus(Tao tao, PetscInt* iterate, PetscReal* f,
                  PetscReal* gnorm, PetscReal* cnorm, PetscReal* xdiff,
                  TaoConvergedReason* reason)
```

最后一个参数返回求解器的终止原因代码。正数表示已找到解，负数表示求解失败。终止原因列表见 `TaoGetConvergedReason()` 手册页。

#### 获取解

退出 `TaoSolve()` 后，可通过以下例程获取解和梯度。

```
TaoGetSolution(Tao, Vec*);
TaoGetGradient(Tao, Vec*, NULL, NULL);
```

注意，`TaoGetSolution()` 返回的 `Vec` 与传递给 `TaoSetSolution()` 的向量相同。无论是在函数求值、自定义监控等用户定义的例程中，还是在求解器终止后，都可以获取此向量。

### 特殊问题结构

某些特殊类别的问题可通过 TAO 的专用代码接口求解。下文按问题类型分别介绍这些接口。

(sec_tao_pde_constrained)=

#### PDE 约束优化

TAO 求解以下形式的偏微分方程（PDE）约束优化问题：

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & f(u,v) \\
\text{subject to} & g(u,v) = 0,
\end{array}
$$

其中，状态变量 $u$ 是由 $g$ 定义、并由设计变量 $v$ 参数化的离散偏微分方程的解；$f$ 是目标函数，约束对应的拉格朗日乘子记为 $y$。要使用该方法，需选择线性约束增广拉格朗日 TAO 求解器 `tao_lcl`。

求解这些问题时，我们作两个主要假设：目标函数和 PDE 约束已被离散化，以便我们可以将该优化问题视为有限维问题，并且
$\nabla_u g(u,v)$ 对所有 $u$ 和 $v$ 均可逆。

与解向量仅包含优化变量的其他 TAO 求解器不同，使用 `tao_lcl` 求解 PDE 约束问题时，设计变量和状态变量会合并到一个整体解向量中：
$x^T = [u^T, v^T]$。因此，用户必须提供索引集以区分这两类变量：

```
TaoSetStateDesignIS(Tao, IS, IS);
```

其中，第一个 IS 是包含状态变量索引的 PETSc 索引集（IndexSet），第二个 IS 包含设计变量的索引。

PDE 约束的一般形式为 $g(x) = 0$，其中 $c: \mathbb R^n \to \mathbb R^m$。用户应编写一个例程来计算 $g(x)$，并在该例程中指定这些约束。计算约束方程的例程应具有以下形式：

```
PetscErrorCode EvaluateConstraints(Tao, Vec, Vec, PetscCtx);
```

该例程的第一个参数是 TAO 求解器对象，第二个参数是待计算约束函数的变量向量，第三个参数是用于存放函数值 $g(x)$ 的向量，第四个参数是指向用户定义上下文的指针。应通过以下调用，将该例程及用户定义的上下文设置到 TAO 求解器中：

```
TaoSetConstraintsRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

调用此函数即可设置约束例程。第一个参数是 TAO 求解器对象，第二个参数是用于存放约束值的向量，第三个参数是指向约束计算例程的函数指针，第四个参数是指向用户定义上下文的指针。

$g(x)$ 的雅可比矩阵是一个属于 $\mathbb R^{m \times n}$ 的矩阵，每一列包含 $g(x)$ 对应一个变量的偏导数。应通过调用以下例程计算 $g$ 的雅可比矩阵：

```
PetscErrorCode JacobianState(Tao, Vec, Mat, Mat, Mat, PetscCtx);
PetscErrorCode JacobianDesign(Tao, Vec, Mat*, PetscCtx);
```

这些函数的第一个参数是 TAO 求解器对象，第二个参数是用于计算雅可比矩阵的变量向量，第三个参数是雅可比矩阵，最后一个参数是指向用户定义上下文的指针。计算状态变量对应的雅可比矩阵时，第四和第五个参数分别用于提供预条件矩阵，以及用于应用状态雅可比矩阵逆的 PETSc 矩阵对象。逆矩阵可以设为 `PETSC_NULL`；此时，TAO 将使用 PETSc Krylov 子空间求解器求解状态系统。应使用以下命令注册这些求值例程：

```
TaoSetJacobianStateRoutine(Tao, Mat, Mat, Mat,
                        PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx),
                        PetscCtx);
TaoSetJacobianDesignRoutine(Tao, Mat,
                        PetscErrorCode (*)(Tao, Vec, Mat*, PetscCtx),
                        PetscCtx);
```

应使用以下命令将这些例程注册到 TAO。第一个参数是 TAO 求解器对象，第二个参数是用于存储雅可比信息的矩阵。对于状态雅可比矩阵，第三个参数是预条件矩阵，第四个参数是可选的状态雅可比矩阵逆。可以将逆矩阵参数设为 `PETSC_NULL`，由 PETSc 使用 KSP 方法应用逆；不过，直接提供逆矩阵可能会更快。第五个参数是函数指针，第六个参数是可选的用户定义上下文。设计变量对应的雅可比矩阵不需要求解，因此无需提供预条件矩阵或逆矩阵。

(sec_tao_evalsof)=

#### 非线性最小二乘

对于非线性最小二乘问题，需要求解以下优化问题：

$$
\min_{x} \;\frac{1}{2}\|r(x)\|_2^2.
$$

对于这类问题，目标函数由残差向量 $r(x)$ 计算得到。用户应提供以下形式的函数来计算残差：

```
PetscErrorCode EvaluateResidual(Tao, Vec, Vec, PetscCtx);
```

并通过以下命令设置该例程：

```
TaoSetResidualRoutine(Tao, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

如果算法需要残差的雅可比矩阵 $J = \partial r(x) / \partial x$，应由以下形式的函数计算：

```
PetscErrorCode EvaluateJacobian(Tao, Vec, Mat, PetscCtx;
```

并通过以下例程设置：

```
TaoSetJacobianResidualRoutine(Tao, PetscErrorCode (*)(Tao, Vec, Mat, PetscCtx), PetscCtx);
```

例程进行设置。

(sec_tao_complementary)=

#### 互补问题

互补问题中的等式约束由非线性方程 $C(X) = 0$ 给出，其中
$C: \mathbb R^n \to \mathbb R^m$。用户应通过以下形式的例程指定这些约束：

```
PetscErrorCode EqualityConstraints(Tao, Vec, Vec, PetscCtx);
```

该例程用于计算 $C(X)$。第一个参数是 TAO 求解器对象，第二个参数是计算约束函数时使用的变量向量 $X$，第三个参数是用于存放函数值 $C(X)$ 的输出向量，第四个参数是指向用户定义上下文的指针。

必须通过以下命令将此例程及用户定义的上下文注册到 TAO：

```
TaoSetConstraintRoutine(Tao, Vec, PetscErrorCode (*)(Tao, Vec, Vec, PetscCtx), PetscCtx);
```

该命令的第一个参数是 TAO 求解器对象，第二个参数是用于存放函数值的向量，第三个参数是计算 $C(X)$ 的用户定义例程，第四个参数是指向用户定义上下文的指针；TAO 会将该指针传回此例程。

约束函数的雅可比矩阵属于
$\mathbb R^{m \times n}$，其第 $j$ 列包含 $C$ 对第 $j$ 个变量的偏导数。应通过以下形式的例程计算 $C$ 的雅可比矩阵：

```
PetscErrorCode EvaluateJacobian(Tao, Vec, Mat, Mat, PetscCtx);
```

此函数的第一个参数是 TAO 求解器对象，第二个参数是计算雅可比矩阵时使用的变量向量，第三个参数是存放雅可比矩阵的矩阵，第四个参数是用于预条件的矩阵，第五个参数是指向用户定义上下文的指针。雅可比矩阵可能用于求解线性方程组，因此有时需要提供预条件矩阵；多数情况下，该矩阵与 Hessian 矩阵相同。

应使用以下命令将此例程指定给 TAO：

```
TaoSetJacobianRoutine(Tao, Mat, Mat, PetscErrorCode (*)(Tao, Vec, Mat, Mat, PetscCtx), PetscCtx);
```

此命令的第一个参数是 TAO Solver 对象；第二和第三个参数分别是用于存储雅可比矩阵和预条件矩阵的 Mat 对象（两者可以是同一个对象）。第四个参数是函数指针，第五个参数是可选的用户定义上下文。创建雅可比矩阵时，应确保它与变量向量相乘所得的结果可以存储在约束向量中。

(sec_tao_solvers)=

## TAO 算法

TAO 提供了多种优化算法，用于求解不同类型的问题，包括无约束、有界约束和 PDE 约束最小化、非线性最小二乘以及互补问题。本节将详细介绍用于求解这些问题的 TAO 算法。可使用 `TaoSetType()` 函数或命令行选项 `-tao_type name` 选择具体算法。若要扩展这些算法或使用新算法，请参阅 {any}`sec_tao_addsolver`。

(sec_tao_unconstrained)=

### 无约束最小化

无约束最小化适用于变量没有任何约束（例如边界约束）的多变量函数最小化问题。TAO 中求解此类问题的方法可按所需的导数信息分为以下几类：

1. 仅需计算函数值：Nelder–Mead 方法（`tao_nm`）
2. 需计算函数值和梯度：有限内存变度量方法（`tao_lmvm`）及非线性共轭梯度法（`tao_cg`）
3. 需计算函数值、梯度和 Hessian 矩阵：Newton-Krylov 方法，包括 Newton 线搜索法（`tao_nls`）、Newton 信赖域法（`tao_ntr`）和 Newton 信赖域线搜索法（`tao_ntl`）

哪种方法最佳，取决于具体问题以及所需的解精度。若能计算 Hessian 矩阵，Newton 线搜索法或 Newton 信赖域法可能表现最佳；若无法计算 Hessian 矩阵，有限内存变度量方法可能更合适。只有在没有梯度信息时，才应将 Nelder–Mead 方法作为最后手段。

每种求解器都有一组选项，可通过命令行设置。本节将简要介绍这些算法及其相关选项。

#### Newton-Krylov 方法

TAO 提供三种 Newton-Krylov 算法，它们采用不同的无约束优化全局化策略：线搜索（NLS）、信赖域（NTR）以及带线搜索的信赖域（NTL）。这些算法分别通过 TAO 求解器 `TAONLS`、`TAONTR` 和 `TAONTL` 提供，也可分别使用 `-tao_type` 选项指定 `nls`、`ntr` 或 `ntl`。

##### Newton 线搜索法（NLS）

Newton 线搜索法求解对称线性方程组

$$
H_k d_k = -g_k
$$

以求得步长方向 $d_k$。其中，$H_k$ 是目标函数在 $x_k$ 处的 Hessian 矩阵，$g_k$ 是目标函数在 $x_k$ 处的梯度。若 Hessian 矩阵是不定的，则求解扰动后的方程组

$$
(H_k + \rho_k I) d_k = -g_k
$$

以求得搜索方向，其中 $\rho_k$ 是正常数。若计算得到的方向不是下降方向，则改用（经过缩放的）最速下降方向。得到搜索方向后，使用 Moré-Thuente 线搜索确定步长 $\tau_k$，使其近似求解一维优化问题

$$
\min_\tau f(x_k + \tau d_k).
$$

可通过 TAO 求解器 `tao_nls` 选择 Newton 线搜索法。该求解器的可用选项见 {numref}`table_nlsoptions`。为提高效率，使用此算法时应同时计算函数值和梯度。

> :::{list-table} `nls` 选项摘要
> :name: table_nlsoptions
> :header-rows: 1
>
> * - 选项名 `-tao_nls_`
>   - 值类型
>   - 默认值
>   - 说明
> * - `ksp_type`
>   - cg, nash, stcg, gltr
>   - stcg
>   - 线性方程组的 KSP 类型
> * - `pc_type`
>   - none, jacobi
>   - lmvm
>   - 线性方程组的 PC 类型
> * - `sval`
>   - real
>   - $0$
>   - 初始扰动值
> * - `imin`
>   - real
>   - $10^{-4}$
>   - 初始扰动值的下限
> * - `imax`
>   - real
>   - $100$
>   - 初始扰动值的上限
> * - `imfac`
>   - real
>   - $0.1$
>   - 初始化扰动时使用的梯度范数因子
> * - `pmax`
>   - real
>   - $100$
>   - 增大扰动值时的上限
> * - `pgfac`
>   - real
>   - $10$
>   - 增大扰动值时的增长因子
> * - `pmgfac`
>   - real
>   - $0.1$
>   - 增大扰动值时使用的梯度范数因子
> * - `pmin`
>   - real
>   - $10^{-12}$
>   - 减小扰动值时允许的最小非零值
> * - `psfac`
>   - real
>   - $0.4$
>   - 减小扰动值时的收缩因子
> * - `pmsfac`
>   - real
>   - $0.1$
>   - 减小扰动值时使用的梯度范数因子
> * - `nu1`
>   - real
>   - 0.25
>   - `step` 更新中的 $\nu_1$
> * - `nu2`
>   - real
>   - 0.50
>   - `step` 更新中的 $\nu_2$
> * - `nu3`
>   - real
>   - 1.00
>   - `step` 更新中的 $\nu_3$
> * - `nu4`
>   - real
>   - 1.25
>   - `step` 更新中的 $\nu_4$
> * - `omega1`
>   - real
>   - 0.25
>   - `step` 更新中的 $\omega_1$
> * - `omega2`
>   - real
>   - 0.50
>   - `step` 更新中的 $\omega_2$
> * - `omega3`
>   - real
>   - 1.00
>   - `step` 更新中的 $\omega_3$
> * - `omega4`
>   - real
>   - 2.00
>   - `step` 更新中的 $\omega_4$
> * - `omega5`
>   - real
>   - 4.00
>   - `step` 更新中的 $\omega_5$
> * - `eta1`
>   - real
>   - $10^{-4}$
>   - `reduction` 更新中的 $\eta_1$
> * - `eta2`
>   - real
>   - 0.25
>   - `reduction` 更新中的 $\eta_2$
> * - `eta3`
>   - real
>   - 0.50
>   - `reduction` 更新中的 $\eta_3$
> * - `eta4`
>   - real
>   - 0.90
>   - `reduction` 更新中的 $\eta_4$
> * - `alpha1`
>   - real
>   - 0.25
>   - `reduction` 更新中的 $\alpha_1$
> * - `alpha2`
>   - real
>   - 0.50
>   - `reduction` 更新中的 $\alpha_2$
> * - `alpha3`
>   - real
>   - 1.00
>   - `reduction` 更新中的 $\alpha_3$
> * - `alpha4`
>   - real
>   - 2.00
>   - `reduction` 更新中的 $\alpha_4$
> * - `alpha5`
>   - real
>   - 4.00
>   - `reduction` 更新中的 $\alpha_5$
> * - `mu1`
>   - real
>   - 0.10
>   - `interpolation` 更新中的 $\mu_1$
> * - `mu2`
>   - real
>   - 0.50
>   - `interpolation` 更新中的 $\mu_2$
> * - `gamma1`
>   - real
>   - 0.25
>   - `interpolation` 更新中的 $\gamma_1$
> * - `gamma2`
>   - real
>   - 0.50
>   - `interpolation` 更新中的 $\gamma_2$
> * - `gamma3`
>   - real
>   - 2.00
>   - `interpolation` 更新中的 $\gamma_3$
> * - `gamma4`
>   - real
>   - 4.00
>   - `interpolation` 更新中的 $\gamma_4$
> * - `theta`
>   - real
>   - 0.05
>   - `interpolation` 更新中的 $\theta$
> :::

方程组可通过共轭梯度法、Nash 共轭梯度法、Steihaug–Toint 共轭梯度法、广义 Lanczos 方法，或 PETSc 提供的其他 Krylov 子空间方法进行近似求解。求解方程组所用的方法由命令行参数 `-tao_nls_ksp_type (cg|nash|stcg|gltr|gmres)` 指定，默认值为 `stcg`。有关如何调整线性方程组求解器的行为，请参阅 PETSc 手册。

好的预条件器可以减少求解线性方程组所需的迭代次数。对于共轭梯度法和广义 Lanczos 方法，预条件器必须是对称正定的。可选预条件器包括不使用预条件器、取 Hessian 矩阵对角线元素绝对值的 Jacobi 预条件器、Hessian 矩阵的有限内存 BFGS 近似，以及 PETSc 包提供的其他预条件器。相应选项由命令行参数 `-tao_nls_pc_type (none|jacobi|icc|ilu|lmvm)` 指定。默认使用 `lmvm` 预条件器，它采用逆 Hessian 矩阵的 BFGS 近似。有关如何调整预条件器的行为，请参阅 PETSc 手册。

当Krylov子空间方法返回的方向不是下降方向、Krylov方法因预条件器或矩阵不定而发散，或发现负曲率方向时，会加入扰动$\rho_k$。在后两种情况下，如果返回的步长对应下降方向，则在线搜索中使用该步长；否则，在线搜索中使用最速下降方向。只要Krylov子空间方法报告求解成功，就减小扰动；若再次遇到问题，则增大扰动。扰动的处理分为三种情况：初始化、增大和减小，具体如下。

1. 如果$\rho_k$为零，且检测到方向或Krylov子空间方法存在问题，则将扰动初始化为

   $$
   \rho_{k+1} = \text{median}\left\{\text{imin}, \text{imfac} \|g(x_k)\|, \text{imax}\right\},
   $$

   其中，$g(x_k)$是目标函数的梯度。`imin`由命令行参数
   `-tao_nls_imin imin`设置，默认值为$10^{-4}$；
   `imfac`由`-tao_nls_imfac`设置，默认值为0.1；
   `imax`由`-tao_nls_imax`设置，默认值为100。使用
   `gltr`方法求解方程组时，可以得到Hessian矩阵最小特征值
   $\lambda_1$的估计。在这种情况下，使用该估计将扰动初始化为
   $\rho_{k+1} = \max\left\{\rho_{k+1}, -\lambda_1\right\}$。

2. 如果$\rho_k$非零，且检测到方向或Krylov子空间方法存在问题，则将扰动增大为

   $$
   \rho_{k+1} = \min\left\{\text{pmax}, \max\left\{\text{pgfac} \rho_k, \text{pmgfac} \|g(x_k)\|\right\}\right\},
   $$

   其中，$g(x_k)$是目标函数的梯度。`pgfac`由命令行参数
   `-tao_nls_pgfac`设置，默认值为10；`pmgfac`由
   `-tao_nls_pmgfac`设置，默认值为0.1；`pmax`由
   `-tao_nls_pmax`设置，默认值为100。

3. 如果$\rho_k$非零，且方向和Krylov子空间方法均未检测到问题，则将扰动减小为

   $$
   \rho_{k+1} = \min\left\{\text{psfac} \rho_k, \text{pmsfac} \|g(x_k)\|\right\},
   $$

   其中，$g(x_k)$是目标函数的梯度。`psfac`由命令行参数
   `-tao_nls_psfac`设置，默认值为0.4；`pmsfac`由
   `-tao_nls_pmsfac`设置，默认值为0.1。此外，如果
   $\rho_{k+1} < \text{pmin}$，则令$\rho_{k+1} = 0$。`pmin`由命令行参数
   `-tao_nls_pmin`设置，默认值为$10^{-12}$。

在无约束优化问题的局部极小点附近，Hessian 矩阵为半正定矩阵，扰动会逐渐趋于零，最终可观察到超线性收敛。

使用 `nash`、`stcg` 或 `gltr` 求解线性方程组时，需要初始化并更新信赖域半径。信赖域半径既限制计算所得步长的大小，也会减少共轭梯度法的迭代次数。初始化方法由命令行参数
`-tao_nls_init_type (constant|direction|interpolation)`
指定，默认值为 `interpolation`。该方法根据 {cite}`cgt` 中的插值方案选择初始值：通过多次计算函数值和梯度，确定一个半径，使二次模型沿梯度方向预测的下降量与非线性函数的实际下降量一致。目标函数值最优的迭代点将作为主线搜索算法的起点。`constant` 方法使用命令行参数 `-tao_trust0 radius` 指定的值初始化信赖域半径，该参数的默认值为 100。`direction` 方法使用标准共轭梯度法求解第一个二次优化问题，并将信赖域半径初始化为 $\|s_0\|$。

信赖域半径的更新方法由命令行参数 `-tao_nls_update_type (step|reduction|interpolation)` 指定，默认值为 `step`。`step` 方法根据 $\tau_k$ 的值更新信赖域半径。具体而言，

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

其中，
$0 < \omega_1 < \omega_2 < \omega_3 = 1 < \omega_4 < \omega_5$ 和
$0 < \nu_1 < \nu_2 < \nu_3 < \nu_4$ 均为常数。`reduction` 方法计算目标函数实际下降量与二次模型对完整步长预测的下降量之比：
$\kappa_k = \frac{f(x_k) - f(x_k + d_k)}{q(x_k) - q(x_k + d_k)}$，
其中 $q$ 是二次模型。随后据此更新信赖域半径：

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

其中，$0 < \alpha_1 < \alpha_2 < \alpha_3 = 1 < \alpha_4 < \alpha_5$，且 $0 < \eta_1 < \eta_2 < \eta_3 < \eta_4$，这些均为常数。`interpolation` 方法采用与初始化相同的插值机制，计算新的信赖域半径。

该算法将在下一版本中弃用，并由有界牛顿线搜索（BNLS）算法取代；BNLS 可用于求解有界约束和无约束问题。

##### 牛顿信赖域方法（NTR）

牛顿信赖域方法通过求解以下带约束的二次规划问题，

$$
\begin{array}{ll}
\min_d  & \frac{1}{2}d^T H_k d  + g_k^T d \\
\text{subject to} & \|d\| \leq \Delta_k
\end{array}
$$

求得搜索方向 $d_k$。其中，$H_k$ 和 $g_k$ 分别是目标函数在 $x_k$ 处的 Hessian 矩阵和梯度，$\Delta_k$ 是信赖域半径。若 $x_k + d_k$ 能使非线性目标函数充分下降，则接受该步并更新信赖域半径；否则，拒绝该步、缩小信赖域半径，并用更新后的半径重新求解二次规划。可通过 TAO 求解器 `tao_ntr` 使用牛顿信赖域方法。该求解器支持的选项见 {numref}`table_ntroptions`。为获得最佳效率，使用此算法时应分别计算函数值和梯度。

> :::{list-table} `ntr` 选项摘要
> :name: table_ntroptions
> :header-rows: 1
>
> * - 选项名（`-tao_ntr_` 后缀）
>   - 可选值
>   - 默认值
>   - 说明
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
>   - 信赖域半径的初始化方法
> * - `mu1_i`
>   - real
>   - 0.35
>   - `interpolation` 初始化中的 $\mu_1$
> * - `mu2_i`
>   - real
>   - 0.50
>   - `interpolation` 初始化中的 $\mu_2$
> * - `gamma1_i`
>   - real
>   - 0.0625
>   - `interpolation` 初始化中的 $\gamma_1$
> * - `gamma2_i`
>   - real
>   - 0.50
>   - `interpolation` 初始化中的 $\gamma_2$
> * - `gamma3_i`
>   - real
>   - 2.00
>   - `interpolation` 初始化中的 $\gamma_3$
> * - `gamma4_i`
>   - real
>   - 5.00
>   - `interpolation` 初始化中的 $\gamma_4$
> * - `theta_i`
>   - real
>   - 0.25
>   - `interpolation` 初始化中的 $\theta$
> * - `update_type`
>   - step, reduction, interpolation
>   - step
>   - 信赖域半径的更新方法
> * - `mu1_i`
>   - real
>   - 0.35
>   - `interpolation` 初始化中的 $\mu_1$
> * - `mu2_i`
>   - real
>   - 0.50
>   - `interpolation` 初始化中的 $\mu_2$
> * - `gamma1_i`
>   - real
>   - 0.0625
>   - `interpolation` 初始化中的 $\gamma_1$
> * - `gamma2_i`
>   - real
>   - 0.50
>   - `interpolation` 初始化中的 $\gamma_2$
> * - `gamma3_i`
>   - real
>   - 2.00
>   - `interpolation` 初始化中的 $\gamma_3$
> * - `gamma4_i`
>   - real
>   - 5.00
>   - `interpolation` 初始化中的 $\gamma_4$
> * - `theta_i`
>   - real
>   - 0.25
>   - `interpolation` 初始化中的 $\theta$
> * - `eta1`
>   - real
>   - $10^{-4}$
>   - `reduction` 更新中的 $\eta_1$
> * - `eta2`
>   - real
>   - 0.25
>   - `reduction` 更新中的 $\eta_2$
> * - `eta3`
>   - real
>   - 0.50
>   - `reduction` 更新中的 $\eta_3$
> * - `eta4`
>   - real
>   - 0.90
>   - $\eta_4$：`reduction` 更新中的参数
> * - `alpha1`
>   - real
>   - 0.25
>   - $\alpha_1$：`reduction` 更新中的参数
> * - `alpha2`
>   - real
>   - 0.50
>   - $\alpha_2$：`reduction` 更新中的参数
> * - `alpha3`
>   - real
>   - 1.00
>   - $\alpha_3$：`reduction` 更新中的参数
> * - `alpha4`
>   - real
>   - 2.00
>   - $\alpha_4$：`reduction` 更新中的参数
> * - `alpha5`
>   - real
>   - 4.00
>   - $\alpha_5$：`reduction` 更新中的参数
> * - `mu1`
>   - real
>   - 0.10
>   - $\mu_1$：`interpolation` 更新中的参数
> * - `mu2`
>   - real
>   - 0.50
>   - $\mu_2$：`interpolation` 更新中的参数
> * - `gamma1`
>   - real
>   - 0.25
>   - $\gamma_1$：`interpolation` 更新中的参数
> * - `gamma2`
>   - real
>   - 0.50
>   - $\gamma_2$：`interpolation` 更新中的参数
> * - `gamma3`
>   - real
>   - 2.00
>   - $\gamma_3$：`interpolation` 更新中的参数
> * - `gamma4`
>   - real
>   - 4.00
>   - $\gamma_4$：`interpolation` 更新中的参数
> * - `theta`
>   - real
>   - 0.05
>   - $\theta$：`interpolation` 更新中的参数
> :::

二次优化问题通过对称方程组 $H_k d = -g_k$ 近似求解，方法是采用 Nash 法、Steihaug-Toint 共轭梯度法或广义 Lanczos 法。用于求解该方程组的方法由命令行参数 `-tao_ntr_ksp_type (nash|stcg|gltr)` 指定，默认值为 `stcg`。有关如何调整这些线性方程组求解器的行为，请参阅 PETSc 手册。

使用良好的预条件器可以减少计算搜索方向所需的迭代次数。对于 Nash 法、Steihaug-Toint 共轭梯度法和广义 Lanczos 法，预条件器必须是对称正定的。可选方案包括不使用预条件器、使用 Hessian 矩阵对角线元素的绝对值、使用 Hessian 矩阵的有限内存 BFGS 近似，或使用 PETSc 提供的其他预条件器。命令行参数 `-tao_ntr_pc_type (none|jacobi|icc|ilu|lmvm)` 可分别用于指定这些预条件器。默认使用 `lmvm` 预条件器。有关如何调整预条件器行为的更多信息，请参阅 PETSc 手册。

初始信赖域半径的确定方法由命令行参数
`-tao_ntr_init_type (constant|direction|interpolation)` 设置。
默认方法为 `interpolation`，它根据 {cite}`cgt` 中介绍的插值方案选择初始值。该方案通过多次计算函数值和梯度，确定一个半径，使沿梯度方向的二次模型预测下降量与非线性函数的实际下降量一致。随后，以目标函数值最优的迭代点作为主信赖域算法的起点。`constant` 方法使用命令行参数 `-tao_trust0 radius` 指定的值初始化信赖域半径；该参数的默认值为 100。`direction` 方法使用标准共轭梯度法求解第一个二次优化问题，并将信赖域半径初始化为
$\|s_0\|$。

信赖域半径的更新方法由命令行参数 `-tao_ntr_update_type (reduction|interpolation)` 设置；默认方法为 `reduction`。该方法计算目标函数的实际下降量与二次模型对完整步长预测的下降量之比：
$\kappa_k = \frac{f(x_k) - f(x_k + d_k)}{q(x_k) - q(x_k + d_k)}$，
其中 $q_k$ 是二次模型。随后按下式更新信赖域半径：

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

其中，
$0 < \alpha_1 < \alpha_2 < \alpha_3 = 1 < \alpha_4 < \alpha_5$，且
$0 < \eta_1 < \eta_2 < \eta_3 < \eta_4$；这些量均为常数。`interpolation` 方法使用与初始化时相同的插值机制，计算新的信赖域半径。

该算法将在下一版本中弃用，并由有界牛顿信赖域（BNTR）算法取代；后者可求解有界约束和无约束问题。

##### 带线搜索的牛顿信赖域方法（NTL）

NTL 通过线搜索保障信赖域全局化：如果步长最初未能通过预测下降量与实际下降量的比较，算法就会使用线搜索。如果线搜索无法为牛顿步找到可接受的步长，则退而采用缩放梯度步或梯度下降步。随后，算法根据线搜索得到的步长调整信赖域半径。

该算法将在下一版本中弃用，并由带线搜索的有界牛顿信赖域（BNTL）算法取代；后者可求解有界约束和无约束问题。

#### 有限内存变度量方法（LMVM）

有限内存变度量方法（LMVM）利用有限数量的历史迭代点和梯度评估结果，构造 Hessian 矩阵的正定近似。随后，通过求解下列方程组求得搜索方向：

$$
H_k d_k = -\nabla f(x_k),
$$

其中，$H_k$ 是通过 BFGS 更新公式得到的 Hessian 近似。应用 $H_k$ 的逆即可得到方向 $d_k$。得到该方向后，使用 Moré–Thuente 线搜索计算步长 $\tau_k$，以近似求解以下一维优化问题：

$$
\min_\tau f(x_k + \tau d_k).
$$

随后更新当前迭代点和 Hessian 近似，并重复上述过程，直至收敛。该算法是默认的无约束最小化求解器，可通过 TAO 求解器 `tao_lmvm` 选择。为提高效率，使用该算法时应同时计算函数值和梯度。

该算法的行为主要取决于所用的 Hessian 近似类型、为构造近似而存储的向量数量，以及近似的初始化和缩放方式。这些选项可通过 `-tao_lmvm_mat_lmvm` 前缀配置。详情请参阅 PETSc 手册中关于 `MATLMVM` 矩阵类型的说明。

LMVM 算法还允许用户通过接口函数 `TaoLMVMSetH0()` 指定自定义的初始 Hessian 矩阵 $H_{0,k}$。这一用户指定的初始化会覆盖 LMVM 近似自身采用的任何标量或对角初始化。提供的 $H_{0,k}$ 必须是表示正定矩阵的 PETSc `Mat` 对象。如果该矩阵实现了 `MATOP_SOLVE`，算法会优先使用 `MatSolve()`；否则，会在 KSP 求解中使用 `MatMult()`，以求得用户指定的初始 Hessian 的逆作用。

对于反复调用 LMVM 算法的 `TaoSolve()` 来求解相似或相关问题的应用，可使用 `-tao_lmvm_recycle` 标志，避免在连续求解之间重置 LMVM 近似。启用此选项还可省去一次额外的函数值和梯度计算，改为重用上一次求解结束时已计算的值。

该算法将在下一版本中弃用，并由有界拟牛顿线搜索（BQNLS）算法取代。BQNLS 可求解有界约束和无约束问题。

#### 非线性共轭梯度法（CG）

非线性共轭梯度法可视为共轭梯度法在求解对称正定线性方程组问题上的推广。该算法只需要计算函数值和梯度，并执行线搜索。TAO实现采用Moré-Thuente线搜索确定步长。可通过TAO求解器`tao_cg`选择该算法。为提高效率，使用该算法时应同时计算函数值和梯度。

TAO实现目前支持五种变体：Fletcher-Reeves方法、Polak-Ribiére方法、Polak-Ribiére-Plus方法{cite}`nocedal2006numerical`、Hestenes-Stiefel方法和Dai-Yuan方法。这些共轭梯度方法可分别通过使用命令行参数`-tao_cg_type (fr|pr|prp|hs|dy)`指定。默认值为`prp`。

当相邻迭代点的梯度不够正交时，共轭梯度法会自动重启。TAO用当前点梯度与上一点梯度的内积除以当前点梯度的欧几里得范数平方，来度量两者的正交程度。当该比值的绝对值大于$\eta$时，算法将重启并采用梯度方向。参数$\eta$可通过命令行参数`-tao_cg_eta eta`设置，默认值为0.1。

该算法将在下一版本中弃用，并由可求解有界约束和无约束问题的有界非线性共轭梯度（BNCG）算法替代。

#### Nelder-Mead单纯形法（NM）

Nelder-Mead算法{cite}`nelder.mead:simplex`是一种直接搜索方法，用于寻找函数$f(x)$的局部极小值。该算法不需要函数$f$的梯度或Hessian信息，因此与其他TAO求解器相比，既有优势也有不足。显而易见的优势是，无需计算导数，应用程序更容易编写；不足之处是算法可能收敛缓慢甚至停滞，而且在变量数量较大时表现不佳。

该求解器维护一组按目标函数值排序的$N+1$个向量
${x_1,x_2,\ldots,x_{N+1}}$，及其对应的函数值$f_1 \leq f_2 \leq \ldots \leq f_{N+1}$。每次迭代中，都会从集合中移除$x_{N+1}$，并用下式得到的向量替换它：

$$
x(\mu) = (1+\mu) \frac{1}{N} \sum_{i=1}^N x_i - \mu x_{N+1},
$$

其中，$\mu$取值为
${\mu_0,2\mu_0,\frac{1}{2}\mu_0,-\frac{1}{2}\mu_0}$之一，具体取值取决于各个候选点$x(\mu)$对应的函数值。

当残差$f_{N+1} - f_1$足够小时，算法终止。由于新向量加入已排序集合的方式，最小函数值和/或残差在某次迭代中可能不会发生变化。

可为Nelder-Mead算法专门设置两个选项：

`-tao_nm_lambda min_lambda`

：设置初始向量集（$x_0$加上`value`，沿每个坐标方向）；默认值为$1$。

`-tao_nm_mu mu`

：设置参数$\mu_0$；默认值为$\mu_0=1$。

(sec_tao_bound)=

### 有界约束优化

有界约束优化算法求解以下形式的问题：

$$
\begin{array}{ll} \displaystyle
\min_{x} & f(x) \\
\text{subject to} & l \leq x \leq u.
\end{array}
$$

这些求解器利用变量的上下界，以及目标函数、梯度和（可能提供的）Hessian 信息。

对于无界变量，可将相应索引的上界设为`PETSC_INFINITY`，下界设为`PETSC_NINFINITY`。如果所有变量的上下界都设为无穷大，则有界约束算法与相应的无约束算法等价。

介绍具体方法之前，先定义所有有界约束算法都会用到的两种投影操作。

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

TAO提供三类有界Newton-Krylov（BNK）算法，按全局化方法区分：投影线搜索（BNLS）、信赖域（BNTR），以及带投影线搜索回退机制的信赖域（BNTL）。它们分别可通过TAO求解器`TAOBNLS`、
`TAOBNTR`和`TAOBNTL`调用，也可通过`-tao_type`
`bnls`/`bntr`/`bntl`选项指定。

BNK类方法采用活动集方法，仅对边界内部的非活动变量求解对称方程组

$$
H_k p_k = -g_k,
$$



活动集估计基于Bertsekas {cite}`bertsekas:projected`，变量索引分为以下几类：

$$
\begin{array}{rlll} \displaystyle
\text{下界约束}: & \mathcal{L}(x) & = & \{ i \; : \; x_i \leq l_i + \epsilon \; \land \; g(x)_i > 0 \}, \\
\text{上界约束}: & \mathcal{U}(x) & = & \{ i \; : \; x_i \geq u_i + \epsilon \; \land \; g(x)_i < 0 \}, \\
\text{固定变量}: & \mathcal{F}(x) & = & \{ i \; : \; l_i = u_i \}, \\
\text{活动集}: & \mathcal{A}(x) & = & \{ \mathcal{L}(x) \; \bigcup \; \mathcal{U}(x) \; \bigcup \; \mathcal{F}(x) \}, \\
\text{非活动集}: & \mathcal{I}(x) & = & \{ 1,2,\ldots,n \} \; \backslash \; \mathcal{A}(x).
\end{array}
$$

在每次迭代中，边界容差按
$\epsilon_{k+1} = \text{min}(\epsilon_k, \|w_k\|_2)$更新，其中
$w_k = x_k - \mathfrak{B}(x_k - \beta D_k g_k)$，矩阵
$D_k$为Hessian逆$H_k^{-1}$的对角近似。初始边界容差$\epsilon_0$和
步长$\beta$的默认值均为$0.001$，可分别通过`-tao_bnk_as_tol`和`-tao_bnk_as_step`选项调整。使用选项
`-tao_bnk_as_type none`可禁用活动集估计。此时，算法不使用边界容差，而是根据当前迭代点确定哪些变量处于活动边界、哪些变量是自由变量。

BNK算法使用Krylov迭代方法求约化Hessian的逆。BNTR和BNTL算法必须使用信赖域共轭梯度方法（`KSPNASH`、`KSPSTCG`和`KSPGLTR`）；BNLS算法也推荐使用这些方法。可使用`-tao_bnk_pc_type`选项更改预条件器类型，支持的类型为`none`/`ilu`/`icc`/`jacobi`/`lmvm`。`lmvm`也是默认选项，它使用`MATLMVM`矩阵对Krylov解进行预条件。其余支持的预条件器类型均为PETSc内置类型。若选择Jacobi预条件器，则会确保对角元素为正。对于稠密Hessian问题，`icc`和`ilu`通常效果良好。LMVM和Jacobi预条件器也用于活动集估计，作为逆Hessian的近似。如果这两种预条件器都不可用，或者Hessian矩阵未定义`MATOP_GET_DIAGONAL`，活动集估计便改用单位矩阵代替$D_k$（这相当于通过梯度下降步估计活动集）。

BNK算法提供一个特殊选项，可通过在每次Newton迭代中执行有限次BNCG迭代来*加速*收敛。默认情况下，BNCG迭代次数为零，因此算法不会执行BNCG步。可使用选项标志`-tao_bnk_max_cg_its its`更改该设置。虽然这样可以减少Newton迭代次数，但实际上只是以增加BNCG求解器中的函数和梯度计算次数为代价，减少BNK求解器中的Hessian计算次数。不过，对于Hessian计算成本远高于目标函数或其梯度计算成本的问题，这种做法可能有用。

(sec_tao_bnls)=

##### 有界牛顿线搜索 (BNLS)

BNLS通过检查搜索方向是否为下降方向来保护Newton步；若条件不满足，则改用BFGS步、缩放梯度步或梯度步。对于Hessian矩阵不定的问题，步方向通过求解扰动后的方程组计算：

$$
(H_k + \rho_k I)p_k = -g_k,
$$

其中$\rho_k$是动态调整的正数常数。该步使用投影Moré-Thuente线搜索进行全局化。如果使用信赖域共轭梯度法进行Hessian求逆，则信赖半径根据线搜索步长进行修改。

(sec_tao_bntr)=

##### 有界牛顿信赖域 (BNTR)

BNTR根据代价函数的预测下降量与实际下降量之比，使用信赖域方法对Newton步进行全局化。只有当接受的步到达信赖域边界时，才增大信赖半径。下降量检查还包含一项保护：如果相关数值小于按最新函数值缩放后的机器精度阈值，就接受完整的Newton步，不作修改。

(sec_tao_bntl)=

##### 带线搜索的有界牛顿信赖域 (BNTL)

BNTL对信赖域全局化进行保护，使得当步最初被预测下降量与实际下降量比较拒绝时使用线搜索。如果线搜索未能为牛顿步找到可行步长，则回退到缩放梯度或梯度下降步。然后根据线搜索步长修改信赖半径。

(sec_tao_bqnls)=

#### 有界拟牛顿线搜索 (BQNLS)

BQNLS采用BNLS框架，但步的计算改为直接应用基于拟牛顿更新公式构造的近似Hessian逆矩阵。该算法不使用Krylov求解器，因此所选的拟牛顿方法必须保证近似Hessian正定。可通过以下选项使用该算法：
`tao_type bqnls`

(sec_tao_bqnk)=

#### 有界拟牛顿-Krylov

BQNK算法采用BNK框架，但以拟牛顿近似替代精确Hessian。它将基于拟牛顿更新公式的无矩阵前向乘积操作与Krylov求解器结合起来，计算步方向；同时，以拟牛顿逆算子对Krylov求解进行预条件，通常可在
$\mathcal{O}(10)$次迭代内求得步方向。这种方法尤其适用于对称秩-1等无法严格保证正定性的拟牛顿更新。若近似Hessian变为不定矩阵，带Hessian平移的BNLS框架或带信赖域保护机制的BNTR框架都能对此进行补偿。

与完整牛顿-Krylov方法类似，BQNK算法按全局化技术分为三种：线搜索（BQNKLS）、信赖域（BQNKTR），以及在线搜索回退机制下使用信赖域（BQNKTL）。可通过以下选项使用这些算法：
`tao_type (bqnkls|bqnktr|bqnktl)`

(sec_tao_bncg)=

#### 有界非线性共轭梯度 (BNCG)

BNCG通过梯度投影和有界Moré-Thuente线搜索，将无约束非线性共轭梯度算法扩展到有界约束。

与无约束情形类似，BNCG提供梯度下降法以及多种共轭梯度更新方法：Fletcher-Reeves、Polak-Ribiére、Polak-Ribiére-Plus、Hestenes-Stiefel、Dai-Yuan、Hager-Zhang、Dai-Kou、Kou-Dai，以及自缩放无记忆（SSML）BFGS、DFP和Broyden方法。可使用以下命令行参数指定相应方法：
`-tao_bncg_type (gd|fr|pr|prp|hs|dy|hz|dk|kd|ssml_bfgs|ssml_dfp|ssml_brdn)`
默认值为`ssml_bfgs`。这些方法支持标量预条件，由`tao_bncg_alpha`选项控制。若要禁用重新缩放，请将$\alpha$设为$-1.0$；否则，$\alpha \in [0, 1]$。可通过TAO求解器`TAOBNCG`或选项`-tao_type bncg`使用BNCG。

部分方法还提供专属参数。Hager-Zhang和Dai-Kou方法各有一个参数，用于控制前一个搜索方向对下一个搜索方向的最小贡献。这两个参数分别由`-tao_bncg_hz_eta`和`-tao_bncg_dk_eta`设置，默认值分别为$0.4$和$0.5$。Kou-Dai方法有多个参数。`-tao_bncg_zeta`的作用与前述参数相同，默认值为$0.1$。另一个参数用于缩放搜索方向更新中$y_k \equiv \nabla f(x_k) - \nabla f(x_{k-1})$的贡献，由`-tao_bncg_xi`控制，默认值为$1.0$。有时，我们希望最大化以$\nabla f(x_k)^T d_k$衡量的下降量；此时可以将$\xi$设为负值。如果不使用下文介绍的对角预条件器，这样做可能获得更好的性能。该功能默认启用，由`-tao_bncg_neg_xi`控制。最后，Broyden方法有一个凸组合参数，由`-tao_bncg_theta`设置。其默认值为$1.0$，因此默认使用BFGS方法。还可以通过乘法因子`-tao_bncg_scale`分别调整BFGS和DFP的贡献；这两个因子的默认值均为$1$。

所有方法都可以通过参数`-tao_bncg_alpha`进行缩放，该参数取值范围为$[0, 1]$。默认值根据各方法的初步测试结果设定。

BNCG还提供一种特殊的缩放方式：可以为其CG方法启用Broyden对角缩放，使用标志`-tao_bncg_diag_scaling`开启。前向（正则）和逆Broyden方法的公式均已实现，使用标志`-tao_bncg_mat_lmvm_forward`选择。该标志默认为True。采用前向还是逆公式取决于具体方法。例如，在初步计算中，前向公式用于SSML_BFGS方法效果更好，而逆公式用于Hestenes-Stiefel方法效果更好。Broyden缩放的凸组合参数由`-tao_bncg_mat_lmvm_theta`控制，默认值为0。我们还对Broyden对角项进行重缩放，这能显著改善线搜索效果。重缩放参数由`-tao_bncg_mat_lmvm_alpha`控制，取值应在$[0, 1]$内。可以通过设置`-tao_bncg_mat_lmvm_sigma_hist 0`禁用Broyden对角项的重缩放。

也可以提供自定义预条件器，用作上述对角缩放的Hessian初始近似。相应的用户接口为`TaoBNCGSetH0(tao, H0)`，其中`H0`是用户定义的`Mat`对象，用作预条件器。用法示例见`tao/tutorials/ex3.c`。

活动集估计采用{any}`sec_tao_bnk`中介绍的Bertsekas方法。可通过`-tao_bncg_as_type none`禁用该方法；此时，算法将根据当前迭代点确定有界变量，不使用容差，也不进行前瞻步。与BNK算法一样，Bertsekas方法使用的初始边界容差和估计步长可分别通过`-tao_bncg_as_tol`和`-tao_bncg_as_step`设置。

除在满足某些局部曲率条件时自动重启、改用缩放梯度下降外，我们还会检查搜索方向是否满足下降条件，并在$\nabla f(x_k)^T d_k \in [-10^{11}, -10^{-9}]$时重启。此外，还提供了多种可选的重启策略，默认均未启用。标志`-tao_bncg_unscaled_restart`用于禁用梯度下降步骤中对梯度的重缩放。标志`-tao_bncg_spaced_restart`使求解器每隔$Mn$次迭代重启一次，其中$n$为问题维度，$M$为由`-tao_bncg_min_restart_num`指定的常数，默认值为6。我们还提供一种动态重启策略：检查目标函数是否局部二次，若是，则执行梯度下降步骤。该策略由标志`-tao_bncg_dynamic_restart`启用，默认禁用，因为在这种情况下，CG求解器通常本来就表现更好。重启前类似二次步骤的最小次数由`-tao_bncg_min_quad`设置，默认值为6。

(sec_tao_constrained)=

### 一般约束求解器

约束求解器用于求解含有等式约束、不等式约束或两者兼有的优化问题，也可以对解变量设置边界。

#### 交替方向乘子法（ADMM）

TAOADMM算法旨在结合对偶上升法的可分解性与乘子法较好的收敛性质。{cite}`boyd` 该算法求解以下形式的问题：

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) + g(z) \\
\text{subject to} & Ax + Bz = c
\end{array}
$$

其中，$x \in \mathbb R^n$，$z \in \mathbb R^m$，
$A \in \mathbb R^{p \times n}$，
$B \in \mathbb R^{p \times m}$，且$c \in \mathbb R^p$。
从本质上说，ADMM封装了两个TAO求解器，分别用于$f(x)$和$g(z)$。应用乘子法可构造增广拉格朗日函数

$$
L_{\rho}(x,z,y) = f(x) + g(z) + y^T(Ax+Bz-c) + (\rho/2)\|Ax+Bz-c\|_2^2
$$

随后，ADMM按以下步骤迭代：

$$
x^{k+1} := \text{argmin}L_{\rho}(x,z^k,y^k)
$$

$$
z^{k+1} := \text{argmin}L_{\rho}(x^{k+1},z,y^k)
$$

$$
y^{k+1} := y^k + \rho(Ax^{k+1}+Bz^{k+1}-c)
$$

在某些形式的ADMM中，$z^{k+1}$可以通过闭式解求得。目前，ADMM为$z^{k+1}$提供了软阈值这一默认实现。可通过`TaoADMMSetRegularizerType()`或
`-tao_admm_regularizer_type regularizer_soft_thresh`使用该实现。用户还可以通过`TaoADMMSetSpectralPenalty()`或`-tao_admm_spectral_penalty`指定谱罚参数$\rho$。
目前，用户可以使用

- `TaoADMMSetMisfitObjectiveAndGradientRoutine()`
- `TaoADMMSetRegularizerObjectiveAndGradientRoutine()`
- `TaoADMMSetMisfitHessianRoutine()`
- `TaoADMMSetRegularizerHessianRoutine()`

目前不支持其他例程组合。Hessian矩阵可以是常数矩阵，也可以随迭代变化；可分别通过`TaoADMMSetMisfitHessianChangeStatus()`和`TaoADMMSetRegHessianChangeStatus()`设置其变化状态。在某些情况下，增广拉格朗日函数的Hessian可能因$\rho$的取值而接近奇异；使用`-tao_admm_dual_update (update_basic|update_adaptive|update_adaptive_relaxed)`时，$\rho$可能会发生变化。可以通过`TaoADMMSetMinimumSpectralPenalty()`避免这一问题。

#### 增广拉格朗日乘子法（ALMM）

TAOALMM求解以下形式的一般约束优化问题：

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) \\
\text{subject to} & g(x) = 0\\
                  & h(x) \geq 0 \\
                  & l \leq x \leq u
\end{array}
$$

其中，$g(x)$表示等式约束，$h(x)$表示不等式约束；$l$和$u$分别是优化变量的下界和上界。

在第 $k$ 次外迭代中（$k = 1,2,\dots$），TAOALMM将上述一般约束问题转化为一系列带边界约束的问题：

$$
\begin{array}{ll}
\displaystyle \min_{x} & L(x, \lambda_k) \\
\text{subject to} & l \leq x \leq u
\end{array}
$$

其中，$L(x, \lambda_k)$是增广拉格朗日函数，$\lambda_k$是第$k$次外迭代时拉格朗日乘子的估计值。

TAOALMM提供两种增广拉格朗日公式：经典的Hestenes–Powell公式{cite}`hestenes1969multiplier` {cite}`powell1969method`，通过引入松弛变量将不等式约束转化为等式约束；以及无松弛变量的Powell–Hestenes–Rockafellar（PHR）公式{cite}`rockafellar1974augmented`，该公式对不等式约束逐点应用`max()`。对于大多数应用，经典的Hestenes–Powell公式可能表现更好。但对于不等式约束数量极大的问题，PHR公式可能更合适，因为它无需引入松弛变量来增加子问题的维数。

内层子问题通过嵌套的带边界约束一阶TAO求解器求解。默认情况下，TAOALMM使用拟牛顿-Krylov信赖域方法（TAOBQNKTR）。其他一阶方法（如TAOBNCG和TAOBQNLS）也可以使用，但对于大多数应用，强烈建议采用信赖域全局化方法。

#### 原始-对偶内点法（PDIPM）

TAOPDIPM 方法（`-tao_type pdipm`）实现了一种原始-对偶内点法，用于求解以下形式的一般非线性规划问题：

$$
\begin{array}{ll}
\displaystyle \min_{x} & f(x) \\
\text{subject to} & g(x) = 0 \\
                  & h(x) \geq 0 \\
                  & x^- \leq x \leq x^+
\end{array}
$$ (eq_nlp_gen1)

其中，$f(x)$ 是非线性目标函数，$g(x)$ 和 $h(x)$ 分别表示等式约束和不等式约束，$x^-$ 和 $x^+$ 分别是决策变量 $x$ 的下界和上界。

PDIPM 引入松弛变量 $z$，并加入对数障碍项，将不等式约束转化为等式约束，从而把 {eq}`eq_nlp_gen1` 转换为

$$
\begin{aligned}
    \text{min}~&f(x) - \mu\sum_{i=1}^{nci}\ln z_i\\
    \text{s.t.}& \\
        &ce(x) = 0 \\
        &ci(x) - z = 0 \\
    \end{aligned}
$$ (eq_nlp_gen2)

其中，$ce(x)$ 表示一组等式约束，包括 $g(x)$ 和固定决策变量对应的约束，即 $x^- = x = x^+$。类似地，$ci(x)$ 表示一组不等式约束，包括 $h(x)$ 以及对 $x$ 的下界、上界和箱式约束。参数 $\mu$ 会随着优化过程逐渐趋于零。

{eq}`eq_nlp_gen2` 的拉格朗日函数为

$$
L_{\mu}(x,\lambda_{ce},\lambda_{ci},z) = f(x) + \lambda_{ce}^Tce(x) - \lambda_{ci}^T(ci(x) - z) - \mu\sum_{i=1}^{nci}\ln z_i
$$ (eq_lagrangian)

其中，$\lambda_{ce}$ 和 $\lambda_{ci}$ 分别是等式约束和不等式约束对应的拉格朗日乘子。

最优性的一阶 KKT 条件为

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

使用PETSc的SNES对象，通过Newton法迭代求解{eq}`eq_nlp_kkt`。每次Newton迭代后，执行线搜索以更新$x$，并确保
$z,\lambda_{ci} \geq 0$。障碍参数$\mu$也在每次Newton迭代后更新。Newton步通过求解二阶KKT系统$Hd = -\nabla L_{\mu}$得到。这里，$H$是KKT系统的Hessian矩阵。对于PDIPM等内点法，Hessian矩阵往往病态，因此需要使用直接求解器。我们建议使用LU预条件器`-pc_type lu`，以及`SuperLU_Dist`或`MUMPS`等直接线性求解器软件包。

### PDE约束优化

TAO求解如下形式的PDE约束优化问题

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & f(u,v) \\
\text{subject to} & g(u,v) = 0,
\end{array}
$$

其中，状态变量$u$是由$g$定义、并由设计变量$v$参数化的离散偏微分方程的解；$f$是目标函数。约束对应的拉格朗日乘子记为$y$。使用线性约束增广拉格朗日TAO求解器`tao_lcl`即可求解这类问题。

求解这类问题时，我们作出两个主要假设：目标函数和PDE约束已离散化，因此优化问题可视为有限维问题；此外，对于所有$u$和$v$，$\nabla_u g(u,v)$均可逆。

(sec_tao_lcl)=

#### 线性约束增广拉格朗日方法（LCL）

给定当前迭代点$(u_k, v_k, y_k)$，线性约束增广拉格朗日方法近似求解以下优化问题：

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & \tilde{f}_k(u, v) \\
\text{subject to} & A_k (u-u_k) + B_k (v-v_k) + g_k = 0,
\end{array}
$$

其中，$A_k = \nabla_u g(u_k,v_k)$，
$B_k = \nabla_v g(u_k,v_k)$，且$g_k = g(u_k, v_k)$；

$$
\tilde{f}_k(u,v) = f(u,v) - g(u,v)^T y^k + \frac{\rho_k}{2} \| g(u,v) \|^2
$$

该优化问题分两个阶段求解。第一阶段计算Newton方向，并找到满足线性约束的可行点。第二阶段计算约化空间方向，使迭代点在线性化约束下保持可行，同时改善增广拉格朗日函数的值。

##### Newton步

Newton方向通过固定设计变量为其当前值，并针对状态变量求解线性化约束来获得。具体而言，我们求解方程组

$$
A_k du = -g_k
$$

以获得方向$du$。我们需要一个能使评价函数充分下降的方向

$$
\frac{1}{2} \|g(u,v)\|^2.
$$

也就是说，我们要求$g_k^T A_k du < 0$。

若Newton方向是下降方向，则选择罚参数$\rho_k$，使$du$也能使增广拉格朗日评价函数充分下降。随后，求取$\alpha$，使增广拉格朗日评价函数沿Newton方向近似达到最小值。

$$
\displaystyle \min_{\alpha \geq 0} \; \tilde{f}_k(u_k + \alpha du, v_k).
$$

搜索过程中，可以施加充分下降条件或Wolfe条件。新点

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

如果计算得到的Newton方向不能使评价函数下降，则可以在搜索过程中采用最速下降方向$du = -A_k^T g_k$。不过，此时中间点近似满足线性约束这一结论不再成立。

##### 修正的约化空间步

现在，我们准备为修正后的优化问题计算约化空间步：

$$
\begin{array}{ll}
\displaystyle \min_{u,v} & \tilde{f}_k(u, v) \\
\text{subject to} & A_k (u-u_k) + B_k (v-v_k) + \alpha_k g_k = 0.
\end{array}
$$

令

$$
\begin{array}{ll}
\displaystyle \min_{du,dv} & \tilde{f}_k(u_k+du, v_k+dv) \\
\text{subject to} & A_k du + B_k dv + \alpha_k g_k = 0
\end{array}
$$

将其代入约束，可得

$$
du = -A_k^{-1}(B_k dv + \alpha_k g_k).
$$

因此，待求解的无约束优化问题为

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \tilde{f}_k(u_k-A_k^{-1}(B_k dv + \alpha_k g_k), v_k+dv), \\
\end{array}
$$

等价地，该问题可写为

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \tilde{f}_k(u_{k+\frac{1}{2}} - A_k^{-1} B_k dv, v_{k+\frac{1}{2}}+dv). \\
\end{array}
$$

我们对该问题执行一步有限内存拟牛顿迭代。通过求解以下二次优化问题，得到搜索方向：

$$
\begin{array}{ll}
\displaystyle \min_{dv} & \frac{1}{2} dv^T \tilde{H}_k dv + \tilde{g}_{k+\frac{1}{2}}^T dv,
\end{array}
$$

其中，$\tilde{H}_k$ 是约化 Hessian 矩阵的有限内存拟牛顿近似，且为正定矩阵；$\tilde{g}_{k+\frac{1}{2}}$ 是约化梯度。

$$
\begin{array}{lcl}
\tilde{g}_{k+\frac{1}{2}} & = & \nabla_v \tilde{f}_k(u_{k+\frac{1}{2}}, v_{k+\frac{1}{2}}) -
          \nabla_u \tilde{f}_k(u_{k+\frac{1}{2}}, v_{k+\frac{1}{2}}) A_k^{-1} B_k \\
       & = & d_{k+\frac{1}{2}} + c_{k+\frac{1}{2}} A_k^{-1} B_k
\end{array}
$$

约化梯度可通过求解一次线性化伴随方程得到：

$$
y_{k+\frac{1}{2}} = A_k^{-T}c_{k+\frac{1}{2}}
$$

再经过简单的线性代数运算，得到

$$
\tilde{g}_{k+\frac{1}{2}} = d_{k+\frac{1}{2}} + y_{k+\frac{1}{2}}^T B_k.
$$

由于Hessian近似矩阵正定，且其逆已知，因此可得方向

$$
dv = -H_k^{-1} \tilde{g}_{k+\frac{1}{2}}
$$

然后，通过求解一次线性化前向方程，恢复全空间方向：

$$
du = -A_k^{-1} B_k dv.
$$

得到满足线性约束的全空间方向后，我们沿该方向近似最小化增广拉格朗日 merit 函数。

$$
\begin{array}{lcl}
\displaystyle \min_{\beta \geq 0} & \tilde{f_k}(u_{k+\frac{1}{2}} + \beta du, v_{k+\frac{1}{2}} + \beta dv)
\end{array}
$$

搜索过程中，我们要求步长满足 Wolfe 条件。新点为

$$
\begin{array}{lcl}
u_{k+1} & = & u_{k+\frac{1}{2}} + \beta_k du \\
v_{k+1} & = & v_{k+\frac{1}{2}} + \beta_k dv.
\end{array}
$$

新点处的约化梯度按下式计算：

$$
\begin{array}{lcl}
y_{k+1} & = & A_k^{-T}c_{k+1} \\
\tilde{g}_{k+1} & = & d_{k+1} - y_{k+1}^T B_k,
\end{array}
$$

其中，$c_{k+1} = \nabla_u \tilde{f}_k (u_{k+1},v_{k+1})$，
$d_{k+1} = \nabla_v \tilde{f}_k (u_{k+1},v_{k+1})$。乘子
$y_{k+1}$将在代码的下一次迭代中继续使用。$v_{k+\frac{1}{2}}$、
$v_{k+1}$、$\tilde{g}_{k+\frac{1}{2}}$和
$\tilde{g}_{k+1}$用于更新$H_k$，从而得到代码下一次迭代所用的约化Hessian矩阵有限内存拟牛顿近似。如果无法执行更新，则跳过该步骤。

(sec_tao_leastsquares)=

### 非线性最小二乘

给定函数$F: \mathbb R^n \to \mathbb R^m$，非线性最小二乘问题的目标是最小化

$$
f(x)= \| F(x) \|_2^2 = \sum_{i=1}^m F_i(x)^2.
$$ (eq_nlsf)

非线性方程组的残差函数$F$应通过
`TaoSetResidualRoutine()`指定。

(sec_tao_pounders)=

#### 有界约束正则化 Gauss–Newton（BRGN）

TAOBRGN 是一种 Gauss–Newton 方法，通过以下迭代过程求解非线性最小二乘问题：

$$
x_{k+1} = x_k - \alpha_k(J_k^T J_k)^{-1} J_k^T r(x_k)
$$

其中，$r(x)$是最小二乘残差向量，$J_k = \partial r(x_k)/\partial x$是残差的Jacobian，$\alpha_k$是步长参数。换言之，Gauss–Newton方法将目标函数的Hessian近似为$H_k \approx (J_k^T J_k)$，将目标函数的梯度近似为$g_k \approx -J_k r(x_k)$。应通过`TaoSetJacobianResidual()`例程向Tao提供最小二乘Jacobian $J$。

BRGN（`-tao_type brgn`）实现会加入正则化项$\beta(x)$，求解以下问题：

$$
\min_{x} \; \frac{1}{2}\|R(x)\|_2^2 + \lambda\beta(x),
$$

其中，$\lambda$是正则化项的标量权重。BRGN为$\beta(x)$提供以下三种默认实现：

- **L2 范数**——$\beta(x) = \frac{1}{2}\|x_k\|_2^2$
- **L2 范数近端项**——
  $\beta(x) = \frac{1}{2}\|x_k - x_{k-1}\|_2^2$
- **带字典矩阵的 L1 范数**——
  $\beta(x) = \|Dx\|_1 \approx \sum_{i} \sqrt{y_i^2 + \epsilon^2}-\epsilon$
  其中$y = Dx$，$\epsilon$为平滑近似参数。

正则化权重可通过`TaoBRGNSetRegularizerWeight()`设置，也可使用命令行选项`-tao_brgn_regularizer_weight`设置；平滑近似参数可通过`TaoBRGNSetL1SmoothEpsilon()`设置，也可使用命令行选项`-tao_brgn_l1_smooth_epsilon`设置。对于L1范数项，用户可通过`TaoBRGNSetDictionaryMatrix()`提供字典矩阵。若未提供字典矩阵，则默认使用单位矩阵，此时正则化项退化为稀疏解项。

可通过命令行选项`-tao_brgn_regularization_type (l2pure|l2prox|l1dict|user)`选择正则化类型。其中，`user`选项允许用户自定义一个$\mathcal{C}2$连续的正则化项，并通过以下接口函数定义：

- `TaoBRGNSetRegularizerObjectiveAndGradientRoutine()`——提供用户回调函数，用于计算正则化项的函数值和梯度。
- `TaoBRGNSetRegularizerHessianRoutine()`——提供用户回调函数，用于计算正则化项的Hessian。

#### POUNDERS

当残差向量$F$的Jacobian不可用时，可使用基于模型的POUNDERS（Practical Optimization Using No Derivatives for sums of Squares，无导数平方和优化）算法（`tao_pounders`）求解最小二乘问题（{eq}`eq_nlsf`）。POUNDERS采用{cite}`dfobook`所述的无导数信赖域框架，求解局部极小点。{cite}`unedf0`给出了将该算法用于实际最小二乘问题的示例。

##### 无导数信赖域算法

在每次迭代$k$中，算法都以当前迭代点$x_k$为中心，维护非线性最小二乘函数$f$的模型$m_k(x)$，如下所述。

若函数评估次数尚未达到上限，且$\|\nabla m_k(x_k)\|_2>$`gtol`，则通过求解以下信赖域子问题，得到下一个待评估点$x_+$：

$$
\min\left\{
 m_k(x) :
 \|x-x_k\|_{p} \leq \Delta_k,
 \right \},
$$ (eq_poundersp)

其中，$\Delta_k$ 是当前信赖域半径。默认情况下，信赖域范数取$p=\infty$，并使用{any}`sec_tao_blmvm`中介绍的BLMVM方法求解（{eq}`eq_poundersp`）。该子问题是有界约束二次规划，但不一定是凸问题，因此BQPIP和GPCG方法可能无法求解。应使用有界Newton-Krylov方法；默认采用BNTR算法。注意，BNTR有自己的内部信赖域，可能会与模型问题（{eq}`eq_poundersp`）使用的无穷范数信赖域相互影响。

随后评估残差向量，得到$F(x_+)$，进而得到$f(x_+)$。实际下降量与预测下降量之比为

$$
\rho_k = \frac{f(x_k)-f(x_+)}{m_k(x_k)-m_k(x_+)},
$$

随后根据该比值以及指标`valid`（用于表示模型在信赖域内的近似质量）更新迭代点：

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

如果$\rho_k\leq 0$且`valid`为`false`，经过上述更新后，迭代点和信赖域半径均保持不变。此时，算法会检查方向$x_+-x_k$能否改进模型。若不能，则额外评估一次，计算$F(x_k+d_k)$，其中$d_k$是一个能够改进模型的方向。

然后更新迭代计数器，并如下文所述获得下一个模型$m_{k}$。

##### 构建信赖域模型

每次迭代中，POUNDERS从已评估的残差向量$\{ F(y_1), F(y_2), \cdots \}$中选取一部分，为每个残差分量构造插值二次模型。这$m$个二次模型

$$
q_k^{(i)}(x) =
 F_i(x_k) + (x-x_k)^T g_k^{(i)} + \frac{1}{2} (x-x_k)^T H_k^{(i)} (x-x_k),
 \qquad i = 1, \ldots, m
$$ (eq_models)

并满足以下插值条件：

$$
q_k^{(i)}(y_j) = F_i(y_j), \qquad i=1, \ldots, m; \, j=1,\ldots , l_k
$$

这些条件在公共插值集$\{y_1, \cdots , y_{l_k}\}$上成立，该插值集的大小为$l_k\in[n+1,$`npmax`$]$。

随后，利用{any}`eq_models`中各模型的梯度和Hessian构造主模型：

$$
m_k(x) = f(x_k) +
$$ (eq_newton2)

$$
2(x-x_k)^T \sum_{i=1}^{m} F_i(x_k) g_k^{(i)} + (x-x_k)^T \sum_{i=1}^{m} \left( g_k^{(i)} \left(g_k^{(i)}\right)^T +  F_i(x_k) H_k^{(i)}\right) (x-x_k).
$$

构造这些模型时，还会计算指标`valid`，用于评估模型在局部区域内的质量。

##### 参数

POUNDERS支持以下参数，可通过命令行或PETSc选项文件设置：

`-tao_pounders_delta delta`

：初始信赖域半径（实数，且大于$0$）。该参数用于确定算法开始搜索时的初始邻域大小。

`-tao_pounders_npmax npmax`

：插值点数的上限（$n+2\leq$ `npmax` $\leq 0.5(n+1)(n+2)$）。此参数供高级用户调整；其他用户建议采用默认值（`npmax`$=2n+1$）。

`-tao_pounders_gqt`

：使用 gqt 算法求解子问题（{eq}`eq_poundersp`，其中 $p=2$），而不是使用 BQPIP。

`-pounders_subsolver`

：如果使用默认的 BQPIP 算法求解子问题（{eq}`eq_poundersp`），可通过命令行选项前缀 `-pounders_subsolver_` 设置子问题求解器的参数。例如，

  ```
  -pounders_subsolver_tao_gatol 1.0e-5
  ```

  将子问题求解器的梯度容差设为 $10^{-5}$。

此外，用户还需提供初始解向量、用于存储可分离目标函数的向量，以及用于计算残差向量 $F$ 的例程。相关说明见 {any}`sec_tao_fghj` 和 {any}`sec_tao_evalsof`。这里需要指出，由于没有梯度信息可用于缩放，问题的尺度应尽量适当。一种简单的做法是对决策变量 $x$ 重新缩放，使其典型取值落在单位超立方体 $[0,1]^n$ 内。

##### 收敛说明

由于没有向 POUNDERS 提供梯度函数，因此无法获得目标函数梯度的范数。作为收敛判据，算法会用模型梯度的范数近似该范数；但只有当模型梯度被认为能够合理近似目标函数梯度时，才会使用这一判据。实际求解昂贵的无导数优化问题时，最常见的终止原因是达到允许的最大函数评估次数。

(sec_tao_complementarity)=

### 互补问题

混合互补问题（也称箱约束变分不等式）与非线性方程组密切相关。给定连续可微函数 $F:\mathbb R^n \to \mathbb R^n$，以及变量的下界和上界 $\ell \in \{\mathbb R\cup \{-\infty\}\}^n$、$u \in \{\mathbb R\cup \{\infty\}\}^n$，且 $\ell \leq u$，若 $\mathbf{x}^* \in [\ell,u]$ 对每个 $i \in \{1, \ldots, n\}$ 都满足以下条件之一，则称其为 MCP($F$, $\ell$, $u$) 的解：

$$
\begin{aligned}
\begin{array}{ll}
F_i(x^*) \geq 0 & \text{if } x^*_i = \ell_i \\
F_i(x^*) = 0 & \text{if } \ell_i < x^*_i < u_i \\
F_i(x^*) \leq 0 & \text{if } x^*_i = u_i.
\end{array}\end{aligned}
$$

当 $\ell = \{-\infty\}^n$ 且 $u = \{\infty\}^n$ 时，该问题就是非线性方程组；当 $\ell = \{0\}^n$ 且 $u = \{\infty\}^n$ 时，该问题对应非线性互补问题 {cite}`cottle:nonlinear`。

简单互补条件源自优化问题的一阶最优性条件{cite}`karush:minima` {cite}`kuhn.tucker:nonlinear`。对于简单的边界约束优化问题，这些条件对应于MCP($\nabla f$, $\ell$, $u$)，其中
$f: \mathbb R^n \to \mathbb R$是目标函数。在一维情形下，这些条件很直观：若解位于下界，则函数必须递增，且$\nabla f \geq 0$；若解位于上界，则函数必须递减，且$\nabla f \leq 0$；若解严格位于两个边界之间，则解必须是驻点，且$\nabla f = 0$。其他互补问题也见于经济学与工程{cite}`ferris.pang:engineering`、博弈论{cite}`nash:equilibrium`和金融学{cite}`huang.pang:option`。

求解问题前，必须提供计算$F$及其雅可比矩阵的例程，以及变量的边界$[\ell,u]$。如果未提供初始点，则默认使用全零向量。

#### 半光滑方法

TAO提供了两种半光滑算法来求解混合互补问题{cite}`munson.facchinei.ea:semismooth` {cite}`deluca.facchinei.ea:semismooth` {cite}`facchinei.fischer.ea:semismooth`。这两种算法都利用Fischer-Burmeister函数{cite}`fischer:special`，将混合互补问题改写为非光滑方程组，再对该方程组应用非光滑牛顿法求解。此类方法的理论性质详见上述参考文献。

Fischer-Burmeister函数$\phi:\mathbb R^2 \to \mathbb R$定义为

$$
\begin{aligned}
\phi(a,b) := \sqrt{a^2 + b^2} - a - b.\end{aligned}
$$

该函数具有以下关键性质：

$$
\begin{aligned}
\begin{array}{lcr}
        \phi(a,b) = 0 & \Leftrightarrow & a \geq 0,\; b \geq 0,\; ab = 0,
\end{array}\end{aligned}
$$

利用这一性质，可将混合互补问题改写为方程组$\Phi(x) = 0$，其中
$\Phi:\mathbb R^n \to \mathbb R^n$。改写后的函数按分量定义为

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

我们注意到，$\Phi$ 并非处处可微，但满足半光滑性{cite}`mifflin:semismooth` {cite}`qi:convergence` {cite}`qi.sun:nonsmooth`。此外，自然优值函数
$\Psi(x) := \frac{1}{2} \| \Phi(x) \|_2^2$ 连续可微。

两个半光滑 TAO 求解器都使用带线搜索的非光滑牛顿法求解方程组 $\Phi(x) = 0$。具体而言，通过求解
$H^kd^k = -\Phi(x^k)$ 来计算搜索方向 $d^k$，其中 $H^k$ 是 $\Phi$ 在 $x^k$ 处的 $B$-次微分 {cite}`qi.sun:nonsmooth` 中的一个元素。如果计算得到的方向不满足适当的下降条件，则改用优值函数的负梯度 $-\nabla \Psi(x^k)$ 作为搜索方向。随后使用标准 Armijo 搜索 {cite}`armijo:minimization` 确定新的迭代点。也可通过设置相应的运行时选项启用非单调搜索 {cite}`grippo.lampariello.ea:nonmonotone`。详情请参见 {any}`sec_tao_linesearch`。

TAO 提供的第一个半光滑算法不保证始终满足边界 $[\ell, u]$ 的可行性，因此称为不可行半光滑法。可通过 `tao_ssils` 求解器指定此方法。该方法采用的下降检验条件为

$$
\begin{aligned}
\nabla \Psi(x^k)^Td^k \leq -\delta\| d^k \|^\rho.\end{aligned}
$$

$\delta > 0$ 和 $\rho > 2$ 均可分别通过运行时选项 `-tao_ssils_delta delta` 和 `-tao_ssils_rho rho` 调整。默认值为 $\delta = 10^{-10}$、$\rho = 2.1$。

另一种方法使用投影 Armijo 线搜索，以确保迭代点满足边界约束。可通过 `tao_ssfls` 求解器指定此方法。其下降检验条件与上文相同；此时，检验中的方向是投影线搜索所搜索的分段线性弧的第一段对应的方向。$\delta > 0$ 和 $\rho > 2$ 均可分别通过运行时选项 `-tao_ssfls_delta delta` 和 `-tao_ssfls_rho rho` 调整。默认值为 $\delta = 10^{-10}$、$\rho = 2.1$。

推荐使用不可行半光滑法 `tao_ssils`，因为它具有良好的全局和局部收敛性质。不过，如果已知 $F$ 在盒约束 $[\ell,u]$ 之外无定义（例如其中包含 $\log$ 函数），则可考虑使用确保可行性的算法 `tao_ssfls`。

#### 活动集方法

TAO 还提供两种用于求解互补问题的活动集半光滑方法。这些方法通过消去活动约束对应的变量块，构造并求解约化系统。在这里，次微分使这种块消元成为可能。

TAO 中的第一种活动集半光滑算法不保证迭代点始终满足边界 $[\ell, u]$ 约束，因此称为不可行活动集半光滑法。可通过 `tao_asils` 求解器指定该方法。

另一种方法使用投影 Armijo 线搜索，使迭代点始终满足边界约束。可通过 `tao_asfls` 求解器指定该方法。

(sec_tao_quadratic)=

### 二次问题求解器

二次问题求解器用于求解以下形式的优化问题：

$$
\begin{array}{ll}
\displaystyle \min_{x} & \frac{1}{2}x^T Q x + c^T x \\
\text{subject to} & l \geq x \geq u
\end{array}
$$

其中，目标函数的梯度和 Hessian 均为常数。

#### 梯度投影共轭梯度法（GPCG）

GPCG {cite}`more-toraldo` 算法与第 {any}`sec_tao_tron` 节讨论的 TRON 算法非常相似，但假设目标函数是凸二次函数。因此，它只需计算一次目标函数、梯度和 Hessian。由于目标函数是二次函数，该算法不使用信赖域。除信赖域选项外，适用于 TRON 的所有选项也适用于 GPCG。可通过 TAO 求解器 `tao_gpcg` 或选项 `-tao_type gpcg` 指定该算法。

(sec_tao_bqpip)=

#### 内点牛顿法（BQPIP）

BQPIP 算法是一种用于有界约束二次优化的内点法。可通过 TAO 求解器 `tao_bqpip` 或选项 `-tao_type bgpip` 指定该算法。由于目标函数是二次函数，该算法只需计算一次目标函数、梯度和 Hessian。该方法还需要求解线性方程组；可通过命令 `TaoGetKSP()` 访问并修改相应的求解器。

### 遗留与第三方求解器

#### 正则化风险最小化束算法（BMRM）

BMRM 是一种用于优化下列形式无约束目标函数的数值方法：
$f(x) + 0.5 \lambda \| x \|^2$。其中，$f$ 是在整个空间上取有限值的凸函数；$\lambda$ 是正权重参数；$\| x \|$ 是 $x$ 的欧几里得范数。该算法只需要一个例程：给定 $x$，返回 $f(x)$ 的值及其在 $x$ 处的梯度。

#### 正交象限方向有限内存拟牛顿法（OWLQN）

OWLQN {cite}`owlqn` 是一种用于优化下列形式无约束目标函数的数值方法：
$f(x) + \lambda \|x\|_1$。其中，$f$ 是凸可微函数，$\lambda$ 是正权重参数，$\| x \|_1$ 是 $x$ 的 $\ell_1$ 范数，即
$\sum_i |x_i|$。该算法只需要计算 $f$ 的值及其梯度。

(sec_tao_tron)=

#### 信赖域牛顿法（TRON）

TRON {cite}`lin_c3` 是一种活动集方法，通过结合梯度投影法和预条件共轭梯度法来最小化目标函数。每次迭代都需要计算函数值、梯度和 Hessian。算法首先执行若干次共轭梯度迭代，随后暂时忽略取值等于某个边界的变量，并对其余 *自由* 变量构成的二次模型应用预条件共轭梯度法。

TRON 求解一个约化线性方程组，其行和列对应于处在上下界之间的变量。算法在共轭梯度迭代中施加信赖域约束，以确保收敛。初始信赖域半径可通过命令 `TaoSetInitialTrustRegionRadius()` 设置，当前信赖域半径可通过命令 `TaoGetCurrentTrustRegionRadius()` 查询。初始信赖域半径会显著影响算法的收敛速度，应根据实际情况调节，以获得良好性能。

此算法将在下一版本中弃用，并由有界牛顿信赖域（BNTR）算法取代。

(sec_tao_blmvm)=

#### 有界约束有限内存变度量法（BLMVM）

BLMVM 是一种有限内存变度量法，也是无约束优化方法 LMVM 的有界约束版本。该方法利用投影梯度近似 Hessian，因此无需计算 Hessian。可通过 TAO 求解器 `tao_blmvm` 使用此方法。更多信息请参阅无约束算法中的 LMVM 部分，以及 PETSc 手册中的 LMVM 矩阵文档。

此算法将在下一版本中弃用，并由有界拟牛顿线搜索（BQNLS）算法取代。

## 高级选项

本节讨论适用于大多数 TAO 求解器和问题类的选项与例程。特别地，我们重点关注线性求解器、收敛测试和线搜索。

(sec_tao_linearsolvers)=

### 线性求解器

许多优化算法中，求解线性方程组是计算量最大的环节之一。线性求解器的性能可能直接影响求解效率。由于线性求解器通常提供多种选项，TAO 允许用户通过以下命令访问 KSP 线性求解器：

```
TaoGetKSP(Tao, KSP *);
```

通过访问 KSP 对象，用户可以根据具体应用对其进行配置，以提高性能。有关 PETSc 中 KSP 选项的详细信息，请参阅 {doc}`/manual/index`。

### 监视器

默认情况下，TAO 求解器不会显示迭代信息。用户可通过以下命令设置监视器：

```
TaoMonitorSet(Tao, PetscErrorCode (*mon)(Tao,void*), void*);
```

例程 `mon` 是用户定义的监视例程；`void*` 是可选的用户定义上下文，用于向监视例程传递私有数据。

`TaoMonitorSet()` 设置的监视例程会在优化求解器的每次迭代中调用一次。因此，用户可以在该例程中执行任何需要在解更新后进行的应用特定计算。

(sec_tao_convergence)=

### 收敛测试

求解器的收敛可以用多种方式定义。TAO 默认采用的方法见 {any}`sec_tao_customize`。这些方法包括绝对和相对收敛容差，以及函数评估次数的上限。如果这些设置不能满足需求，用户可以指定自定义收敛测试。

用户可以定义自己的收敛测试，其形式如下：

```
PetscErrorCode  conv(Tao, void*);
```

第二个参数是指向用户定义结构的指针。在此例程中，可通过 `TaoGetSolutionStatus()`、`TaoGetTolerances()` 等例程查询求解器在当前迭代中的解向量、梯度向量或其他统计信息。

要在 TAO 求解器中使用自定义收敛测试，可调用以下命令：

```
TaoSetConvergenceTest(Tao, PetscErrorCode (*conv)(Tao,void*), void*);
```

此命令的第二个参数是收敛测试例程，最后一个参数是可选的用户定义上下文，用于保存私有数据。收敛测试例程接收 TAO 求解器对象和该私有数据结构。可调用以下例程设置终止标志：

```
TaoSetConvergedReason(Tao, TaoConvergedReason);
```

(sec_tao_linesearch)=

### 线搜索

可通过命令行选项 `-tao_ls_type` 选择线搜索方法。可用的方法包括 Moré-Thuente {cite}`more:92`、Armijo、gpcg 和 unit。

线搜索例程包含多个参数，这些参数默认设置为适用于许多应用的合理值。用户可通过以下选项覆盖这些默认值：

- `-tao_ls_max_funcs max`
- `-tao_ls_stepmin min`
- `-tao_ls_stepmax max`
- `-tao_ls_ftol ftol`
- `-tao_ls_gtol gtol`
- `-tao_ls_rtol rtol`

运行 TAO 程序时使用 `-help` 选项，可查看详细信息。用户也可以参考提供的默认实现，编写自己的线搜索代码。

(sec_tao_recyclehistory)=

### 历史信息重用

某些 TAO 算法可以重用上一次 `TaoSolve()` 调用中积累的信息，以热启动新一轮求解。可通过 `-tao_recycle_history` 选项或代码中的 `TaoSetRecycleHistory()` 接口启用此功能。

对于非线性共轭梯度求解器（`TAOBNCG`），此选项会重用上一次 `TaoSolve()` 调用中的最新搜索方向，作为新一轮 `TaoSolve()` 的初始搜索方向。默认情况下，此功能处于禁用状态，初始搜索方向为负梯度。

对于拟牛顿方法族（`TAOBQNLS`、`TAOBQNKLS`、`TAOBQNKTR`、`TAOBQNKTL`），此选项会重用上一次 `TaoSolve()` 调用中积累的拟牛顿 Hessian 近似。默认情况下，此功能处于禁用状态，每次开始新的 `TaoSolve()` 时，算法都会将拟牛顿近似重置为单位矩阵。

此选项对其他 TAO 求解器不起作用。

(sec_tao_addsolver)=

## 添加求解器

TAO 和 PETSc 的一大优势是，用户可以通过扩展内置求解器来实现自定义算法。虽然也可以在 TAO 框架之外开发新的优化算法，但借助 TAO 实现求解器有许多优势：

1. TAO 提供多个接口一致的优化求解器，应用程序可以方便地切换求解器并比较其效果。
2. TAO 支持函数求值和导数信息。应用开发者可以直接计算这些信息；TAO 也提供有限的有限差分近似支持，并允许使用无矩阵方法。求解器可以通过简单的接口获取函数和导数信息，具体计算细节则由工具包处理。
3. TAO 提供线搜索、收敛测试、监控例程等有助于实现优化算法的工具。借助这些工具，求解器开发者无需自行编写相应的实用功能。
4. PETSc 提供求解器可用的向量、矩阵、索引集和线性求解器。这些标准数学对象有多种实现形式：可以分布在多个处理器上，也可以仅限于单个处理器；可以采用稠密表示或稀疏数据结构，也可以采用其他表示方式。TAO 求解器无需了解这些对象的表示形式，也无需了解其操作的实现方式，而是通过抽象接口调用这些操作，将具体细节交由 PETSc 和外部库处理。这种抽象使求解器能够无缝使用各种数据结构，同时让应用开发者可以选择最适合自身需求的数据结构。
5. PETSc 为用户提供了便捷的方式，可在运行时设置选项、进行性能分析和调试。

(header_file_1)=

### 头文件

TAO 求解器的实现文件必须包含 TAO 实现头文件
`taoimpl.h`：

```
#include "petsc/private/taoimpl.h"
```

该文件包含一些通常对应用程序开发者隐藏的数据，但求解器实现可能需要访问这些数据。

### TAO 与求解器的接口

TAO 求解器必须使用 C 或 C++ 编写，并实现若干具有特定调用约定的例程。其中两个例程是必需的：一个负责用适当的信息初始化 TAO 结构，另一个负责将算法应用于具体问题。还可以编写其他例程，用于设置求解器选项、查看求解器，以及创建和销毁所需的数据结构。例如，实现共轭梯度算法时，以下结构很有用。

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

该结构包含两个参数、两个计数器和两个工作向量。无需在其中保存解向量和梯度向量，因为 TAO 结构中已有指向它们的指针。

#### 求解器例程

所有 TAO 求解器都包含一个接受 TAO 结构并计算解的例程。应用程序调用 `TaoSolve()` 时，TAO 会调用该例程，并向求解器提供目标函数和约束信息、指向变量向量和梯度向量的指针，以及线搜索、线性求解器和收敛监控等支持。例如，以下代码使用共轭梯度法求解无约束最小化问题。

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

该例程的第一行将 `tao->data` 转换为指向 `TAO_CG` 结构的指针。该结构中保存了共轭梯度算法所需的参数、计数器和工作向量。

声明并初始化变量后，求解器调用 `TaoComputeObjectiveAndGradient()`，让 TAO 在当前点计算目标函数值和梯度。其他例程还可用于计算 Hessian 矩阵或约束。TAO 如何获取这些信息——直接计算还是通过其他方式——不影响此处算法的实现。

梯度范数是无约束最小化求解器常用的收敛度量。它始终非负，并在解处为零。求解器通过以下例程将梯度范数、当前函数值、当前迭代次数和不可行性度量传递给 TAO：

```
PetscErrorCode TaoMonitor(Tao tao, PetscInt iter, PetscReal f,
               PetscReal res, PetscReal cnorm, PetscReal steplength,
               TaoConvergedReason *reason);
```

大多数优化算法都采用迭代方式，求解器应在每次迭代中调用此例程。该例程会记录这些信息，并执行默认设置或用户设置的监控例程和收敛测试。第二个参数是当前迭代次数，第三个参数是当前函数值。第四个参数是非负误差度量，用于反映当前解与最优解之间的差距，例如梯度范数或对偶间隙的平方根。第五个参数是非负误差，通常用于衡量不可行性，例如约束范数或违反边界的程度。对于无约束求解器，该参数应为零。第六个参数是非负步长，即加到前一次迭代点上的步方向的倍数。收敛测试的结果通过最后一个参数返回。如果终止原因是 `TAO_CONTINUE_ITERATING`，算法就应继续迭代。

接下来，求解器使用共轭梯度算法计算步方向，并通过 Vec 对象执行向量运算。这些运算

非线性共轭梯度算法还需要线搜索。TAO 提供了多种线搜索，并支持在求解器中使用线搜索。以下例程

```
TaoLineSearchApply(TaoLineSearch ls, Vec x, PetscReal *f, Vec g,
                       TaoVec *s, PetscReal *steplength,
                       TaoLineSearchConvergedReason *lsflag)
```

会将当前解、梯度和目标函数值传给线搜索，并返回更新后的解、梯度和目标函数值。有关线搜索的更多信息，请参阅 {any}`sec_tao_linesearch`。具体使用哪种线搜索，可在创建线搜索时另行指定。

TAO 还支持使用 PETSc KSP 对象的线性求解器。尽管此算法不需要线性求解器，但它是许多算法的重要组成部分。有关如何使用这些求解器的详细信息，请参阅 PETSc 用户手册。

#### 创建例程

TAO 求解器在单独的例程中针对具体算法进行初始化。该例程设置默认收敛容差，按需创建线搜索或线性求解器，并创建求解器所需的数据结构。例如，可按如下方式实现用于创建上述非线性共轭梯度算法的例程。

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

此例程先声明一些变量，然后为 `TAO_CG` 数据结构分配内存。注意，`Tao` 对象现在通过指针 `tao->data` 指向该数据结构，因此为此求解器实现的其他函数可以访问它。

最后，此求解器将其他例程的名称传递给 TAO。

最后，此求解器将其使用的其他例程的名称传递给 TAO。

注意，此例程由 `EXTERN_C_BEGIN` 和 `EXTERN_C_END` 两行包围。这些宏可避免 C++ 编译器（如果使用）对函数名进行名称修饰，从而保留该函数的名称。

#### 销毁例程

大多数求解器还需要一个销毁例程，用来释放先前例程创建的数据结构。对于前面讨论的非线性共轭梯度法，以下例程会销毁两个工作向量和 `TAO_CG` 结构。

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

此例程由 `TaoDestroy()` 调用。它只销毁特定于算法的数据对象。由 TAO 管理的对象（如 `tao->linesearch`、`tao->ksp` 和 `tao->gradient`）会在算法专用的销毁例程执行完毕后由 TAO 销毁。

#### SetUp 例程

如果初始化例程设置了 SetUp 回调，TAO 会在执行 `TaoSolve()` 时调用它。此例程是可选的，但通常用于分配求解器所需的梯度向量、工作向量及其他数据结构。其形式如下。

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

SetFromOptions 例程用于检查用户设置的特定于算法的选项。应用程序调用 `TaoSetFromOptions()` 时，TAO 会调用此例程。其形式如下。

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

View 例程用于在求解结束时输出特定于算法的信息或统计数据。应用程序调用 `TaoView()`，或使用命令行选项 `-tao_view` 时，TAO 会调用此例程。其形式如下。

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

实现新求解器后，需要向 TAO 注册其名称以及用于创建该求解器的函数。可以使用以下例程：

```
TaoRegister(const char *name,
                const char *path,
                const char *cname,
                PetscErrorCode (*create) (Tao));
```

其中，`name` 是求解器的名称（例如 `tao_blmvm`），`path` 是包含该求解器的库的路径，`cname` 是创建求解器的例程名称（此处为 `TaoCreate_CG`），`create` 则是指向该创建例程的函数指针。如果使用动态加载，第四个参数将被忽略。

注册求解器后，可以通过调用 `TaoSetType()` 或使用命令行选项 `-tao_type` 来选择它。

(sec_tao_cutest)=

## 使用 TAO 求解无约束 CUTEst 问题

<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/tao/unconstrained/tutorials/cutest.c.html">
<code>src/tao/unconstrained/tutorials/cutest.c</code></a> 使用 TAO 求解连续无约束 CUTEst 问题，并采用 CUTEst 提供的初始点和回调函数。目前尚不支持有限变量边界和一般约束。PETSc 必须配置为支持 CUTEst 和 SIFDecode，配置时需使用

```console
--download-cutest --download-sifdecode --with-meson --with-ninja
```

CUTEst和SIFDecode需要使用Fortran编译器和Meson进行构建；Meson需要Python 3。Configure不会自行搜索Meson及其Ninja后端。对于已安装的Meson和Ninja，使用`--with-meson`和`--with-ninja`；或者使用`--download-meson`和`--download-ninja`下载并构建它们。
预先安装的CUTEst和SIFDecode不需要Meson或Ninja。

`--download-cutest`会安装单精度、双精度和四精度库，这些库均使用32位CUTEst整数，与PETSc索引的位宽无关。问题规模和CUTEst索引必须能用32位整数表示。要构建全部三种精度的库，需要支持四精度的Fortran编译器和quadmath库。

对于已有安装，使用`--with-cutest-dir=/path/to/cutest`和
`--with-sifdecode-dir=/path/to/sifdecode`。也可以指定
`--with-sifdecode=1 --with-sifdecode-exec=/path/to/sifdecoder`。
Configure会检查所选精度对应的CUTEst库及所需符号。对于这些示例，已有的CUTEst库必须支持运行时加载问题（版本为2.5.1或更高）、使用与PETSc相同的精度，并采用32位CUTEst整数。CUTEst会直接链接到教程和Hessian检查器中。解码后的问题需要使用兼容的Fortran编译器。教程和Hessian检查器要求PETSc标量为实数双精度，并支持动态库。

提供的SIF文件位于`share/petsc/datafiles/cutest`，解码用的makefile和运行脚本位于`share/petsc/cutest`。教程和Hessian检查器共用`include/petsc/private/taocutestimpl.h`中的回调函数。解码运行脚本需要Python 3，且仅使用其标准库。

以下命令假设您当前位于`src/tao/unconstrained/tutorials`目录，并已为PETSc构建设置`PETSC_DIR`和`PETSC_ARCH`。

### 求解Rosenbrock问题

文件`share/petsc/datafiles/cutest/ROSENBR.SIF`包含一个二元Rosenbrock问题，其起始点为$(-1.2, 1)$，最小值位于$(1, 1)$。

1. 构建TAO示例：

   ```sh
   make cutest
   ```

2. 为该问题创建目录，并使用提供的makefile对问题进行解码和编译：

   ```sh
   mkdir rosenbrock
   cd rosenbrock
   make -f "$PETSC_DIR/share/petsc/cutest/makefile" \
     SIF="$PETSC_DIR/share/petsc/datafiles/cutest/ROSENBR.SIF"
   ```

   makefile会以PETSc配置的精度运行SIFDecode，编译生成的Fortran例程，并将它们链接为`libcutest_ROSENBR.so`。库文件名由SIF文件名去掉目录和扩展名后得到。makefile使用PETSc配置的解码器、编译器和共享库选项。如果所在平台使用不同的共享库后缀，下面的命令中请使用makefile实际生成的库文件名。

   SIFDecode还会生成`OUTSDIF.d`，其中保存解码后的问题数据。请将此文件与库文件放在一起。

3. 在同一个`rosenbrock`目录中运行求解器：

   ```sh
   ../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
     -tao_type ntr
   ```

这会从CUTEst提供的起始点运行TAO的Newton信赖域方法，并输出易读的摘要。添加`-cutest_solution_view`可输出最终解向量。

解码后的问题可以重复使用，无需再次解码或编译。仍在`rosenbrock`目录中时，可运行TAO的有限内存变度量法：

```sh
../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -tao_type lmvm
```

也可以运行采用线搜索的不精确Newton法SNES：

```sh
../cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -tao_type snes -snes_type newtonls
```

驱动程序默认会组装稀疏Hessian。使用`-cutest_hessian shell`可在不组装Hessian的情况下，精确计算Hessian与向量的乘积。常用的TAO、SNES、KSP和PC选项均可用于配置所选求解器。

要使用其他SIF文件，请为该问题单独创建目录，并将`SIF`设为该文件的完整路径，再重复执行makefile命令。更多无约束问题可从[CUTEst SIF集合](https://github.com/ralna/SIF)获取。

选项`-cutest_result result.csv`可将屏幕摘要改为写入CSV文件。文件包含初始和最终的目标函数值与梯度范数、终止原因、迭代次数、回调函数的求值次数，以及Hessian-向量乘积的次数。

### 检查问题的 Hessian

仍在 `rosenbrock` 目录中时，使用同一个库和 `OUTSDIF.d` 构建并运行 Hessian 检查器：

```sh
make -C ../../../tests cutest
../../../tests/cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -cutest_check_type matrix -info :mat | grep CheckHessian
```

`matrix` 检查会在五个点比较组装形式和 shell 形式的 Hessian 及其转置。这些点包括试探点评估目标函数和梯度之后，以及重置求解器移位之后。由于 Hessian 是对称的，正向和转置乘法都应与同一参考结果一致。使用 `-info :mat` 时，检查器会报告相对差异。要用随机向量比较正向乘积和转置乘积，请运行：

```sh
../../../tests/cutest -cutest_lib ./libcutest_ROSENBR.so -cutest_data ./OUTSDIF.d \
  -cutest_check_type mult
```

使用 `-cutest_check_vectors n` 设置每个乘法方向使用的随机向量数量（默认值为 8）。测试使用 `ROSENBR.SIF` 和同一数据目录中的多项式问题 `COOHESS.SIF`，检验这两种比较方法。

```{rubric} 脚注
```

[^mpi]: 有关 MPI 和 PETSc 的更多信息，请参见 {any}`sec_running`。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
