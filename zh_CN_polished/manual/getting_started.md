(sec_getting_started)=

# 入门

PETSc由一系列类组成，手册后续部分（{doc}`programming`和{doc}`additional`）将对这些类作详细介绍。PETSc的主要类包括：

- 索引集（`IS`），用于向量索引、重编号、置换等；
- {any}`ch_vectors`（`Vec`）；
- （通常为稀疏的）{any}`ch_matrices`（`Mat`）；
- {any}`ch_ksp`（`KSP`）；
- 预条件器（`PC`），包括多重网格、块求解器、补丁求解器和稀疏直接求解器；
- {any}`ch_snes`（`SNES`）；
- {any}`ch_ts`（`TS`），用于求解随时间演化的（非线性）偏微分方程，支持微分代数方程，并可计算伴随量（即解的灵敏度或梯度）；
- 可扩展的 {any}`ch_tao`（`Tao`），提供丰富的梯度优化器、牛顿法优化器和约束优化功能；
- {any}ch_regressor (`PetscRegressor)`；
- {any}`ch_dmbase`（`DM`），用于管理网格数据结构与向量、矩阵和求解器之间的交互。

每个类都包含一个抽象接口（可简单理解为一组调用序列，对应于 C++ 中的抽象基类），并针对不同算法和数据结构提供相应的实现。这种设计便于比较和使用不同算法，例如试用不同的 Krylov 子空间方法、预条件器或截断牛顿法。因此，PETSc 不仅为科学应用建模提供了丰富的环境，也便于快速设计和验证算法原型。

这些类便于定制和扩展算法及其实现，从而促进代码复用并提高灵活性。PETSc 的基础设施为构建大规模应用奠定了基础。

了解 PETSc 各组成部分之间的关系很有帮助。{any}`fig_library`展示了其中一些组成部分及其层次结构，帮助用户针对具体问题选择合适的求解器。

:::{figure} /images/manual/library_structure.svg
:alt: PETSc numerical libraries
:name: fig_library

PETSc 数值库
:::

## 阅读建议

手册分为四部分：

- {doc}`introduction`
- {doc}`programming`
- {doc}`dm`
- {doc}`additional`

{doc}`introduction`介绍使用 PETSc 库的基本流程，并通过简单示例说明如何用 PETSc 求解线性方程组。本部分展示了 PETSc 各处通用的编程风格，帮助应用程序开发者快速上手。

{doc}`programming`详细介绍各种 PETSc 代数对象的用法，包括向量、矩阵、索引集以及 PETSc 求解器；其中涵盖线性和非线性求解器、时间积分器及优化功能。

{doc}`dm`详细介绍如何使用`DM`构造，将用户的模型和离散化方案与求解器对接。

{doc}`additional`介绍多项实用内容，包括性能分析、选项数据库、查看器、错误处理，以及PETSc设计的相关细节。

[Visual Studio Code](https://code.visualstudio.com/)、Eclipse、Emacs和Vim用户可以利用开发环境提供的源代码搜索功能来探索PETSc源代码。有关此功能的详细介绍，参见{any}`sec_developer_environments`。

**致Fortran程序员**：本手册的大多数示例和调用序列都使用C/C++语言。不过，Fortran程序员也可以通过Fortran使用PETSc的全部功能，用户接口只有少许差异。{any}`ch_fortran`介绍了通过Fortran和C使用PETSc时的差异，并提供了几个完整的Fortran示例。

**致Python程序员**：若要使用Python编写PETSc程序，需在配置时启用Python绑定（即petsc4py），设置配置选项`--with-petsc4py=1`。详情参见{doc}`PETSc installation guide </install/index>`。

(sec_running)=

## 运行PETSc程序

使用PETSc之前，必须先设置环境变量`PETSC_DIR`，将其指向PETSc主目录的完整路径。例如，在Unix的bash shell中，可以运行以下命令：

```console
$ export PETSC_DIR=$HOME/petsc
```

可以将该命令添加到用户的`.bashrc`或其他启动文件中。此外，用户可能还需要设置环境变量`$PETSC_ARCH`，以指定所用PETSc库的构建配置。`$PETSC_ARCH`只是安装者为一组特定编译器选项和机器类型所编译的库指定的名称。设置不同的`$PETSC_ARCH`值，即可轻松切换不同的库构建，例如调试版和优化版。若要判断是否需要设置`$PETSC_ARCH`，请查看`$PETSC_DIR`所指向的目录；其中以`arch`开头的子目录名可作为`$PETSC_ARCH`的候选值。

参见{any}`handson`，即可开始运行PETSc代码。

所有PETSc程序都使用MPI（消息传递接口）标准进行消息传递{cite}`mpi-final`。因此，运行PETSc程序前，用户需要了解如何在所选计算机系统上启动MPI作业。例如，使用[MPICH](https://www.mpich.org/)或许多其他MPI实现时，可以用以下命令启动一个使用八个处理器的程序：

```console
$ mpiexec -n 8 ./petsc_program_name petsc_options
```

使用构建 PETSc 时所用 MPI 安装中的 `mpiexec`。对于通过 `--download-mpich` 或 `--download-openmpi` 进行的原地构建，`mpiexec` 通常位于 `$PETSC_DIR/$PETSC_ARCH/bin/mpiexec`。在受管系统上，请使用系统管理员推荐的启动器。

所有 PETSc 程序都支持某些通用选项。下面列出几个特别有用的选项；使用选项 `-help` 运行任意 PETSc 程序，即可查看完整列表。

- `-log_view` - 汇总程序的性能（参见 {any}`ch_profiling`）
- `-fp_trap` - 遇到浮点异常时停止，例如除以零
- `-malloc_dump` - 启用内存跟踪；在程序结束时列出尚未释放的内存，参见 {any}`detecting_memory_problems`
- `-malloc_debug` - 启用内存调试（PETSc 的调试版本默认启用此功能），参见 {any}`detecting_memory_problems`
- `-start_in_debugger [(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 在调试器中启动所有进程或其中一部分。有关调试 PETSc 程序的更多信息，请参见 {any}`sec_debugging`。
- `-on_error_attach_debugger` `[(noxterm)],[(gdb|lldb|...)]`
  `[-display name]` - 仅在发生错误时启动调试器
- `-info` - 在程序运行时打印大量有关其执行情况的信息
- `-version` - 显示正在使用的 PETSc 版本

(sec_writing)=

## 编写 PETSc 程序

大多数 PETSc 程序都会调用：

```
PetscInitialize(int *argc,char ***argv,char *file,char *help);
```

该函数用于初始化 PETSc 和 MPI。参数 `argc` 和 `argv` 是 C 和 C++ 程序中常见的命令行参数。参数 `file` 是可选的，用于指定 PETSc 选项文件的替代文件名；默认文件名为 `.petscrc`，文件位于用户主目录中。有关此文件以及可用于在运行时定制程序的 PETSc 选项数据库的详细信息，请参见 {any}`sec_options`。最后一个参数 `help` 是可选字符串；如果程序使用 `-help` 选项运行，就会打印该字符串。在 Fortran 中，初始化命令的形式为

```fortran
call PetscInitialize(character(*) file,integer ierr)
```

其中文件名参数是可选的。

如果 MPI 尚未初始化，`PetscInitialize()` 会自动调用 `MPI_Init()`。在某些情况下，需要直接初始化 MPI，或由其他库初始化 MPI。此时，用户可以先调用 `MPI_Init()`（也可以由其他库完成初始化），再调用 `PetscInitialize()`。默认情况下，`PetscInitialize()` 会将 PETSc 的“world”通信器 `PETSC_COMM_WORLD` 设置为 `MPI_COMM_WORLD`。

对于不熟悉 MPI 的读者，*通信器*（communicator）表示一组共同参与计算或通信的进程，其类型为 `MPI_Comm`。大多数情况下，用户可以用 `PETSC_COMM_WORLD` 表示本次运行中的所有进程，用 `PETSC_COMM_SELF` 表示单个进程。

MPI 提供了创建新通信器的例程，可将处理器子集组成一个通信器，不过大多数用户很少需要使用这些例程。Lusk、Gropp 和 Skjellum 所著的 *Using MPI* {cite}`using-mpi` 对 MPI 的相关概念作了很好的介绍。另请参见 [MPI 主页](https://www.mcs.anl.gov/research/projects/mpi/)。PETSc 用户通常不必直接使用 MPI 编写大量消息传递代码，但需要熟悉消息传递和分布式内存计算的基本概念。

所有 PETSc 程序都应在最后（或接近最后）调用 `PetscFinalize()`。该例程负责处理程序结束时需要完成的工作；如果 MPI 是由 `PetscInitialize()` 启动的，它还会调用 `MPI_Finalize()`。如果 MPI 是在 PETSc 之外启动的（由用户或其他软件包启动），则用户负责调用 `MPI_Finalize()`。

### 错误检查

大多数 PETSc 函数都会返回 `PetscErrorCode`，这是一个整数，用于指示调用是否出错。若检测到错误，返回值为非零；否则为零。对于 C/C++ 接口，错误码是函数的返回值；对于 Fortran 接口，每个 PETSc 例程都以一个整数错误码变量作为最后一个参数。

应始终检查这些例程的错误码，例如：C/C++ 中可写为：

```c
PetscCall(PetscFunction(Args));
```

Fortran 中可写为：

```fortran
! within the main program
PetscCallA(PetscFunction(Args,ierr))
```

```fortran
! within any subroutine
PetscCall(PetscFunction(Args,ierr))
```

这些宏会检查返回的错误代码；如果代码非零，就会调用 PETSc 错误处理程序，并携带该错误代码从当前函数返回。所有 PETSc 调用都应使用上述宏，以便获得完整的错误回溯。有关 PETSc 错误处理的详细信息，请参见 {any}`sec_error2`。

(sec_simple)=

## PETSc 简单示例

为了帮助用户快速上手 PETSc，我们先介绍一个单处理器示例：使用有限差分法求解一维拉普拉斯问题。这段顺序执行的代码演示了如何使用 `KSP` 求解线性方程组。`KSP` 是 PETSc 提供的接口，可用于预条件器、Krylov 子空间方法和直接线性求解器。代码之后，我们将重点介绍此示例中的几个重要部分。

:::{admonition} 代码清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex1.c.html">KSP 教程：src/ksp/ksp/tutorials/ex1.c</a>
:name: ksp-ex1

```{literalinclude} /../src/ksp/ksp/tutorials/ex1.c
:end-before: /*TEST
```
:::

### 头文件

在 C/C++ 程序中，应使用如下语句包含 PETSc 头文件：

```
#include <petscksp.h>
```

其中，<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscksp.h.html">petscksp.h</a> 是线性求解器库的头文件。每个 PETSc 程序都必须包含一个与程序所需最高层 PETSc 对象相对应的头文件；许多较低层对象所需的头文件会由较高层头文件自动包含。例如，<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscksp.h.html">petscksp.h</a> 会包含矩阵头文件 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscmat.h.html">petscmat.h</a>、向量头文件 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscvec.h.html">petscvec.h</a>，以及 PETSc 基础设施头文件 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscsys.h.html">petscsys.h</a>。PETSc 头文件位于 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/index.html">\$PETSC_DIR/include</a> 目录。有关 Fortran 程序中的 PETSc 头文件，请参见 {any}`sec_fortran_includes`。

(the_options_database)=

### 选项数据库

如 {any}`sec_simple` 所示，用户可以在运行时通过选项数据库输入控制参数。在本例中，命令 `PetscOptionsGetInt(NULL,NULL,"-n",&n,NULL);` 会检查用户是否在命令行中指定了选项 `-n`，以设置问题维度 `n`。如果指定了该选项，就相应地设置变量 `n`；否则，`n` 保持原值。使用选项数据库需要包含 `petscsys.h`。选项数据库的完整说明见 {any}`sec_options`。

(sec_vecintro)=

### 向量

使用以下命令创建全局维度为 `M` 的并行或串行向量 `x`：

```
VecCreate(MPI_Comm comm,Vec *x);
VecSetSizes(Vec x, PetscInt m, PetscInt M);
```

其中，`comm` 表示 MPI 通信器；`m` 是可选的局部大小，可以设为 `PETSC_DECIDE`。可以通过调用 `VecSetType()` 或 `VecSetFromOptions()` 来设置向量的存储类型。使用以下命令可以创建与现有向量类型相同的新向量：

```
VecDuplicate(Vec old,Vec *new);
```

以下命令分别用于

```
VecSet(Vec x,PetscScalar value);
VecSetValues(Vec x,PetscInt n,PetscInt *indices,PetscScalar *values,INSERT_VALUES);
```

将向量的所有分量设为同一个标量值，以及为指定分量赋予相应的值。有关 PETSc 向量的更多信息，包括基本操作、散射与聚集、索引集和分布式数组，见第 {any}`ch_vectors` 章。

注意，本例使用了 PETSc 变量类型 `PetscScalar`。在未针对复数配置的 PETSc 版本中，`PetscScalar` 在 C/C++ 中定义为 `double`，在 Fortran 中则对应 `double precision`。使用 `PetscScalar` 数据类型，可以让同一份代码也适用于针对复数配置的 PETSc 库。{any}`sec_complex` 介绍了如何在 PETSc 程序中使用复数。

(sec_matintro)=

### 矩阵

PETSc 矩阵和向量的用法类似。用户可以使用以下例程创建一个新的并行或串行矩阵 `A`，其全局行数为 `M`，全局列数为 `N`：

```
MatCreate(MPI_Comm comm,Mat *A);
MatSetSizes(Mat A,PETSC_DECIDE,PETSC_DECIDE,PetscInt M,PetscInt N);
```

其中，矩阵格式可以在运行时通过选项数据库指定。用户也可以分别用 `m` 和 `n` 指定每个进程拥有的局部行数和列数。

```
MatSetSizes(Mat A,PetscInt m,PetscInt n,PETSC_DETERMINE,PETSC_DETERMINE);
```

通常，接下来会设置矩阵类型，例如：

```
MatSetType(A,MATAIJ);
```

这样，矩阵 `A` 就会以压缩稀疏行格式存储矩阵元素。所有矩阵类型的列表见 `MatType`。随后可以使用以下命令设置矩阵元素的值：

```
MatSetValues(Mat A,PetscInt m,PetscInt *im,PetscInt n,PetscInt *in,PetscScalar *values,INSERT_VALUES);
```

将所有元素插入矩阵后，必须使用以下命令对矩阵进行组装：

```
MatAssemblyBegin(A,MAT_FINAL_ASSEMBLY);
MatAssemblyEnd(A,MAT_FINAL_ASSEMBLY);
```

{any}`ch_matrices` 详细介绍了各种矩阵格式以及一些用于基本矩阵操作的例程。

### 线性求解器

创建好定义线性方程组 `Ax` $=$ `b` 的矩阵和向量后，用户可以使用 `KSP` 求解该方程组，命令序列如下：

```
KSPCreate(MPI_Comm comm,KSP *ksp);
KSPSetOperators(KSP ksp,Mat Amat,Mat Pmat);
KSPSetFromOptions(KSP ksp);
KSPSolve(KSP ksp,Vec b,Vec x);
KSPDestroy(KSP ksp);
```

用户首先创建 `KSP` 上下文，并设置系统对应的算子：`Amat` 是定义线性方程组的矩阵，`Pmat` 是用于构造预条件器的矩阵。随后，用户设置求解选项、求解线性方程组，最后销毁 `KSP` 上下文。调用 `KSPSetFromOptions()` 后，用户可以在运行时通过选项数据库定制线性求解方法，相关内容见 {any}`sec_options`。通过该数据库，用户不仅可以选择迭代方法和预条件器，还可以指定收敛容差、设置各种监控例程等（例如参见 {any}`sec_profiling_programs`）。

{any}`ch_ksp` 详细介绍了 `KSP` 包，包括用于预条件器的 `PC` 包和用于 Krylov 子空间方法的 `KSP` 包。

### 非线性求解器

PETSc 提供了用于处理非线性问题的接口 `SNES`，非线性求解器的详细介绍见 {any}`ch_snes`。我们强烈建议大多数 PETSc 用户直接使用 `SNES`，而不是只用 PETSc 求解线性问题、再自行编写非线性求解器。同样，用户也应使用 `TS`，而不是自行编写时间积分器。

(sec_error2)=

### 错误检查

如上所述，PETSc 函数会返回一个整数类型的 `PetscErrorCode`，用于指示调用过程中是否发生错误。下面展示一个示例 PETSc 程序在检测到错误时生成的回溯信息。错误发生在文件 `$PETSC_DIR/src/mat/impls/aij/seq/aij.c` 的第 3618 行，原因是尝试分配过大的数组。该例程由程序 `ex3.c` 第 66 行调用。有关使用 PETSc Fortran 接口时的错误检查，请参见 {any}`sec_fortran_errors`。此示例中的路径、主机名和用户名均为占位内容；行号则取决于源代码版本。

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

运行 PETSc 库的调试版本 [^debug-footnote] 时，库会检查内存是否遭到破坏（例如写入数组边界之外）。可以在代码的任何位置调用宏 `CHKMEMQ`，检查当前内存状态是否正常。在代码中多处插入此宏，通常就能较容易地定位发生内存损坏的代码片段。也可以使用 Valgrind 查找内存错误；参见 [FAQ](https://petsc.org/release/faq/)。

为确保完整的错误处理，调用 MPI 函数时应使用 `PetscCallMPI(MPI_Function(Args))`。在 Fortran 子例程中，应使用 `PetscCallMPI(MPI_Function(Args, ierr))`；在 Fortran 主程序中，应使用
`PetscCallMPIA(MPI_Function(Args, ierr))`。

PETSc 中有少量仅供 C/C++ 使用的宏不会显式返回错误码。它们的用法如下：

```c
XXXBegin(Args);
other code
XXXEnd();
```

这类宏包括 `PetscOptionsBegin()`、`PetscOptionsEnd()`、`PetscObjectOptionsBegin()`、
`PetscOptionsHeadBegin()`、`PetscOptionsHeadEnd()`、`PetscDrawCollectiveBegin()`、`PetscDrawCollectiveEnd()`、
`MatPreallocateEnd()` 和 `MatPreallocateBegin()`。这些宏无需检查错误码。
还有一类采用 `Begin()` 和 `End()` 调用模式的函数，例如 `MatAssemblyBegin()` 和 `MatAssemblyEnd()`；它们会返回错误码，因此应检查返回值。

PETSc 中还有一组仅供 C/C++ 使用的宏：它们返回对象；如果检测到错误，则返回 `NULL`。这类宏包括
`PETSC_VIEWER_STDOUT_WORLD`、`PETSC_VIEWER_DRAW_WORLD`、`PETSC_VIEWER_STDOUT_(MPI_Comm)` 和 `PETSC_VIEWER_DRAW_(MPI_Comm)`。

最后，`PetscObjectComm((PetscObject)x)` 返回与对象 `x` 关联的通信器；如果检测到错误，则返回 `MPI_COMM_NULL`。

(sec_parallel)=

# 并行与 GPU 编程

如今，数值计算中的并行性体现在多个层次：

- 低层次：单指令多数据（SIMD）并行，或 GPU 上与之大致相当的并行；
- 中层次：共享内存上的多指令多数据并行（线程并行）；
- 高层次：分布式内存并行。

传统 CPU 可通过 Intel AVX 类指令（{any}`sec_cpu_simd`）和 Unix 线程支持较低的两个并行层次；线程通常由 OpenMP pragma 管理（{any}`sec_cpu_openmp`），也可以使用多个进程。GPU 则通过内核函数（{any}`sec_gpu_kernels`）和流（{any}`sec_gpu_streams`）支持较低的两个层次。
分布式内存并行性则通过组合多个 CPU 和/或 GPU，并使用 MPI 通信来实现（{any}`sec_mpi`）。

此外，计算（浮点运算）与数据移动之间也存在并发：数据移动包括在内存、缓存和寄存器之间传输数据，以及通过 MPI 在不同内存节点之间传输数据。

PETSc 支持上述所有并行层次，但对基于 MPI 的分布式内存并行支持最为完善。

(sec_mpi)=

## MPI 并行

PETSc 使用消息传递模型进行并行编程，并通过 MPI 实现所有处理器间通信，因此用户可以根据需要在应用程序中调用 MPI 例程。不过，默认情况下，PETSc 将内部消息传递的许多细节封装在向量、矩阵和求解器等并行对象中，用户无需直接处理这些细节。此外，PETSc 还提供向量散布和收集等工具，帮助管理并行数据。

创建 PETSc 对象（如向量、矩阵或求解器）时，用户必须指定一个通信器，以确定该对象分布在哪些处理器上。例如，如上所述，创建矩阵、向量和线性求解器的命令包括：

```
MatCreate(MPI_Comm comm,Mat *A);
VecCreate(MPI_Comm comm,Vec *x);
KSPCreate(MPI_Comm comm,KSP *ksp);
```

创建例程需要由通信器中的所有进程集体调用，因此通信器中的所有处理器*都必须*调用该例程。此外，若一系列例程需要集体调用，则每个进程都*必须*按相同顺序调用它们。

下面的示例演示如何并行求解线性方程组。代码对应于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex2.c.html">KSP 教程 ex2</a>，用于处理通过有限差分离散的二维拉普拉斯算子，并再次使用 KSP 求解线性方程组。该代码完成的任务与 {any}`sec_simple` 中的串行版本相同。请注意，在单处理器和多处理器示例中，用于启动程序、创建向量和矩阵以及求解线性方程组的用户接口*完全*相同。本例与 {any}`sec_simple` 的主要区别在于：并行情况下，每个处理器只构造矩阵和向量的局部部分。

:::{admonition} 清单：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex2.c.html">KSP 教程 src/ksp/ksp/tutorials/ex2.c</a>
:name: ksp-ex2

```{literalinclude} /../src/ksp/ksp/tutorials/ex2.c
:end-before: /*TEST
```
:::

(sec_cpu_simd)=

## CPU SIMD 并行性

SIMD 并行最常见于 Intel 高级向量扩展（AVX）指令系列（参见 [Wikipedia](https://en.wikipedia.org/wiki/Advanced_Vector_Extensions)）。优化编译器可能会自动生成 SIMD 指令，PETSc 使用的底层库（如 BLAS）也可能使用 SIMD（参见 [BLIS](https://github.com/flame/blis)）；PETSc 的 C/C++ 代码中则较少直接使用，例如 [MatMult_SeqSELL](https://petsc.org/main/src/mat/impls/sell/seq/sell.c.html#MatMult_SeqSELL)。

(sec_cpu_openmp)=

## CPU OpenMP 并行性

**计算节点** 是高性能计算（HPC）系统的基本构成单元。计算节点有时也称为共享内存节点，由一个或多个物理 CPU 组成，包含多个可访问同一内存的核心。在计算节点内，除非受到限制，操作系统可以在不同核心之间自由迁移线程（独立的指令流）和进程。并行 HPC 系统由通过网络连接的多个计算节点组成。在传统集群中，线程和进程不能在不同计算节点之间迁移。

OpenMP 并行是在计算节点内实现的线程并行。多个线程处理数据，并对所有线程共享（可访问）的内存中的不同部分执行计算。OpenMP 模型通过在代码中插入 pragma，标明一组指令（通常是循环体）可以并行执行。这也称为并行性的 fork-join 模型：大部分代码仍按串行方式运行，只有“并行区域”中计算开销较大的部分并行执行。因此，借助 OpenMP，可以相对容易地为传统串行代码增加并行性，使其在共享内存环境中运行。

POSIX 线程（pthreads）是可从 C/C++ 调用的线程库，提供创建、汇合和销毁线程，以及管理线程间通信与同步的例程。数值库和应用程序很少直接使用 pthreads；有时，OpenMP 会基于 pthreads 实现。

在 MPI 程序中使用 OpenMP 并行时，不得**超额订阅**硬件资源。例如，如果 MPI 已经为每个硬件核心分配了一个 MPI 进程（rank），那么再让每个 MPI 进程使用四个 OpenMP 线程，会迫使每个核心上的线程轮流运行，从而降低程序性能。

如果应用程序使用了 BLAS/LAPACK、SuperLU_DIST、MUMPS、MKL 或 SuiteSparse 等外部软件包，可以通过配置选项 `--with-openmp` 构建 PETSc 及这些软件包，以启用 OpenMP。可以使用 PETSc 命令行选项 `-omp_num_threads num` 或环境变量 `OMP_NUM_THREADS` 设置应用程序的 OpenMP 线程数。运行 PETSc 程序时指定 `-omp_view`，可以查看实际使用的线程数。对于特定硬件，默认线程数通常过多，因此建议始终根据实际情况进行设置。

用户也可以在自己的代码中加入 OpenMP 指令。不过，标准版 PETSc 并非线程安全，因此通常不应在并行区域内调用 PETSc 例程。

PETSc 提供一个支持 OpenMP 线程安全的子集，可通过`--with-threadsafety`启用（通常与`--with-openmp`或
`--download-concurrencykit`搭配使用）。<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex61f.F90.html">KSP教程ex61f</a>演示了
如何将其与OpenMP配合使用。在这种模式下，每个OpenMP线程都可以管理自己的
（串行）PETSc对象，但只能访问自己管理的对象。
当需要在多核系统上以“令人尴尬的并行”方式集成许多小型系统（或ODE组）时，这种模式很有用。

配置时使用`--with-openmp-kernels`，可使PETSc的部分数值内核通过OpenMP指令编译，从而利用多核。在每个计算节点上，MPI进程数与每个MPI进程的OpenMP线程数之积不得超过核心数；否则会发生**超额订阅**，显著拖慢程序。

PETSc中基于MPI的线性求解器也可以从串行或非MPI的OpenMP程序中调用，参见{any}`sec_pcmpi`。

:::{seealso}
Edward A. Lee，[线程的问题](https://digitalassets.lib.berkeley.edu/techreports/ucb/text/EECS-2006-1.pdf)，技术报告 UCB/EECS-2006-1，2006年1月10日。[[DOI]](https://doi.org/10.1109/MC.2006.180)
:::

(sec_gpu_kernels)=

## GPU内核并行

GPU内核并行可同时执行大量操作，例如对不同的向量元素应用相同的计算。PETSc支持以下几种实现：

- NVIDIA GPU：CUDA，对应`VECCUDA`和`MATAIJCUSPARSE`。
- AMD GPU：HIP，对应`VECHIP`和`MATAIJHIPSPARSE`。
- NVIDIA、AMD和Intel GPU：Kokkos分别通过CUDA、HIP和SYCL提供支持，对应`VECKOKKOS`和`MATAIJKOKKOS`。

为所选后端配置PETSc时，分别使用`--with-cuda`、`--with-hip`或`--with-sycl`。若要使用Kokkos，还需指定`--download-kokkos --download-kokkos-kernels`。详情参见{any}`doc_config_accel_kokkos`。

GPU向量和矩阵也支持CPU访问。PETSc会按需在主机端和设备端存储之间传输数据，但频繁传输可能会成为主要耗时。应尽可能让连续的计算都在GPU上进行。

(sec_gpu_streams)=

## GPU 流并行

流会按提交顺序执行工作。不同流上的独立工作可能并行执行，但对共享数据的访问需要显式同步。PETSc使用`PetscDeviceContext`表示流及其关联的库句柄。有关其用法、同步机制以及当前主机端访问的限制，请参见{any}`ch_device`。

```{raw} latex
\newpage
```

# 编译和运行程序

以下命令用于编译并运行一个PETSc教程。`make`打印的编译器和链接器命令取决于PETSc的配置。这里使用构建PETSc时所用MPI安装中的`mpiexec`。有关编译PETSc程序的说明，请参见{any}`sec_writing_application_codes`。如果在链接PETSc程序时遇到困难，请参阅[常见问题](https://petsc.org/release/faq/)。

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

使用选项
`-log_view`可打印性能摘要，其中包括耗时、浮点运算速率和消息传递活动。{any}`ch_profiling`详细介绍了性能分析，并说明如何解读以下输出。本例在单个处理器上使用GMRES和ILU求解线性方程组。由于求解的系统非常小，本例的浮点运算速率较低。这里仅以此例展示如何轻松获取性能信息。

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

内存用量以字节为单位：

对象类型          创建次数   销毁次数     内存用量  后代对象内存用量
仅报告进程 0 的信息。

--- 事件阶段 0：主阶段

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

PETSc 各处的示例展示了软件的用法，也可作为开发自定义应用程序的模板。我们建议 PETSc 新用户查看目录
`$PETSC_DIR/src/<library>/tutorials` 中的程序。`<library>` 表示 PETSc 的任一库（见下一节），例如
`SNES`、`KSP`、`TS` 或 `Tao`。手册页 <https://petsc.org/release/documentation/> 按例程名称和概念组织，并提供指向教程示例的链接。

开发使用 PETSc 的应用程序时，我们建议按以下步骤进行：

- {ref}`下载 <doc_download>` 并 {ref}`安装 <doc_install>` PETSc。

- 开发全新的应用程序

  > 1. 为源代码创建一个目录，例如 `mkdir $HOME/application`
  >
  > 2. 切换到该目录，例如 `cd $HOME/application`
  >
  > 3. 将与所关注问题对应目录中的示例复制到该目录，例如：
  >    `cp $PETSC_DIR/src/snes/tutorials/ex19.c app.c`
  >
  > 4. 选择应用程序的构建方式。无论采用哪种方式，都必须设置环境变量 `PETSC_DIR`（如果配置 PETSc 时未使用 `--prefix=directoryname` 选项，还必须设置 `PETSC_ARCH`）。
  >
  >    - make（推荐）。该方式使用 [pkg-config](https://en.wikipedia.org/wiki/Pkg-config)。将 \$PETSC_DIR/share/petsc/Makefile.user 或 \$PETSC_DIR/share/petsc/Makefile.basic.user 复制到你的目录中，例如：`cp $PETSC_DIR/share/petsc/Makefile.user makefile`
  >
  >      阅读此 makefile 中的注释。
  >
  >      Makefile.user 使用 [pkg-config](https://en.wikipedia.org/wiki/Pkg-config)，是推荐的构建方式。
  >
  >      使用 `make app` 编译程序。
  >
  >    - CMake。将 \$PETSC_DIR/share/petsc/CMakeLists.txt 复制到你的目录中，例如：`cp $PETSC_DIR/share/petsc/CMakeLists.txt CMakeLists.txt`
  >
  >      编辑 CMakeLists.txt，阅读其中的使用说明，并将应用程序名称从 ex1 改为你的可执行文件名称。
  >
  > 5. 运行程序，例如：
  >    `./app`
  >
  > 6. 开始修改程序，开发自己的应用程序。

- 将 PETSc 集成到现有应用程序

  > 1. 先准备一份可以正常构建和运行的代码，以确认应用程序本身工作正常。
  >
  > 2. 调整构建流程。使用以下任一方法时，都必须设置环境变量 `PETSC_DIR`；如果配置 PETSc 时未使用 `--prefix=directoryname` 选项，还必须设置 `PETSC_ARCH`。
  >
  >    - 使用 make。修改应用程序的 makefile，加入相应的 PETSc 头文件搜索目录和库。
  >
  >      - 推荐方法。查看 \$PETSC_DIR/share/petsc/Makefile.user 中的注释，并将其中适用的部分移入你的 makefile。
  >
  >      - 精简方法。在 makefile 末尾添加以下行：
  >
  >        ```console
  >        include ${PETSC_DIR}/lib/petsc/conf/variables
  >        ```
  >
  >        这样会定义一组可在 makefile 中使用的 PETSc 专用 make 变量。变量用法详见 \$PETSC_DIR/share/petsc/Makefile.basic.user 中的注释。
  >
  >      - 简单方法，但会由 PETSc 接管构建流程。在 makefile 末尾添加以下行：
  >
  >        ```console
  >        include ${PETSC_DIR}/lib/petsc/conf/variables
  >        include ${PETSC_DIR}/lib/petsc/conf/rules
  >        ```
  >
  >        用法详见 \$PETSC_DIR/share/petsc/Makefile.basic.user 中的注释。由于构建流程现在由 PETSc 的规则控制，你可能需要精简 makefile，并删除其中不少内容。
  >
  >      - 不推荐的方法：每换一种配置或计算系统，都必须修改 makefile。由于所需信息会直接写入 makefile，构建应用程序时无需设置环境变量 `PETSC_DIR`。在 PETSc 根目录下运行以下命令，获取 makefile 所需的信息：
  >
  >        ```console
  >        $ make getlinklibs getincludedirs getcflags getcxxflags getfortranflags getccompiler getfortrancompiler getcxxcompiler
  >        ```
  >
  >        输出中列出的所有库都必须链接到可执行文件中；头文件搜索目录和编译标志也必须传递给相应的编译器。通常，可在 makefile 中设置 `LDFLAGS=<list of library flags and libraries>`、`CFLAGS=<list of -I and other flags>`、`FFLAGS=<list of -I and other flags>` 等变量来完成。
  >
  >    - 使用 CMake。参考 \$PETSC_DIR/share/petsc/CMakeLists.txt 中的代码和注释，修改应用程序的 CMakeLists.txt。
  >
  > 3. 重新构建应用程序，并确认它仍能正常运行。
  >
  > 4. 在代码开头附近添加 `PetscInitialize()`，在末尾附近添加 `PetscFinalize()`，并加入相应的头文件包含指令（Fortran 中则使用相应的 `use` 语句）。
  >
  > 5. 重新构建应用程序，并确认它仍能正常运行。
  >
  > 6. 逐步在代码中使用 PETSc 功能；每次修改后，都要确认代码仍能正常构建和运行。

(sec_oo)=

# PETSc 的面向对象设计

PETSc 的 API 虽然庞大，但其概念相当简单。基本数据对象有三类抽象类：索引集（`IS`）、向量（`Vec`）和矩阵（`Mat`）。此外，还有许多抽象算法对象（类），例如预条件器（`PC`）和 Krylov 求解器（`KSP`）等。

用 `Object` 表示上述任意一种对象。对象按以下方式创建：

```
Object obj;
ObjectCreate(MPI_Comm, &obj);
```

对象创建后初始为空，可执行的操作很少。设置对象的“type”后，便可将该类的一种具体实现与对象关联起来。type 只是实现类的字符串名称，设置方式如下：

```
ObjectSetType(obj,"ImplementationName");
```

某些对象支持子类，即对类型进行特化。设置子类的方式如下：

```
ObjectNameSetType(obj,"ImplementationSubName");
```

例如，对于 `TS`，可以这样设置：

```
TS ts;
TSCreate(PETSC_COMM_WORLD,&ts);
TSSetType(ts,TSARKIMEX);
TSARKIMEXSetType(ts,TSARKIMEX3);
```

抽象类 `TS` 可以表示任意一种 ODE/DAE 积分方案。此例创建了一个加性 Runge-Kutta ODE/DAE IMEX 积分器：其类型名为 `TSARKIMEX`，采用三阶方案，且隐式部分具有 L 稳定性；子类型名为 `TSARKIMEX3`。

PETSc 对象支持在运行时配置，因此可以通过统一的方式，在运行时从所谓的 PETSc“选项数据库”中选择类型（类）和子类型。上述代码可以改写为：

``` 
TS obj;
TSCreate(PETSC_COMM_WORLD,&obj);
TSSetFromOptions(obj);
```

现在，可以方便地通过命令行设置对象的类型和子类型：

```console
$ ./app -ts_type arkimex -ts_arkimex_type 3
```

对象的类型（实现类）或子类也可以随时通过再次调用 `TSSetType()` 来更改。不过，若要覆盖命令行选项，必须在调用 `TSSetFromOptions()` \_之后\_ 再调用 `TSSetType()`。例如：

```
// (if set) command line options "override" TSSetType()
TSSetType(ts, TSGLLE);
TSSetFromOptions(ts);

// TSSetType() overrides command line options
TSSetFromOptions(ts);
TSSetType(ts, TSGLLE);
```

后一次调用总会覆盖前一次调用，因此第二种形式很少（如果有的话）使用，因为直接通过命令行配置更加灵活。

对象的标准方法通常采用以下形式：

```
ObjectSetXXX(obj,...);
ObjectGetXXX(obj,...);
ObjectYYY(obj,...);
```

例如：

```
TSSetRHSFunction(obj,...)
```

特定类型或子类型的对象可能还提供专属方法，形式如下：

```
ObjectNameSetXXX(obj,...);
ObjectNameGetXXX(obj,...);
ObjectNameYYY(obj,...);
```

以及：

```
ObjectNameSubNameSetXXX(obj,...);
ObjectNameSubNameGetXXX(obj,...);
ObjectNameSubNameYYY(obj,...);
```

其中，Name 和 SubName 分别表示类型名和子类型名（例如上文的 `TSARKIMEX` 和 `3`）。大多数“set”操作都有对应的选项数据库选项：名称改为小写，各部分用下划线分隔，并去掉“set”。例如，

```
KSPGMRESSetRestart(obj,30);
```

可在命令行中这样设置：

```console
$ ./app -ksp_gmres_restart 30
```

如果对象的类型与函数名所指定的类型不符，某些类型专用方法会被忽略。这些方法通常是用于设置子类型特定属性的函数。上文的 MPI 示例（{any}`sec_mpi`）就利用了这一特性：对多种不同类型的矩阵调用 `Mat*SetPreallocation()` 时，不适用的调用会被忽略。另一个例子是：

```
KSPGMRESSetRestart(obj,30);   // ignored if the type is not KSPGMRES
```

这样可以简化应用程序代码，无需编写大量 if 语句来跳过不适用的方法。例如，不必写成：

```
if (type == KSPGMRES) {     // unneeded clutter
  KSPGMRESSetRestart(obj,30);
}
```

许多“get”例程会临时开放对对象内部数据的访问。使用方式如下：

```
XXX xxx;
ObjectGetXXX(obj,&xxx);
// use xxx
ObjectRestoreXXX(obj,&xxx);
```

通过“get”例程取得的对象应通过相应的“restore”例程归还，通常应在同一函数内完成。通过“create”例程创建的对象则应通过“destroy”例程销毁。

有些“get”例程的变体对所取得的对象提供的访问权限更有限。例如，

```
const PetscScalar *x;

// specialized variant of VecGetArray()
VecGetArrayRead(vec, &x);
// one can read but not write with x[]
PetscReal y = 2*x[0];
// don't forget to restore x after you are done with it
VecRestoreArrayRead(vec, &x);
```

对象可通过以下方式显示（显示方式有很多种）：

```
ObjectView(obj,PetscViewer viewer);
ObjectViewFromOptions(obj,...);
```

其中，`PetscViewer` 是一种抽象对象，可表示标准输出、ASCII 或二进制文件、图形窗口等。使用第二种变体，用户可以将查看器和显示格式的选择，以及是否显示对象的决定，推迟到运行时。使用 `PetscViewer` 例程必须包含 `petscsys.h`。

对象通过以下方式销毁：

```
ObjectDestroy(&obj)
```

:::{figure} /images/manual/objectlife.svg
:name: fig_objectlife

PETSc 对象生命周期示例
:::

## 用户回调

在许多情况下，用户可能希望覆盖现有功能或提供自定义功能。PETSc 通过回调实现这一点：库会在适当的时候调用用户提供的函数。使用回调的一般形式如下：

```
ObjectCallbackSetter(obj, callbackfunction(), PetscCtx ctx, contextdestroy(PetscCtx ctx));
```

其中，`ObjectCallbackSetter()` 是用于设置回调的例程，例如 `SNESSetFunction()`；`callbackfunction()` 是库将调用的函数；`ctx` 是可选的上下文数据结构（数组、struct 或 PETSc 对象），供 `callbackfunction()` 使用；`contextdestroy(PetscCtx ctx)` 则是可选的销毁函数，在 `obj` 销毁时调用，用于释放 `ctx` 中的数据。借助 `contextdestroy()`，用户可以设置好数据结构后不再管理它们；即使这些数据结构在其他地方不再需要，仍可在适当时机将其释放。下面是一个较完整的回调示例：

```
TS              ts;
TSMonitorLGCtx *ctx;

TSMonitorLGCtxCreate(..., &ctx)
TSMonitorSet(ts, TSMonitorLGTimeStep, ctx, (PetscCtxDestroyFn *)TSMonitorLGCtxDestroy);
TSSolve(ts);
```

有时，设置回调的例程还会接受额外的数据对象，供相应的 PETSc 对象使用；这些对象并非回调函数的上下文数据。例如：

```
SNES obj;
Vec  r;
PetscCtx ctx;

SNESSetFunction(snes, r, UserApplyFunction(SNES, Vec, Vec, PetscCtx ctx), ctx);
```

`r` 是用户提供的可选向量，`SNES` 会将其用作工作空间。请注意，此回调机制不会在销毁 `SNES` 对象时自动销毁 `ctx`；用户必须自行确保在适当的时候释放它。PETSc 在不同位置接受回调函数的方式并不统一。

请参见 {any}`fig_taocallbacks`，了解 `Tao` 回调的示意图。

(sec_directory)=

# 目录结构

本引言最后概述 PETSc 软件的组织结构。PETSc 根目录包含以下目录：

- `doc` - 用于构建网站和文档的源代码及 Python 脚本

- `lib/petsc/conf` - PETSc 基础配置文件，定义 PETSc 使用的标准
  make 变量和规则

- `include` - PETSc 中供用户使用的所有头文件。

- `include/petsc/finclude` - PETSc Fortran 包含文件。

- `include/petsc/private` - PETSc 的私有头文件，应用程序员通常
  *无需*使用。

- `share` - 少量测试矩阵和其他数据文件

- `src` - PETSc 所有库的源代码，目前
  包括

  - `vec` - 向量，

    - `is` - 索引集，

  - `mat` - 矩阵，

  - `ksp` - 线性方程组求解器，

    - `ksp` - Krylov 子空间方法，
    - `pc` - 预条件器，

  - `snes` - 非线性求解器

  - `ts` - ODE/DAE 求解器和时间积分，

  - `tao` - 优化器，

  - `ml` - 机器学习

    - `regressor` - 回归求解器
    - `da` - 集合数据同化

  - `dm` - 管理网格与求解器、向量和
    矩阵之间的数据，

  - `sys` - 通用系统例程，

    - `logging` - PETSc 日志记录和性能分析例程，

    - `classes` - 底层类

      - `draw` - 简单绘图，
      - `viewer` - 用于打印和可视化 PETSc
        对象的工具，
      - `bag` - 用于将存储在 C 结构体中的用户数据
        保存到磁盘并从磁盘加载的机制。
      - `random` - 随机数生成器。

每个 PETSc 源代码库目录下都有以下子目录：

- `tutorials` - 用于帮助用户学习 PETSc 的程序，
  也可作为应用程序的模板。
- `tests` - 用于全面测试 PETSc 的程序，
  通常不供用户查阅。
- `interface` - 提供对象的抽象基类。
  此处的代码不涉及具体实现，也不操作底层数值数据。
- `impls` - 针对特定数据结构或算法的一个或多个类实现的源代码。
- `utils` - 实用例程。此处的源代码可能了解具体实现，但理想情况下不依赖其他组件的实现。

```{rubric} 脚注
```

[^debug-footnote]: 配置 PETSc 时使用 `--with-debugging` 启用调试功能。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
