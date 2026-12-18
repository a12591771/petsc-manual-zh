(sec_getting_started)=

# 入门

PETSc由一组类组成，手册后续部分（{doc}`programming`和{doc}`additional`）将详细讨论这些类。重要的PETSc类包括

- 索引集（`IS`），用于索引到
  向量、重编号、置换等；
- {any}`ch_vectors` (`Vec`);
- （通常稀疏的）{any}`ch_matrices`（`Mat`）
- {any}`ch_ksp` (`KSP`);
- 预条件器，包括多重网格、块求解器、区域求解器和
  稀疏直接求解器（`PC`）；
- {any}`ch_snes` (`SNES`);
- {any}`ch_ts`用于求解时间相关（非线性）偏微分方程，包括
  支持微分代数方程，以及计算
  伴随（解的灵敏度/梯度）（`TS`）；
- 可扩展{any}`ch_tao`，包括丰富的基于梯度的优化器、
  基于牛顿的优化器和带约束优化（`Tao`）。
- {any}ch_regressor (`PetscRegressor)`
- {any}`ch_dmbase`用于管理网格数据结构与向量之间交互的代码，
  矩阵和求解器（`DM`）；

每个类由一个抽象接口（简单地说，是一组对应于C++抽象基类的调用序列）以及针对每种算法和数据结构的实现组成。这种设计便于轻松比较和使用不同算法（例如，试验不同的Krylov子空间方法、预条件器或截断牛顿法）。因此，PETSc为科学应用建模以及快速算法设计与原型开发提供了丰富的环境。

这些类便于对算法和实现进行定制和扩展。这种方法促进代码复用和灵活性。PETSc基础设施为构建大规模应用奠定了基础。

{any}`fig_library`是其中一些组成部分的示意图。该图展示了库的层次组织，使用户能够为特定问题采用最合适的求解器。

:::{figure} /images/manual/library_structure.svg
:alt: PETSc numerical libraries
:name: fig_library

PETSc中的数值库
:::

## 建议阅读

手册分为四部分：

- {doc}`introduction`
- {doc}`programming`
- {doc}`dm`
- {doc}`additional`

{doc}`introduction`描述使用PETSc库的基本流程，并给出用PETSc求解线性方程组的简单示例。本节传达整个库使用的典型风格，并使应用程序程序员能够立即开始使用该软件。

{doc}`programming`详细解释各种PETSc代数对象的使用，如向量、矩阵、索引集和PETSc求解器，包括线性与非线性求解器、时间积分器和优化支持。

{doc}`dm`详细说明如何通过使用`DM`构造，轻松将用户的模型和离散化与求解器接口。

{doc}`additional`描述各种有用信息，包括性能分析、选项数据库、查看器、错误处理以及PETSc设计的一些细节。

[Visual Studio Code](https://code.visualstudio.com/)、Eclipse、Emacs和Vim用户可能会发现其开发环境中用于在源代码中搜索的选项有助于探索PETSc源代码。此功能的详细信息在{any}`sec_developer_environments`中提供。

**致Fortran程序员的说明**：在手册的大部分内容中，示例和调用序列给出
用于C/C++语言族。然而，Fortran程序员可以从Fortran使用PETSc的所有功能，用户界面仅有细微差别。{any}`ch_fortran`讨论了从Fortran和C使用PETSc之间的差异，以及几个完整的Fortran示例。

**致Python程序员的说明**：要在Python中使用PETSc编程，需要启用Python绑定
（即petsc4py），使用配置选项`--with-petsc4py=1`。参见
{doc}`PETSc installation guide </install/index>`了解更多细节。

(sec_running)=

## 运行PETSc程序

在使用PETSc之前，用户必须首先设置环境变量
`PETSC_DIR`以指示PETSc主目录的完整路径。对于
例如，在Unix bash shell下，形式为的命令

```console
$ export PETSC_DIR=$HOME/petsc
```

可以放在用户的`.bashrc`或其他启动文件中。此外，用户可能需要设置环境变量
`$PETSC_ARCH`以指定PETSc的特定配置
库。注意`$PETSC_ARCH`只是安装程序选择的一个名称，用于指代为特定编译器选项和机器类型编译的库。使用不同的
`$PETSC_ARCH`值可以轻松地在几组不同的（比如
调试版和优化版）库之间切换。要确定是否需要设置`$PETSC_ARCH`，请查看`$PETSC_DIR`指示的目录；如果存在以`arch`开头的子目录，则这些子目录给出`$PETSC_ARCH`的可能值。

参见{any}`handson`立即开始运行PETSc代码。

所有PETSc程序都使用MPI（消息传递接口）标准进行消息传递通信{cite}`mpi-final`。因此，要执行PETSc程序，用户必须知道在其所选计算机系统上启动MPI作业的流程。例如，当使用[MPICH](https://www.mpich.org/)的MPI实现及许多其他实现时，以下命令启动一个使用八个处理器的程序：

```console
$ mpiexec -n 8 ./petsc_program_name petsc_options
```

使用用于构建 PETSc 的 MPI 安装中的 `mpiexec`。使用 `--download-mpich` 或 `--download-openmpi` 进行原地构建时，通常为
`$PETSC_DIR/$PETSC_ARCH/bin/mpiexec`。在受管系统上，使用
系统管理员推荐的启动器。

某些选项受所有 PETSc 程序支持。下面列出几个特别有用的选项；通过使用选项 `-help` 运行任何 PETSc 程序，可以获得完整列表。

- `-log_view` - 汇总程序的性能（参见 {any}`ch_profiling`）
- `-fp_trap` - 在浮点异常时停止；例如除以
  零
- `-malloc_dump` - 启用内存跟踪；转储未释放内存列表
  在运行结束时，参见
  {any}`detecting_memory_problems`,
- `-malloc_debug` - 启用内存调试（默认情况下，这
  对于 PETSc 的调试版本已激活），参见
  {any}`detecting_memory_problems`,
- `-start_in_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 在调试器中启动所有（或一部分）进程。参见
  {any}`sec_debugging`，获取有关
  调试 PETSc 程序的更多信息。
- `-on_error_attach_debugger` `[(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 仅在遇到错误时启动调试器
- `-info` - 打印大量关于程序
  运行时正在做什么的信息
- `-version` - 显示正在使用的 PETSc 版本

(sec_writing)=

## 编写 PETSc 程序

大多数 PETSc 程序以调用

```
PetscInitialize(int *argc,char ***argv,char *file,char *help);
```

其初始化 PETSc 和 MPI。参数 `argc` 和 `argv` 是 C 和 C++ 程序中常见的命令行参数。参数 `file` 可选地指示 PETSc 选项文件的替代名称 `.petscrc`，该文件默认位于用户主目录中。{any}`sec_options` 提供了有关此文件和 PETSc 选项数据库的详细信息，该数据库可用于运行时定制。最后一个参数，`help`，是一个可选字符串，如果程序使用
`-help` 选项运行，则会打印该字符串。在 Fortran 中，初始化命令的形式为

```fortran
call PetscInitialize(character(*) file,integer ierr)
```

其中文件参数是可选的。

`PetscInitialize()` 会自动调用 `MPI_Init()`，如果 MPI 尚未
先前初始化。在某些情况下，MPI 需要直接初始化（或由其他库初始化），用户可以首先调用 `MPI_Init()`（或让其他库执行此操作），然后调用 `PetscInitialize()`。默认情况下，
`PetscInitialize()` 设置 PETSc “world” 通信器
`PETSC_COMM_WORLD` 为 `MPI_COMM_WORLD`。

对于不熟悉 MPI 的人，*通信器*表示将参与计算或通信的一组进程。通信器具有变量类型
`MPI_Comm`。在大多数情况下，用户可以使用通信器
`PETSC_COMM_WORLD` 来表示给定运行中的所有进程，并使用
`PETSC_COMM_SELF` 表示单个进程。

MPI 提供了用于生成由处理器子集组成的新通信器的例程，尽管大多数用户很少需要使用这些例程。Lusk、Gropp 和 Skjellum 所著的 *Using MPI* {cite}`using-mpi` 很好地介绍了 MPI 中的概念。另请参见 [MPI 主页](https://www.mcs.anl.gov/research/projects/mpi/)。请注意，PETSc 用户不必直接使用 MPI 编写大量消息传递程序，但必须熟悉消息传递和分布式内存计算的基本概念。

所有PETSc程序都应调用`PetscFinalize()`作为其最终（或接近最终）语句。此例程处理程序结束时调用的选项，并且调用`MPI_Finalize()`（如果`PetscInitialize()`启动了MPI）。如果MPI是由PETSc外部（由用户或其他软件包）启动的，则用户负责调用
`MPI_Finalize()`.

### 错误检查

大多数 PETSc 函数返回一个 `PetscErrorCode`，这是一个整数，指示调用期间是否发生错误。如果检测到错误，错误代码被设置为非零；否则为零。对于 C/C++ 接口，错误变量是该例程的返回值；而对于 Fortran 版本，每个 PETSc 例程都有一个整数错误变量作为其最后一个参数。

应始终检查这些例程值，如下面分别以 C/C++ 格式所示：

```c
PetscCall(PetscFunction(Args));
```

或对于 Fortran

```fortran
! within the main program
PetscCallA(PetscFunction(Args,ierr))
```

```fortran
! within any subroutine
PetscCall(PetscFunction(Args,ierr))
```

这些宏检查返回的错误代码，如果它非零，则调用 PETSc 错误处理程序，然后带着错误代码从函数返回。上述宏应用于所有 PETSc 调用，以启用完整的错误回溯。有关 PETSc 错误处理的更多详细信息，请参见 {any}`sec_error2`。

(sec_simple)=

## 简单的 PETSc 示例

为了帮助用户立即使用 PETSc，我们从一个简单的单处理器示例开始，该示例用有限差分法求解一维拉普拉斯问题。这段顺序代码演示了使用 `KSP`（PETSc 的预条件器、Krylov子空间方法和直接线性求解器的接口）求解线性方程组。在代码之后，我们重点介绍此示例的几个最重要部分。

:::{admonition} 清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex1.c.html">KSP 教程 src/ksp/ksp/tutorials/ex1.c</a>
:name: ksp-ex1

```{literalinclude} /../src/ksp/ksp/tutorials/ex1.c
:end-before: /*TEST
```
:::

### 包含文件

PETSc 的 C/C++ 包含文件应通过如下语句使用

```
#include <petscksp.h>
```

其中 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscksp.h.html">petscksp.h</a> 是线性求解器库的包含文件。每个 PETSc 程序都必须指定一个包含文件，对应于程序内所需的最高层 PETSc 对象；许多所需的较低层包含文件会自动包含在较高层文件中。例如，<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscksp.h.html">petscksp.h</a> 包含
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscmat.h.html">petscmat.h</a>
(矩阵)，以及
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscvec.h.html">petscvec.h</a>
(向量)，以及
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscsys.h.html">petscsys.h</a>
(基础 PETSc
文件)。PETSc 包含文件位于目录
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/index.html">\$PETSC_DIR/include</a>.
关于 Fortran 程序中的 PETSc 包含文件，参见 {any}`sec_fortran_includes`。

(the_options_database)=

### 选项数据库

如 {any}`sec_simple` 所示，用户可以在运行时使用选项数据库输入控制数据。在本示例中，命令 `PetscOptionsGetInt(NULL,NULL,"-n",&n,NULL);` 检查用户是否提供了用于设置 `n`（问题维度）值的命令行选项。如果提供了，则相应设置变量 `n`；否则，`n` 保持不变。要使用选项数据库，必须包含 `petscsys.h`。选项数据库的完整说明可在 {any}`sec_options` 中找到。

(sec_vecintro)=

### 向量

使用以下命令创建一个新的并行或串行向量 `x`，其全局维度为 `M`

```
VecCreate(MPI_Comm comm,Vec *x);
VecSetSizes(Vec x, PetscInt m, PetscInt M);
```

其中 `comm` 表示 MPI 通信器，`m` 是可选的局部大小，可以为 `PETSC_DECIDE`。向量的存储类型可通过调用 `VecSetType()` 或
`VecSetFromOptions()`。相同类型的其他向量可通过
以下命令形成

```
VecDuplicate(Vec old,Vec *new);
```

这些命令

```
VecSet(Vec x,PetscScalar value);
VecSetValues(Vec x,PetscInt n,PetscInt *indices,PetscScalar *values,INSERT_VALUES);
```

分别将向量的所有分量设置为某个特定标量值，并为每个分量赋予不同的值。有关 PETSc 向量的更详细信息，包括其基本操作、散射/聚集、索引集和分布式数组，可在第 {any}`ch_vectors` 章中找到。

注意本示例中使用了 PETSc 变量类型 `PetscScalar`。
`PetscScalar` 在 C/C++ 中定义为 `double`（或
相应地，在 Fortran 中为 `double precision`），适用于*未*针对复数使用进行编译的 PETSc 版本。该
`PetscScalar` 数据类型使得相同的代码可用于当
PETSc 库已针对复数使用进行编译时。{any}`sec_complex` 讨论了 PETSc 程序中复数的使用。

(sec_matintro)=

### 矩阵

PETSc 矩阵和向量的用法类似。用户可以使用以下例程创建一个新的并行或串行矩阵 `A`，其具有 `M` 个全局行和 `N` 个全局列

```
MatCreate(MPI_Comm comm,Mat *A);
MatSetSizes(Mat A,PETSC_DECIDE,PETSC_DECIDE,PetscInt M,PetscInt N);
```

其中矩阵格式可以在运行时通过选项数据库指定。用户也可以使用 `m` 和 `n` 分别指定每个进程的局部行数和列数。

```
MatSetSizes(Mat A,PetscInt m,PetscInt n,PETSC_DETERMINE,PETSC_DETERMINE);
```

通常，随后设置矩阵的“类型”，例如：

```
MatSetType(A,MATAIJ);
```

这会使矩阵 `A` 使用压缩稀疏行存储格式来存储矩阵元素。所有矩阵类型的列表参见 `MatType`。随后可以使用以下命令设置值

```
MatSetValues(Mat A,PetscInt m,PetscInt *im,PetscInt n,PetscInt *in,PetscScalar *values,INSERT_VALUES);
```

在将所有元素插入矩阵后，必须使用以下一对命令对其进行处理

```
MatAssemblyBegin(A,MAT_FINAL_ASSEMBLY);
MatAssemblyEnd(A,MAT_FINAL_ASSEMBLY);
```

{any}`ch_matrices` 讨论了各种矩阵格式以及一些基本矩阵操作例程的详细信息。

### 线性求解器

在创建定义线性方程组的矩阵和向量后，
`Ax` $=$ `b`，用户随后可以使用 `KSP` 求解
该系统，使用以下命令序列：

```
KSPCreate(MPI_Comm comm,KSP *ksp);
KSPSetOperators(KSP ksp,Mat Amat,Mat Pmat);
KSPSetFromOptions(KSP ksp);
KSPSolve(KSP ksp,Vec b,Vec x);
KSPDestroy(KSP ksp);
```

用户首先创建 `KSP` 上下文，并设置与系统关联的算子（定义线性方程组的矩阵，
`Amat` 以及用于构造预条件器的矩阵，
`Pmat`）。然后用户设置用于定制求解的各种选项，
求解线性方程组，最后销毁 `KSP` 上下文。命令 `KSPSetFromOptions()` 使用户能够在运行时使用选项数据库定制线性求解方法，这将在 {any}`sec_options` 中讨论。通过该数据库，用户不仅可以选择迭代方法和预条件器，还可以规定收敛容差、设置各种监控例程等（例如参见 {any}`sec_profiling_programs`）。

{any}`ch_ksp` 详细描述了 `KSP` 包，包括用于预条件器和 Krylov 子空间方法的 `PC` 和 `KSP` 包。

### 非线性求解器

PETSc 提供了一个用于处理非线性问题的接口，称为 `SNES`。{any}`ch_snes` 详细描述了非线性求解器。我们强烈建议大多数 PETSc 用户直接使用
`SNES`，而不是使用 PETSc 处理线性问题并编写自己的
非线性求解器。同样，用户应使用 `TS`，而不是自行编写自己的时间积分器。

(sec_error2)=

### 错误检查

如上所述，PETSc 函数返回一个 `PetscErrorCode`，它是一个整数，指示调用期间是否发生错误。下面，我们展示一个示例 PETSc 程序中由错误检测生成的回溯。错误发生在文件的第 3618 行
`$PETSC_DIR/src/mat/impls/aij/seq/aij.c`，并且是由尝试
在内存中分配过大的数组导致的。该例程在程序 `ex3.c` 的第 66 行被调用。有关使用 PETSc Fortran 接口时错误检查的详细信息，请参见 {any}`sec_fortran_errors`。在此示例回溯中，路径、主机名和用户名是占位符；行号取决于源代码版本。

```none
$ cd $PETSC_DIR/src/ksp/ksp/tutorials
$ make ex3
$ mpiexec -n 1 ./ex3 -m 100000
[0]PETSC ERROR: --------------------- Error Message --------------------------------
[0]PETSC ERROR: Out of memory. This could be due to allocating
[0]PETSC ERROR: too large an object or bleeding by not properly
[0]PETSC ERROR: destroying unneeded objects.
[0]PETSC ERROR: Memory allocated 11282182704 Memory used by process 7075897344
[0]PETSC ERROR: Try running with -malloc_dump or -malloc_view for info.
[0]PETSC ERROR: Memory requested 18446744072169447424
[0]PETSC ERROR: PETSc Development Git Revision: v3.7.1-224-g9c9a9c5 Git Date: 2016-05-18 22:43:00 -0500
[0]PETSC ERROR: ./ex3 on a arch-darwin-double-debug named host by user Mon Jun 27 18:04:03 2016
[0]PETSC ERROR: Configure options PETSC_DIR=/path/to/petsc PETSC_ARCH=arch-darwin-double-debug --download-mpich --download-f2cblaslapack --with-cc=clang --with-cxx=clang++ --with-fc=gfortran --with-debugging=1 --with-precision=double --with-scalar-type=real --with-viennacl=0 --download-c2html -download-sowing
[0]PETSC ERROR: #1 MatSeqAIJSetPreallocation_SeqAIJ() line 3618 in /path/to/petsc/src/mat/impls/aij/seq/aij.c
[0]PETSC ERROR: #2 PetscTrMallocDefault() line 188 in /path/to/petsc/src/sys/memory/mtr.c
[0]PETSC ERROR: #3 MatSeqAIJSetPreallocation_SeqAIJ() line 3618 in /path/to/petsc/src/mat/impls/aij/seq/aij.c
[0]PETSC ERROR: #4 MatSeqAIJSetPreallocation() line 3562 in /path/to/petsc/src/mat/impls/aij/seq/aij.c
[0]PETSC ERROR: #5 main() line 66 in /path/to/petsc/src/ksp/ksp/tutorials/ex3.c
[0]PETSC ERROR: PETSc Option Table entries:
[0]PETSC ERROR: -m 100000
[0]PETSC ERROR: ----------------End of Error Message ------- send entire error message to petsc-maint@mcs.anl.gov----------
```

当运行 PETSc 库的调试版本 [^debug-footnote] 时，它会检查内存损坏（写入数组边界之外等）。宏 `CHKMEMQ` 可以在代码中的任何位置调用，以检查内存当前是否存在损坏。通过在代码中放置几个（或许多）这样的宏，通常可以轻松追踪到代码的哪个小片段中发生了损坏。还可以使用 Valgrind 追踪内存错误；参见 [FAQ](https://petsc.org/release/faq/)。

为了完整的错误处理，对 MPI 函数的调用应使用 `PetscCallMPI(MPI_Function(Args))` 进行。在 Fortran 子例程中使用 `PetscCallMPI(MPI_Function(Args, ierr))`，在 Fortran 主程序中使用
`PetscCallMPIA(MPI_Function(Args, ierr))`.

PETSc 有少量仅限 C/C++ 的宏，它们不显式返回错误码。这些宏的使用方式为

```c
XXXBegin(Args);
other code
XXXEnd();
```

包括 `PetscOptionsBegin()`、`PetscOptionsEnd()`、`PetscObjectOptionsBegin()`，
`PetscOptionsHeadBegin()`, `PetscOptionsHeadEnd()`, `PetscDrawCollectiveBegin()`, `PetscDrawCollectiveEnd()`,
`MatPreallocateEnd()` 和 `MatPreallocateBegin()`。不应检查这些的错误码。
另一类采用 `Begin()` 和 `End()` 范式的函数，包括 `MatAssemblyBegin()` 和 `MatAssemblyEnd()`，确实会返回应检查的错误码。

PETSc 还有一组仅限 C/C++ 的宏，它们返回一个对象，或者在检测到错误时返回 `NULL`。这些包括
`PETSC_VIEWER_STDOUT_WORLD`、`PETSC_VIEWER_DRAW_WORLD`、`PETSC_VIEWER_STDOUT_(MPI_Comm)` 和 `PETSC_VIEWER_DRAW_(MPI_Comm)`。

最后，`PetscObjectComm((PetscObject)x)` 返回与对象 `x` 关联的通信器，或者在检测到错误时返回 `MPI_COMM_NULL`。

(sec_parallel)=

# 并行与 GPU 编程

当今数值计算具有多个层次的并行性（并发性）。

- 低层次的单指令多数据（SIMD）并行性，或者某种程度上类似的 GPU 上并行性，
- 中层次的多指令多数据共享内存并行性（线程并行性），以及
- 高层次的分布式内存并行性。

传统 CPU 通过例如 Intel AVX 类指令（{any}`sec_cpu_simd`）和 Unix 线程（通常通过使用 OpenMP pragma（{any}`sec_cpu_openmp`）管理）来支持较低的两个层次，
（或多个进程）。GPU 也通过内核函数（{any}`sec_gpu_kernels`）和流（{any}`sec_gpu_streams`）支持较低的两个层次。
分布式内存并行性通过组合多个 CPU 和/或 GPU 并使用 MPI 进行通信（{any}`sec_mpi`）来创建。

此外，计算（浮点操作）与数据移动（从内存到缓存和寄存器，以及通过 MPI 在不同内存节点之间）之间也存在并发性。

PETSc 支持所有这些并行层次，但其最强支持是基于 MPI 的分布式内存并行性。

(sec_mpi)=

## MPI 并行性

由于 PETSc 使用消息传递模型进行并行编程，并采用 MPI 进行所有处理器间通信，用户可以在整个应用代码中根据需要采用 MPI 例程。然而，默认情况下，用户无需了解 PETSc 内部消息传递的许多细节，因为这些细节隐藏在并行对象（如向量、矩阵和求解器）中。此外，PETSc 提供诸如向量散布和收集等工具来协助管理并行数据。

回想一下，用户在创建任何 PETSc 对象（如向量、矩阵或求解器）时必须指定一个通信器，以指示该对象要分布到的处理器。例如，如上所述，一些用于创建矩阵、向量和线性求解器的命令是：

```
MatCreate(MPI_Comm comm,Mat *A);
VecCreate(MPI_Comm comm,Vec *x);
KSPCreate(MPI_Comm comm,KSP *ksp);
```

创建例程在通信器中的所有进程上是集合性的；因此，通信器中的所有处理器*必须*调用创建例程。此外，如果使用一系列集合性例程，则它们*必须*在每个进程上以相同顺序调用。

下面给出的下一个示例说明了并行求解线性方程组。这段代码对应于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex2.c.html">KSP Tutorial ex2</a>,
处理用有限差分离散的二维拉普拉斯算子，其中线性方程组再次使用 KSP 求解。该代码执行与 {any}`sec_simple` 中的串行版本相同的任务。请注意，用于启动程序、创建向量和矩阵以及求解线性方程组的用户界面在单处理器和多处理器示例中*完全*相同。{any}`sec_simple` 中的示例与此处示例的主要区别在于，在并行情况下，每个处理器仅形成其矩阵和向量的局部部分。

:::{admonition} 清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex2.c.html">KSP 教程 src/ksp/ksp/tutorials/ex2.c</a>
:name: ksp-ex2

```{literalinclude} /../src/ksp/ksp/tutorials/ex2.c
:end-before: /*TEST
```
:::

(sec_cpu_simd)=

## CPU SIMD 并行性

SIMD 并行性最常见于 Intel 高级向量扩展（AVX）指令系列（参见 [Wikipedia](https://en.wikipedia.org/wiki/Advanced_Vector_Extensions))。它可能由优化编译器自动使用，或在 PETSc 使用的低级库（如 BLAS）中使用
（参见 [BLIS](https://github.com/flame/blis))，或很少，
直接在 PETSc C/C++ 代码中使用，如 [MatMult_SeqSELL](https://petsc.org/main/src/mat/impls/sell/seq/sell.c.html#MatMult_SeqSELL)。

(sec_cpu_openmp)=

## CPU OpenMP 并行性

**计算节点** 是 HPC 系统的构建块。计算节点（有时称为共享内存节点）由一个或多个物理 CPU 组成。计算节点包含多个核心，这些核心具有
对公共内存的访问。在计算节点内，除非受到约束，操作系统可以自由地在核心之间迁移操作系统线程（独立的指令流）和进程。并行 HPC 系统由通过网络连接的多个计算节点组成。在传统集群上，操作系统线程和进程不能在计算节点之间迁移。

OpenMP并行是计算节点内的线程并行。多个线程处理数据并在所有线程共享（可访问）的内存的不同部分上执行计算。OpenMP模型基于将pragma插入代码中，表明一系列指令
（通常在一个循环内）可以并行运行。这也称为并行性的fork-join模型，因为大部分代码保持串行，只有
在“并行区域”中计算代价高的部分是并行的。因此，OpenMP使得在共享内存环境中向传统串行代码添加一些并行性相对容易。

POSIX线程（pthreads）是一个可从C/C++调用的库。该库包含创建、合并和移除线程的例程，以及管理线程间通信和同步的例程。Pthreads很少在数值库和应用程序中直接使用。有时OpenMP是在pthreads之上实现的。

当在MPI代码中使用OpenMP并行时，不得**超额订阅**硬件资源。例如，如果MPI已经每个硬件核心有一个MPI进程（rank），那么每个MPI进程使用四个OpenMP线程会使代码变慢，因为一个核心必须在四个OpenMP线程之间来回切换。

对于使用某些外部包（包括BLAS/LAPACK、SuperLU_DIST、MUMPS、MKL和SuiteSparse）的应用程序代码，可以通过使用配置选项`--with-openmp`来构建PETSc和这些包以利用OpenMP。应用程序中使用的OpenMP线程数可以通过PETSc命令行选项`-omp_num_threads num`或环境变量`OMP_NUM_THREADS`来控制。使用`-omp_view`运行PETSc程序将显示所使用的线程数。默认数量对于给定硬件通常高得离谱，因此我们建议始终适当地设置它。

用户也可以将OpenMP pragma放入自己的代码中。然而，由于标准PETSc不是线程安全的，通常不应从并行区域内部调用PETSc例程。

有一个PETSc的OpenMP线程安全子集，可以配置为使用`--with-threadsafety`（通常与`--with-openmp`或
`--download-concurrencykit`）。<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex61f.F90.html">KSP教程ex61f</a>演示了
如何将其与OpenMP一起使用。在此模式下，可以有各个OpenMP线程，每个线程管理自己的
（串行）PETSc对象（每个线程只能与其自己的对象交互）。这
在拥有许多小系统（或ODE组）且必须在多核系统上以“令人尴尬的并行”方式集成时很有用。

./configure选项`--with-openmp-kernels`会使某些PETSc数值内核使用OpenMP pragma编译，以利用多核。在每个计算节点上，MPI进程数与每个MPI进程的OpenMP线程数的乘积不得超过核心数；否则，由于**超额订阅**，代码将显著变慢。

PETSc的基于MPI的线性求解器可以从串行或非MPI的OpenMP程序访问，参见{any}`sec_pcmpi`。

:::{seealso}
Edward A. Lee, [线程的问题](https://digitalassets.lib.berkeley.edu/techreports/ucb/text/EECS-2006-1.pdf), 技术报告 No. UCB/EECS-2006-1 一月 [[DOI]](https://doi.org/10.1109/MC.2006.180) 10, 2006
:::

(sec_gpu_kernels)=

## GPU内核并行

GPU内核并行执行许多操作，例如对不同的向量条目应用相同的计算。PETSc提供了几种实现：

- 用于NVIDIA GPU的CUDA：`VECCUDA`和`MATAIJCUSPARSE`。
- 用于AMD GPU的HIP：`VECHIP`和`MATAIJHIPSPARSE`。
- 用于NVIDIA、AMD和Intel GPU的Kokkos，分别通过CUDA、HIP和SYCL，
  ：`VECKOKKOS`和`MATAIJKOKKOS`。

使用`--with-cuda`、`--with-hip`或`--with-sycl`为所选后端配置PETSc。对于Kokkos，还需使用`--download-kokkos --download-kokkos-kernels`；详情参见{any}`doc_config_accel_kokkos`。

GPU向量和矩阵也允许CPU访问。PETSc根据需要在内存储存和设备存储之间传输值，但频繁传输可能主导执行时间。尽可能将连续计算保持在GPU上。

(sec_gpu_streams)=

## GPU流并行

流按顺序执行提交的工作。不同流上的独立工作可能重叠，但共享数据需要显式排序。PETSc用`PetscDeviceContext`表示流及其关联的库句柄。有关其使用、同步以及主机访问的当前限制，请参见{any}`ch_device`。

```{raw} latex
\newpage
```

# 编译和运行程序

以下命令编译并运行一个PETSc教程。由`make`打印的编译器和链接器命令取决于PETSc配置，此处省略。使用用于构建PETSc的MPI安装中的`mpiexec`。有关如何编译PETSc程序的讨论，请参见{any}`sec_writing_application_codes`。遇到链接PETSc程序困难的用户应参考[FAQ](https://petsc.org/release/faq/)。

```none
$ cd $PETSC_DIR/src/ksp/ksp/tutorials
$ make ex2
$ mpiexec -n 1 ./ex2
Norm of error 0.000156044 iterations 6
$ mpiexec -n 2 ./ex2
Norm of error 0.000411674 iterations 7
```

(sec_profiling_programs)=

# 程序性能分析

选项
`-log_view` 激活性能摘要的打印，包括
时间、浮点运算（flop）速率和消息传递活动。{any}`ch_profiling` 提供有关性能分析的详细信息，包括对以下输出数据的解释。这个特定示例涉及使用 GMRES 和 ILU 在单个处理器上求解线性方程组。本例中浮点运算（flop）速率低是因为代码求解了一个极小的系统。我们包含此示例仅是为了演示提取性能信息的简便性。

(listing_exprof)=

```none
$ mpiexec -n 1 ./ex1 -n 1000 -pc_type ilu -ksp_type gmres -ksp_rtol 1.e-7 -log_view
...
------------------------------------------------------------------------------------------------------------------------
Event                Count      Time (sec)     Flops                             --- Global ---  --- Stage ----  Total
                   Max Ratio  Max     Ratio   Max  Ratio  Mess   AvgLen  Reduct  %T %F %M %L %R  %T %F %M %L %R Mflop/s
------------------------------------------------------------------------------------------------------------------------

VecMDot                1 1.0 3.2830e-06 1.0 2.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  0  5  0  0  0   0  5  0  0  0   609
VecNorm                3 1.0 4.4550e-06 1.0 6.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  0 14  0  0  0   0 14  0  0  0  1346
VecScale               2 1.0 4.0110e-06 1.0 2.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  0  5  0  0  0   0  5  0  0  0   499
VecCopy                1 1.0 3.2280e-06 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
VecSet                11 1.0 2.5537e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  2  0  0  0  0   2  0  0  0  0     0
VecAXPY                2 1.0 2.0930e-06 1.0 4.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  0 10  0  0  0   0 10  0  0  0  1911
VecMAXPY               2 1.0 1.1280e-06 1.0 4.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  0 10  0  0  0   0 10  0  0  0  3546
VecNormalize           2 1.0 9.3970e-06 1.0 6.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  1 14  0  0  0   1 14  0  0  0   638
MatMult                2 1.0 1.1177e-05 1.0 9.99e+03 1.0 0.0e+00 0.0e+00 0.0e+00  1 24  0  0  0   1 24  0  0  0   894
MatSolve               2 1.0 1.9933e-05 1.0 9.99e+03 1.0 0.0e+00 0.0e+00 0.0e+00  1 24  0  0  0   1 24  0  0  0   501
MatLUFactorNum         1 1.0 3.5081e-05 1.0 4.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  2 10  0  0  0   2 10  0  0  0   114
MatILUFactorSym        1 1.0 4.4259e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  3  0  0  0  0   3  0  0  0  0     0
MatAssemblyBegin       1 1.0 8.2015e-08 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
MatAssemblyEnd         1 1.0 3.3536e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  2  0  0  0  0   2  0  0  0  0     0
MatGetRowIJ            1 1.0 1.5960e-06 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
MatGetOrdering         1 1.0 3.9791e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  3  0  0  0  0   3  0  0  0  0     0
MatView                2 1.0 6.7909e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  5  0  0  0  0   5  0  0  0  0     0
KSPOrthogonalize       1 1.0 7.5970e-06 1.0 4.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00  1 10  0  0  0   1 10  0  0  0   526
KSPSetUp               1 1.0 3.4424e-05 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  2  0  0  0  0   2  0  0  0  0     0
KSPSolve               1 1.0 2.7264e-04 1.0 3.30e+04 1.0 0.0e+00 0.0e+00 0.0e+00 19 79  0  0  0  19 79  0  0  0   121
PCSetUp                1 1.0 1.5234e-04 1.0 4.00e+03 1.0 0.0e+00 0.0e+00 0.0e+00 11 10  0  0  0  11 10  0  0  0    26
PCApply                2 1.0 2.1022e-05 1.0 9.99e+03 1.0 0.0e+00 0.0e+00 0.0e+00  1 24  0  0  0   1 24  0  0  0   475
------------------------------------------------------------------------------------------------------------------------

Memory usage is given in bytes:

Object Type          Creations   Destructions     Memory  Descendants' Mem.
Reports information only for process 0.

--- Event Stage 0: Main Stage

              Vector     8              8        76224     0.
              Matrix     2              2       134212     0.
       Krylov Solver     1              1        18400     0.
      Preconditioner     1              1         1032     0.
           Index Set     3              3        10328     0.
              Viewer     1              0            0     0.
========================================================================================================================
...
```

(sec_writing_application_codes)=

# 编写 C/C++ 或 Fortran 应用程序

整个库中的示例演示了软件用法，并可作为开发自定义应用程序的模板。我们建议新的 PETSc 用户检查以下目录中的程序
`$PETSC_DIR/src/<library>/tutorials`，其中 `<library>` 表示任意
PETSc 库（列于下一节），例如
`SNES` 或 `KSP`、`TS` 或 `Tao`。手册页位于
<https://petsc.org/release/documentation/> provide links (organized by
例程名称和概念）到教程示例。

要开发使用 PETSc 的应用程序，我们建议如下：

- {ref}`Download <doc_download>` 和 {ref}`install <doc_install>` PETSc。

- 对于全新的应用程序

  > 1. 为你的源代码创建一个目录：例如，`mkdir $HOME/application`
  >
  > 2. 切换到该目录，例如
  >    例如，`cd $HOME/application`
  >
  > 3. 将对应于所关注问题的目录中的示例复制到你的目录中，
  >    例如，
  >    例如，`cp $PETSC_DIR/src/snes/tutorials/ex19.c app.c`
  >
  > 4. 选择应用程序构建过程。`PETSC_DIR`（以及 `PETSC_ARCH`，如果 `--prefix=directoryname`
  >    选项在配置 PETSc 时未使用）环境变量必须为
  >    任何这些方法设置。
  >
  >    - make（推荐）。它使用 [pkg-config](https://en.wikipedia.org/wiki/Pkg-config) 工具
  >      并且是推荐方法。复制 \$PETSC_DIR/share/petsc/Makefile.user 或 \$PETSC_DIR/share/petsc/Makefile.basic.user
  >      到你的目录中，例如，`cp $PETSC_DIR/share/petsc/Makefile.user makefile`
  >
  >      检查此 makefile 中的注释。
  >
  >      Makefile.user 使用 [pkg-config](https://en.wikipedia.org/wiki/Pkg-config) 工具，是推荐方法。
  >
  >      使用 `make app` 编译你的程序。
  >
  >    - CMake。复制 \$PETSC_DIR/share/petsc/CMakeLists.txt 到你的目录中，例如， `cp $PETSC_DIR/share/petsc/CMakeLists.txt CMakeLists.txt`
  >
  >      编辑 CMakeLists.txt，阅读使用说明注释，并将应用程序名称从 ex1 改为你的应用程序可执行文件名。
  >
  > 5. 运行程序，例如，
  >    `./app`
  >
  > 6. 开始修改程序以开发你的应用程序。

- 将 PETSc 添加到现有应用程序

  > 1. 从你的代码的一个可工作版本开始，构建并运行以确认其正常工作。
  >
  > 2. 升级你的构建过程。`PETSC_DIR`（以及 `PETSC_ARCH`，如果 `--prefix=directoryname`
  >    选项在配置 PETSc 时未使用）环境变量必须为
  >    任何这些方法设置。
  >
  >    - 使用 make。更新应用程序 makefile 以添加适当的 PETSc 包含
  >      目录和库。
  >
  >      - 推荐方法。检查 \$PETSC_DIR/share/petsc/Makefile.user 中的注释，并将该文件的选定部分
  >        转移到你的 makefile。
  >
  >      - 极简方法。添加行
  >
  >        ```console
  >        include ${PETSC_DIR}/lib/petsc/conf/variables
  >        ```
  >
  >        到你的 makefile 底部。这将提供一组 PETSc 特定的 make 变量，你可以在 makefile 中使用。参见
  >        文件 \$PETSC_DIR/share/petsc/Makefile.basic.user 中的注释以了解使用详情。
  >
  >      - 简单，但将构建过程交给 PETSc 控制。添加行
  >
  >        ```console
  >        include ${PETSC_DIR}/lib/petsc/conf/variables
  >        include ${PETSC_DIR}/lib/petsc/conf/rules
  >        ```
  >
  >        到你的 makefile 底部。参见文件 \$PETSC_DIR/share/petsc/Makefile.basic.user 中的注释以了解使用详情。
  >        由于 PETSc 的规则现在控制构建过程，你可能需要简化并删除
  >        你的 makefile 中的许多内容。
  >
  >      - 不推荐，因为每次新的配置/计算系统都必须更改 makefile。此方法不需要
  >        在构建应用程序时设置环境变量 `PETSC_DIR`，因为信息将硬编码在你的
  >        makefile 中。在 PETSc 根目录中运行以下命令以获取 makefile 所需的信息：
  >
  >        ```console
  >        $ make getlinklibs getincludedirs getcflags getcxxflags getfortranflags getccompiler getfortrancompiler getcxxcompiler
  >        ```
  >
  >        列出的所有库都需要链接到你的可执行文件中，并且
  >        包含目录和标志需要传递给编译器。通常，
  >        这是通过设置 `LDFLAGS=<list of library flags and libraries>` 和
  >        `CFLAGS=<list of -I and other flags>` 和 `FFLAGS=<list of -I and other flags>` 等在你的 makefile 中完成的。
  >
  >    - 使用 CMake。通过检查以下文件中的代码和注释来更新应用程序 CMakeLists.txt：
  >      \$PETSC_DIR/share/petsc/CMakeLists.txt
  >
  > 3. 重新构建你的应用程序并确保它仍能正确运行。
  >
  > 4. 在代码开头附近添加 `PetscInitialize()`，在末尾附近添加 `PetscFinalize()`，并使用适当的包含命令
  >    （并在 Fortran 中使用语句）。
  >
  > 5. 重新构建您的应用程序，并确保它仍能正确运行。
  >
  > 6. 逐步开始在您的代码中使用 PETSc 功能，并确保您的代码继续正确构建和运行。

(sec_oo)=

# PETSc 的面向对象设计

尽管 PETSc 具有庞大的 API，但概念上相当简单。有三类抽象基本数据对象（类）：索引集、`IS`、向量、`Vec` 和矩阵、`Mat`。此外还有大量抽象算法对象（类），从以下开始：预条件器、`PC`、Krylov 求解器、`KSP` 等等。

令 `Object` 表示这些对象中的任意一个。对象通过以下方式创建

```
Object obj;
ObjectCreate(MPI_Comm, &obj);
```

对象初始为空，几乎无法对其执行操作。通过设置对象的“type”，可将该类的特定实现与对象关联，其中 type 只是实现类的字符串名称，使用

```
ObjectSetType(obj,"ImplementationName");
```

某些对象支持子类，即该类型的特化。这些子类通过以下方式设置

```
ObjectNameSetType(obj,"ImplementationSubName");
```

例如，在 `TS` 中，可以执行

```
TS ts;
TSCreate(PETSC_COMM_WORLD,&ts);
TSSetType(ts,TSARKIMEX);
TSARKIMEXSetType(ts,TSARKIMEX3);
```

抽象类 `TS` 可以体现任何 ODE/DAE 积分器方案。此示例创建一个加性 Runge-Kutta ODE/DAE IMEX 积分器，其类型名为 `TSARKIMEX`，使用具有 L-稳定隐式部分的三阶方案，其子类型名为 `TSARKIMEX3`。

为使 PETSc 对象可在运行时配置，PETSc 对象提供了一种通用方式，可在运行时从所谓的 PETSc“选项数据库”中选择类型（类）和子类型。上述代码可替换为

```
TS obj;
TSCreate(PETSC_COMM_WORLD,&obj);
TSSetFromOptions(obj);
```

现在，类型和子类型都可以方便地从命令行设置

```console
$ ./app -ts_type arkimex -ts_arkimex_type 3
```

对象的类型（实现类）或子类也可以随时通过再次调用 `TSSetType()` 来更改（不过要覆盖命令行选项，对 `TSSetType()` 的调用必须在 `TSSetFromOptions()` \_之后\_ 进行）。例如：

```
// (if set) command line options "override" TSSetType()
TSSetType(ts, TSGLLE);
TSSetFromOptions(ts);

// TSSetType() overrides command line options
TSSetFromOptions(ts);
TSSetType(ts, TSGLLE);
```

由于后一次调用总是覆盖前一次调用，所示的第二种形式很少——如果有的话——被使用，因为它不如配置命令行设置灵活。

对象上的标准方法具有一般形式。

```
ObjectSetXXX(obj,...);
ObjectGetXXX(obj,...);
ObjectYYY(obj,...);
```

例如

```
TSSetRHSFunction(obj,...)
```

对象的特定类型和子类型可能有自己的方法，其形式为

```
ObjectNameSetXXX(obj,...);
ObjectNameGetXXX(obj,...);
ObjectNameYYY(obj,...);
```

以及

```
ObjectNameSubNameSetXXX(obj,...);
ObjectNameSubNameGetXXX(obj,...);
ObjectNameSubNameYYY(obj,...);
```

其中 Name 和 SubName 是类型名和子类型名（例如，如上文的 `TSARKIMEX` 和 `3`。大多数“set”操作都有选项数据库版本，其名称相同但为小写、用下划线分隔，并去掉单词“set”。例如，

```
KSPGMRESSetRestart(obj,30);
```

可以在命令行中通过以下方式设置

```console
$ ./app -ksp_gmres_restart 30
```

如果类型与函数名不匹配，则会忽略一组特殊的类型特定方法。这些通常是控制子类型特定方面的 setter 函数。请注意，我们在上面的 MPI 示例（{any}`sec_mpi`）中利用了此功能，通过对多种不同矩阵类型调用 `Mat*SetPreallocation()`。作为另一个示例，

```
KSPGMRESSetRestart(obj,30);   // ignored if the type is not KSPGMRES
```

这些方法允许更简洁的应用程序代码，因为它不需要许多 if 语句来避免未激活的方法。也就是说，不需要编写类似以下的代码

```
if (type == KSPGMRES) {     // unneeded clutter
  KSPGMRESSetRestart(obj,30);
}
```

许多“get”例程提供对对象内部数据的临时访问。它们的使用风格为

```
XXX xxx;
ObjectGetXXX(obj,&xxx);
// use xxx
ObjectRestoreXXX(obj,&xxx);
```

通过“get”例程获得的对象应通过“restore”例程归还，通常在同一函数内。通过“create”例程获得的对象应通过“destroy”例程释放。

可能存在“get”例程的变体，它们对获得的对象提供更有限的访问。例如，

```
const PetscScalar *x;

// specialized variant of VecGetArray()
VecGetArrayRead(vec, &x);
// one can read but not write with x[]
PetscReal y = 2*x[0];
// don't forget to restore x after you are done with it
VecRestoreArrayRead(vec, &x);
```

对象可以通过以下方式显示（以多种方式）

```
ObjectView(obj,PetscViewer viewer);
ObjectViewFromOptions(obj,...);
```

其中 `PetscViewer` 是一个抽象对象，可以表示标准输出、ASCII 或二进制文件、图形窗口等。第二种变体允许用户将使用哪个查看器和格式来查看对象，或是否查看对象的决定推迟到运行时。要使用 `PetscViewer` 例程，必须包含 `petscsys.h`。

对象通过以下方式销毁

```
ObjectDestroy(&obj)
```

:::{figure} /images/manual/objectlife.svg
:name: fig_objectlife

PETSc 对象的生命周期示例
:::

## 用户回调

在许多情况下，用户可能希望覆盖或提供自定义功能。这通过回调来处理，库将在适当的时候调用回调。应用回调的最一般方式具有以下形式：

```
ObjectCallbackSetter(obj, callbackfunction(), PetscCtx ctx, contextdestroy(PetscCtx ctx));
```

其中 `ObjectCallbackSetter()` 是回调设置器，例如 `SNESSetFunction()`。`callbackfunction()` 是库将调用的内容，`ctx` 是可选的数据结构（数组、struct、PETSc 对象），由 `callbackfunction()` 使用，而 `contextdestroy(PetscCtx ctx)` 是可选函数，将在 `obj` 被销毁时调用，以释放 `ctx` 中的任何内容。使用 `contextdestroy()` 允许用户“设置后即忘”那些在其他地方不再需要、但在不再需要时仍需删除的数据结构。以下是使用完整回调的示例

```
TS              ts;
TSMonitorLGCtx *ctx;

TSMonitorLGCtxCreate(..., &ctx)
TSMonitorSet(ts, TSMonitorLGTimeStep, ctx, (PetscCtxDestroyFn *)TSMonitorLGCtxDestroy);
TSSolve(ts);
```

有时，设置回调函数的例程会接受额外的数据对象，这些对象将由该对象使用，但不是该函数的上下文数据。例如，

```
SNES obj;
Vec  r;
PetscCtx ctx;

SNESSetFunction(snes, r, UserApplyFunction(SNES, Vec, Vec, PetscCtx ctx), ctx);
```

`r` 向量是用户提供的可选参数，将由 `SNES` 用作工作空间。注意，此回调并不提供一种方式，让用户能够使 `ctx` 在 `SNES` 对象被销毁时被销毁；用户必须确保在适当的时候释放它。对于 PETSc 在代码不同位置接受回调函数的各种方式，并不存在统一的逻辑。

请参见 {any}`fig_taocallbacks`，查看关于 `Tao` 中回调的漫画。

(sec_directory)=

# 目录结构

我们以 PETSc 软件组织结构的概述来结束本引言。PETSc 的根目录包含以下目录：

- `doc` 用于构建网站和文档的源代码及 Python 脚本

- `lib/petsc/conf` - 定义标准
  make 变量和规则的基础 PETSc 配置文件，供 PETSc 使用

- `include` - PETSc 的所有包含文件，这些文件对
  用户可见。

- `include/petsc/finclude` - PETSc Fortran 包含文件。

- `include/petsc/private` - PETSc 私有包含文件，这些文件应
  *不*需要由应用程序员使用。

- `share` - 一些小测试矩阵和其他数据文件

- `src` - 所有 PETSc 库的源代码，目前
  包括

  - `vec` - 向量，

    - `is` - 索引集，

  - `mat` - 矩阵，

  - `ksp` - 完整的线性方程求解器，

    - `ksp` - Krylov 子空间加速器，
    - `pc` - 预条件器，

  - `snes` - 非线性求解器

  - `ts` - ODE/DAE 求解器和时间步进，

  - `tao` - 优化器，

  - `ml` - 机器学习

    - `regressor` - 回归求解器
    - `da` - 集合数据同化

  - `dm` - 网格与求解器、向量和
    矩阵之间的数据管理，

  - `sys` - 通用系统相关例程，

    - `logging` - PETSc 日志记录和性能分析例程，

    - `classes` - 低级类

      - `draw` - 简单图形，
      - `viewer` - 用于打印和可视化 PETSc
        对象的机制，
      - `bag` - 从磁盘保存和加载用户
        存储在 C 结构体中的数据的机制。
      - `random` - 随机数生成器。

每个 PETSc 源代码库目录都有以下子目录：

- `tutorials` - 旨在向用户传授 PETSc 知识的程序。
  这些代码可作为应用程序的模板。
- `tests` - 旨在对 PETSc 进行全面测试的程序。由于
  此，这些代码不供用户检查。
- `interface` - 为对象提供抽象基类。
  此处的代码不知道具体实现，也不执行
  对底层数值数据的操作。
- `impls` - 针对特定
  数据结构或算法的类的一个或多个实现的源代码。
- `utils` - 实用例程。此处的源代码可能了解
  这些实现，但理想情况下不会了解
  其他组件的实现。

```{rubric} 脚注
```

[^debug-footnote]: 使用 `--with-debugging` 配置 PETSc。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
