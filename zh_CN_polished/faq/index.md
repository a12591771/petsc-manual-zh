(doc_faq)=

# 常见问题

```{contents} Table Of Contents
:backlinks: top
:local: true
```

______________________________________________________________________

## 一般问题

### 如何订阅 PETSc 邮件列表？

参见邮件列表{ref}`相关说明 <doc_mail>`

### 有哪些有用的数值计算书籍？

[Bueler，《PETSc 求解偏微分方程：使用 C 和 Python 进行数值求解》](https://my.siam.org/Store/Product/viewproduct/?ProductId=32850137)

[Oliveira 和 Stewart，《编写科学软件：良好风格指南》](https://www.cambridge.org/core/books/writing-scientific-software/23206704175AF868E43FE3FB399C2F53)

(doc_faq_general_parallel)=

### 使用 PETSc 需要什么样的并行计算机或集群？为什么加速效果不明显？

:::{important}
PETSc 可用于任何支持 MPI 的并行系统，但若要获得良好的性能，需要：

- 快速、**低延迟**的互连；任何以太网（即使是 10 GigE）都无法提供所需的性能。
- 较高的每核**内存**性能。每个核心都需要独享至少 2 GB/s 的内存带宽。大多数现代计算机的瓶颈并非计算速度，而是数据获取速度。
:::

要获得良好的性能，首先要了解计算机的硬件配置：有多少个计算节点（通常可理解为有多少块主板）、每个节点有多少个内存插槽、每个内存插槽对应多少个核心，以及每个插槽的内存带宽是多少。

如果你不了解这些信息，又可以使用 mpiexec 运行 MPI 程序（也就是说，没有批处理系统），请在 `$PETSC_DIR` 目录下运行：

```console
$ make streams [NPMAX=maximum_number_of_mpi_processes_you_plan_to_use]
```

此命令会汇总不同 MPI 进程数下的带宽，并给出可能达到的加速比。详细讨论请参见 {any}`ch_streams`。

如果你有批处理系统：

```console
$ cd $PETSC_DIR/src/benchmarks/streams
$ make MPIVersion
submit MPIVersion to the batch system a number of times with 1, 2, 3, etc. MPI processes
collecting all of the output from the runs into the single file scaling.log. Copy
scaling.log into the src/benchmarks/streams directory.
$ ./process.py createfile ; process.py
```

即使内存带宽充足，如果操作系统在不同核心之间迁移进程，性能也可能下降。将进程合理地绑定到核心或插槽（即把进程固定到指定的核心或内存插槽）可能会有所帮助。例如，可以使用少于核心数的进程，并将它们绑定到不同的插槽，让每个进程使用不同的内存总线：

- [使用 Hydra 进程管理器进行 MPICH2 进程绑定](https://github.com/pmodels/mpich/blob/main/doc/wiki/how_to/Using_the_Hydra_Process_Manager.md#process-core-binding]

  ```console
  $ mpiexec.hydra -n 4 --binding cpu:sockets
  ```

- [Open MPI 绑定](https://www.open-mpi.org/faq/?category=tuning#using-paffinity)

  ```console
  $ mpiexec -n 4 --map-by socket --bind-to socket --report-bindings
  ```

- `taskset`，属于 [util-linux](https://github.com/karelzak/util-linux) 软件包的一部分

  有关详情，请参阅 `man taskset`。务必为**你的**程序设置亲和性，**不要**为 `mpiexec` 程序设置。

- `numactl`

  除了设置任务亲和性，该工具还可以更改默认的内存亲和策略。在 Linux 上，默认策略是在内存发生缺页时（而不是调用 `malloc()` 时），尝试从与线程当前运行核心连接到同一内存总线的内存中分配。如果本地内存不可用，则会从其他位置分配，这可能导致严重的内存分布不均。

  选项 `--localalloc` 会在本地 NUMA 节点上分配内存，其作用类似于 `libnuma` 库中的 `numa_alloc_local()` 函数。选项 `--cpunodebind=nodes` 会将进程绑定到指定的 NUMA 节点（请注意，NUMA 节点的范围可能大于或小于一个 CPU 插槽；一个 NUMA 节点通常包含多个核心）。

  选项 `--physcpubind=cpus` 会将进程绑定到指定的处理器核心（编号依据 `/proc/cpuinfo`，因此启用超线程时也包括逻辑核心）。

  使用 Open MPI 时，你可以根据机器的 NUMA 层次结构和核心编号，利用环境变量 `OMPI_COMM_WORLD_LOCAL_RANK` 计算出相应的 NUMA 节点或处理器编号。不过，大多数情况下，让 mpiexec 或资源管理器设置亲和性会更简单。

### PETSc 使用什么许可证发布？

参见{ref}`许可文档 <doc_license>`。

### 为什么 PETSc 用 C 编写，而不是 Fortran 或 C++？

20 世纪 90 年代初做出这一决定时，C 语言使我们能够构建用于存储稀疏矩阵、求解器信息等内容的数据结构，而 Fortran 当时无法做到这一点。ANSI C 已形成完整标准，所有现代 C 编译器都支持该标准，而且 C 语言在不同机器上的表现一致。C++ 当时仍在发展，不同机器上的编译器也不尽相同。我们利用 C 函数指针实现数据封装和多态性，从而获得 C++ 的许多优点，而不必采用这种更庞大、更复杂的语言。用 C++ 编写 PETSc 也完全合理；但我们最终选择了 C。

### PETSc 的所有错误检查和日志记录会降低 PETSc 的效率吗？

不会

(doc_faq_maintenance_strats)=

### 这么小的团队是如何编写并维护 PETSc 这样庞大而优秀的软件包的？

1. **我们的工作效率很高**。

   - 我们使用功能强大的编辑器和编程环境。
   - 手册页由代码中的格式化注释自动生成，因此无需另行编写和维护手册页。
   - 我们在多种机器架构上对整个 PETSc 库进行持续集成测试。虽然没有任何缺陷检测流程能够做到万无一失，但这项工作能**显著降低**新增代码时意外引入缺陷的风险。每项新功能都**必须**通过包含数千项测试的测试套件，并经过正式的代码审查，才能纳入 PETSc。

2. **我们非常重视设计，并不断改进设计**

   - PETSc 作为一个软件包，应当易于使用、开发和维护。我们的准则是：编写代码时，要设想所有人都会使用它。

3. **我们愿意投入精力处理繁琐的工作**

   - 我们定期检查 PETSc，确保所有代码都符合接口设计。即使修正糟糕的设计决策需要大量修改，我们也不会因此将错就错；该改的代码，我们会认真修改。

4. **我们不断寻找并尝试新的设计思路**

   - 有用的思路就保留，其余的则舍弃。做这些决定时，我们考量的不只是性能，也包括**实用性**。

5. **函数名和变量名必须遵循严格的命名规范**

   - 命名规范甚至对大小写也有要求，目的是让人容易辨认特定对象或例程的名称。我们记性都不太好，因此，谨慎且一致的命名有助于减轻大脑有限的记忆负担。

6. **PETSc 的目录树经过精心设计，便于浏览整个软件包**

7. **我们有一套完善、可靠且响应迅速的缺陷报告机制**

   - 我们会定期查收发往 <mailto:petsc-maint@mcs.anl.gov> 的邮件，并以迅速、准确地回复为荣。电子邮件开销很小，而缺陷报告系统会归档所有已报告的问题及其修复方案，便于日后查找已发现问题的解决办法。

8. **我们运用强大的面向对象编程技术来控制 PETSc 的复杂性**

   - 数据封装可以隐藏复杂的数据格式或数据移动细节，并提供易于理解的抽象接口。因此，程序无法直接访问 `Mat` 对象的内部内容。
   - 多态性让程序行为的改变尽可能简单，也进一步将程序的*意图*与代码中*实际写出的内容*分离开来。无论矩阵是稠密还是稀疏、串行还是并行，都调用 `MatMult()`，而不必为每种格式分别调用不同的例程。

9. **我们努力提供用户请求的功能**

### 对于复数，使用 C++ 会获得更好的性能吗？

要在 PETSc 中使用复数，可在 `configure` 时指定 `--with-scalar-type=complex`，并将 `--with-clanguage` 设为 `c++` 或 `c`（默认值）。据我们的经验，这两种设置的性能（速度）非常接近；如果在意性能，可以分别试试，看看哪种更快。

### 为什么我在相同进程数上运行同一程序却得到“不同”的答案？

PETSc 使用 `MPI_Allreduce()` 计算内积和范数。在不同的运行中，各个值经 MPI 到达某个进程的顺序可能不同，因此部分浮点运算的执行顺序也会随之改变。由于浮点运算不满足结合律，最终计算结果可能略有差异。

一次运行中，内积和范数的这些细微差异会逐步影响其他计算结果。需要注意的是，计算结果并不存在谁更正确、谁更错误之分（事实上，串行计算并不比并行计算更正确）。结果彼此等价，只是有些比另一些更等价。

上述讨论假设不同进程数下使用的是同一种算法。如果算法随进程数变化（除 Jacobi 外，几乎所有预条件器算法都是如此），那么不同进程数下的结果差异可能更大。在某些情况下（例如块 Jacobi 预条件器），算法在某些进程数下有效，在另一些进程数下则可能无效。

### 为什么我在不同进程数上运行同一个线性求解器时，迭代次数会不同？

PETSc 中许多预条件器的收敛特性取决于进程数，默认的并行预条件器块 Jacobi 也不例外。进程数越多，收敛速度通常会（略微）变慢。这是迭代求解器并行化的特点：并行度越高，求解过程中使用的信息往往越滞后，因此收敛也越慢。

(doc_faq_gpuhowto)=

### PETSc 能否使用 GPU 加速计算？

:::{seealso}
有关 PETSc GPU 集成状态的最新信息，请参见 GPU 开发 {ref}`roadmap <doc_gpu_roadmap>`。

有关安装 PETSc 以使用 GPU 的最新信息，请参见 GPU 安装 {ref}`documentation <doc_config_accel>`。有关设备上下文、流和主机访问，请参见 {any}`ch_device`。
:::

配置好相应后端后，可在运行时选择向量和矩阵类型：

| 后端 | 向量选项 | 稀疏矩阵选项 |
|---------|---------------|----------------------|
| CUDA | `-vec_type cuda` | `-mat_type aijcusparse` |
| HIP | `-vec_type hip` | `-mat_type aijhipsparse` |
| Kokkos | `-vec_type kokkos` | `-mat_type aijkokkos` |
| OpenCL/ViennaCL（旧版） | `-vec_type viennacl` | `-mat_type aijviennacl` |

应用程序必须调用 `VecSetFromOptions()` 和 `MatSetFromOptions()`，这些选项才会生效。也可以分别通过 `VecSetType()` 和 `MatSetType()` 设置类型。如果向量和矩阵由 `DM` 创建，则应改用 `-dm_vec_type type` 和 `-dm_mat_type type`，例如：`-dm_vec_type hip -dm_mat_type aijhipsparse`。

一般建议：

- 先使用默认向量开发代码，再通过命令行选项在正式运行时启用 GPU。由于在 GPU 上调试较为困难，这种做法有助于开发。
- 大多数 Krylov 方法会使用所选的向量和矩阵实现执行线性代数运算。某些方法（包括 `KSPIBCGS`）会在 CPU 上访问向量元素。
- 各预条件器对 GPU 的支持程度不同。对于 `PCGAMG` 等多重网格方法，平滑器和粗网格求解器也会影响计算是否在 GPU 上执行。使用 `-log_view` 检查计算和数据传输；GPU 相关列见 {any}`sec_profgpu`。

应根据所需精度以及设备和相关库的能力选择单精度或双精度。不同 GPU 的双精度性能差异较大；使用 GPU 并不意味着必须设置 `--with-precision=single`。

(doc_faq_extendedprecision)=

### 可以使用扩展精度运行 PETSc 吗？

可以，使用 gcc 和 gfortran 即可。配置 PETSc 时，指定选项 `--with-precision=__float128` 和 `--download-f2cblaslapack`。

::: {admonition} 警告
:class: yellow

此模式下无法保证外部软件包都能正常工作！
:::

### 为什么 PETSc 不使用 Qd 来支持扩展精度？

我们曾竭力尝试，但未能实现。QD 的 C++ 类虽试图模拟 `double` 内置类型，但它们并非原生类型，无法在通用数值代码中直接使用。因此，代码必须改写，以适应 QD 类的限制。不过，PETSc 可以配置为使用四倍精度，详见 {ref}`here <doc_faq_extendedprecision>`。

### 如何引用 PETSc？

请使用 {any}`这些引用格式 <doc_index_citing_petsc>`。

______________________________________________________________________

## 安装

### 如果 PETSc 已由他人构建并安装完成，我该如何开始使用？

假设 PETSc 库已针对某种架构和优化级别成功构建，新用户只需完成以下设置：

1. 将 `PETSC_DIR` 设置为 PETSc 主目录的完整路径。该目录中包含 `configure` 脚本，通常名为“petsc”或类似名称（例如 /path/to/petsc）。
2. 设置 `PETSC_ARCH`，以指定要使用的 PETSc 配置。请注意，`$PETSC_ARCH` 只是安装程序为该配置取的名称。`$PETSC_DIR` 下会有一个与 `$PETSC_ARCH` 同名的目录。同一系统上可能有多个这样的目录，例如，使用 C 编译器构建的调试版目录名为“linux-c-debug”，优化版则为“linux-c-opt”。

::: {admonition} 仍然遇到问题？
如果您遗漏了某个步骤，请参阅 {ref}`快速入门教程 <tut_install>`，其中提供了安装 PETSc 的分步指南。

请参阅用户手册中的 {ref}`入门指南 <sec_getting_started>`。
:::

### PETSc 发行版太大了。如何减少磁盘空间占用？

1. PETSc 用户手册的 PDF 文件位于 `$PETSC_DIR/manual.pdf`，可以删除以节省空间。
2. PETSc 测试套件为许多示例附带了输出文件。这些文件位于 `$PETSC_DIR/src/*/tutorials/output` 和 `$PETSC_DIR/src/*/tests/output` 目录中。运行完测试示例后，可以删除这些目录以节省磁盘空间。在基于 Unix 的系统上，可以运行例如 `find . -name output -type d | xargs du -sh | sort -hr` 来查找占用空间最大的目录。
3. 调试版库比优化版库占用更多空间。如有需要，可以改用优化版；不过，调试版更便于查找错误，使用优化版排错可能会比较困难。

### 如果我只想编写单处理器程序，是否仍需安装并使用某种 MPI？

不需要。运行 `configure` 时指定选项 `--with-mpi=0` 即可。

### 我可以安装 PETSc，使其不依赖 X Window 系统吗？（无论是在 Unix 系统上，还是在使用 GCC 的 Microsoft Windows 系统上。）

是的。运行 `configure` 时添加选项 `--with-x=0` 即可。

### 为什么要使用 MPI？

MPI 是消息传递标准。由于它是标准，接口不会频繁变化；因此，消息传递系统的提供方更改接口时，我们不必随之修改 PETSc。MPI 由工业界、学术界和政府实验室的专家精心设计，旨在提供高性能和强大的功能。

例如，通信器经过精心设计，使不同的库能够轻松嵌套；其他消息传递系统都不具备这种支持。所有主要并行计算机厂商都参与了 MPI 的设计，并承诺提供高质量的实现。

此外，MPI 作为一项标准，已有多个团体提供完整的免费实现。因此，用户不必依赖某个特定团体的技术能力来提供消息传递库。如今，MPI 是编写高效、可移植并行数值软件的唯一实用方法。

(invalid_mpi_compilers)=

### 如果我的 MPI 编译器包装器无效，该怎么办？

大多数 MPI 实现都提供编译器包装器（例如 `mpicc`），用于向底层编译器传递该 MPI 实现所需的包含路径和链接选项。如果 `--with-mpi-dir` 指定的 MPI 中缺少这些包装器，或包装器无法正常工作，配置就会失败。你可以添加选项 `--with-mpi-compilers=0` 重新运行 `configure`，让它尝试自动检测可用的编译器；但这些编译器可能与该 MPI 构建不兼容。如果这样仍无法解决问题，请运行 `configure` 并指定已知可与该 MPI 配合使用的编译器：C 编译器使用 `--with-cc=[your_c_compiler]`，C++ 编译器使用 `--with-cxx=[your_cxx_compiler]`，Fortran 编译器使用 `--with-fc=[your_fortran_compiler]`。

(bit_indices)=

### 何时需要使用 `configure` 选项 `--with-64-bit-indices`？

默认情况下，PETSc 使用 `PetscInt` 类型表示数组索引和数组大小，该类型定义为 32 位 `int`。如果你的问题符合以下任一条件：

- 未知数超过 2^31 - 1 个（约 20 亿）。
- 矩阵在单个进程上可能包含超过 2^31 - 1 个非零元。

那么就需要使用此选项；否则，程序可能会发生难以诊断的崩溃。

无论使用 32 位还是 64 位指针，都可以启用此选项。如果使用 64 位指针，但上述两种情况都不成立，则无需启用此选项。

### 遇到编译器内部错误时该怎么办？

可以降低优化级别，单独重新编译出错的文件。**然后务必向编译器供应商投诉并提交错误报告**。例如，如果编译器在处理 `src/mat/impls/baij/seq/baijsolvtrannat.c` 时出错，可以在 `$PETSC_DIR` 目录下运行以下命令：

```console
$ make -f gmakefile PCC_FLAGS="-O1" $PETSC_ARCH/obj/src/mat/impls/baij/seq/baijsolvtrannat.o
$ make all
```

### 如何为 PETSc 启用 Python 绑定（petsc4py）？

1. 安装 [Cython](https://cython.org/)。
2. 配置 PETSc 时使用 `--with-petsc4py=1` 选项。
3. 设置 `PYTHONPATH=$PETSC_DIR/$PETSC_ARCH/lib`

(macos_gfortran)=

### 在 macOS 上推荐使用哪个 Fortran 编译器？

建议通过 [Homebrew](https://brew.sh/) 安装 [gfortran](https://gcc.gnu.org/wiki/GFortran)，参见 {any}`doc_macos_install`。

### 如何查找通过 `--download-PACKAGE` 安装的软件包的 URL？

```console
$ grep "self.download " $PETSC_DIR/config/BuildSystem/config/packages/*.py
```

### PETSc 配置时使用了某个 MPICH（或 Open MPI）版本的 `mpi.h`，为什么编译时似乎却使用了另一个版本？

通常有以下两种原因：

- 你之前运行 `configure` 时使用了 `--download-mpich`（或 `--download-openmpi`），后来又运行 `configure`，改为使用机器上已安装的 MPI。解决方法是：

  ```console
  $ rm -rf $PETSC_DIR/$PETSC_ARCH
  $ ./configure --your-args
  ```

(mpi_network_misconfigure)=

### `make check` 在 `PetscOptionsInsertFile()` 处挂起或报错，是什么原因？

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

这通常是网络配置不正确所致，例如 VPN 设置可能导致系统调用 `gethostbyname()` 失败或一直等待。

- 确认使用的 `mpiexec` 与链接 PETSc 时使用的 MPI 实现相匹配。

- 如果机器启用了 VPN，请尝试关闭 VPN 后运行 `make check`，以判断问题是否由 VPN 与 MPI 不兼容造成。

- 如果 ``ping `hostname` ``（macOS 上使用 `/sbin/ping`）失败或一直等待，请执行：

  ```none
  echo 127.0.0.1 `hostname` | sudo tee -a /etc/hosts
  ```

  然后重新运行 `make check`。

- 尝试让机器完全断开网络，再检查 `make check` 是否能正常运行。

- 尝试在 PETSc 的 `configure` 命令中同时使用 `--download-mpich` 和 `--download-mpich-device=ch3:nemesis`。

______________________________________________________________________

## 用法

### 在 Windows Developer Studio 中使用 GUI 编程，或将输出重定向到 C++ 流时，如何重定向 PETSc 的 `stdout` 和 `stderr`？

如果只需自定义错误消息的处理方式，可以编写自己的 `MyPrintError()` 函数，让它执行所需操作（例如弹出窗口），并按如下方式使用。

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

将此文件加入项目，并使用以下预处理器定义进行编译：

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

链接时使用以下选项：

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
上述程序按控制台程序进行编译和链接。链接器会查找 `main` 函数，并由该函数启动 `WinMain`。这种方式也适用于 MFC 模板及其派生类。

编写 Windows 控制台应用程序时，无需进行额外设置；`stdout` 和 `stderr` 会自动输出到控制台窗口。
:::

要更改 PETSc 的 `stdout` 和 `stderr` 的输出位置（也可以重新指定 `PetscVFPrintf()`，以任意方式处理这两个输出流），请编写以下函数：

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

在主程序中，应在调用 `PetscInitialize()` 之前将 `PetscVFPrintf` 赋值为 `mypetscprintf`。

### 我想在不使用 GMRES 的情况下使用 Hypre boomerAMG，但运行 `-pc_type hypre -pc_hypre_type boomeramg -ksp_type preonly` 后，得到的解不够准确！

应使用 `-ksp_type richardson` 运行，让 PETSc 执行多个 V 周期或 W 周期。`-ksp_type preonly` 会使 boomerAMG 只执行一个 V/W 周期。可使用 `-pc_hypre_boomeramg_max_iter it` 设置每次应用 boomerAMG 预条件器时执行的周期数（默认值为 1）。还可使用 `-pc_hypre_boomeramg_tol tol` 设置 boomerAMG 在达到 `max_iter` 之前判断是否停止的容差（默认值为 1.e-7）。使用 `-ksp_view` 可查看所有已使用的 hypre 选项；使用 `-help | grep boomeramg` 可查看所有命令行选项。

### 如何使用 PETSc 进行区域分解？

PETSc 的预条件器套件包含加性 Schwarz 方法，统称为 `PCASM`。可通过运行时选项 `-pc_type asm` 启用这些方法。还可以设置多种选项，例如重叠度 `-pc_asm_overlap number` 和限制/延拓类型 `-pc_asm_type (none|restrict|interpolate|basic|weighted)`，后者用于设置 ASM 类型。使用 `-pc_type asm -help` 可查看所有可用的 ASM 选项。有关过程式接口，请参阅相应的手册页，例如 `PCASMType()`；`PCASMCreateSubdomains()` 可在用户手册索引中查找。

PETSc 还提供一种受区域分解启发的线框法（wirebasket）或基于面的两层方法。该方法通过求解特定的局部子域问题来定义从粗网格到细网格的插值。目前，这种方法仅适用于使用 PETSc `DMDA` 创建的结构化网格上的三维标量问题。示例请参阅 `PCEXOTIC` 手册页和 `src/ksp/ksp/tutorials/ex45.c`。

PETSc 还提供一种平衡 Neumann-Neumann 型预条件器，详见 `PCBDDC` 手册页。使用该预条件器时，矩阵必须通过有限元方法并借助 `MatCreateIS()` 构造。示例见 `src/ksp/ksp/tests/ex59.c`。

### PETSc 有 `MATAIJ` 和 `MATBAIJ` 矩阵格式，也有用于对称存储的 `MATSBAIJ`，为什么没有 `MATSAIJ`？

这只是历史原因；块大小为 1 的 `MATSBAIJ` 格式与 `MATSAIJ` 一样高效。

### 可以为不同的块行创建块大小不同的 BAIJ 矩阵吗？

不可以。`MATBAIJ` 格式要求整个矩阵使用统一的固定块大小。不过，`MATAIJ` 格式会自动查找匹配的行，因此仍能利用矩阵中的自然块结构。

:::{note}
如果使用 `MATAIJ`，就不能使用 `MatSetValuesBlocked()`。
:::

### 如何访问远程并行 `Vec` 中的值？

1. 在每个进程上创建一个本地 `Vec`，其容量足以存放该进程要访问的所有值。
2. 创建一个 `VecScatter`，将数据从并行 `Vec` 散射到本地 `Vec`。
3. 使用 `VecGetArray()` 访问本地 `Vec` 中的值。

例如，假设大小为 $N$ 的向量 `vecGlobal` 分布在 $R$ 个进程上，每个进程持有 $N/R = m$ 个值（假设 $N$ 可被 $R$ 整除）。我们希望每个进程 $r$ 从其后继进程 $r+1$ 收集前 $n$ 个值（假设 $n \leq m$；最后一个进程则从进程 0 获取值）。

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

### 如何将并行 PETSc Vec 中的所有值收集到一个处理器上？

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

请注意，收集时只是按照向量的并行顺序拼接各进程上的数据；该顺序由拥有相应数据的进程的 `MPI_Comm_rank` 决定。如果使用的是通过 `DMCreateGlobalVector()` 创建的 `Vec`，通常应先调用 `DMDAGlobalToNaturalBegin()`，再调用 `DMDAGlobalToNaturalEnd()`，将原始 `Vec` 转换为采用自然顺序的新全局 `Vec`。然后再调用 `VecScatterBegin()`/`VecScatterEnd()`，将这个自然顺序的 `Vec` 收集到所有进程上。

### 如何将并行 PETSc `Vec` 的所有值收集到 0 号进程？

请参阅关于收集到 {ref}`任意进程 <doc_faq_usage_alltoone>` 的 FAQ 条目，但将

```
PetscCall(VecScatterCreateToAll(in_par, &ctx, &out_seq));
```

替换为

```
PetscCall(VecScatterCreateToZero(in_par, &ctx, &out_seq));
```

:::{note}
上述条目中讨论的排序问题在这里同样适用。
:::

### 如何读写 Matrix Market、Harwell–Boeing、Slapc 或其他 ASCII 格式的稀疏矩阵？

如果可以使用 Python 或 MATLAB/Octave 读写矩阵，可以使用 `$PETSC_DIR/lib/petsc/bin` 中为这两种语言提供的 `PetscBinaryIO` 模块。如果只需转换 `MatrixMarket` 文件，可以运行：

```console
$ python -m $PETSC_DIR/lib/petsc/bin/PetscBinaryIO convert matrix.mtx
```

该命令会生成 `matrix.petsc`。

也可以直接运行该脚本，或在 Python 代码中导入它。此外，还有一个 Julia 包 `PETScBinaryIO.jl`。

对于其他格式，可以改编上述库之一，或参阅 `$PETSC_DIR/src/mat/tests` 中的示例，尤其是 `ex72.c` 和 `ex78.c`。你可能需要稍作修改，使代码适配所需的 ASCII 格式。

:::{note}
切勿并行读写 ASCII 矩阵文件。

应使用基于 `ex72.c` 或 `ex78.c` 的独立程序，以顺序方式读入矩阵；随后用二进制查看器 `PetscViewerBinaryOpen()` 保存矩阵，并在实际的 PETSc 程序中通过 `MatLoad()` 并行加载。

写出矩阵时，先用二进制查看器保存，再用顺序代码加载并将其存为 ASCII 格式。
:::

### TSSetFromOptions()、SNESSetFromOptions() 或 KSPSetFromOptions() 会重置之前设置的所有参数吗？为什么这些设置似乎没有生效？

如果使用 `XXSetFromOptions()`（并通过 `-xxx_type aaaa` 更改对象类型），则与原类型关联的所有参数都会被清除。除此之外，该调用不会重置参数。

`TS/SNES/KSPSetXXX()` 命令用于设置特定类型对象的属性（例如 `KSPGMRESSetRestart()`），只有对象已经是该类型时才会生效。例如：

```
KSP ksp;

PetscCall(KSPCreate(PETSC_COMM_WORLD, &ksp));
PetscCall(KSPGMRESSetRestart(ksp, 10));
```

由于尚未将类型设为 `KSPGMRES`，因此重启参数会被忽略。要使这些设置生效，可以采用以下任一方法：

- 允许从命令行设置类型；如果命令行未指定类型，则自动使用默认类型。

```
/* Create generic object */
XXXCreate(..,&obj);
/* Must set all settings here, or default */
XXXSetFromOptions(obj);
```

- 在代码中明确指定类型，同时允许用户通过后续调用 `XXXSetFromOptions()` 覆盖该设置。这样，用户就可以自定义对象的“默认”类型。

```
/* Create generic object */
XXXCreate(..,&obj);
/* Set type directly */
XXXSetYYYYY(obj,...);
/* Can always change to different type */
XXXSetFromOptions(obj);
```

### 如何编译并链接自己的 PETSc 应用程序？可以使用自己的 `makefile` 或编译规则，而不使用 PETSc 提供的吗？

关于如何使用 PETSc 编写应用程序代码，请参阅用户手册中的 {ref}`相关章节 <sec_writing_application_codes>`。

### 可以使用 CMake 构建依赖 PETSc 的项目吗？

请参阅用户手册中介绍如何使用 PETSc 编写应用程序代码的 {ref}`section <sec_writing_application_codes>`。

### 如何在 Fortran 的 `PetscPrintf()` 语句中插入换行符？

可以像在 C 中一样，在字符串中使用 `\n`。请注意，其他 C 格式指令均不受支持。

也可以使用 Fortran 的字符串拼接运算符 `//` 和 `char(10)`；例如，在下一行拼接字符串：`'some string'//char(10)//'another string`。

### 如何使用 C++ 类方法实现回调？

将类方法声明为静态方法。静态方法没有 `this` 指针，但通常可以将 `void*` 上下文参数转换为指向类实例的指针，并用它发挥与 `this` 指针相同的作用。

::: {admonition} 注意
所有 PETSc 回调函数都返回 `PetscErrorCode`。
:::

### 编写牛顿法时，通常应同时计算函数值及其雅可比矩阵。在 PETSc 中如何实现这一点？

牛顿法的迭代更新为

$$
u^{n+1} = u^n - \lambda \left[J(u^n)\right]^{\dagger} F(u^n)
$$

PETSc 默认不同时计算函数值和雅可比矩阵，原因如下：

- 进行线搜索时，可能需要针对多个 $\lambda$ 计算 $F \left(u^n - \lambda \text{step} \right)$。这些计算不一定都需要雅可比矩阵；而且在算出函数值之前，无法预先确定最终采用哪个 $\lambda$，因此可能会多算许多次雅可比矩阵。
- 在最后一步，如果 $\| F(u^p)\|$ 满足收敛条件，就无需再计算雅可比矩阵。

你可以让 `FormFunction()` 在该处按需计算雅可比矩阵的部分内容，将这些信息保存在应用程序上下文中（即 `FormFunction()` 和 `FormJacobian()` 的最后一个参数），然后在 `FormJacobian()` 中取用。

### 计算雅可比矩阵或预条件器很耗时。有没有办法降低计算频率？

PETSc 提供了多种延迟计算雅可比矩阵或预条件器的方法，详见 `SNESComputeJacobian()` 手册页和 {ref}`用户手册 <ch_snes>`：

-s

nes_lag_jacobian

(`SNESSetLagJacobian()`) 设置雅可比矩阵的重建频率（设为 -1 表示永不重建；设为 -2 表示下次请求时重建一次，此后不再重建）。

-s

nes_lag_jacobian_persists

(`SNESSetLagJacobianPersists()`) 使雅可比矩阵的延迟更新在多次 `SNES` 求解之间持续生效，效果等同于将 `-snes_lag_jacobian` 设为 -2。默认情况下，每次新的 `SNES` 求解通常都会触发雅可比矩阵的重新计算。

-s

nes_lag_preconditioner

(`SNESSetLagPreconditioner()`) 设置预条件器的重建频率。注意：如果雅可比矩阵处于延迟更新状态，系统会识别出矩阵未发生变化，因此不会重新计算预条件器。

-s

nes_lag_preconditioner_persists

(`SNESSetLagPreconditionerPersists()`) 使预条件器的延迟更新在多次 `SNES` 求解之间持续生效

:::{note}
这些选项通常会（但并非必须）与 `-snes_mf_operator` 配合使用；该选项会在每次矩阵-向量乘法时，以矩阵无关的方式使用最新的雅可比矩阵。否则，矩阵-向量乘法将使用基于滞后雅可比矩阵计算的结果。
:::

通过 `KSPMonitorSet()` 和/或 `SNESMonitorSet()`，可以编写代码监控收敛速度，并在迭代方法的收敛情况变差时自动触发雅可比矩阵或预条件器的更新。例如，若 `SNES` 迭代次数翻倍，可以触发重新计算雅可比矩阵。要确定哪种方法最适合你的问题，通常只能通过实验。

:::{important}
务必针对实际问题，并在实际求解所需的规模下进行实验，因为性能收益取决于具体问题及其规模！
:::

### 如何以无矩阵方式使用牛顿法？能否对不同于 `SNESSetFunction()` 所提供的函数进行差分？

最简单的方法是使用选项 `-snes_mf`。该选项会对传递给 `SNESComputeFunction()` 的函数进行有限差分，以近似雅可比矩阵的作用。

:::{important}
由于没有提供雅可比矩阵的矩阵表示，使用此选项时必须设置 `-pc_type none`。你也可以通过 `SNESGetKSP()`、`KSPGetPC()` 和 `PCSetType()` 设置自定义预条件器，并使用 `PCSHELL`。
:::

选项 `-snes_mf_operator` 会在 Krylov 求解器中以无矩阵方式应用雅可比矩阵，但计算预条件器时仍会使用通过 `SNESSetJacobian()` 提供的矩阵（前提是你设置了该矩阵）。

若要通过代码实现（而不是使用上述选项），请调用 `MatCreateSNESMF()`，并将生成的矩阵对象传递给 `SNESSetJacobian()`。

对于纯无矩阵方式（如 `-snes_mf`），将该矩阵对象同时传递给两个矩阵参数，并将函数 `MatMFFDComputeJacobian()` 作为参数传递。

若要提供自己的近似雅可比矩阵来计算预条件器（如 `-snes_mf_operator`），请将该矩阵作为第二个矩阵参数传递给 `SNESSetJacobian()`。确保你提供的 `computejacobian()` 函数对传递给它的**两个**矩阵参数分别调用 `MatAssemblyBegin()` 和 `MatAssemblyEnd()`。参见 `src/snes/tests/ex7.c`。

若要对不同于传递给 `SNESSetJacobian()` 的函数进行差分，以计算无矩阵雅可比矩阵-向量乘积，请调用 `MatMFFDSetFunction()` 设置另一个函数。参见 `src/snes/tests/ex7.c.h`。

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

以估算算子的条件数。通常，最大奇异值的估计较为准确；但如果迭代尚未收敛，最小奇异值可能会被高估。请避免重启。若要估算预条件算子的条件数，请在上述命令中使用 `-pc_type somepc`。

您也可以使用 [SLEPc](https://slepc.upv.es) 进行高可扩展性、高效率、高质量的特征值计算。

### 如何在 PETSc 中计算矩阵的逆？

:::{admonition} 确定要这么做吗？
:class: yellow

计算矩阵的逆代价很高，而且实际应用中很少需要。我们强烈建议避免使用需要显式求逆的算法。
:::

矩阵（无论稠密还是稀疏）的逆通常都是稠密矩阵。因此，首先创建一个稠密矩阵 B，并用单位矩阵填充（对角线元素为 1）；再创建一个同样大小的稠密矩阵 X，用于存放结果。然后，使用 `MatLUFactor()` 或 `MatCholeskyFactor()` 对要取逆的矩阵进行分解，并将分解后的矩阵记为 A。最后调用 `MatMatSolve(A,B,X)`，将 A 的逆存入 X。另请参见 {any}`舒尔补 <how_can_i_compute_the_schur_complement>` 一节。

(how_can_i_compute_the_schur_complement)=

### 如何在 PETSc 中计算舒尔补？

:::{admonition} 确定要这么做吗？
:class: yellow

计算矩阵的舒尔补代价很高，而且实际应用中很少需要。我们强烈建议避免使用需要显式计算舒尔补的算法。
:::

矩阵 $M \in \mathbb{R}^{\left(p+q \right) \times
\left(p + q \right)}$ 的舒尔补为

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

与求逆类似，矩阵（无论稠密还是稀疏）的舒尔补几乎总是稠密的。因此，若要计算 $S_A = D - C \underbrace{ \overbrace{(A^{-1})}^{U} B}_{V}$，首先需要：

1. 构造稠密矩阵 $B$。
2. 再创建一个与 $B$ 同尺寸的稠密矩阵 $V$。
3. 对矩阵 $A$ 进行分解：可以直接调用 `MatLUFactor()` 或 `MatCholeskyFactor()`；如果要使用 SuperLU_Dist 等外部求解器包，则依次调用 `MatGetFactor()`、`MatLUFactorSymbolic()` 和 `MatLUFactorNumeric()`。将分解结果记为 $U$。
4. 调用 `MatMatSolve(U,B,V)`。
5. 调用 `MatMatMult(C,V,MAT_INITIAL_MATRIX,1.0,&S)`。
6. 调用 `MatAXPY(S,-1.0,D,MAT_SUBSET_NONZERO)`。
7. 最后调用 `MatScale(S,-1.0)`。

像这样计算舒尔补时，使用 `KSP` 迭代求解器并不合适：对于许多中等规模问题，直接分解的速度远快于迭代求解。如上所示，这种做法需要大量的工作空间和计算，因此最好避免。

不过，用舒尔补 $S$ 求解线性系统，并不需要显式组装 $S$。调用 `MatCreateSchurComplement(A,A_pre,B,C,D,&S)` 可创建一个矩阵，用于计算 $S$ 对向量的作用，而不显式组装该矩阵；其中使用 `A_pre` 来处理涉及 $A$ 的求解。

如果已有一个分块矩阵 `M = [A, B; C, D]`（按某种顺序排列），也可以创建索引集（`IS`）`isa` 和 `isb`，分别选取各个块，再调用 `MatGetSchurComplement()` 创建舒尔补，和/或创建适用于预条件的近似矩阵。

由于 $S$ 通常是稠密矩阵，标准预条件方法往往无法直接用于舒尔补。对舒尔补进行预条件有多种方法，例如使用 `SIMPLE` 近似：

$$
D - C \text{diag}(A)^{-1} B
$$

由此得到一个近似舒尔补的稀疏矩阵（在 `MatGetSchurComplement()` 中，该矩阵默认作为可选的“preconditioning”矩阵返回）。

另一种方法是将这些矩阵视为微分算子，并利用近似交换子论证，寻找一种谱等价且可高效应用的操作（参见“PCD”预条件器 {cite}`elman_silvester_wathen_2014`）。最小二乘交换子是其一种变体，与 Moore-Penrose 伪逆密切相关；`PCLSC` 提供了这种预条件器，可用于类型为 `MATSCHURCOMPLEMENT` 的矩阵。

### 有使用 PETSc 在非结构化网格上实现有限元方法（FEM）的示例吗？

使用 PETSc 编写有限元代码至少有三种方式：

1. 使用 `DMPLEX` 管理网格和离散化。这是一种高层次的方法。更多信息请参见 {ref}`tutorials sections <tut_stokes>`，或查看 `src/snes/tutorial/ex62.c`。
2. 使用 [deal.ii](https://www.dealii.org)、[libMesh](https://libmesh.github.io) 或 [Firedrake](https://www.firedrakeproject.org) 等软件包，并由 PETSc 提供求解器。
3. 自行管理网格数据结构，并使用 PETSc 的 `PetscSF`、`IS` 和 `VecScatter` 完成所需的幽灵点通信。参见 `src/snes/tutorials/ex10d/ex10.c`。

### DMDA 对区域的分解方式与 MPI_Cart_create() 命令不同，如何将二者结合使用？

`MPI_Cart_create()` 先沿 z 方向划分网格，再沿 y 方向，最后沿 x 方向；`DMDA` 则依次沿 x、y、z 方向划分。因此，同一个进程秩（例如秩 1）在两种方案中可能对应网格的不同部分。为解决这一问题，可以创建一个新的 MPI 通信器并将其传给 `DMDACreate()`，重新排列进程秩，使每个物理进程在 `DMDA` 和 `MPI_Cart_create()` 中都对应网格的同一部分。以下是 Rolf Kuiper 提供的确定新秩编号的代码：

```
// the numbers of processors per direction are (int) x_procs, y_procs, z_procs respectively
// (no parallelization in direction 'dir' means dir_procs = 1)

MPI_Comm    NewComm;
int         x, y, z;
PetscMPIInt MPI_Rank, NewRank;

// get rank from MPI ordering:
PetscCallMPI(MPI_Comm_rank(MPI_COMM_WORLD, &MPI_Rank));

// 根据 MPI 排列计算各进程的坐标：
x = MPI_rank / (z_procs*y_procs);
y = (MPI_rank % (z_procs*y_procs)) / z_procs;
z = (MPI_rank % (z_procs*y_procs)) % z_procs;

// 按 PETSc 排列计算新的秩：
NewRank = z*y_procs*x_procs + y*x_procs + x;

// 创建一个新通信器，使进程秩按 PETSc 的顺序排列
PetscCallMPI(MPI_Comm_split(PETSC_COMM_WORLD, 1, NewRank, &NewComm));

// 将默认通信器（默认为 MPI_COMM_WORLD）替换为新通信器
PETSC_COMM_WORLD = NewComm;
```

### 求解带 Dirichlet 边界条件的系统时，我可以用 MatZeroRows() 消去 Dirichlet 行，但这样会得到非对称系统。如何在施加 Dirichlet 边界条件的同时保持矩阵对称？

- 对于非对称系统，将相应的边界解设入 x 向量，然后调用 `MatZeroRows()`，再调用 `KSPSetOperators()`。
- 对于对称问题，使用 `MatZeroRowsColumns()`。
- 如果 Dirichlet 位置很多，可以使用 `MatZeroRows()`（**不要**使用 `MatZeroRowsColumns()`），并指定 `-ksp_type preonly -pc_type redistribute`（参见 `PCREDISTRIBUTE`）。PETSc 会重新划分并行矩阵以实现负载均衡。此时，尽管使用了 `MatZeroRows()`，最终求解的矩阵仍然是对称的。

另一种方法是在组装矩阵时（即生成矩阵元素并将其传入矩阵时），完全不将 Dirichlet 网格点对应的位置纳入向量和矩阵；而在将其他值加入载荷向量时，再考虑这些位置的影响。

### 如何在 PETSc 与 MATLAB 之间传递向量和矩阵？

PETSc 与 MATLAB 可以通过多种方式配合使用。除第一种方式外，其余方式都要求 PETSc 配置时启用 `--with-matlab`。

1. 要将 PETSc 的 `Mat` 和 `Vec` 保存为 MATLAB 可读取的文件，请使用 `PetscViewerBinaryOpen()` 打开查看器，再调用 `VecView()` 或 `MatView()` 保存对象。要读取 MATLAB 保存的对象，则调用 `VecLoad()` 和 `MatLoad()`。在 MATLAB 中加载和保存这些对象的方法，见 `share/petsc/matlab/PetscBinaryRead.m` 和 `share/petsc/matlab/PetscBinaryWrite.m`。
2. 使用 [MATLAB Engine](https://www.mathworks.com/help/matlab/calling-matlab-engine-from-c-programs-1.html)，PETSc 可以自动调用 MATLAB 执行特定计算；但用户不能通过这种方式交互式地使用 MATLAB。参见 `PetscMatlabEngine`。
3. 可以在 MATLAB 与 PETSc 之间建立套接字连接，以便在交互式 MATLAB 会话和运行中的 PETSc 程序之间双向传递对象。PETSc 端参见 `PetscViewerSocketOpen()`；MATLAB 端参见 `share/petsc/matlab/PetscReadBinary.m`。
4. 可以使用 `PetscViewerMatlabOpen()` 查看器将 PETSc 的 `Vec`（**不能**保存 `Mat`）保存为 `.mat` 文件，再在 MATLAB 中使用 `load()` 命令加载。

### 如何开始使用 Cython 来扩展 petsc4py？

1. 学习如何[构建 Cython 模块](http://docs.cython.org/src/quickstart/build.html)。
2. 阅读这个简单的[示例](https://stackoverflow.com/questions/3046305/simple-wrapping-of-c-code-with-cython)。还要留意下一条评论，其中介绍了如何在 Cython 中创建 numpy 数组并将其传回。
3. 查看[此页面](http://docs.cython.org/src/tutorial/numpy.html)，了解如何实现快速索引。
4. 查看 petsc4py 的[数组相关源代码](http://code.google.com/p/petsc4py/source/browse/src/PETSc/arraynpy.pxi)。

### 如何计算自定义范数，供 KSP 用作收敛判据或监控指标？

对 `KSP` 对象调用 `KSPBuildResidual()`，然后计算所得残差的相应范数。请注意，具体取决于该方法设置的 `KSPSetNormType()`，你计算的范数可能与该方法提供的范数不同。另请参见 `KSPSetPCSide()`。

### 串行程序能否使用 PETSc 并行求解器？

:::{important}
不要指望获得显著的加速！并行求解器带来的大部分加速，来自一开始就并行构造底层矩阵和向量。即便如此，线性求解器的耗时也应该会有所减少。
:::

可以，但必须使用 MPI 配置 PETSc（即使程序不会使用 MPI），并至少启用以下选项：

```console
$ ./configure --download-superlu_dist --download-parmetis --download-metis --with-openmp
```

编译器必须支持 OpenMP。要让线性求解器并行运行，请按以下方式运行程序：

```console
$ OMP_NUM_THREADS=n ./myprog -pc_type lu -pc_factor_mat_solver superlu_dist
```

其中，`n` 是线程数，应小于或等于可用的核心数。

:::{note}
如果代码使用 MPI 并行，也可以使用相同的选项，让 SuperLU_dist 的直接求解器在每个 MPI 进程中使用多个线程。请确保每个 MPI 进程使用的 `$OMP_NUM_THREADS` 不超过该进程可用的核心数。例如，如果计算节点有 6 个核心，每个节点运行 2 个 MPI 进程，则可将 `$OMP_NUM_THREADS` 设为 2 或 3。
:::

另一种使用 PETSc 并行求解器的方法是采用 `PCMPI`。

### TS 或 SNES 产生不可行（超出定义域）的解或状态时，如何防止这种情况？

对于 `TS`，调用 `TSSetFunctionDomainError()`。对于 `TS` 和 `SNES`，当求解器向你的例程传入不可行（超出定义域）的解或状态时，调用 `SNESSetFunctionDomainError()`。

如果这种情况发生在 DAE 中，应确保代数约束得到充分满足，以免随后出现数值崩溃。可以尝试收紧 `SNES` 的容差，在可行时使用直接线性求解器（`PCType` 为 `PCLU`），并减小时间步长（对于自适应时间步进，也可以收紧 `TS` 的容差）。

### PETSc 支持 Hermitian 矩阵吗？

PETSc 对 Hermitian 矩阵的支持有限。许多运算和求解器支持对称矩阵（`MATSBAIJ`）以及转置矩阵运算，但对 Hermitian 矩阵及其转置（复共轭转置）运算几乎没有直接支持。可以使用 `KSPSolveTranspose()` 求解转置后的线性系统，但没有 `KSPSolveHermitian()`。

创建已知为 Hermitian 的矩阵时，可使用：

- `MatCreateNormalHermitian()`
- `MatCreateHermitianTranspose()`

查询或设置现有矩阵的 Hermitian 状态时，可使用：

- `MatIsHermitian()`
- `MatIsHermitianKnown()`
- `MatIsStructurallySymmetric()`
- `MatIsSymmetricKnown()`
- `MatIsSymmetric()`
- `MatSetOption()`（使用 `MAT_SYMMETRIC` 或 `MAT_HERMITIAN`，向 PETSc 声明矩阵具有相应性质。）

对已知为 Hermitian 的矩阵执行运算时，可使用以下函数（常规的 `Mat` 函数，如 `MatMult()`，当然也适用于 Hermitian 矩阵）：

- `MatMultHermitianTranspose()`
- `MatMultHermitianTransposeAdd()`（支持非常有限）

### 如何组装一批相似的矩阵？

可以先添加所有矩阵共有的数值，再用 `MatStoreValues()` 暂存这些数值。每次迭代时，调用 `MatRetrieveValues()` 恢复它们，然后设置矩阵各自特有的数值并完成组装。

### 能否调整 PETSc 矩阵或向量的大小？

不能。矩阵或向量的大小一经设定，且对象已可正常使用，就不能再更改其大小，也不能更改其所在的处理器数量。若需改变大小，可以创建新向量，再将旧向量中的值复制过去，例如使用 `VecScatterCreate()`。

### 如何使用 MUMPS 计算稀疏矩阵的零空间？

假设已有矩阵 $A$，现在要计算它的零空间 $V$：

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

## 程序执行

### PETSc 可执行文件体积很大，链接耗时很长

:::{note}
更多信息请参见 {ref}`shared libraries section <doc_faq_sharedlibs>`。
:::

我们也觉得这很烦人。在大多数机器上，PETSc 都可以使用共享库，从而显著减小可执行文件的体积。运行 `configure` 时添加选项 `--with-shared-libraries` 即可启用共享库（默认已启用）。此外，如果磁盘空间允许，在本机的 `/tmp` 或其他本地磁盘上编译和链接 PETSc，而不是通过网络磁盘操作，速度会快得多。

### PETSc 的 `-help` 选项如何工作？为什么它对不同程序有所不同？

与选项数据库交互有两种方式：

- `PetscOptionsGetXXX()`，其中 `XXX` 表示某种类型或数据结构（例如 `PetscOptionsGetBool()` 或 `PetscOptionsGetScalarArray()`）。这是传统的“getter”函数：它根据选项名查询命令行选项，并返回相应的值。
- `PetscOptionsXXX()`，其中 `XXX` 表示某种类型或数据结构（例如 `PetscOptionsBool()` 或 `PetscOptionsScalarArray()`）。这是所谓的“provider”函数：它先将选项名记录在内部的已遇到选项列表中，再调用 `PetscOptionsGetXXX()` 查询该选项的状态。

用户通常使用第一种函数，而开发者*始终*使用第二种（provider）函数。因此，程序运行时会逐步建立一份已遇到选项名的列表，并**按照这些选项在根进程上出现的顺序**打印出来。不同程序执行 PETSc 源代码时可能经过不同的路径，因而会遇到不同的 provider，`-help` 的输出也就不同。

选项按块打印；每对 `PetscOptionsBegin()` / `PetscOptionsEnd()` 对应一个块，每个块都属于某个手册小节，例如 `KSP`、`SNES`、`Mat` 或 `Sys`。向 `-help` 传入一个或多个以逗号分隔的小节名（例如 `-help ksp` 或 `-help ksp,snes`），只会打印属于这些小节的块。匹配时不区分大小写。未指定手册小节的帮助输出不会被筛选选中，因此 `-help mansec` 的输出会少于普通的 `-help`，不会更多。在块之外注册的选项也有所属小节：通过 `PetscBagRegisterInt()` 及其他 `PetscBagRegister` 例程注册的选项属于 `Bag` 小节，因此 `-help bag` 会选中它们。以上规则适用于 PETSc 自身打印的帮助；应用程序代码调用 `PetscOptionsHasHelp()` 后自行打印的帮助不受此限制。

一个选项只属于一个手册章节：它属于注册该选项的代码块所在章节，而非它所控制的对象所在章节。特别是，对象创建的查看器选项（如 `-ksp_monitor` 和 `-ksp_view`）由 `PetscViewer` 机制注册，因此属于 `Viewer` 章节。`-help ksp` 不会列出这些选项；`-help viewer` 会列出本次运行中所有对象的这些选项；`-help ksp,viewer` 则会同时列出两个章节的选项。若要让 `-ksp_monitor` 同时出现在 `ksp` 和 `viewer` 章节下，就必须允许一个选项属于多个手册章节，而 PETSc 不支持这一点。

由于 `-help` 也接受逻辑值，值恰好为 `0`、`no`、`false` 或 `off` 时会关闭帮助输出；值恰好为 `1`、`yes`、`true` 或 `on` 时会开启帮助输出，而不会被当作章节名。`intro` 也有特殊含义：`-help intro` 会打印示例说明和 PETSc 版本，然后退出。只有值与这些词完全一致时，才会按上述方式解读；因此，名为这些词之一的章节仍可在逗号分隔的列表中选中，例如 `-help 0,ksp`。PETSc 的手册章节没有使用这些名称，所以只有在自己的代码中采用这类章节名时才需要注意。

### PETSc 为我的程序提供了太多选项，难以理清。

使用 `-help` 选项运行 PETSc 程序，可以查看许多可用选项。若要检查程序中指定和使用的选项，可使用 `-options_left`：它会列出用户指定但程序未实际使用的选项，以及所有已使用的选项，有助于发现拼写错误。PETSc 网站右上角提供搜索功能，可以快速查找大多数 PETSc 问题的答案。

### PETSc 会自动处理并行 PDE 求解器中的许多细节。如何了解程序实际执行的过程？

使用 `-info` 可获取求解过程的更多信息。`-log_view` 可显示求解各阶段的耗时分布。使用 `-ts_view`、`-snes_view` 或 `-ksp_view` 可查看当前使用的求解器选项。使用 `-ts_monitor`、`-snes_monitor` 或 `-ksp_monitor` 可监视求解方法的收敛过程。`-snes_converged_reason` 和 `-ksp_converged_reason` 可说明求解器是否收敛，以及收敛的原因。

### 组装大型稀疏矩阵耗时很长，该如何加快？或者，MatSetValues() 太慢，该如何提速？

你可能需要预先分配存储空间，详见 {any}`sec_matsparse`。另请参阅用户手册中的 {ref}`性能章节 <ch_performance>`。

对于 GPU（甚至 CPU），使用 `MatSetPreallocationCOO()` 和 `MatSetValuesCOO()` 可以更快地组装矩阵。

### 如何使用 PETSc 生成性能摘要？

运行时使用以下选项：

-l

og_view

此选项会输出程序运行时间、内存使用量和通信开销的综合摘要。有关如何解读摘要数据的信息，请参阅用户手册中的 {ref}`性能分析章节 <ch_profiling>`。

### 如何查看多重网格求解器/预条件器各层级所花费的时间？

使用 `-log_view` 和 `-pc_mg_log` 运行程序。

### 示例所需的输入矩阵从哪里获取？

有些示例使用 `$DATAFILESPATH/matrices/medium` 等文件。这些 PETSc 二进制格式的测试矩阵可在 [datafiles repository](https://gitlab.com/petsc/datafiles) 中获取。

### 将矩阵和向量写入二进制文件时，似乎会生成一些扩展名为 `.info` 的空文件。这是怎么回事？

PETSc 二进制查看器会将矩阵块大小等附加信息写入 `.info` 文件。这些文件无害；如果你确实不想生成它们，可以使用 `-viewer_binary_skip_info` 或 `PetscViewerBinarySkipInfo()`。

:::{note}
必须先调用 `PetscViewerBinarySkipInfo()`，再调用 `PetscViewerFileSetName()`。也就是说，不能直接使用 `PetscViewerBinaryOpen()`。
:::

### 为什么并行求解器比串行求解器慢，或者加速效果不佳？

可能有以下几种原因：

1. 先确认变慢的确实是 `KSPSolve()`（可使用 `-log_view` 运行代码）。较慢的部分往往是矩阵生成或其他操作。
2. 每个进程的工作量必须足够大，才能抵消通信开销。建议每个进程至少处理约 10,000 个未知量；这只是最低要求，最好达到 20,000 个或更多。使用多个 GPU 时，这一点尤为重要：每个 GPU 需要处理数百万个未知量。
3. 确认并行计算机的 {ref}`通信速度 <doc_faq_general_parallel>` 足以支持并行求解器。
4. 比较并行求解器和串行求解器的迭代次数。大多数预条件器在进程数增加时都需要更多迭代，块 Jacobi（默认的并行预条件器）尤其如此。可以尝试使用 `-pc_type asm`（`PCASM`）；进程数增加时，它的迭代次数增长会稍缓。也可以考虑多重网格预条件器，例如 `PCMG` 或 `PCHYPRE` 中的 BoomerAMG。

(doc_faq_pipelined)=

### 如何配置才能让流水线求解器高效运行？

流水线求解器（如 `KSPPGMRES`、`KSPPIPECG`、`KSPPIPECR` 和 `KSPGROPPCG`）可能需要特殊的 MPI 配置，才能有效地让归约操作与计算重叠。通常，这要求 MPI 实现支持 MPI-3 和多线程，并启用“进度线程”。详情请查阅 MPI 供应商或计算设施提供的文档。

- Cray MPI MPT-5.6 支持 MPI-3。要启用线程支持，请将 `$MPICH_MAX_THREAD_SAFETY` 设为 "multiple"，并设置 `$MPICH_ASYNC_PROGRESS` 或 `$MPICH_NEMESIS_ASYNC_PROGRESS`。例如：
  ```console
  $ export MPICH_MAX_THREAD_SAFETY=multiple
  $ export MPICH_ASYNC_PROGRESS=1
  $ export MPICH_NEMESIS_ASYNC_PROGRESS=1
  ```

- MPICH 3.0 及更高版本实现了 MPI-3 标准，且默认配置支持多线程。要启用进度线程，请设置环境变量 `$MPICH_ASYNC_PROGRESS`。例如：
  ```console
  $ export MPICH_ASYNC_PROGRESS=1
  ```

### 使用 PETSc 单精度模式（运行 `configure` 时指定 `--with-precision=single`）时，运算使用单精度还是双精度？

PETSc 在计算过程中**不会**显式地将单精度数转换为双精度数；实际采用的处理方式取决于硬件和编译器。例如，编译器可能会将单精度数放入常用的双精度寄存器，再使用双精度浮点运算单元；也可能使用直接处理单精度数的 SSE2 指令。有时很难弄清编译器具体做出了什么选择。在某些情况下，可以通过编译器标志影响这一选择。

### 为什么牛顿法（SNES）不收敛，或收敛缓慢？

牛顿法可能因多种原因不收敛，以下是一些最常见的原因：

- 雅可比矩阵有误（或者串行计算时正确，并行计算时不正确）。
- 线性系统{ref}`未能求解 <doc_faq_execution_kspconv>`，或者求解精度不足。
- 雅可比系统存在奇异性，而线性求解器未能处理这种情况。
- 函数求值例程存在错误。
- 函数不连续，或者一阶导数不连续（例如发生相变或使用 TVD 限制器时）。
- 方程可能无解（例如系统出现极限环而非稳态），也可能是从初始猜测到稳态解之间存在一道“障碍”（例如，反应物必须先点燃并燃烧才能达到稳态，而燃烧期间的稳态残差反而更大）。

以下是一些帮助调试牛顿法不收敛的方法：

- 在单进程上运行，检查问题是否只在并行计算时出现。

- 使用 `-info` 运行，以获取有关求解过程的更详细信息。

- 使用以下选项运行

  ```text
  -snes_monitor -ksp_monitor_true_residual -snes_converged_reason -ksp_converged_reason
  ```

  - 如果线性求解不收敛，请检查雅可比矩阵是否正确，然后参见{ref}`此问题 <doc_faq_execution_kspconv>`。
  - 如果预处理后的残差收敛，而真实残差没有收敛，预条件器可能是奇异的。
  - 如果线性求解收敛良好，但线搜索失败，雅可比矩阵可能有误。

- 使用 `-pc_type lu` 或 `-pc_type svd` 运行，检查是否是线性求解器性能不佳导致问题。

- 使用 `-mat_view` 或 `-mat_view draw` 运行，以查看雅可比矩阵是否合理。

- 使用 `-snes_test_jacobian -snes_test_jacobian_view` 运行，检查所用的雅可比矩阵是否有误。再添加 `-mat_fd_type ds` 运行并比较输出，检查结果是否对差分参数的选择敏感。

- 使用 `-snes_mf_operator -pc_type lu` 运行，检查所用的雅可比矩阵是否有误。如果问题规模太大，无法直接求解，请尝试

  ```text
  -snes_mf_operator -pc_type ksp -ksp_ksp_rtol 1e-12.
  ```

  比较添加 `-mat_mffd_type ds` 后的输出，判断结果是否对差分参数的选择敏感。

- 使用 `-snes_linesearch_monitor` 运行，检查线搜索是否失败（这通常表明雅可比矩阵有误）。PETSc 3.1 及更早版本使用 `-info`，PETSc 3.2 使用 `-snes_ls_monitor`，PETSc 3.3 及更高版本使用 `-snes_linesearch_monitor`。

如果以上检查均未发现问题，可以尝试以下方法改善牛顿迭代：

- 使用网格序列（`-snes_grid_sequence`）在更细的网格上生成更好的初始猜测；如果使用 `DM`，只需启用此选项即可。

- 使用四倍精度运行，例如：

  ```console
  $ ./configure --with-precision=__float128 --download-f2cblaslapack
  ```

  :::{note}
  四倍精度需要 PETSc 3.2 或更高版本，以及较新版本的 GNU 编译器。
  :::

- 调整单位（无量纲化）、边界条件的缩放方式或问题的表述，使雅可比矩阵的条件数更好。参见 [Buckingham pi theorem](https://en.wikipedia.org/wiki/Buckingham_%CF%80_theorem) 和 [Dimensional and Scaling Analysis](https://epubs.siam.org/doi/pdf/10.1137/16M1107127)。

- 对函数中一阶导数不连续的部分进行平滑处理（残差计算中使用“if”语句时常会出现这种情况，例如相变或 TVD 限制器）。如果这些不连续性不可忽略，可使用变分不等式求解器（`SNESVINEWTONRSLS`）。

- 尝试使用信赖域方法（`-ts_type tr`），并视情况调整参数。

- 从已知解出发，引入某个延拓参数进行求解；对于稳态问题，参见 `TSPSEUDO`。

- PHCpack 等同伦求解器软件包可以求出所有可能的解，并确认是否已找到全部解；不过，这类软件包不具备良好的可扩展性，只适用于小规模问题。

(doc_faq_execution_kspconv)=

### 为什么线性求解器（KSP）不收敛，或收敛缓慢？

:::{tip}
排查方法为何不收敛时，务必使用 `-ksp_converged_reason -ksp_monitor_true_residual` 运行！
:::

KSP 不收敛的常见原因有：

- 对非对称问题使用了对称方法。

- 方程意外奇异（例如忘记施加边界条件）。请使用 `-pc_type svd -pc_svd_monitor` 对小问题进行检查。

- 方程有意设置为奇异（例如存在常数零空间），但没有将这一信息告知 Krylov 方法，参见 `MatSetNullSpace()`。每当奇异性发生变化，都要告知相应的 Krylov 子空间求解器。否则，你的计算和键盘操作许可证将立即被吊销，你还会受到最近的 Krylov 子空间方法代表的严厉训斥。

- 方程有意设置为奇异，并且调用了 `MatSetNullSpace()`，但右端项与方程不相容。调用 `KSPSolve()` 前，可能需要先对右端项调用 `MatNullSpaceRemove()`。参见 `MatSetTransposeNullSpace()`。

- 方程组是不定的，因此标准预条件器可能不起作用。通常可以根据物理问题判断这一点，也可以使用以下选项进行检查：

  ```text
  -ksp_compute_eigenvalues -ksp_gmres_restart 1000 -pc_type none
  ```

  对于简单的鞍点问题，可以尝试

  ```text
  -pc_type fieldsplit -pc_fieldsplit_type schur -pc_fieldsplit_detect_saddle_point
  ```

  对于更复杂的问题，请查阅文献，寻找稳健的求解方法。若需要有关实现这些方法的建议，可联系 <mailto:petsc-users@mcs.anl.gov> 或 <mailto:petsc-maint@mcs.anl.gov>。

- 如果该方法在预条件残差意义下收敛，但在真实残差意义下不收敛，那么预条件器很可能是奇异的或近似奇异的。这在鞍点问题（例如不可压缩流）或强非对称算子（例如具有大时间步长的低马赫数双曲问题）中很常见。

- 预条件器可能过弱或不稳定。试试 `-pc_type asm -sub_pc_type lu`，看看能否加快收敛。如果 GMRES 重启时损失了太多进展，可尝试增大重启长度，例如使用 `-ksp_gmres_restart 300`。如果有可用的转置，也可以尝试 `-ksp_type bcgs` 或其他无需重启的方法。

  :::{note}
  遗憾的是，这些方法的收敛表现往往不稳定。
  :::

- 预条件器是非线性的（例如，预条件过程中包含嵌套迭代求解），请尝试 `-ksp_type fgmres` 或 `-ksp_type gcr`。

- 你正在使用几何多重网格，但某些方程（通常是边界条件）在不同层上的缩放不相容。请尝试 `-pc_mg_galerkin`，以代数方式构造缩放正确的粗层算子；如果希望使用重新离散化的粗层，则应确保各层的方程采用相同的缩放方式。

- 矩阵的条件数很大。请检查 {ref}`条件数 <doc_faq_usage_condnum>`。

  - 尝试调整各分量和边界条件的相对缩放，以改善矩阵的条件数。
  - 也可以考虑改变问题的表述方式，使其对应的代数方程更易于求解。

- 调整单位（进行无量纲化）、边界条件的缩放或问题的表述方式，以改善雅可比矩阵的条件数。参见 [Buckingham π 定理](https://en.wikipedia.org/wiki/Buckingham_%CF%80_theorem) 和 [量纲与缩放分析](https://epubs.siam.org/doi/pdf/10.1137/16M1107127)。

- 经典 Gram–Schmidt 正交化可能变得不稳定。请尝试 `-ksp_orthogonalization mgs`，或改用其他正交化方式的方法，例如 `-ksp_type gcr`。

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

### 在 C++ 中，程序结束时调用 `VecDestroy()`（或销毁其他 PETSc 对象）导致崩溃

如果 C++ 类的析构函数在程序结束时自动调用，而此时 `PetscFinalize()` 已经执行，就可能导致这种崩溃。可以使用以下代码：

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

某些 MPI 实现使用的 hwloc 库会打印此消息，可以忽略。若要禁止打印此消息，请将环境变量 `HWLOC_HIDE_ERRORS` 设为 2。例如：

```
export HWLOC_HIDE_ERRORS=2
```

也可以将这条命令添加到登录配置文件中，例如 `~/.bashrc`。

### 如何关闭 PETSc 的信号处理，以便在 `xlf` 中使用 `-C` 选项？

调用 `PetscInitialize()` 后立即调用 `PetscPopSignalHandler()`。

一些 Fortran 编译器（包括 IBM xlf、xlF 等）提供了编译选项，用于检查 Fortran 数组访问是否越界（IBM 编译器的选项为 `-C`）。这项功能很有用，但要求显式指定数组维度，不能使用 `*`。

### 如果 `-start_in_debugger` 在我的机器上不起作用，该如何调试？

可以使用脚本 <https://github.com/Azrael3000/tmpi>，通过 tmux 在调试器中运行多个 MPI 进程。

在较新的 macOS 系统上，必须属于管理员组才能使用调试器。

在较新的 Ubuntu Linux 系统上，必须禁用 `ptrace_scope`：

```console
$ sudo echo 0 > /proc/sys/kernel/yama/ptrace_scope
```

这样才能正常使用调试器启动功能。

如果 `-start_in_debugger` 在你的操作系统上不起作用，对于单处理器作业，可以直接尝试使用调试器，例如：`gdb ex1`。你也可以使用 [TotalView](https://totalview.io/products/totalview)，这是一款优秀的图形化并行调试器。

### 如何查看我的代码卡在哪里？

你可以使用 `-start_in_debugger` 选项在调试器中启动所有进程（每个进程都会在各自的 xterm 中启动），也可以在 [TotalView](https://totalview.io/products/totalview) 中运行。然后，在每个 xterm 中输入 `cont`（继续运行）。确认程序已挂起后，在每个 xterm 中按 Ctrl+C，再输入 `where`，查看各进程的堆栈跟踪。

### 在调试器中如何检查 PETSc 向量和矩阵的值？

下面以 `gdb` 为例说明；其他调试器的操作应该类似。获取数组后，可以直接查看本进程拥有的 `Vec` 元素。对于 `Vec` 变量 v，可以用以下命令打印其所有本地元素：

```console
(gdb) p ((Vec_Seq*) v->data)->array[0]@v->map.n
```

不过，检查矩阵要复杂得多，因此建议使用默认查看器查看对象。对于 `Vec` 变量 v 和 `Mat` 变量 m，可以这样做：

```console
(gdb) call VecView(v, 0)
(gdb) call MatView(m, 0)
```

或者，若要使用 `MPI_COMM_WORLD` 以外的通信器：

```console
(gdb) call MatView(m, PETSC_VIEWER_STDOUT_(m->comm))
```

TotalView 8.8.0 及更高版本支持由库提供代码，在调试器中显示对象。因此，理论上可以为每种 PETSc 对象（如 `Vec`、`Mat`）编写自定义代码，打印对象中的值。目前，我们只为 `Vec` 和 `Mat` 实现了最基本的显示功能。例程 `TV_display_type()`（位于 `src/vec/vec/interface/vector.c`）展示了如何编写这类代码。如果你希望添加更多显示功能，请联系我们。

### 如何查找非数（NaN）或无穷大等浮点异常的原因？

定位浮点异常的最佳方法是使用调试器。在受支持的架构上（包括 Linux 和基于 glibc 的系统），只需在调试器中运行程序，并向 PETSc 应用程序传递 `-fp_trap`。这会启用浮点异常陷阱，调试器将在程序首次发生除零或以其他方式产生浮点异常的代码行处中断。

如果不使用调试器，在调试模式下通过 `-fp_trap` 运行程序，只能确定发生错误的函数，无法确定出错的代码行或异常类型。如果你的架构不支持 `-fp_trap`，请查阅调试器文档；通常可以配置调试器来捕获浮点异常。

(error_libimf)=

### 加载共享库时出错：无法打开共享对象文件 libimf.so：没有此文件或目录

运行应用程序之前，先加载构建 PETSc 时使用的 Intel 编译器环境。在受管系统上，加载相应的编译器模块。对于 Intel oneAPI 安装，根据安装布局，执行 `source setvars.sh` 或 `source oneapi-vars.sh`；参见 Intel 的[环境设置说明](https://www.intel.com/content/www/us/en/docs/oneapi/programming-guide/2024-0/use-the-setvars-script-with-linux-or-macos.html)。批处理脚本中也要加入这项环境设置，因为脚本可能不会读取交互式 shell 的初始化文件。

(object_type_not_set)=

### “Object Type Not Set: Argument # N”是什么意思？

许多 PETSc 对象操作都要求先设置对象的具体类型，再执行操作。因此，在调用导致错误的操作之前，必须调用 `XXXSetType()` 或 `XXXSetFromOptions()`。例如：

```
Mat A;

PetscCall(MatCreate(PETSC_COMM_WORLD, &A));
PetscCall(MatSetValues(A,....));
```

这样写无法正常工作。必须先调用 `MatSetType()` 或 `MatSetFromOptions()`，再调用 `MatSetValues()`。也就是说：

```
Mat A;

PetscCall(MatCreate(PETSC_COMM_WORLD, &A));

PetscCall(MatSetType(A, MATAIJ));
/* Will override MatSetType() */
PetscCall(MatSetFromOptions());

PetscCall(MatSetValues(A,....));
```

(split_ownership)=

### `PetscSplitOwnership()` 报告“sum of local lengths ...”错误是什么意思？

在此前调用 `VecSetSizes()`、`MatSetSizes()`、`VecCreateXXX()` 或 `MatCreateXXX()` 时，你传入的本地大小和全局大小与处理器数量不匹配。例如，本地大小为 2、全局大小为 100，而运行时使用两个处理器，那么本地大小之和为 4，而不是 100，因此这些设置无法成立。

(valgrind)=

### “corrupt argument”、“caught signal”、“SEGV”、“segmentation violation”或“bus error”是什么意思？我可以使用 Valgrind 或 CUDA Compute Sanitizer 调试内存损坏问题吗？

有时，这类错误表示函数参数无效。在 Fortran 中，可能是调用时漏传了某个参数，尤其是最后的 `PetscErrorCode` 参数。

除此之外，这类错误通常由内存损坏引起，也就是说，代码在某处写入了数组边界之外的位置。要查找问题，请使用 `-malloc_debug` 选项重新运行调试版程序。有时程序只在优化版中崩溃；此时也可以使用 `-malloc_debug` 运行优化版。如果确认问题由内存损坏引起，可以在崩溃位置附近的代码中插入宏 `CHKMEMQ`，以确定具体是哪一行导致了问题。

如果 `-malloc_debug` 没有帮助，在 NVIDIA CUDA 系统上可以使用 <https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/index.html>。例如：`compute-sanitizer --tool memcheck [sanitizer_options] app_name [app_options]`。

如果 `-malloc_debug` 没有帮助，在 GNU/Linux（macOS 除外）上可以使用 [Valgrind](http://valgrind.org)。请按以下步骤操作：

1. 使用 `--download-mpich --with-debugging` 选项配置 PETSc（也可以使用其他 MPI 实现，但大多数实现会产生 Valgrind 误报）。

2. 使用此版本的 PETSc 编译您的应用程序代码。

3. 使用 Valgrind 运行。

   ```console
   $ mpiexec -n NPROC valgrind --tool=memcheck -q --num-callers=20 \
   --suppressions=$PETSC_DIR/share/petsc/suppressions/valgrind \
   --log-file=valgrind.log.%p PETSCPROGRAMNAME -malloc off PROGRAMOPTIONS
   ```

:::{note}
- 选项 `--with-debugging` 可使 valgrind 输出包含源文件和行号信息的堆栈跟踪。
- 使用 `--download-mpich` 构建的 MPI 可通过 valgrind 检查；其他 MPI 构建可能会导致 valgrind 报告误报。
- 使用构建 PETSc 时所用 MPI 安装中的 `mpiexec`。对于使用 `--download-mpich` 的就地构建，该程序通常位于 `$PETSC_DIR/$PETSC_ARCH/bin/mpiexec`。
- 选项 `--log-file=valgrind.log.%p` 会将每个进程的输出分别写入不同文件，因为 `%p`（即 PID）对每个 MPI 进程都不同。
:::

您也可以考虑使用 <http://drmemory.org>。它支持 GNU/Linux、Apple Mac OS 和 Microsoft Windows。（注意：我们自己尚未试用过。）

(zeropivot)=

### “在 LU 分解中检测到零主元”是什么意思？

LU、ILU、Cholesky 或 ICC 稀疏矩阵分解中出现零主元，并不一定意味着矩阵是奇异的。您可以使用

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

来避免出现零主元。在 bjacobi 或 ASM 预条件器中，对各个块使用 lu、ilu、cholesky 或 icc 时，`[level]` 为 `sub`；在多重网格平滑器内部或粗网格求解器中使用这些分解时，`[level]` 为 `mg_levels` 或 `mg_coarse`。参见 `PCFactorSetShiftType()` 和 `PCFactorSetShiftAmount()`。

如果矩阵是奇异矩阵，也可能发生此错误；有关如何处理，请参见 `MatSetNullSpace()`。如果错误出现在矩阵的第 0 行，很可能是生成矩阵的代码有误。

### 创建绘图窗口或 `PETSCVIEWERDRAW` 窗口，或使用选项 `-ksp_monitor draw::draw_lg`、`-snes_monitor draw::draw_lg` 后，程序似乎运行正常，但窗口始终没有打开

这些库在编译时未启用 X 窗口支持。请确认运行 `configure` 时使用了选项 `--with-x`。

### 程序运行时占用的内存似乎不断增加，尽管您认为自己并未分配更多内存

可能是以下原因之一：

- 您创建了新的 PETSc 对象，却没有释放它们。
- PETSc 或您的代码中存在内存泄漏。
- 还有一种较隐蔽的情况（适用于使用 Fortran 的情形）：在 Fortran 中声明大型数组时，操作系统不会立即为数组分配所有内存页；只有在您开始访问数组中的相应位置时，才会分配这些内存页。因此，如果代码每一步都访问数组中更靠后的元素，那么用 `ps` 或 `top` 查看时，虚拟内存使用量就会“持续”增加。
- 您运行程序时使用了 `-log`、`-log_mpe` 或 `-log_all` 选项。这些选项会将大量日志信息保存在内存中，直到程序运行结束。
- 您链接了 MPI 性能分析库，这会导致记录所有 MPI 活动。另一个迹象是，程序结束时可能会输出有关写入日志文件的消息。

以下建议或许有帮助：

- 使用 `-malloc_debug` 和 `-malloc_view` 选项运行程序。也可以在代码中适当位置调用 `PetscMallocDump()` 和 `PetscMallocView()`，跟踪已分配但尚未释放的内存。使用 `PetscMallocGetCurrentUsage()` 和 `PetscMemoryGetCurrentUsage()` 监控当前内存用量；使用 `PetscMallocGetMaximumUsage()` 和 `PetscMemoryGetMaximumUsage()` 查看程序运行过程中的最大内存用量。
- 这只是 Unix 的正常行为，不会造成危害。
- 不要使用 `-log`、`-log_mpe` 或 `-log_all` 选项；也可以调用 `PetscLogEventDeactivate()` 或 `PetscLogEventDeactivateClass()`，关闭特定事件的日志记录。
- 确保没有链接 MPI 性能分析库。

### 调用 `MatPartitioningApply()` 时出现消息“Error! Key 16615 Not Found”

您使用的矩阵图不对称。矩阵分区要求使用对称矩阵。

### 使用 GMRES 时，重启处打印的第二个残差范数与第一个不一致

例如：

```text
26 KSP Residual norm 3.421544615851e-04
27 KSP Residual norm 2.973675659493e-04
28 KSP Residual norm 2.588642948270e-04
29 KSP Residual norm 2.268190747349e-04
30 KSP Residual norm 1.977245964368e-04
30 KSP Residual norm 1.994426291979e-04 <----- At restart the residual norm is printed a second time
```

这其实并不奇怪！GMRES 根据前几次迭代的残差范数和当前迭代中计算出的量之间的递推关系，计算每次迭代的残差范数，而不是直接计算 $\| b - A x^{n} \|$。

有时，尤其是矩阵病态或通过差分计算矩阵-向量乘积时，GMRES 计算出的残差范数会逐渐偏离其真实值。重启时，程序会直接计算残差范数，因此会出现这种看似“奇怪”的差异。如果漂移不大，就不会造成影响，也不会降低 GMRES 所得解的精度。

使用更强的预条件器通常可以减小漂移，使其不那么明显。如果采用无矩阵方式运行，则可能需要调整无矩阵参数。

### 为什么某些 Krylov 方法似乎每次迭代都会打印两个残差范数？

例如：

```text
1198 KSP Residual norm 1.366052062216e-04
1198 KSP Residual norm 1.931875025549e-04
1199 KSP Residual norm 1.366026406067e-04
1199 KSP Residual norm 1.931819426344e-04
```

某些 Krylov 方法（例如 `KSPTFQMR`）在循环内部实际上包含一个长度为 2 的“子迭代”。两个子步都会各自计算矩阵-向量乘积、应用预条件器，并更新残差近似值。因此，输出看起来像是每次迭代都打印了两个残差范数。也可以将其理解为迭代次数加倍。

### 无法定位 PETSc 动态库 `libpetsc`

使用动态库时，库安装后不能再移动。集群上也可能出现这种情况：运行节点上的路径与编译前端上的路径不同。**不要使用动态库或共享库**。运行 `configure` 时指定 `--with-shared-libraries=0 --with-dynamic-loading=0`。

:::{important}
此选项已在 PETSc v3.5 中移除
:::

### 如何确定是哪次 PETSc 更新导致代码出错？

如果代码在 PETSc 开发历史中的某个版本上可以正常工作，但在最新版本中出现问题，可以用 Git 找出可能导致这一变化的代码提交。你需要：

- 使用 Git 获取 PETSc 源代码
- 找到已知可正常工作的 PETSc 版本对应的 Git 提交
- 找到已知存在问题的 PETSc 版本对应的 Git 提交
- 使用 Git 的 [bisect](https://mirrors.edge.kernel.org/pub/software/scm/git/docs/git-bisect.html) 功能

Git bisect 的操作步骤如下：

1. 获取 PETSc 开发版源代码（即 Git 中的 `main` 分支）

   ```console
   $ git clone https://gitlab.com/petsc/petsc.git
   ```

2. 找到用于启动二分查找的正常版本和问题版本的提交。可以通过查看 `git log`、`gitk`、<https://gitlab.com/petsc/petsc>，或 petsc-release 克隆仓库的 Web 历史记录来查找。假设已知有问题的提交是 21af4baa815c，已知正常的提交是 5ae5ab319844。

3. 使用这两个已知提交启动二分查找。构建 PETSc 并测试代码，以确认各提交对应的正常或异常行为：

   ```console
   $ git bisect start 21af4baa815c 5ae5ab319844
   ```

   构建并测试；例如，可能发现当前状态有问题：

   ```console
   $ git bisect bad
   ```

   构建并测试；例如，可能发现当前状态正常：

   ```console
   $ git bisect good
   ```

   重复执行二分查找、构建 PETSc 并测试代码，判断代码是否正常工作。经过约 5–15 次迭代后，`git bisect` 就能精确定位导致应用程序行为发生变化的代码提交。

:::{tip}
更多调试技巧，请参见 [git-bisect(1)](https://mirrors.edge.kernel.org/pub/software/scm/git/docs/git-bisect.html) 和 [Git Book 的调试章节](https://git-scm.com/book/en/Git-Tools-Debugging-with-Git)。
:::

### 如何解决“PMIX Error: error in file gds_ds12_lock_pthread.c”错误？

使用 Open MPI 和启用了线程的 OpenBLAS 时（也可能是使用其他线程软件包时），似乎会出现此错误。

```console
$ export PMIX_MCA_gds=hash
```

这应该可以解决问题。

______________________________________________________________________

(doc_faq_sharedlibs)=

## 共享库

### 我可以将 PETSc 库安装为共享库吗？

可以。运行以下命令：

```console
$ ./configure --with-shared-libraries
```

### 为什么要使用共享库？

链接共享库时，共享库中的函数符号不会复制到可执行文件中。因此，与使用常规库相比，可执行文件会小得多。这有几方面好处：

- 创建多个可执行文件时，可以节省磁盘空间。
- 编译速度会大幅提升，因为编译器需要写入磁盘的可执行文件小得多。

### 如何链接 PETSc 共享库？

默认情况下，编译器会链接共享库，而不是常规库，无需进行特殊设置。

### 如果要链接常规 `.a` 库文件，该怎么办？

必须使用选项 `--with-shared-libraries=0` 运行 `configure`。可以为此构建使用不同的 `$PETSC_ARCH`，以便在两种构建之间轻松切换。

### 如果要将可执行文件移到另一台机器上，该怎么办？

你还需要能够访问新机器上的共享库。另一种办法是构建不使用共享库的可执行文件：先删除共享库，再创建可执行文件。

```{bibliography} /petsc.bib
:filter: docname in docnames
```

