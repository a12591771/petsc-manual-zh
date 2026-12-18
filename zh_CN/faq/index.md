(doc_faq)=

# FAQ

```{contents} Table Of Contents
:backlinks: top
:local: true
```

______________________________________________________________________

## 通用

### 如何订阅 PETSc 邮件列表？

参见邮件列表 {ref}`documentation <doc_mail>`

### 有哪些有用的数值计算书籍？

[Bueler，《面向偏微分方程的PETSc：C和Python数值解》](https://my.siam.org/Store/Product/viewproduct/?ProductId=32850137)

[Oliveira 和 Stewart，Writing Scientific Software: A Guide to Good Style](https://www.cambridge.org/core/books/writing-scientific-software/23206704175AF868E43FE3FB399C2F53)

(doc_faq_general_parallel)=

### 使用 PETSc 需要什么样的并行计算机或集群？或者为什么我的加速效果很小？

:::{important}
PETSc 可用于任何支持 MPI 的并行系统，但要获得尚可的性能，需要：

- 快速、**低延迟**的互连；任何以太网（即使是 10 GigE）都无法提供所需的性能。
- 较高的每核**内存**性能。每个核心需要拥有至少 2 GB/s 或更高的**独立**内存带宽。大多数现代计算机的瓶颈并不是计算速度，而是通常受限于获取数据的速度。
:::

要获得良好性能，了解你的机器很重要！也就是说，要知道有多少个计算节点（通常是有多少块主板）、每个节点有多少个内存插槽、每个内存插槽有多少个核心，以及每个插槽的内存带宽是多少。

如果你不知道这些信息，并且可以使用 mpiexec 运行 MPI 程序（也就是说，你没有批处理系统），请从 `$PETSC_DIR` 运行以下命令：

```console
$ make streams [NPMAX=maximum_number_of_mpi_processes_you_plan_to_use]
```

这将给出不同数量 MPI 进程下的带宽摘要以及可能的加速比。详细讨论请参见 {any}`ch_streams`。

如果你有批处理系统：

```console
$ cd $PETSC_DIR/src/benchmarks/streams
$ make MPIVersion
submit MPIVersion to the batch system a number of times with 1, 2, 3, etc. MPI processes
collecting all of the output from the runs into the single file scaling.log. Copy
scaling.log into the src/benchmarks/streams directory.
$ ./process.py createfile ; process.py
```

即使你有足够的内存带宽，如果操作系统在核心之间切换进程，性能也可能下降。智能地将进程绑定到核心/插槽（这只是指将进程锁定到特定核心或内存插槽）可能会有所帮助。例如，可以考虑使用少于核心数的进程，并将进程绑定到不同的插槽，使每个进程使用不同的内存总线：

- [使用 Hydra 进程管理器进行 MPICH2 绑定](https://github.com/pmodels/mpich/blob/main/doc/wiki/how_to/Using_the_Hydra_Process_Manager.md#process-core-binding]

  ```console
  $ mpiexec.hydra -n 4 --binding cpu:sockets
  ```

- [Open MPI 绑定](https://www.open-mpi.org/faq/?category=tuning#using-paffinity)

  ```console
  $ mpiexec -n 4 --map-by socket --bind-to socket --report-bindings
  ```

- `taskset`，属于 [util-linux](https://github.com/karelzak/util-linux) 软件包的一部分

  有关详细信息，请检查 `man taskset`。确保为**你的**程序设置亲和性，**而不是**为 `mpiexec` 程序设置。

- `numactl`

  除了任务亲和性之外，该工具还允许更改默认的内存亲和策略。在 Linux 上，默认策略是：当内存发生缺页时，尝试在服务于线程所运行核心的同一内存总线上查找内存
  （而不是在调用 `malloc()` 时）。如果本地内存不可用，则会在其他地方找到内存，可能导致严重的内存不均衡。

  选项 `--localalloc` 会在本地 NUMA 节点上分配内存，类似于 `libnuma` 库中的 `numa_alloc_local()` 函数。选项 `--cpunodebind=nodes` 会将进程绑定到指定的 NUMA 节点（请注意，NUMA 节点的范围可能大于或小于一个 CPU（插槽）；一个 NUMA 节点通常包含多个核心）。

  选项 `--physcpubind=cpus` 将进程绑定到给定的处理器核心（根据 `/proc/cpuinfo` 编号，因此如果启用了超线程，则包括逻辑核心）。

  使用 Open MPI 时，你可以利用机器上的 NUMA 层次结构和核心编号知识，根据环境变量 `OMPI_COMM_WORLD_LOCAL_RANK` 计算出正确的 NUMA 节点或处理器编号。在大多数情况下，让 mpiexec 或资源管理器设置亲和性更容易。

### PETSc 在什么许可证下发布？

参见许可 {ref}`documentation <doc_license>`

### 为什么 PETSc 用 C 编写，而不是 Fortran 或 C++？

当这个决定在 20 世纪 90 年代初做出时，C 使我们能够以 Fortran 根本不允许的方式构建用于存储稀疏矩阵、求解器信息等的数据结构。ANSI C 是一个所有现代 C 编译器都支持的完整标准。该语言在所有机器上完全相同。C++ 仍在演进，不同机器上的编译器也不完全相同。使用 C 函数指针来提供数据封装和多态性，使我们能够获得 C++ 的许多优势，而无需使用如此庞大且更复杂的语言。用 C++ 编写 PETSc 本来是很自然且合理的；但我们选择改用 C。

### PETSc 的所有错误检查和日志记录会降低 PETSc 的效率吗？

不会

(doc_faq_maintenance_strats)=

### 这样一小群人如何设法编写和维护像 PETSc 这样庞大而奇妙的软件包？

1. **我们工作效率非常高**。

   - 我们使用强大的编辑器和编程环境。
   - 我们的手册页由代码中的格式化注释自动生成，从而减轻了创建和维护手册页的需要。
   - 我们对整个 PETSc 库在许多不同机器架构上进行持续集成测试。这个过程**显著地**防止（没有任何缺陷捕获过程是完美的）因新增内容而无意引入缺陷。每个新功能**必须**通过我们包含数千项测试的测试套件以及正式代码审查，之后才能被纳入。

2. **我们在设计中非常谨慎（并且不断修订我们的设计）**

   - PETSc 作为一个软件包，应当易于使用、编写和维护。我们的座右铭是：像所有人都在使用它一样编写代码。

3. **我们愿意做繁琐的工作**

   - 我们会定期检查 PETSc，以确保所有代码符合我们的接口设计。我们绝不会仅仅因为改变一个糟糕的设计决策需要大量编辑就保留它；我们做了大量编辑。

4. **我们不断寻求并尝试新的设计理念**

   - 我们保留有用的，丢弃其余的。所有这些决策不仅基于性能，还基于**实用性**。

5. **函数和变量名必须遵守严格的准则**

   - 甚至关于大小写的规则也旨在让人容易弄清楚特定对象或例程的名称。我们的记忆力很差，因此仔细且一致的命名可以减轻我们有限的人类 RAM 的压力。

6. **PETSc 目录树的设计旨在让您轻松浏览整个软件包**

7. **我们拥有丰富、稳健且快速的缺陷报告系统**

   - <mailto:petsc-maint@mcs.anl.gov> 始终会被检查，我们以快速、准确地响应为荣。电子邮件非常轻量，因此缺陷报告系统会保留所有已报告问题和修复的归档，便于重新查找先前发现问题的修复。

8. **我们通过强大的面向对象编程技术来控制 PETSc 的复杂性**

   - 数据封装用于抽象复杂的数据格式或向人类可读格式的转换。这就是为什么您的程序不能例如直接查看对象 `Mat` 的内部内容。
   - 多态性使改变程序行为尽可能容易，并进一步将程序的*意图*与代码中*写出的内容*抽象开来。无论您的矩阵是稠密、稀疏、并行还是串行，您都调用 `MatMult()`；不必为每种格式调用不同的例程。

9. **我们努力提供用户请求的功能**

### 对于复数，使用 C++ 会获得更好的性能吗？

要使用 PETSc 处理复数，您可以使用以下 `configure` 选项：`--with-scalar-type=complex` 以及 `--with-clanguage=c++` 或（默认）`--with-clanguage=c`。根据我们的经验，它们会提供非常相似的性能
（速度），但如果有人担心，他们应该两种都试一下，看看哪种更快。

### 为什么我在相同进程数上运行同一程序却得到“不同”的答案？

PETSc 中的内积和范数使用 `MPI_Allreduce()` 命令计算。不同运行中，值到达给定进程（通过 MPI）的顺序可能不同，因此执行某些浮点算术运算的顺序也会不同。由于浮点算术不满足结合律，计算出的量可能略有不同。

在一次运行中，内积和范数的许多细微差异会影响所有计算结果。重要的是要认识到，所有计算出的答案都不存在哪一个更对或更错（事实上，串行计算并不比并行计算更正确）。所有答案都是平等的，但有些比另一些更平等。

上述讨论假设在不同进程数上使用的是完全相同的算法。当不同进程数所用算法不同时
（几乎所有预条件器算法除 Jacobi 外，在不同进程数下都不同）那么预期会看到（也确实会看到）不同进程数下结果有更大差异。在某些情况下（例如块 Jacobi 预条件器），算法可能在某些进程数下有效，而在其他进程数下无效。

### 为什么我在不同进程数上运行同一个线性求解器时，迭代次数会不同？

PETSc 中许多预条件器的收敛性，包括默认并行预条件器块 Jacobi，取决于进程数。进程数越多，
（略微）收敛越慢。这是迭代求解器的本质：并行度越高，意味着求解过程中使用的“较旧”信息越多，因此收敛越慢。

(doc_faq_gpuhowto)=

### PETSc 能否使用 GPU 加速计算？

:::{seealso}
有关 PETSc GPU 集成状态的最新信息，请参见 GPU 开发 {ref}`roadmap <doc_gpu_roadmap>`。

有关安装 PETSc 以使用 GPU 的最新信息，请参见 GPU 安装 {ref}`documentation <doc_config_accel>`。有关设备上下文、流和主机访问，请参见 {any}`ch_device`。
:::

在配置相应后端后，于运行时选择向量和矩阵类型：

| 后端 | 向量选项 | 稀疏矩阵选项 |
|---------|---------------|----------------------|
| CUDA | `-vec_type cuda` | `-mat_type aijcusparse` |
| HIP | `-vec_type hip` | `-mat_type aijhipsparse` |
| Kokkos | `-vec_type kokkos` | `-mat_type aijkokkos` |
| OpenCL/ViennaCL（旧版） | `-vec_type viennacl` | `-mat_type aijviennacl` |

应用程序必须调用 `VecSetFromOptions()` 和 `MatSetFromOptions()` 才能使这些选项生效。也可以使用 `VecSetType()` 和 `MatSetType()` 选择这些类型。当 `DM` 创建向量和矩阵时，应改用 `-dm_vec_type type` 和 `-dm_mat_type type`，例如 `-dm_vec_type hip -dm_mat_type aijhipsparse`。

通用提示：

- 先用默认向量开发代码，然后使用命令行选项在生产运行中使用 GPU，这会很有用，因为在 GPU 上调试很困难。
- 大多数 Krylov 方法使用所选的向量和矩阵实现来进行线性代数运算。某些方法（包括 `KSPIBCGS`）会在 CPU 上访问向量元素。
- 不同预条件器对 GPU 的支持程度不同。对于 `PCGAMG` 等多重网格方法，平滑器和粗网格求解器也决定计算是否留在 GPU 上。使用 `-log_view` 检查计算和传输；GPU 相关列参见 {any}`sec_profgpu`。

根据所需的精度以及设备及其库的能力，选择单精度或双精度。双精度性能因 GPU 而异；使用 GPU 本身并不要求 `--with-precision=single`。

(doc_faq_extendedprecision)=

### 我可以使用扩展精度运行 PETSc 吗？

可以，使用 gcc 和 gfortran。`configure` PETSc，使用选项 `--with-precision=__float128` 和 `--download-f2cblaslapack`。

::: {admonition} 警告
:class: yellow

外部软件包不保证能在此模式下工作！
:::

### 为什么 PETSc 不使用 Qd 来实现扩展精度支持？

我们确实非常努力，但没能做到。问题在于，QD 的 C++ 类尽管试图实现 `double` 的内置数据类型，但这些类型并非原生类型，不能“直接使用”在通用的数值源代码中。相反，代码必须重写以在 QD 类的限制内运行。不过，PETSc 可以构建为使用四倍精度，具体见 {ref}`here <doc_faq_extendedprecision>`。

### 如何引用 PETSc？

使用 {any}`these citations <doc_index_citing_petsc>`。

______________________________________________________________________

## 安装

### 如果软件已由他人完全构建并安装，我如何开始使用 PETSc？

假设 PETSc 库已针对特定体系结构和优化级别成功构建，新用户只需：

1. 将 `PETSC_DIR` 设置为 PETSc 主目录的完整路径。这将是 `configure` 脚本所在的位置，通常称为“petsc”或类似名称（例如 /path/to/petsc）。
2. 设置 `PETSC_ARCH`，它指示将使用 PETSc 的配置。注意，`$PETSC_ARCH` 只是安装程序在安装库时使用的名称。`$PETSC_DIR` 中会存在一个以其对应 `$PETSC_ARCH` 命名的目录。单个系统上可能有多个，例如由 C 编译器编译的调试版本使用“linux-c-debug”，优化版本使用“linux-c-opt”。

::: {admonition} 仍然遇到问题？
如果遗漏了某个步骤，请参阅 {ref}`quick-start tutorial <tut_install>` 中关于安装 PETSc 的分步指南。

请参阅用户手册中关于 {ref}`getting started <sec_getting_started>` 的章节。
:::

### PETSc 发行版太大了。如何减少磁盘空间占用？

1. PETSc 用户手册以 PDF 格式提供，位于 `$PETSC_DIR/manual.pdf`。您可以删除它。
2. PETSc 测试套件包含许多示例的示例输出。这些内容位于 PETSc 目录 `$PETSC_DIR/src/*/tutorials/output` 和 `$PETSC_DIR/src/*/tests/output` 中。运行测试示例后，可以删除所有这些目录以节省一些磁盘空间。在基于 Unix 的系统上，可以使用例如 `find . -name output -type d | xargs du -sh | sort -hr` 定位最大的目录。
3. 库的调试版本比优化版本更大。必要时可以使用优化版本，不过我们祝你好运能找到错误，因为使用调试版本要容易得多。

### 我只想将 PETSc 用于单处理器程序。还必须安装并使用某个版本的 MPI 吗？

不需要，运行 `configure` 并使用选项 `--with-mpi=0`

### 我可以安装 PETSc 使其不使用 X 窗口（无论是在 Unix 下还是在使用 GCC 的 Microsoft Windows 下）吗？

是的。运行 `configure` 并加上额外标志 `--with-x=0`

### 为什么要使用 MPI？

MPI 是消息传递标准。因为它是标准，所以不会频繁变化；因此，每当消息传递系统的提供方决定更改接口时，我们不必更改 PETSc。MPI 由来自工业界、学术界和政府实验室的专家精心设计，以提供最高质量的性能和能力。

例如，MPI 中通信器的精心设计使得不同库可以轻松嵌套；没有其他消息传递系统提供这种支持。所有主要并行计算机厂商都参与了 MPI 的设计，并承诺提供高质量的实现。

此外，由于 MPI 是一个标准，多个不同团体已经提供了完整的免费实现。因此，人们不必依赖某一个特定团体的技术能力来提供消息传递库。如今，MPI 是编写高效并行数值软件的唯一实用且可移植的方法。

(invalid_mpi_compilers)=

### 如果我的 MPI 编译器包装器无效，该怎么办？

大多数 MPI 实现提供编译器包装器（例如 `mpicc`），它们将使用该版本 MPI 所需的包含选项和链接选项提供给底层编译器。如果 `--with-mpi-dir` 指向的 MPI 中这些包装器缺失或损坏，配置将失败。你可以使用额外选项 `--with-mpi-compilers=0` 重新运行 configure，它会尝试自动检测可用的编译器；但是，这些编译器可能与该特定 MPI 构建不兼容。如果此修复不起作用，请使用 `--with-cc=[your_c_compiler]` 运行，其中你知道 `your_c_compiler` 可与该特定 MPI 配合使用，C++（`--with-cxx=[your_cxx_compiler]`）和 Fortran 同理
(`--with-fc=[your_fortran_compiler]`).

(bit_indices)=

### 何时应该/可以使用 `configure` 选项 `--with-64-bit-indices`？

默认情况下，PETSc 用于数组索引和保存数组大小的类型是一个 `PetscInt`，它被定义为 32 位 `int`。如果你的问题：

- 涉及超过 2^31 - 1 个未知数（约 20 亿）。
- 你的矩阵在单个进程上可能包含超过 2^31 - 1 个非零元。

那么你需要使用此选项。否则会出现奇怪的崩溃。

无论使用 32 位还是 64 位指针，都可以使用此选项。如果你使用的是 64 位指针，除非上述两个条件成立，否则不需要使用此选项。

### 如果遇到内部编译器错误怎么办？

你可以用较低的优化级别单独重新编译出错的文件。**然后务必向编译器供应商投诉并提交错误报告**。例如，如果编译器在处理 `src/mat/impls/baij/seq/baijsolvtrannat.c` 时出错，你可以从 `$PETSC_DIR` 运行以下命令：

```console
$ make -f gmakefile PCC_FLAGS="-O1" $PETSC_ARCH/obj/src/mat/impls/baij/seq/baijsolvtrannat.o
$ make all
```

### 如何为 PETSc 启用 Python 绑定（petsc4py）？

1. 安装 [Cython](https://cython.org/)。
2. `configure` PETSc，并使用 `--with-petsc4py=1` 选项。
3. 设置 `PYTHONPATH=$PETSC_DIR/$PETSC_ARCH/lib`

(macos_gfortran)=

### 在 macOS 上你推荐使用哪个 Fortran 编译器？

我们建议使用 [homebrew](https://brew.sh/) 安装 [gfortran](https://gcc.gnu.org/wiki/GFortran)，参见 {any}`doc_macos_install`

### 如何找到使用 `--download-PACKAGE` 安装的软件包的 URL 位置？

```console
$ grep "self.download " $PETSC_DIR/config/BuildSystem/config/packages/*.py
```

### 如何解决此问题：PETSc 配置时使用的是某个 MPICH（或 Open MPI）`mpi.h` 版本，但现在似乎在使用另一个 MPICH（或 Open MPI）`mpi.h` 版本进行编译

这通常由以下两个原因之一导致：

- 你之前运行 `configure` 并带有选项 `--download-mpich`（或 `--download-openmpi`），但后来运行 `configure` 以使用机器上已安装的 MPI 版本。解决方案：

  ```console
  $ rm -rf $PETSC_DIR/$PETSC_ARCH
  $ ./configure --your-args
  ```

(mpi_network_misconfigure)=

### 当 `make check` 在 `PetscOptionsInsertFile()` 上挂起或出错时，这意味着什么？

例如：

```none
Possible error running C/C++ src/snes/tutorials/ex19 with 2 MPI processes
See https://petsc.org/release/faq/
[0]PETSC ERROR: #1 PetscOptionsInsertFile() line 563 in /path/to/petsc/src/sys/objects/options.c
[0]PETSC ERROR: #2 PetscOptionsInsert() line 720 in /path/to/petsc/src/sys/objects/options.c
[0]PETSC ERROR: #3 PetscInitialize() line 828 in /path/to/petsc/src/sys/objects/pinit.c
```

或

```none
$ make check
Running check examples to verify correct installation
Using PETSC_DIR=/path/to/petsc and PETSC_ARCH=arch-debug
C/C++ example src/snes/tutorials/ex19 run successfully with 1 MPI process
PROGRAM SEEMS TO BE HANGING HERE
```

这通常发生在网络设置配置错误（可能由于 VPN）时，导致系统调用 `gethostbyname()` 失败或挂起。

- 请确认你为与 PETSc 链接的 MPI 使用了正确的 `mpiexec`。

- 如果你的机器上启用了 VPN，请尝试将其关闭，然后运行 `make check`，以确认不是 VPN 与 MPI 配合不佳导致的问题。

- 如果 ``ping `hostname` ``（在 macOS 上为 `/sbin/ping`）失败或挂起，请执行：

  ```none
  echo 127.0.0.1 `hostname` | sudo tee -a /etc/hosts
  ```

  然后再次尝试 `make check`。

- 尝试将你的机器完全断开网络，看看 `make check` 是否能够工作

- 尝试使用 PETSc 的 `configure` 选项 `--download-mpich-device=ch3:nemesis`，并配合 `--download-mpich`。

______________________________________________________________________

## 用法

### 在 Windows Developer Studio 中使用 GUI 界面编程时，或者要重定向到 C++ 流时，如何重定向 PETSc 的 `stdout` 和 `stderr`？

如果只想重载错误消息，可以编写自己的 `MyPrintError()` 函数，让它执行任意操作（包括弹出窗口等），并按如下方式使用。

```c
extern "C" {
  int PASCAL WinMain(HINSTANCE,HINSTANCE,LPSTR,int);
};

#include <petscsys.h>
#include <mpi.h>

const char help[] = "Set up from main";

int MyPrintError(const char error[], ...)
{
  printf("%s", error);
  return 0;
}

int main(int ac, char *av[])
{
  char           buf[256];
  HINSTANCE      inst;
  PetscErrorCode ierr;

  inst = (HINSTANCE)GetModuleHandle(NULL);
  PetscErrorPrintf = MyPrintError;

  buf[0] = 0;
  for (int i = 1; i < ac; ++i) {
    strcat(buf, av[i]);
    strcat(buf, " ");
  }

  PetscCall(PetscInitialize(&ac, &av, NULL, help));

  return WinMain(inst, NULL, buf, SW_SHOWNORMAL);
}
```

将此文件放入项目中，并使用以下预处理器定义进行编译：

```
WIN32
_DEBUG
_CONSOLE
_MBCS
USE_PETSC_LOG
USE_PETSC_BOPT_g
USE_PETSC_STACK
_AFXDLL
```

并使用以下链接选项：

```
/nologo
/subsystem:console
/incremental:yes
/debug
/machine:I386
/nodefaultlib:"libcmtd.lib"
/nodefaultlib:"libcd.lib"
/nodefaultlib:"mvcrt.lib"
/pdbtype:sept
```

:::{note}
上述内容会像控制台程序一样进行编译和链接。链接器会查找一个 main 函数，然后从它开始运行 `WinMain`。这也适用于 MFC 模板和派生类。

编写 Windows 控制台应用程序时，无需做任何操作，`stdout` 和 `stderr` 会自动输出到控制台窗口。
:::

要更改所有 PETSc `stdout` 和 `stderr` 的输出位置（也可以重新分配 `PetscVFPrintf()`，以任意方式处理 `stdout` 和 `stderr`），请编写以下函数：

```
PetscErrorCode mypetscvfprintf(FILE *fd, const char format[], va_list Argp)
{
  PetscFunctionBegin;
  if (fd != stdout && fd != stderr) { /* handle regular files */
    PetscCall(PetscVFPrintfDefault(fd, format, Argp));
  } else {
    char buff[1024]; /* Make sure to assign a large enough buffer */
    int  length;

    PetscCall(PetscVSNPrintf(buff, 1024, format, &length, Argp));

    /* now send buff to whatever stream or whatever you want */
  }
  PetscFunctionReturn(PETSC_SUCCESS);
}
```

然后，在你的主程序中，赋值 `PetscVFPrintf = mypetscprintf` 要在 `PetscInitialize()` 之前完成。

### 我想在不使用 GMRES 的情况下使用 Hypre boomerAMG，但运行 `-pc_type hypre -pc_hypre_type boomeramg -ksp_type preonly` 时得到的答案不太准确！

应使用 `-ksp_type richardson` 运行，以便让 PETSc 执行多个 V 周期或 W 周期。`-ksp_type preonly` 会使 boomerAMG 仅使用一个 V/W 周期。可以使用 `-pc_hypre_boomeramg_max_iter it` 控制 boomerAMG 预条件器每次应用时执行的周期数（默认值为 1）。还可以使用 `-pc_hypre_boomeramg_tol tol` 控制 boomerAMG 在 `max_iter` 之前决定是否停止的容差（默认值为 1.e-7）。使用 `-ksp_view` 运行可查看所有已使用的 hypre 选项，使用 `-help | grep boomeramg` 可查看所有命令行选项。

### 如何使用 PETSc 进行区域分解？

PETSc 在 `PCASM` 这个总称下的预条件器套件中包含了加性 Schwarz 方法。可通过运行时选项 `-pc_type asm` 激活这些方法。还可以设置多种其他选项，包括重叠度 `-pc_asm_overlap number`、限制/延拓类型 `-pc_asm_type (none|restrict|interpolate|basic|weighted)`（用于设置 ASM 类型）以及其他若干选项。使用 `-pc_type asm -help` 可以查看可用的 ASM 选项。请参阅手册页中的过程接口，例如 `PCASMType()`，并查看用户手册索引中的 `PCASMCreateSubdomains()`。

PETSc 还包含一种受区域分解启发的线框（wirebasket）或基于面的两层方法，其中粗网格到细网格的插值通过求解特定的局部子域问题来定义。目前它仅适用于使用 PETSc `DMDA` 创建的结构化网格上的三维标量问题。请参阅 `PCEXOTIC` 和 `src/ksp/ksp/tutorials/ex45.c` 的手册页以查看示例。

PETSc 还包含一种平衡 Neumann-Neumann 型预条件器，请参阅 `PCBDDC` 的手册页。这要求矩阵通过有限元方法使用 `MatCreateIS()` 构造。请参阅 `src/ksp/ksp/tests/ex59.c` 中的示例。

### 你们有 `MATAIJ` 和 `MATBAIJ` 矩阵格式，以及用于对称存储的 `MATSBAIJ`，为什么没有 `MATSAIJ`？

只是出于历史原因；块大小为 1 的 `MATSBAIJ` 格式与 `MATSAIJ` 格式一样高效。

### 我可以为不同块行创建具有不同大小块的 BAIJ 矩阵吗？

不可以。`MATBAIJ` 格式在整个矩阵上只支持单一固定块大小。但 `MATAIJ` 格式会自动搜索匹配的行，因此仍能利用矩阵中的自然块来获得良好性能。

:::{note}
如果使用 `MATAIJ`，就不能使用 `MatSetValuesBlocked()`。
:::

### 如何访问远程并行 PETSc Vec 的值？

1. 在每个进程上创建一个足够大的本地 `Vec`，以容纳它希望访问的所有值。
2. 创建一个 `VecScatter`，将数据从并行 `Vec` 散射到本地 `Vec`。
3. 使用 `VecGetArray()` 访问本地 `Vec` 中的值。

例如，假设我们将大小为 $N$ 的向量 `vecGlobal` 分发给 $R$ 个进程，并且每个远程进程持有 $N/R = m$ 个值（类似地，假设 $N$ 可被 $R$ 整除）。我们希望每个进程 $r$ 从其紧邻的上一个邻居 $r+1$ 收集前 $n$ 个值（还假设 $n \leq m$；最后一个进程将从进程 0 获取值）。

```
Vec            vecLocal;
IS             isLocal, isGlobal;
VecScatter     ctx;
PetscScalar    *arr;
PetscInt       N, firstGlobalIndex;
MPI_Comm       comm;
PetscMPIInt    r, R;

/* Create sequential local vector, big enough to hold local portion */
PetscCall(VecCreateSeq(PETSC_COMM_SELF, n, &vecLocal));

/* Create IS to describe where we want to scatter to */
PetscCall(ISCreateStride(PETSC_COMM_SELF, n, 0, 1, &isLocal));

/* Compute the global indices */
PetscCall(VecGetSize(vecGlobal, &N));
PetscCall(PetscObjectGetComm((PetscObject) vecGlobal, &comm));
PetscCallMPI(MPI_Comm_rank(comm, &r));
PetscCallMPI(MPI_Comm_size(comm, &R));
firstGlobalIndex = r == R-1 ? 0 : (N/R)*(r+1);

/* Create IS that describes where we want to scatter from */
PetscCall(ISCreateStride(comm, n, firstGlobalIndex, 1, &isGlobal));

/* Create the VecScatter context */
PetscCall(VecScatterCreate(vecGlobal, isGlobal, vecLocal, isLocal, &ctx));

/* Gather the values */
PetscCall(VecScatterBegin(ctx, vecGlobal, vecLocal, INSERT_VALUES, SCATTER_FORWARD));
PetscCall(VecScatterEnd(ctx, vecGlobal, vecLocal, INSERT_VALUES, SCATTER_FORWARD));

/* Retrieve and do work */
PetscCall(VecGetArray(vecLocal, &arr));
/* Work */
PetscCall(VecRestoreArray(vecLocal, &arr));

/* Don't forget to clean up */
PetscCall(ISDestroy(&isLocal));
PetscCall(ISDestroy(&isGlobal));
PetscCall(VecScatterDestroy(&ctx));
PetscCall(VecDestroy(&vecLocal));
```

(doc_faq_usage_alltoone)=

### 如何将并行 PETSc Vec 的所有值收集到单个处理器？

1. 创建将执行通信的 `VecScatter` 上下文：

   ```
   Vec        in_par,out_seq;
   VecScatter ctx;

   PetscCall(VecScatterCreateToAll(in_par, &ctx, &out_seq));
   ```

2. 启动通信（如果需要，可以重复此操作）：

   ```
   PetscCall(VecScatterBegin(ctx, in_par, out_seq, INSERT_VALUES, SCATTER_FORWARD));
   PetscCall(VecScatterEnd(ctx, in_par, out_seq, INSERT_VALUES, SCATTER_FORWARD));
   /* May destroy context now if no additional scatters are needed, otherwise reuse it */
   PetscCall(VecScatterDestroy(&ctx));
   ```

请注意，这只是按照向量的并行顺序进行拼接（该顺序由拥有该向量的进程通过 `MPI_Comm_rank` 计算得出）。如果使用的是来自 `DMCreateGlobalVector()` 的 `Vec`，通常应先调用 `DMDAGlobalToNaturalBegin()`，再调用 `DMDAGlobalToNaturalEnd()`，将原始 `Vec` 散布到一个新的全局 `Vec` 中，使其采用自然顺序，然后再调用 `VecScatterBegin()`/`VecScatterEnd()`，将自然顺序的 `Vec` 散布到所有进程。

### 如何将并行 PETSc Vec 的所有值收集到第 0 个秩上？

请参阅关于收集到 {ref}`an arbitrary processor <doc_faq_usage_alltoone>` 的 FAQ 条目，但将

```
PetscCall(VecScatterCreateToAll(in_par, &ctx, &out_seq));
```

替换为

```
PetscCall(VecScatterCreateToZero(in_par, &ctx, &out_seq));
```

:::{note}
上述条目中讨论的相同排序注意事项也适用于此。
:::

### 如何读取或写入 Matrix Market、Harwell-Boeing、Slapc 或其他 ASCII 格式的稀疏矩阵？

如果你能使用 Python 或 MATLAB/Octave 读写矩阵，`PetscBinaryIO` 模块已在 `$PETSC_DIR/lib/petsc/bin` 为每种语言提供，可协助读写。如果你只想转换 `MatrixMarket`，可以使用：

```console
$ python -m $PETSC_DIR/lib/petsc/bin/PetscBinaryIO convert matrix.mtx
```

以生成 `matrix.petsc`。

您也可以直接调用该脚本，或从 Python 代码中导入它。还有一个 `PETScBinaryIO.jl` Julia 包。

对于其他格式，可以改编上述库之一，或参见 `$PETSC_DIR/src/mat/tests` 中的示例，特别是 `ex72.c` 或 `ex78.c`。您可能需要稍作修改代码以匹配所需的 ASCII 格式。

:::{note}
切勿并行读写 ASCII 矩阵文件。

相反，应使用基于 `ex72.c` 或 `ex78.c` 的独立代码顺序读入，然后使用二进制查看器 `PetscViewerBinaryOpen()` 保存矩阵，并在您的“实际”PETSc 程序中使用 `MatLoad()` 并行加载矩阵。

对于写入，使用二进制查看器保存，然后用顺序代码加载以将其存储为 ASCII。
:::

### TSSetFromOptions()、SNESSetFromOptions() 或 KSPSetFromOptions() 是否会重置我之前设置的所有参数，或者为什么它们似乎不起作用？

如果使用 `XXSetFromOptions()`（配合 `-xxx_type aaaa`）来更改对象的类型，则与先前类型关联的所有参数都会被移除。否则，它不会重置参数。

`TS/SNES/KSPSetXXX()` 命令用于设置特定类型对象（例如 `KSPGMRESSetRestart()`）的属性，这些命令仅当该对象已经是该类型时才有效。例如，使用

```
KSP ksp;

PetscCall(KSPCreate(PETSC_COMM_WORLD, &ksp));
PetscCall(KSPGMRESSetRestart(ksp, 10));
```

重启将被忽略，因为类型尚未设置为 `KSPGMRES`。要使这些值生效，您应执行以下操作之一：

- 允许从命令行设置类型，如果命令行中没有指定，则自动设置默认类型。

```
/* Create generic object */
XXXCreate(..,&obj);
/* Must set all settings here, or default */
XXXSetFromOptions(obj);
```

- 在代码中硬编码类型，但允许用户通过后续的 `XXXSetFromOptions()` 调用覆盖它。这实质上允许用户自定义对象的“默认”类型。

```
/* Create generic object */
XXXCreate(..,&obj);
/* Set type directly */
XXXSetYYYYY(obj,...);
/* Can always change to different type */
XXXSetFromOptions(obj);
```

### 如何编译和链接我自己的 PETSc 应用程序代码，我可以使用自己的 `makefile` 或编译规则，而不是 PETSc 的吗？

请参阅用户手册中关于使用 PETSc 编写应用程序代码的 {ref}`section <sec_writing_application_codes>`。

### 我可以使用 CMake 构建依赖于 PETSc 的我自己的项目吗？

请参阅用户手册中关于使用 PETSc 编写应用程序代码的 {ref}`section <sec_writing_application_codes>`。

### 如何在 Fortran 的 `PetscPrintf()` 语句中放入回车符？

您可以使用与 C 中相同的表示法，只需在字符串中放入 `\n`。请注意，不支持其他 C 格式指令。

或者您可以使用 Fortran 连接 `//` 和 `char(10)`；例如下一行的 `'some string'//char(10)//'another string`。

### 如何使用 C++ 类方法实现回调？

将类方法声明为静态。静态方法没有 `this` 指针，但通常会将 `void*` 上下文参数转换为指向类的指针，在那里它可以起到相同的作用。

::: {admonition} 记住
所有 PETSc 回调都返回 `PetscErrorCode`。
:::

### 众所周知，在编写牛顿法时，应同时计算函数及其雅可比矩阵。在 PETSc 中如何做到这一点？

牛顿法中的更新量计算为

$$
u^{n+1} = u^n - \lambda \left[J(u^n)\right]^{\dagger} F(u^n)
$$

PETSc 默认不同时计算函数值和雅可比矩阵，原因是：

- 为了进行线搜索，$F \left(u^n - \lambda \text{step} \right)$ 可能需要针对若干个 $\lambda$ 进行计算。这些对象并不都需要雅可比矩阵，而且在函数值计算出来之前，无法预先知道哪一个会成为最终的 $\lambda$，因此可能会计算许多额外的雅可比矩阵。
- 在最后一步中，如果 $\| F(u^p)\|$ 满足收敛标准，则无需计算雅可比矩阵。

你可以让 `FormFunction()` 在该点按你的意愿计算雅可比矩阵的任意部分，将信息保存在应用程序上下文中（`FormFunction()` 和 `FormJacobian()` 的最后一个参数），然后在 `FormJacobian()` 函数中取回这些信息。

### 计算雅可比矩阵或预条件器很耗时。有没有办法减少计算频率？

PETSc 有多种延迟计算雅可比矩阵或预条件器的方法。它们记录在 `SNESComputeJacobian()` 的手册页以及 {ref}`users manual <ch_snes>` 中：

-s

nes_lag_jacobian

(`SNESSetLagJacobian()`) 重建雅可比矩阵的频率（使用 -1 表示从不重建，使用 -2 表示下次请求时重建一次，之后不再重建）。

-s

nes_lag_jacobian_persists

(`SNESSetLagJacobianPersists()`) 强制在多个 `SNES` 求解过程中延迟雅可比矩阵更新，等同于向 `-snes_lag_jacobian` 传递 -2。默认情况下，每次新的 `SNES` 求解通常会触发雅可比矩阵的重新计算。

-s

nes_lag_preconditioner

(`SNESSetLagPreconditioner()`) 重建预条件器的频率。注意：如果正在延迟雅可比矩阵更新，系统会知道矩阵没有发生变化，因此不会重新计算
（同一个）预条件器。

-s

nes_lag_preconditioner_persists

(`SNESSetLagPreconditionerPersists()`) 在多个 `SNES` 求解过程中延迟预条件器更新

:::{note}
这些选项通常（但不一定）与 `-snes_mf_operator` 结合使用；后者会在每次矩阵-向量乘积计算时，以无矩阵方式使用最新的 Jacobian 矩阵。否则，将使用通过滞后的 Jacobian 计算出的过时矩阵-向量乘积。
:::

通过使用 `KSPMonitorSet()` 和/或 `SNESMonitorSet()`，可以提供代码来监控收敛速率，并根据迭代方法收敛性下降自动触发雅可比矩阵或预条件器的更新。例如，如果 `SNES` 迭代次数翻倍，可能触发雅可比矩阵的新计算。实验是确定哪种方法最适合你的问题的唯一通用方法。

:::{important}
同样重要的是，在你要解决问题的真实规模上对你的真实问题进行实验，因为性能收益取决于具体问题和问题规模！
:::

### 如何以无矩阵方式使用牛顿法？我能否对不同于 `SNESSetFunction()` 所提供的函数进行差分？

最简单的方法是使用选项 `-snes_mf`，它会对提供给 `SNESComputeFunction()` 的函数进行有限差分，以近似雅可比矩阵的作用。

:::{important}
由于没有提供雅可比矩阵的矩阵表示，与此选项一起使用的 `-pc_type` 必须是 `-pc_type none`。你可以通过 `SNESGetKSP()`、`KSPGetPC()` 和 `PCSetType()` 提供自定义预条件器，并使用 `PCSHELL`。
:::

选项 `-snes_mf_operator` 将使用无矩阵方式应用雅可比矩阵（在 Krylov 求解器中），但会使用你通过 `SNESSetJacobian()` 提供的任何矩阵
（假设你设置了一个）来计算预条件器。

若要编写代码（而不是使用上述选项），请使用 `MatCreateSNESMF()`，并将得到的矩阵对象传递给 `SNESSetJacobian()`。

对于纯无矩阵方式（如 `-snes_mf`），为两个矩阵参数都传入该矩阵对象，并传入函数 `MatMFFDComputeJacobian()`。

要提供你自己的近似雅可比矩阵来计算预条件器（如 `-snes_mf_operator`），请将该另一个矩阵作为第二个矩阵参数传递给 `SNESSetJacobian()`。确保你提供的 `computejacobian()` 函数对此函数的**两个**矩阵参数分别调用 `MatAssemblyBegin()` 和 `MatAssemblyEnd()`。参见 `src/snes/tests/ex7.c`。

要对不同于传递给 `SNESSetJacobian()` 的函数进行差分以计算无矩阵雅可比矩阵乘法，请调用 `MatMFFDSetFunction()` 设置该另一个函数。参见 `src/snes/tests/ex7.c.h`。

(doc_faq_usage_condnum)=

### 如何确定矩阵的条件数？

对于小矩阵，可以使用以下方法可靠地计算条件数

```text
-pc_type svd -pc_svd_monitor
```

对于较大的矩阵，可以运行

```text
-pc_type none -ksp_type gmres -ksp_monitor_singular_value -ksp_gmres_restart 1000
```

以获得算子条件数的近似值。这通常对最大奇异值准确，但除非方法已经收敛，否则可能会高估最小奇异值。请务必避免重启。要估计预条件算子的条件数，请在最后一条命令中使用 `-pc_type somepc`。

您可以使用 [SLEPc](https://slepc.upv.es) 进行高度可扩展、高效且高质量的特征值计算。

### 如何在 PETSc 中计算矩阵的逆？

::: {admonition} 您确定吗？
:class: yellow

计算矩阵的逆代价非常高，而且实践中很少需要。我们强烈建议避免使用需要求逆的算法。
:::

矩阵（稠密或稀疏）的逆本质上总是稠密的，因此首先创建一个稠密矩阵 B，并用单位矩阵填充它（对角线元素为 1），同时创建一个相同大小的稠密矩阵 X 来存放解。然后使用 `MatLUFactor()` 或 `MatCholeskyFactor()` 对希望求逆的矩阵进行分解，将结果称为 A。接着调用 `MatMatSolve(A,B,X)` 将逆计算到 X 中。另请参见关于 {any}`Schur's complement <how_can_i_compute_the_schur_complement>` 的章节。

(how_can_i_compute_the_schur_complement)=

### 如何在 PETSc 中计算舒尔补？

::: {admonition} 您确定吗？
:class: yellow

计算矩阵的舒尔补代价非常高，而且实践中很少需要。我们强烈建议避免使用需要它的算法。
:::

矩阵 $M \in \mathbb{R}^{\left(p+q \right) \times \left(p + q \right)}$ 的舒尔补

$$
M = \begin{bmatrix}
A & B \\
C & D
\end{bmatrix}
$$

其中

$$
A \in \mathbb{R}^{p \times p}, \quad B \in \mathbb{R}^{p \times q}, \quad C \in \mathbb{R}^{q \times p}, \quad D \in \mathbb{R}^{q \times q}
$$

为

$$
S_D := A - BD^{-1}C \\
S_A := D - CA^{-1}B
$$

与逆矩阵类似，矩阵（稠密或稀疏）的舒尔补本质上总是稠密的，因此假设你希望计算 $S_A = D - C \underbrace{ \overbrace{(A^{-1})}^{U} B}_{V}$，首先需要：

1. 构造一个稠密矩阵 $B$
2. 同时创建另一个同样大小的稠密矩阵 $V$。
3. 然后，要么直接对矩阵 $A$ 用 `MatLUFactor()` 或 `MatCholeskyFactor()` 进行分解，要么如果你希望使用像 SuperLU_Dist 这样的外部求解器包，则依次使用 `MatGetFactor()`、`MatLUFactorSymbolic()` 和 `MatLUFactorNumeric()`。将结果称为 $U$。
4. 然后调用 `MatMatSolve(U,B,V)`。
5. 然后调用 `MatMatMult(C,V,MAT_INITIAL_MATRIX,1.0,&S)`。
6. 现在调用 `MatAXPY(S,-1.0,D,MAT_SUBSET_NONZERO)`。
7. 接着调用 `MatScale(S,-1.0)`。

对于像这样计算舒尔补，使用 `KSP` 迭代求解器没有意义，因为对于求解许多中等规模的问题，使用直接分解比迭代求解器快得多。如你所见，这需要大量的工作空间和计算量，因此最好避免使用。

然而，为了用舒尔补 $S$ 求解系统，并不需要将其组装出来。使用 `MatCreateSchurComplement(A,A_pre,B,C,D,&S)` 创建一个矩阵，该矩阵应用 $S$ 的作用（使用 `A_pre` 配合 `A` 求解），但不进行组装。

或者，如果你已经有一个分块矩阵 `M = [A, B; C, D]`（按某种排序），那么你可以创建索引集（`IS`）`isa` 和 `isb` 来寻址每个块，然后使用 `MatGetSchurComplement()` 创建舒尔补和/或适合预条件处理的近似。

由于 $S$ 通常是稠密的，标准预条件方法通常不能直接应用于舒尔补。有许多方法可以对舒尔补进行预条件处理，包括使用 `SIMPLE` 近似

$$
D - C \text{diag}(A)^{-1} B
$$

来创建一个近似舒尔补的稀疏矩阵（在 `MatGetSchurComplement()` 中，这是可选的“preconditioning”矩阵默认返回的结果）。

另一种方法是将这些矩阵解释为微分算子，并应用近似交换子论证来找到一个可以高效应用的谱等价操作（参见“PCD”预条件器 {cite}`elman_silvester_wathen_2014`）。其变体是最小二乘交换子，它与 Moore-Penrose 伪逆密切相关，可在 `PCLSC` 中使用，该函数作用于类型为 `MATSCHURCOMPLEMENT` 的矩阵。

### 你们有使用 PETSc 进行非结构化网格有限元方法（FEM）的示例吗？

使用 PETSc 编写有限元代码至少有三种方式：

1. 使用 `DMPLEX`，这是一种管理网格和离散化的高层方法。更多信息请参见 {ref}`tutorials sections <tut_stokes>`，或参见 `src/snes/tutorial/ex62.c`。
2. 使用诸如 [deal.ii](https://www.dealii.org)、[libMesh](https://libmesh.github.io) 或 [Firedrake](https://www.firedrakeproject.org) 等软件包，这些软件包使用 PETSc 作为求解器。
3. 自行管理网格数据结构，并使用 PETSc `PetscSF`、`IS` 和 `VecScatter` 来传递所需的幽灵点通信。参见 `src/snes/tutorials/ex10d/ex10.c`。

### DMDA 对区域的分解方式与 MPI_Cart_create() 命令不同。如何将二者结合使用？

`MPI_Cart_create()` 首先沿 z 方向划分网格，然后沿 y 方向，最后沿 x 方向。`DMDA` 则依次沿 x、y、z 方向划分。因此，举例来说，对于这两种方案，秩为 1 的进程会位于网格的不同部分。要解决这个问题，可以创建一个新的 MPI 通信器并传给 `DMDACreate()`，该通信器会对进程秩重新编号，使每个物理进程在 `DMDA` 和 `MPI_Cart_create()` 下都对应网格的同一部分。确定新编号的代码由 Rolf Kuiper 提供：

```
// the numbers of processors per direction are (int) x_procs, y_procs, z_procs respectively
// (no parallelization in direction 'dir' means dir_procs = 1)

MPI_Comm    NewComm;
int         x, y, z;
PetscMPIInt MPI_Rank, NewRank;

// get rank from MPI ordering:
PetscCallMPI(MPI_Comm_rank(MPI_COMM_WORLD, &MPI_Rank));

// calculate coordinates of cpus in MPI ordering:
x = MPI_rank / (z_procs*y_procs);
y = (MPI_rank % (z_procs*y_procs)) / z_procs;
z = (MPI_rank % (z_procs*y_procs)) % z_procs;

// set new rank according to PETSc ordering:
NewRank = z*y_procs*x_procs + y*x_procs + x;

// create communicator with new ranks according to PETSc ordering
PetscCallMPI(MPI_Comm_split(PETSC_COMM_WORLD, 1, NewRank, &NewComm));

// override the default communicator (was MPI_COMM_WORLD as default)
PETSC_COMM_WORLD = NewComm;
```

### 在求解带有 Dirichlet 边界条件的系统时，我可以用 MatZeroRows() 消去 Dirichlet 行，但这会得到一个非对称系统。如何在施加 Dirichlet 边界条件的同时保持矩阵对称？

- 对于非对称系统，将相应的边界解放入 x 向量，然后使用 `MatZeroRows()`，接着使用 `KSPSetOperators()`。
- 对于对称问题，使用 `MatZeroRowsColumns()`。
- 如果有很多 Dirichlet 位置，可以使用 `MatZeroRows()`（**不是** `MatZeroRowsColumns()`）和 `-ksp_type preonly -pc_type redistribute`（参见 `PCREDISTRIBUTE`），PETSc 会为负载均衡重新划分并行矩阵。在这种情况下，即使使用了 `MatZeroRows()`，求解的新矩阵仍保持对称。

另一种方法是，在组装矩阵（生成数值并将其传入矩阵）时，始终不把 Dirichlet 网格点的位置包含在向量和矩阵中，而是在将其他值放入载荷时将这些位置考虑在内。

### 如何将 PETSc 向量和矩阵传到 MATLAB，或反向进行？

将 PETSc 与 MATLAB 结合使用有多种方式。除第一种方法外，其余方法都要求 PETSc 使用 --with-matlab 进行配置。

1. 要将 PETSc `Mat` 和 `Vec` 保存为可由 MATLAB 读取的文件，请使用 `PetscViewerBinaryOpen()` 查看器，并使用 `VecView()` 或 `MatView()` 保存供 MATLAB 使用的对象，再使用 `VecLoad()` 和 `MatLoad()` 获取 MATLAB 已保存的对象。有关在 MATLAB 中加载和保存对象，请参见 `share/petsc/matlab/PetscBinaryRead.m` 和 `share/petsc/matlab/PetscBinaryWrite.m`。
2. 使用 [MATLAB Engine](https://www.mathworks.com/help/matlab/calling-matlab-engine-from-c-programs-1.html)，可以让 PETSc 自动调用 MATLAB 来执行某些特定计算。这不允许用户以交互方式使用 MATLAB。参见 `PetscMatlabEngine`。
3. 可以在 MATLAB 和 PETSc 之间打开套接字连接，从而在交互式 MATLAB 会话和正在运行的 PETSc 程序之间来回发送对象。从 PETSc 一侧访问请参见 `PetscViewerSocketOpen()`，从 MATLAB 一侧访问请参见 `share/petsc/matlab/PetscReadBinary.m`。
4. 可以使用保存 `.mat` 文件的 `PetscViewerMatlabOpen()` 查看器保存 PETSc `Vec`（**而不是** `Mat`），随后使用 MATLAB 中的 `load()` 命令加载这些文件。

### 如何开始使用 Cython，以便扩展 petsc4py？

1. 学习如何 [构建 Cython 模块](http://docs.cython.org/src/quickstart/build.html)。
2. 阅读简单的 [示例](https://stackoverflow.com/questions/3046305/simple-wrapping-of-c-code-with-cython)。另请注意下一条注释，其中展示了如何在 Cython 中创建 numpy 数组并将其传回。
3. 查看 [此页面](http://docs.cython.org/src/tutorial/numpy.html)，其中介绍了如何实现快速索引。
4. 请查看 petsc4py 的 [数组源代码](http://code.google.com/p/petsc4py/source/browse/src/PETSc/arraynpy.pxi)。

### 如何为 KSP 计算自定义范数，以用作收敛测试或进行监控？

需要对 `KSP` 对象调用 `KSPBuildResidual()`，然后对得到的残差计算相应的范数。请注意，根据该方法的 `KSPSetNormType()`，返回的范数可能与该方法提供的范数不同。另请参见 `KSPSetPCSide()`。

### 如果我有一个串行程序，能否使用 PETSc 并行求解器？

:::{important}
不要期望获得很大的加速！使用并行求解器获得的大部分加速，来自一开始就并行构建底层矩阵和向量。线性求解器的耗时应该会有所减少。
:::

可以，但必须使用 MPI 配置 PETSc（即使你不会使用 MPI），并至少启用以下选项：

```console
$ ./configure --download-superlu_dist --download-parmetis --download-metis --with-openmp
```

编译器必须支持 OpenMP。要让线性求解器并行运行，请使用以下方式运行程序：

```console
$ OMP_NUM_THREADS=n ./myprog -pc_type lu -pc_factor_mat_solver superlu_dist
```

其中 `n` 是线程数，应小于或等于可用的核心数。

:::{note}
如果你的代码是 MPI 并行的，也可以使用这些相同选项，让 SuperLU_dist 的直接求解器在每个 MPI 进程中使用多个线程。请确保每个 MPI 进程使用的 `$OMP_NUM_THREADS` 小于或等于该 MPI 进程可用的核心数。例如，如果计算节点有 6 个核心，并且每个节点使用 2 个 MPI 进程，则将 `$OMP_NUM_THREADS` 设置为 2 或 3。
:::

另一种允许使用 PETSc 并行求解器的方法是使用 `PCMPI`。

### TS 或 SNES 产生不可行（超出定义域）的解或状态。如何防止这种情况？

对于 `TS`，调用 `TSSetFunctionDomainError()`。对于 `TS` 和 `SNES`，当求解器把不可行（超出定义域）的解或状态传递给你的例程时，调用 `SNESSetFunctionDomainError()`。

如果这种情况出现在 DAE 中，确保代数约束得到良好满足很重要，这可以防止之后出现“崩溃”。因此，可以尝试对 `SNES` 使用较严格的容差，在可能时使用直接线性求解器（`PCType`，对应 `PCLU`），并减小时间步长（或针对自适应时间步进收紧 `TS` 容差）。

### PETSc 能处理 Hermitian 矩阵吗？

PETSc 对 Hermitian 矩阵的支持有限。许多运算和求解器适用于对称（`MATSBAIJ`）矩阵以及转置矩阵上的运算，但对 Hermitian 矩阵和 Hermitian 转置（复共轭转置）运算几乎没有直接支持。有 `KSPSolveTranspose()` 可用于求解线性系统的转置，但没有 `KSPSolveHermitian()`。

用于创建已知的 Hermitian 矩阵：

- `MatCreateNormalHermitian()`
- `MatCreateHermitianTranspose()`

用于确定或设置现有矩阵的 Hermitian 状态：

- `MatIsHermitian()`
- `MatIsHermitianKnown()`
- `MatIsStructurallySymmetric()`
- `MatIsSymmetricKnown()`
- `MatIsSymmetric()`
- `MatSetOption()`（与 `MAT_SYMMETRIC` 或 `MAT_HERMITIAN` 一起使用，向 PETSc 声明属于其中一种情况）。

用于对已知的 Hermitian 矩阵执行矩阵运算（注意，常规的 `Mat` 函数（如 `MatMult()`）当然也可用于 Hermitian 矩阵）：

- `MatMultHermitianTranspose()`
- `MatMultHermitianTransposeAdd()`（支持非常有限）

### 如何组装一批相似的矩阵？

你可以先添加所有矩阵共有的值，然后使用 `MatStoreValues()` 暂存这些公共值。每次迭代时调用 `MatRetrieveValues()`，然后设置矩阵中的特有值并进行组装。

### 能否调整 PETSc 矩阵或向量的大小，或改变其尺寸？

不能。一旦向量或矩阵的大小已设定，并且矩阵或向量已完全可用，就无法更改矩阵或向量的大小，也无法更改它们所在的处理器数量。可以创建新向量，并复制旧向量中的值，例如使用 `VecScatterCreate()`。

### 如何使用 MUMPS 计算稀疏矩阵的零空间？

假设已有一个矩阵 $A$，你想求其零空间 $V$：

```
Mat      F, work, V;
PetscInt N, rows;

/* Determine factorability */
PetscCall(MatGetFactor(A, MATSOLVERMUMPS, MAT_FACTOR_LU, &F));
PetscCall(MatGetLocalSize(A, &rows, NULL));

/* Set MUMPS options, see MUMPS documentation for more information */
PetscCall(MatMumpsSetIcntl(F, 24, 1));
PetscCall(MatMumpsSetIcntl(F, 25, 1));

/* Perform factorization */
PetscCall(MatLUFactorSymbolic(F, A, NULL, NULL, NULL));
PetscCall(MatLUFactorNumeric(F, A, NULL));

/* This is the dimension of the null space */
PetscCall(MatMumpsGetInfog(F, 28, &N));

/* This will contain the null space in the columns */
PetscCall(MatCreateDense(comm, rows, N, PETSC_DETERMINE, PETSC_DETERMINE, NULL, &V));

PetscCall(MatDuplicate(V, MAT_DO_NOT_COPY_VALUES, &work));
PetscCall(MatMatSolve(F, work, V));
```

______________________________________________________________________

## 执行

### PETSc 可执行文件非常大，链接时间也非常长

:::{note}
更多信息请参见 {ref}`shared libraries section <doc_faq_sharedlibs>`。
:::

我们也觉得这很烦人。在大多数机器上，PETSc 可以使用共享库，因此可执行文件应该小得多；运行 `configure` 时加上额外选项 `--with-shared-libraries`（这是默认设置）。此外，如果有空间，在机器的 `/tmp` 磁盘或类似本地磁盘上编译和链接 PETSc，而不是通过网络进行，会快得多。

### PETSc 的 `-help` 选项如何工作？为什么它对不同程序有所不同？

与选项数据库交互有 2 种方式：

- `PetscOptionsGetXXX()`，其中 `XXX` 是某种类型或数据结构（例如 `PetscOptionsGetBool()` 或 `PetscOptionsGetScalarArray()`）。这是经典的“getter”函数，它查询命令行选项中匹配的选项名，并返回指定的值。
- `PetscOptionsXXX()`，其中 `XXX` 是某种类型或数据结构（例如 `PetscOptionsBool()` 或 `PetscOptionsScalarArray()`）。这是所谓的“provider”函数。它先将选项名记录到已遇到选项的内部列表中，然后调用 `PetscOptionsGetXXX()` 查询该选项的状态。

虽然用户通常使用第一种选项，但开发者会*始终*使用第二种
（provider）函数变体。因此，随着程序运行，它会构建一个已遇到选项名的列表，随后这些选项名会**按照它们在根进程上出现的顺序**打印出来。不同程序在 PETSc 源代码中可能走不同路径，因此会遇到不同的 provider，从而产生不同的 `-help` 输出。

选项按块打印，每个 `PetscOptionsBegin()` / `PetscOptionsEnd()` 对对应一个块，每个块属于某个手册小节，例如 `KSP`、`SNES`、`Mat` 或 `Sys`。向 `-help` 传递一个或多个小节名构成的逗号分隔列表（例如 `-help ksp` 或 `-help ksp,snes`），只会打印这些小节中的块。匹配忽略大小写。未指定任何手册章节的帮助输出永远不会被选中，因此 `-help mansec` 打印的内容少于普通的 `-help`，绝不会更多。在块之外注册的选项确实会指定小节：通过 `PetscBagRegisterInt()` 及其他 `PetscBagRegister` 例程注册的选项属于 `Bag` 小节，因此 `-help bag` 会选择它们。这涵盖 PETSc 自身打印的帮助；应用程序代码在调用 `PetscOptionsHasHelp()` 后自行打印的帮助不受此限制。

一个选项只属于一个手册章节，即注册它的代码块所属的章节，而不是它所控制行为的对象所属的章节。特别地，对象创建的查看器选项（例如 `-ksp_monitor` 和 `-ksp_view`）由 `PetscViewer` 机制注册，因此属于 `Viewer` 章节：`-help ksp` 不会列出它们，`-help viewer` 会为运行中的每个对象列出它们，而 `-help ksp,viewer` 则两者都给出。而要让 `-ksp_monitor` 同时显示在 `ksp` 和 `viewer` 下，就需要一个选项携带多个手册章节，而 PETSc 不支持这一点。

由于 `-help` 也接受逻辑值，恰好为 `0`、`no`、`false` 或 `off` 的值会关闭帮助输出，而 `1`、`yes`、`true` 或 `on` 会开启帮助输出，而不是命名一个小节；`intro` 也以相同方式保留，因为 `-help intro` 会打印示例说明和 PETSc 版本并退出。这些解读仅在值恰好是这些词之一时适用，因此这样命名的小节仍可作为逗号分隔列表的一部分被选中，如 `-help 0,ksp` 所示。PETSc 没有以这种方式命名的手册小节，因此只有在自己的代码中使用这样的小节名时才有影响。

### PETSc 为我的程序提供了太多选项，很难把它们理清楚。

使用选项 `-help` 运行 PETSc 程序会打印出许多选项。要打印程序中已指定的选项，可使用 `-options_left` 打印用户指定但程序实际未使用的任何选项，以及所有已使用的选项；这有助于检测拼写错误。PETSc 网站的右上角有一个搜索选项，可以快速找到大多数 PETSc 问题的答案。

### PETSc 自动处理并行 PDE 求解器中的许多细节。我怎样才能理解程序内部实际发生了什么？

可以使用选项 `-info` 获取有关求解过程的更多细节。选项 `-log_view` 提供有关求解过程各阶段所耗时间分布的细节。可以使用 `-ts_view`、`-snes_view` 或 `-ksp_view` 运行，以查看正在使用的求解器选项。使用 `-ts_monitor`、`-snes_monitor` 或 `-ksp_monitor` 运行，以观察方法的收敛情况。`-snes_converged_reason` 和 `-ksp_converged_reason` 将指示求解器是否收敛以及收敛原因。

### 组装大型稀疏矩阵需要很长时间。我可以做些什么来加快这个过程？或者 MatSetValues() 太慢了；我该如何加速它？

你可能需要进行预分配，如 {any}`sec_matsparse` 中所述。另请参阅用户手册的 {ref}`performance chapter <ch_performance>`。

对于 GPU（甚至 CPU），你可以使用 `MatSetPreallocationCOO()` 和 `MatSetValuesCOO()` 来更快地组装。

### 如何使用 PETSc 生成性能摘要？

在运行时使用此选项：

-l

og_view

为你的程序输出全面的计时、内存消耗和通信摘要。有关如何解读摘要数据的信息，请参阅用户手册的 {ref}`profiling chapter <ch_profiling>`。

### 我如何知道多重网格求解器/预条件器每一层所花费的时间？

使用 `-log_view` 和 `-pc_mg_log` 运行

### 我从哪里获取示例的输入矩阵？

有些示例使用 `$DATAFILESPATH/matrices/medium` 和其他文件。这些 PETSc 二进制格式的测试矩阵可在 [datafiles repository](https://gitlab.com/petsc/datafiles) 中找到。

### 当我将一些矩阵和向量转储为二进制时，似乎会生成一些带有 `.info` 扩展名的空文件。这些是怎么回事？

PETSc 二进制查看器会将一些额外信息（如矩阵块大小）写入 `.info` 文件。这没有害处，但如果你*真的*不喜欢，可以使用 `-viewer_binary_skip_info` 或 `PetscViewerBinarySkipInfo()`。

:::{note}
你需要先调用 `PetscViewerBinarySkipInfo()`，然后再调用 `PetscViewerFileSetName()`。换言之，**不能**直接使用 `PetscViewerBinaryOpen()`。
:::

### 为什么我的并行求解器比串行求解器慢，或者加速效果很差？

这可能有多种原因：

1. 请确保确实是 `KSPSolve()` 中的时间更慢（通过使用 `-log_view` 运行代码来确认）。较慢的时间通常出现在生成矩阵或其他操作中。
2. 每个进程必须有足够的工作量来抵消通信时间。我们建议每个进程至少约 10,000 个未知量，这是绝对最低值；最好达到 20,000 或更多。使用多个 GPU 时这一点更加明显，此时每个 GPU 需要数百万个未知量。
3. 请确保 {ref}`communication speed of the parallel computer <doc_faq_general_parallel>` 对于并行求解器来说足够好。
4. 将并行求解器的求解器迭代次数与串行求解器进行比较。大多数预条件器在更多进程上使用时需要更多迭代，对于块 Jacobi（默认并行预条件器）尤其如此。你可以尝试 `-pc_type asm`（`PCASM`），在更多进程上它的迭代次数扩展性稍好一些。你也可以考虑多重网格预条件器，例如 `PCMG` 或 `PCHYPRE` 中的 BoomerAMG。

(doc_faq_pipelined)=

### 要使流水线求解器高效执行，需要哪些步骤？

像 `KSPPGMRES`、`KSPPIPECG`、`KSPPIPECR` 和 `KSPGROPPCG` 这样的流水线求解器可能需要特殊的 MPI 配置，才能有效地将归约与计算重叠。通常，这需要 MPI-3 实现、支持多线程的实现，以及使用“进度线程”。有关更多详细信息，请咨询供应商或计算设施提供的文档。

- Cray MPI MPT-5.6 MPI-3：通过将 `$MPICH_MAX_THREAD_SAFETY` 设置为 "multiple" 以支持线程，并加上 `$MPICH_ASYNC_PROGRESS` 或 `$MPICH_NEMESIS_ASYNC_PROGRESS`。例如：
  ```console
  $ export MPICH_MAX_THREAD_SAFETY=multiple
  $ export MPICH_ASYNC_PROGRESS=1
  $ export MPICH_NEMESIS_ASYNC_PROGRESS=1
  ```

- MPICH 3.0 及更高版本实现了 MPI-3 标准，并且默认配置支持使用线程。进度线程的使用通过设置环境变量 `$MPICH_ASYNC_PROGRESS` 来配置。例如：
  ```console
  $ export MPICH_ASYNC_PROGRESS=1
  ```

### 在使用 PETSc 的单精度模式（`--with-precision=single`，当运行 `configure` 时）时，操作是以单精度还是双精度完成的？

PETSc 在执行计算之前**不会**对单精度到双精度进行任何显式转换；会发生什么取决于硬件和编译器。例如，编译器可能选择将单精度数字放入通常的双精度寄存器，然后使用通常的双精度浮点单元。或者它可能使用直接作用于单精度数字的 SSE2 指令。有时会做出什么决定有点令人费解。在某些情况下，可能有编译器标志会影响这一点。

### 为什么牛顿法（SNES）不收敛，或收敛缓慢？

牛顿法可能因多种原因不收敛，以下是一些最常见的原因：

- 雅可比矩阵不正确（或在串行中正确但在并行中不正确）。
- 线性系统 {ref}`not solved <doc_faq_execution_kspconv>` 或求解精度不够。
- 雅可比系统存在线性求解器未处理的奇异性。
- 函数求值例程中存在缺陷。
- 函数不连续或没有连续的一阶导数（例如相变或 TVD 限制器）。
- 方程可能无解（例如出现极限环而不是稳态），或者在初始猜测与稳态之间存在“山丘”（例如反应物必须先点燃并燃烧才能达到稳态，但燃烧期间的稳态残差会更大）。

以下是一些帮助调试牛顿法不收敛的方法：

- 在单处理器上运行，以查看问题是否仅出现在并行情况下。

- 使用 `-info` 运行，以获取有关求解过程的更详细信息。

- 使用以下选项运行

  ```text
  -snes_monitor -ksp_monitor_true_residual -snes_converged_reason -ksp_converged_reason
  ```

  - 如果线性求解不收敛，请检查雅可比矩阵是否正确，然后参见 {ref}`this question <doc_faq_execution_kspconv>`。
  - 如果预处理残差收敛但真实残差未收敛，则预条件器可能是奇异的。
  - 如果线性求解收敛良好但线搜索失败，则雅可比矩阵可能不正确。

- 使用 `-pc_type lu` 或 `-pc_type svd` 运行，以查看问题是否出在较差的线性求解器。

- 使用 `-mat_view` 或 `-mat_view draw` 运行，以查看雅可比矩阵是否合理。

- 使用 `-snes_test_jacobian -snes_test_jacobian_view` 运行，以查看所用的雅可比矩阵是否错误。添加 `-mat_fd_type ds` 时比较输出，以查看结果是否对差分参数的选择敏感。

- 使用 `-snes_mf_operator -pc_type lu` 运行，以检查你正在使用的雅可比矩阵是否正确。如果问题规模太大，无法直接求解，请尝试

  ```text
  -snes_mf_operator -pc_type ksp -ksp_ksp_rtol 1e-12.
  ```

  比较添加 `-mat_mffd_type ds` 时的输出，以判断结果是否对差分参数的选择敏感。

- 使用 `-snes_linesearch_monitor` 运行，以检查线搜索是否失败（这通常表明雅可比矩阵有问题）。在 PETSc 3.1 及更早版本中使用 `-info`，在 PETSc 3.2 中使用 `-snes_ls_monitor`，在 PETSc 3.3 及更高版本中使用 `-snes_linesearch_monitor`。

如果上述检查都通过，以下是一些有助于牛顿迭代过程的方法：

- 使用网格序列运行（`-snes_grid_sequence`；如果你处理的是 `DM`，只需这个即可），以便在更细的网格上生成更好的初始猜测。

- 使用四倍精度运行，即

  ```console
  $ ./configure --with-precision=__float128 --download-f2cblaslapack
  ```

  :::{note}
  四倍精度需要 PETSc 3.2 及更高版本，以及较新版本的 GNU 编译器。
  :::

- 改变单位（无量纲化）、边界条件缩放或公式表述，使雅可比矩阵的条件数更好。参见 [Buckingham pi theorem](https://en.wikipedia.org/wiki/Buckingham_%CF%80_theorem) 和 [Dimensional and Scaling Analysis](https://epubs.siam.org/doi/pdf/10.1137/16M1107127)。

- 平滑函数中一阶导数不连续的特征（当残差评估中存在“if”语句时经常出现，例如相变或 TVD 限制器）。如果不连续性至关重要，请使用变分不等式求解器（`SNESVINEWTONRSLS`）。

- 尝试信赖域方法（`-ts_type tr`，可能需要调整参数）。

- 从已知解的点出发，使用某个延拓参数运行；对于稳态问题，参见 `TSPSEUDO`。

- 有一些同伦求解器软件包（如 PHCpack）可以求出所有可能的解
  （并告诉你它已找到全部解），但这些软件包不可扩展，只能求解小规模问题。

(doc_faq_execution_kspconv)=

### 为什么线性求解器（KSP）不收敛，或收敛缓慢？

:::{tip}
在试图弄清某个方法为何不收敛时，请始终使用 `-ksp_converged_reason -ksp_monitor_true_residual` 运行！
:::

KSP 不收敛的常见原因有：

- 对非对称问题使用了对称方法。

- 方程意外奇异（例如忘记施加边界条件）。请使用 `-pc_type svd -pc_svd_monitor` 对小问题进行检查。

- 这些方程是有意奇异的（例如常数零空间），但没有告知 Krylov 方法，参见 `MatSetNullSpace()`。任何奇异性变化都要告知你本地的 Krylov 子空间求解器。否则，将立即吊销你的计算和键盘操作许可证，并受到最近的 Krylov 子空间方法代表的严厉训斥。

- 这些方程有意设置为奇异方程，并使用了 `MatSetNullSpace()`，但右端项不相容。你可能需要先对右端项调用 `MatNullSpaceRemove()`，再调用 `KSPSolve()`。参见 `MatSetTransposeNullSpace()`。

- 这些方程是不定的，因此标准预条件器不起作用。通常你可以从物理上知道这一点，但也可以用以下方式检查：

  ```text
  -ksp_compute_eigenvalues -ksp_gmres_restart 1000 -pc_type none
  ```

  对于简单的鞍点问题，可以尝试

  ```text
  -pc_type fieldsplit -pc_fieldsplit_type schur -pc_fieldsplit_detect_saddle_point
  ```

  对于更困难的问题，请查阅文献以寻找稳健的方法，如果你想获得关于如何实现这些方法的建议，可以询问 <mailto:petsc-users@mcs.anl.gov> 或 <mailto:petsc-maint@mcs.anl.gov>。

- 如果该方法在预条件残差上收敛，但在真实残差上不收敛，那么预条件器很可能是奇异的或接近奇异。这在鞍点问题中很常见
  （例如不可压缩流）或强非对称算子（例如具有大时间步长的低马赫数双曲问题）。

- 预条件器太弱或不稳定。看看 `-pc_type asm -sub_pc_type lu` 是否能提高收敛速度。如果 GMRES 在重启时损失了太多进展，看看更长的重启是否对 `-ksp_gmres_restart 300` 有帮助。如果有转置可用，尝试 `-ksp_type bcgs` 或其他不需要重启的方法。

  :::{note}
  遗憾的是，使用这些方法时收敛往往很不稳定。
  :::

- 预条件器是非线性的（例如嵌套迭代求解），请尝试 `-ksp_type fgmres` 或 `-ksp_type gcr`。

- 你正在使用几何多重网格，但某些方程（通常是边界条件）在各层之间没有以相容的方式缩放。请尝试 `-pc_mg_galerkin`，以代数方式构造一个正确缩放的粗层算子，或者确保所有方程都以相同方式缩放（如果你希望使用重新离散化的粗层）。

- 矩阵非常病态。检查 {ref}`condition number <doc_faq_usage_condnum>`。

  - 尝试通过选择各分量/边界条件的相对缩放来改善它。
  - 也许可以改变问题的表述形式，以产生更友好的代数方程。

- 改变单位（无量纲化）、边界条件缩放或公式表述，使雅可比矩阵的条件数更好。参见 [Buckingham pi theorem](https://en.wikipedia.org/wiki/Buckingham_%CF%80_theorem) 和 [Dimensional and Scaling Analysis](https://epubs.siam.org/doi/pdf/10.1137/16M1107127)。

- 经典 Gram-Schmidt 正变得不稳定，请尝试 `-ksp_orthogonalization mgs`，或使用以不同方式正交化的方法，例如 `-ksp_type gcr`。

### 我收到错误消息：Actual argument at (1) to assumed-type dummy is of derived type with type-bound or FINAL procedures

使用以下代码片段：

```fortran
module context_module
#include petsc/finclude/petsc.h
use petsc
implicit none
private
type, public ::  context_type
  private
  PetscInt :: foo
contains
  procedure, public :: init => context_init
end type context_type
contains
subroutine context_init(self, foo)
  class(context_type), intent(in out) :: self
  PetscInt, intent(in) :: foo
  self%foo = foo
end subroutine context_init
end module context_module

!------------------------------------------------------------------------

program test_snes
use,intrinsic :: iso_c_binding
use petsc
use context_module
implicit none

SNES :: snes
type(context_type),target :: context
type(c_ptr) :: contextOut
PetscErrorCode :: ierr

call PetscInitialize(PETSC_NULL_CHARACTER, ierr)
call SNESCreate(PETSC_COMM_WORLD, snes, ierr)
call context%init(1)

contextOut = c_loc(context) ! contextOut is a C pointer on context

call SNESSetConvergenceTest(snes, convergence, contextOut, PETSC_NULL_FUNCTION, ierr)

call SNESDestroy(snes, ierr)
call PetscFinalize(ierr)

contains

subroutine convergence(snes, num_iterations, xnorm, pnorm,fnorm, reason, contextIn, ierr)
SNES, intent(in) :: snes

PetscInt, intent(in) :: num_iterations
PetscReal, intent(in) :: xnorm, pnorm, fnorm
SNESConvergedReason, intent(out) :: reason
type(c_ptr), intent(in out) :: contextIn
type(context_type), pointer :: context
PetscErrorCode, intent(out) :: ierr

call c_f_pointer(contextIn,context)  ! convert the C pointer to a Fortran pointer to use context as in the main program
reason = 0
ierr = 0
end subroutine convergence
end program test_snes
```

### 在 C++ 中，程序结束时在 `VecDestroy()`（或其他某个 PETSc 对象）上发生崩溃

当 C++ 类的析构函数在程序结束时、`PetscFinalize()` 之后被自动调用时，就可能发生这种情况。使用以下代码片段：

```
main()
{
  PetscCall(PetscInitialize());
  {
    your variables
    your code

    ...   /* all your destructors are called here automatically by C++ so they work correctly */
  }
  PetscCall(PetscFinalize());
  return 0
}
```

______________________________________________________________________

## 调试

### 消息 hwloc/linux: Ignoring PCI device with non-16bit domain 是什么意思？

这是由某些 MPI 实现所使用的 hwloc 库打印的。可以忽略。要防止该消息总是被打印，请将环境变量 `HWLOC_HIDE_ERRORS` 设置为 2。例如

```
export HWLOC_HIDE_ERRORS=2
```

可以将其添加到你的登录配置文件（例如 `~/.bashrc`）中。

### 如何关闭 PETSc 的信号处理，以便使用 `-C` 选项（在 `xlf` 上）？

在调用 `PetscInitialize()` 之后立即调用 `PetscPopSignalHandler()`。

一些 Fortran 编译器，包括 IBM xlf、xlF 等编译器，有一个编译选项
（IBM 的为 `-C`），该选项会使 Fortran 中的所有数组访问都检查是否越界。这是一个很好的特性，但确实要求显式设置数组维度，而不是使用 \*。

### 如果 `-start_in_debugger` 在我的机器上不起作用，我该如何调试？

脚本 <https://github.com/Azrael3000/tmpi> 可用于使用 tmux 在调试器中运行多个 MPI 进程。

在较新的 macOS 机器上——必须属于管理员组才能使用调试器。

在较新的 Ubuntu Linux 机器上，必须用 `ptrace_scope` 禁用

```console
$ sudo echo 0 > /proc/sys/kernel/yama/ptrace_scope
```

才能使调试器启动正常工作。

如果 `-start_in_debugger` 在你的操作系统上不起作用，对于单处理器作业，可直接尝试调试器，例如：`gdb ex1`。你也可以使用 [TotalView](https://totalview.io/products/totalview)，它是一个很好的图形化并行调试器。

### 如何查看我的代码卡在哪里？

你可以使用 `-start_in_debugger` 选项在调试器中启动所有进程（每个进程都会在自己的 xterm 中启动），或者在 [TotalView](https://totalview.io/products/totalview) 中运行。然后，在每个 xterm 中使用 `cont`（表示继续）。一旦确定程序已经挂起，就在每个 xterm 中按 control-c，然后使用 'where' 打印每个进程的堆栈跟踪。

### 在调试器中如何检查 PETSc 向量和矩阵的值？

我将用 `gdb` 说明这一点，但在其他调试器上应该类似。你可以通过获取数组来直接查看本地 `Vec` 值。对于 `Vec` 类型的 v，我们可以使用以下方式打印所有本地值：

```console
(gdb) p ((Vec_Seq*) v->data)->array[0]@v->map.n
```

然而，对于矩阵，这会变得复杂得多。因此，建议使用默认查看器来查看该对象。对于 `Vec` 类型的 v 和 `Mat` 类型的 m，可以这样做：

```console
(gdb) call VecView(v, 0)
(gdb) call MatView(m, 0)
```

或者使用 `MPI_COMM_WORLD` 之外的通信器：

```console
(gdb) call MatView(m, PETSC_VIEWER_STDOUT_(m->comm))
```

Totalview 8.8.0+ 有一项新功能，允许库提供自己的代码，以便在调试器中显示对象。因此，理论上每个 PETSc 对象（`Vec`、`Mat` 等）都可以有自定义代码来打印对象中的值。我们只为 `Vec` 和 `Mat` 的最基本显示实现了这一点。有关如何编写这些代码的示例，请参见例程 `TV_display_type()`（位于 `src/vec/vec/interface/vector.c` 中）。如果你想添加更多内容，请联系我们。

### 如何找到诸如非数（NaN）或无穷大之类的浮点异常的原因？

定位浮点异常的最佳方法是使用调试器。在受支持的架构上（包括 Linux 和基于 glibc 的系统），只需在调试器中运行，并向 PETSc 应用程序传递 `-fp_trap`。这将激活信号异常，调试器会在首次除以零或以其他方式生成异常的行处中断。

如果不使用调试器，在调试模式下使用 `-fp_trap` 运行只能确定发生错误的函数，而不能确定出错的行或异常类型。如果你的架构不支持 `-fp_trap`，请查阅调试器的文档，因为很可能有办法让它捕获异常。

(error_libimf)=

### 加载共享库时出错：libimf.so：无法打开共享对象文件：没有那个文件或目录

在运行应用程序之前，加载用于构建 PETSc 的 Intel 编译器环境。在受管系统上，加载相应的编译器模块。对于 Intel oneAPI 安装，根据安装布局，执行 source `setvars.sh` 或 `oneapi-vars.sh`；参见 Intel 的 [环境设置说明](https://www.intel.com/content/www/us/en/docs/oneapi/programming-guide/2024-0/use-the-setvars-script-with-linux-or-macos.html)。请将此设置也包含在批处理脚本中，因为它们可能不会读取交互式 shell 的初始化文件。

(object_type_not_set)=

### “Object Type Not Set: Argument # N”是什么意思？

对 PETSc 对象的许多操作要求在执行操作之前设置对象的具体类型。在发起导致错误的调用之前，必须调用 `XXXSetType()` 或 `XXXSetFromOptions()`。例如

```
Mat A;

PetscCall(MatCreate(PETSC_COMM_WORLD, &A));
PetscCall(MatSetValues(A,....));
```

将无法工作。必须添加 `MatSetType()` 或 `MatSetFromOptions()`，然后再调用 `MatSetValues()`。也就是说

```
Mat A;

PetscCall(MatCreate(PETSC_COMM_WORLD, &A));

PetscCall(MatSetType(A, MATAIJ));
/* Will override MatSetType() */
PetscCall(MatSetFromOptions());

PetscCall(MatSetValues(A,....));
```

(split_ownership)=

### 在 `PetscSplitOwnership()` 中检测到的关于“sum of local lengths ...”的错误是什么意思？

在先前对 `VecSetSizes()`、`MatSetSizes()`、`VecCreateXXX()` 或 `MatCreateXXX()` 的调用中，你传入的本地大小和全局大小对于正确的处理器数量并不合理。例如，如果你传入本地大小 2 和全局大小 100，并在两个处理器上运行，这无法工作，因为本地大小之和为 4，而不是 100。

(valgrind)=

### “corrupt argument”或“caught signal”或“SEGV”或“segmentation violation”或“bus error”是什么意思？我可以使用 Valgrind 或 CUDA Compute Sanitizer 来调试内存损坏问题吗？

有时它可能表示函数的某个参数无效。在 Fortran 中，这可能是由于在调用时忘记列出某个参数，尤其是最后的 `PetscErrorCode` 参数。

否则通常是由内存损坏引起的，即代码在某处写入时超出了数组边界。要追踪此问题，请使用 `-malloc_debug` 选项重新运行代码的调试版本。有时代码可能只在使用优化版本时崩溃，这种情况下请使用 `-malloc_debug` 运行优化版本。如果确定问题源于内存损坏，可以在崩溃位置附近的代码中放入 CHKMEMQ 宏，以确定具体是哪一行导致了问题。

如果 `-malloc_debug` 没有帮助：在 NVIDIA CUDA 系统上，您可以使用 <https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/index.html>，例如 `compute-sanitizer --tool memcheck [sanitizer_options] app_name [app_options]`。

如果 `-malloc_debug` 没有帮助：在 GNU/Linux（不是 macOS 机器）上，可以使用 [valgrind](http://valgrind.org)。请按照以下说明操作：

1. `configure` PETSc，并使用 `--download-mpich --with-debugging`（您可以使用其他 MPI 实现，但大多数会产生虚假的 Valgrind 消息）

2. 使用此版本的 PETSc 编译您的应用程序代码。

3. 使用 Valgrind 运行。

   ```console
   $ mpiexec -n NPROC valgrind --tool=memcheck -q --num-callers=20 \
   --suppressions=$PETSC_DIR/share/petsc/suppressions/valgrind \
   --log-file=valgrind.log.%p PETSCPROGRAMNAME -malloc off PROGRAMOPTIONS
   ```

:::{note}
- 选项 `--with-debugging` 使 valgrind 能够给出包含额外源文件:行号信息的堆栈跟踪。
- 启用选项 `--download-mpich` 时，valgrind 不会报告问题；其他 MPI 构建则会让 valgrind 报告问题。
- 使用构建 PETSc 时所用 MPI 安装中的 `mpiexec`。对于使用 `--download-mpich` 的就地构建，它通常是 `$PETSC_DIR/$PETSC_ARCH/bin/mpiexec`。
- 选项 `--log-file=valgrind.log.%p` 告诉 valgrind 将每个进程的输出存储到不同的文件 \[as 中；%p 即 PID，对每个 MPI 进程都不同。
:::

您也可以考虑使用 <http://drmemory.org>，它支持 GNU/Linux、Apple Mac OS 和 Microsoft Windows 机器。（注意：我们自己尚未尝试过）。

(zeropivot)=

### “在 LU 分解中检测到零主元”是什么意思？

LU、ILU、Cholesky 或 ICC 稀疏分解中出现零主元并不总是意味着矩阵奇异。您可以使用

```text
-pc_factor_shift_type nonzero -pc_factor_shift_amount [amount]
```

或

```text
-pc_factor_shift_type positive_definite -[level]_pc_factor_shift_type nonzero
 -pc_factor_shift_amount [amount]
```

或

```text
-[level]_pc_factor_shift_type positive_definite
```

来防止零主元。[level] 在 bjacobi 或 ASM 预条件器的每个单独块中使用 lu、ilu、cholesky 或 icc 时为 “sub”。[level] 在多重网格光滑器内部或粗网格求解器中使用 lu、ilu、cholesky 或 icc 时为 “mg_levels” 或 “mg_coarse”。参见 `PCFactorSetShiftType()`、`PCFactorSetShiftAmount()`。

如果矩阵奇异，也可能发生此错误；有关如何处理，请参见 `MatSetNullSpace()`。如果此错误发生在矩阵的第零行，则很可能是生成矩阵的代码中存在错误。

### 您创建了绘图窗口或 `PETSCVIEWERDRAW` 窗口，或者使用了选项 `-ksp_monitor draw::draw_lg` 或 `-snes_monitor draw::draw_lg`，程序似乎运行正常，但窗口从未打开。

这些库在编译时未包含对 X 窗口的支持。请确保 `configure` 是使用选项 `--with-x` 运行的。

### 程序在运行过程中似乎占用的内存越来越多，即使您认为自己并没有分配更多内存。

可能出现以下某些情况：

- 您正在创建新的 PETSc 对象，却从不释放它们。
- PETSc 或您的代码中存在内存泄漏。
- 一些更隐蔽的情况：（如果您使用 Fortran）。在 Fortran 中声明大数组时，操作系统不会为该数组分配所有内存页，直到您开始使用数组中的不同位置。因此，在代码中，如果每一步都开始使用数组中更靠后的值，那么按 `ps` 或 `top` 的测量结果，虚拟内存使用量会“持续”增加。
- 您正在使用 `-log`、`-log_mpe` 或 `-log_all` 选项运行。使用这些选项时，大量日志信息会存储在内存中，直到运行结束。
- 您正在链接 MPI 性能分析库；这些库会导致记录所有 MPI 活动。另一个症状是，在运行结束时程序可能会打印一些关于写入日志文件的消息。

以下内容可能有帮助：

- 使用 `-malloc_debug` 选项和 `-malloc_view` 运行。或者在代码中各处加入 `PetscMallocDump()` 和 `PetscMallocView()`，以跟踪已分配但之后未释放的内存。使用命令 `PetscMallocGetCurrentUsage()` 和 `PetscMemoryGetCurrentUsage()` 监控已分配的内存，并使用 `PetscMallocGetMaximumUsage()` 和 `PetscMemoryGetMaximumUsage()` 监控代码运行过程中使用的总内存。
- 这只是 Unix 的工作方式，并无害处。
- 不要使用 `-log`、`-log_mpe` 或 `-log_all` 选项，或者使用 `PetscLogEventDeactivate()` 或 `PetscLogEventDeactivateClass()` 来关闭特定事件的日志记录。
- 确保不要与 MPI 性能分析库链接。

### 调用 `MatPartitioningApply()` 时会收到消息“Error! Key 16615 Not Found”

您使用的矩阵图不是对称的。进行分区必须使用对称矩阵。

### 使用 GMRES 时，在重启处打印的第二个残差范数与第一个不匹配

I.e.

```text
26 KSP Residual norm 3.421544615851e-04
27 KSP Residual norm 2.973675659493e-04
28 KSP Residual norm 2.588642948270e-04
29 KSP Residual norm 2.268190747349e-04
30 KSP Residual norm 1.977245964368e-04
30 KSP Residual norm 1.994426291979e-04 <----- At restart the residual norm is printed a second time
```

这其实并不奇怪！GMRES 通过前几次迭代的残差范数与当前迭代计算量之间的递推关系，计算每次迭代的残差范数。它不通过直接 $\| b - A x^{n} \|$ 来计算。

有时，特别是矩阵病态，或通过差分计算矩阵-向量乘积时，GMRES 计算的残差范数开始偏离正确值。在重启时，我们直接计算残差范数，因此会出现“奇怪的东西”，即打印出的差异。如果漂移保持很小，则无害（不影响 GMRES 计算解的精度）。

如果使用更强大的预条件器，漂移通常会更小且不易察觉。或者，如果以无矩阵方式运行，可能需要调整无矩阵参数。

### 为什么某些 Krylov 方法似乎每次迭代打印两个残差范数？

I.e.

```text
1198 KSP Residual norm 1.366052062216e-04
1198 KSP Residual norm 1.931875025549e-04
1199 KSP Residual norm 1.366026406067e-04
1199 KSP Residual norm 1.931819426344e-04
```

某些 Krylov 方法（例如 `KSPTFQMR`）实际上在循环内部有一个大小为 2 的“子迭代”。两个子步各自有矩阵向量乘积和预条件器应用，并更新残差近似。这就是为什么会出现这种“有趣”的输出，看起来每次迭代有两个残差范数。也可以将其视为迭代次数加倍。

### 无法定位 PETSc 动态库 `libpetsc`

使用 DYNAMIC 库时——库安装后不能移动。这也可能发生在集群上——（运行）节点上的路径与（编译）前端不同。**不要使用动态库和共享库**。运行 `configure` 时使用 `--with-shared-libraries=0 --with-dynamic-loading=0`。

:::{important}
此选项已在 PETSc v3.5 中移除
:::

### 如何确定是哪个 PETSc 更新破坏了我的代码？

如果在某个时刻（在 PETSc 代码历史中）您有一个可工作的代码——但最新的 PETSc 代码破坏了它，则可以确定可能导致此行为的 PETSc 代码更改。可通过以下方式实现：

- 使用 Git 访问 PETSc 源代码
- 知道已知可工作版本的 PETSc 的 Git 提交
- 知道已知损坏版本的 PETSc 的 Git 提交
- 使用 Git 的 [bisect](https://mirrors.edge.kernel.org/pub/software/scm/git/docs/git-bisect.html) 功能

Git bisect 可按如下方式进行：

1. 获取 PETSc 开发（git 中的 main 分支）源代码

   ```console
   $ git clone https://gitlab.com/petsc/petsc.git
   ```

2. 找到好的和坏的标记以开始二分过程。可以通过检查 `git log` 或 `gitk` 或 <https://gitlab.com/petsc/petsc> 或 petsc-release 克隆的 Web 历史来完成。假设已知坏提交是 21af4baa815c，已知好提交是 5ae5ab319844。

3. 使用这些已知修订开始二分过程。构建 PETSc，并测试代码以确认已知的好/坏行为：

   ```console
   $ git bisect start 21af4baa815c 5ae5ab319844
   ```

   构建/测试，可能发现这个新状态是坏的

   ```console
   $ git bisect bad
   ```

   构建/测试，可能发现这个状态是好的

   ```console
   $ git bisect good
   ```

   现在直到完成——继续二分、构建 PETSc，并用它测试代码，确定代码是否工作。经过大约 5-15 次迭代后，`git bisect` 将精确定位导致应用程序行为差异的确切代码更改。

:::{tip}
更多调试技巧请参见 [git-bisect(1)](https://mirrors.edge.kernel.org/pub/software/scm/git/docs/git-bisect.html) 和 [Git Book 的调试章节](https://git-scm.com/book/en/Git-Tools-Debugging-with-Git)。
:::

### 如何修复“PMIX Error: error in file gds_ds12_lock_pthread.c”错误？

这似乎是使用 Open MPI 和带线程的 OpenBLAS（或其他使用线程的软件包）时出现的错误。

```console
$ export PMIX_MCA_gds=hash
```

应该能解决该问题。

______________________________________________________________________

(doc_faq_sharedlibs)=

## 共享库

### 我可以将 PETSc 库安装为共享库吗？

可以。使用

```console
$ ./configure --with-shared-libraries
```

### 为什么应该使用共享库？

链接共享库时，共享库中的函数符号不会复制到可执行文件中。这样，可执行文件的大小比使用常规库时小得多。这有几方面好处：

- 创建多个可执行文件时节省磁盘空间
- 极大改善编译时间，因为编译器写入磁盘的文件（可执行文件）要小得多。

### 如何链接到 PETSc 共享库？

默认情况下，编译器应选择共享库而不是常规库。无需为此做特殊处理。

### 如果我想链接常规 `.a` 库文件怎么办？

必须使用选项 `--with-shared-libraries=0` 运行 `configure`（可以为此构建使用不同的 `$PETSC_ARCH`，以便轻松地在两者之间切换）。

### 如果我想将可执行文件移到另一台机器上，该怎么办？

你还需要能够访问新机器上的共享库。另一种选择是先删除共享库，然后创建可执行文件，从而构建不依赖共享库的可执行文件。

```{bibliography} /petsc.bib
:filter: docname in docnames
```

