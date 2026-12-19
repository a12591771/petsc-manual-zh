---
html_theme.sidebar_secondary.remove: 'true'
---

(ch_streams)=

# STREAMS：示例研究

PETSc中的大多数算法都受内存带宽限制。模拟速度主要取决于计算机可实现的总内存带宽[^achievable-footnote]，而非浮点运算单元的速度或数量。

STREAMS基准测试是本领域的重要工具，可通过测量可实现的内存带宽，帮助我们深入了解并行性能及其扩展性。PETSc提供了多种`triad` STREAMS基准测试实现，包括<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/benchmarks/streams/OpenMPVersion.c.html">OpenMP版本</a>和<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/benchmarks/streams/MPIVersion.c.html">MPI版本</a>。

```
for (int j = 0; j < n; ++j) a[j] = b[j]+scalar*c[j]
```

STREAMS测量在共享内存节点上运行`n`个独立线程或进程时可实现的总内存带宽。每个线程或进程访问数组中互不重叠的内存区域，数组总长度为`N`。

带宽按`3*n*sizeof(double)/min(time[])`计算，计时使用`MPI_Wtime()`。计时器调用耗时不到3e-08秒，远小于基准测试的运行时间。STREAMS基准测试刻意设计得易于并行：每个线程或进程只处理自己的数据，与其他线程或进程处理的数据完全独立。虽然实际模拟的内存访问模式更复杂，但大多数偏微分方程（PDE）计算都包含大段私有数据，只在幽灵区（halo）交换数据。因此，STREAMS采用的完全独立、互不重叠的内存访问模式仍能提供有用的信息。

随着线程或进程数量增加，带宽会在某个`n`值处开始饱和；这个值通常小于节点上的核心数。带宽饱和的快慢，以及特定系统上可获得的加速比（或并行效率），有助于判断内存带宽受限计算的预期性能。

图{any}`fig_gcc_streams`展示了在一台Intel系统上运行时达到的总内存带宽和加速比；该系统的详细信息见下文。开始时，核心数增加会使带宽迅速提升；使用更多核心后，带宽增幅则逐渐减小。还需注意，增加核心数带来的性能提升并不一定单调。这是因为核心与各级缓存之间的互连结构较为复杂，而且线程或进程到核心的分配方式也会影响性能。

:::{figure} /images/manual/gcc_streams.svg
:alt: STREAMS benchmark gcc
:name: fig_gcc_streams

STREAMS 基准测试（gcc）
:::

理解内存带宽受限的计算，需要掌握三个重要概念。

- 将线程或进程**绑定**到共享内存节点中的硬件子集。Unix 操作系统允许线程和进程在计算过程中迁移到节点的不同核心上，这种迁移由操作系统（OS）管理。[^memorymigration-footnote]
  原本“靠近”某些数据的线程或进程，迁移后可能突然离这些数据很远。
  将线程或进程绑定到硬件单元，可以防止或限制这种迁移。
- 使用更多线程或进程时，需要将它们**映射**（分配）到硬件子集。物理内存划分为多个独立单元，每个单元都能提供一定的内存带宽。不同核心可能与不同内存单元连接得更紧密。这会导致非统一内存访问（**NUMA**）：特定核心的内存访问延迟或带宽取决于所请求内存的物理地址。
  线程或进程从一个增加到两个时，通常希望第二个线程或进程使用不同的内存单元，而不与第一个线程或进程共享同一单元。
  将每个新线程或进程映射到不与已分配核心共享内存单元的核心，可提高总带宽。
- 除了映射，还必须确保每个线程或进程**使用距离最近的内存单元中的数据**。操作系统依据**首次触碰**原则选择存放虚拟内存新页面的内存单元：首次触碰某个内存地址（读取或写入）的线程或进程所在的核心，决定该数据页分配到哪个内存单元。对于多个进程，这一过程会自动进行，因为每个进程的数据只会由该进程（在某个核心上）触碰。对于线程，则必须确保每个线程要处理的数据由该线程首先触碰。
  例如，如果由第一个线程初始化整个数组，而之后由多个线程访问，性能就会下降。
  对于始终驻留在缓存中的小型数组，首次触碰可能不会影响性能。

MPI 和 OpenMP 提供了绑定进程和核心、映射进程和核心的方法，也提供了显示当前映射的方式。

- MPI：`mpiexec` 选项

  - --bind-to hwthread | core | l1cache | l2cache | l3cache | socket | numa | board
  - --map-by hwthread | core | socket | numa | board | node
  - --report-bindings
  - --cpu-list 核心列表
  - --cpu-set 核心集合列表

- OpenMP：环境变量

  - OMP_NUM_THREADS=n
  - OMP_PROC_BIND=close | spread
  - OMP_PLACES="核心集合列表"，例如 \{0:2\},\{2:2\},\{32:2\},\{34:2}
  - OMP_DISPLAY_ENV=false | true
  - OMP_DISPLAY_AFFINITY=false | true

合适的设置可能是实现高性能的关键；默认设置可能导致性能不佳。STREAMS 基准测试中表现最佳的绑定方式，通常也适用于大型 PETSc 应用程序。Linux 命令 `lscpu` 和 `numactl -H` 可用于了解硬件配置。

MPI 初始化（包括使用 `mpiexec`）可能会改变 OpenMP 默认的绑定和映射行为，从而显著影响应用程序的运行时间。<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69.c.html">C</a> 和 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69f.F90.html">Fortran</a> 示例展示了这一点。

我们不通过 `mpiexec` 运行 `ex69f`，而是直接使用四个 OpenMP 线程运行；结果显示几乎实现了理想的并行扩展。进程的 CPU 时间（即进程中四个线程的 CPU 时间总和）与墙钟时间相同，这表明每个线程都按预期运行在不同的核心上。

```
$ OMP_NUM_THREADS=4  ./ex69f
  CPU time reported by cpu_time()               6.1660000000000006E-002
  Wall clock time reported by system_clock()    1.8335562000000000E-002
  Wall clock time reported by omp_get_wtime()   1.8330062011955306E-002
```

通过 `mpiexec` 运行时，墙钟时间明显不同，这表明四个线程都运行在同一个核心上。

```
$ OMP_NUM_THREADS=4 mpiexec -n 1  ./ex69f
  CPU time reported by cpu_time()               7.2290999999999994E-002
  Wall clock time reported by system_clock()    7.2356641999999999E-002
  Wall clock time reported by omp_get_wtime()   7.2353694995399565E-002
```

向 `mpiexec` 添加绑定和映射选项后，结果如下：

```
$ OMP_NUM_THREADS=4 mpiexec --bind-to numa -n 1 --map-by core ./ex69f
  CPU time reported by cpu_time()               7.0021000000000000E-002
  Wall clock time reported by system_clock()    1.8489282999999999E-002
  Wall clock time reported by omp_get_wtime()   1.8486462999135256E-002
```

因此可以判断，这个 `mpiexec` 实现默认会将进程（包括其所有线程）绑定到同一个核心。还可以考虑使用 `mpiexec` 选项 `--map-by socket:pe=$OMP_NUM_THREADS`，确保每个线程都能在独立的核心上运行。

注意，仅设置 `OMP_PROC_BIND=spread` 并不能解决这个问题，下面的输出可作说明。

```
$ OMP_PROC_BIND=spread OMP_NUM_THREADS=4 mpiexec -n 1  ./ex69f
  CPU time reported by cpu_time()               7.2841999999999990E-002
  Wall clock time reported by system_clock()    7.2946015000000003E-002
  Wall clock time reported by omp_get_wtime()   7.2942997998325154E-002
```

Fortran 例程 `cpu_time()` 在多线程运行时有时会给出误导性结果。再看这个 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69f.F90.html">Fortran</a> 示例。对于可用核心充足且线程正确绑定到核心的 OpenMP 并行循环，进程 CPU 时间通常约为墙钟时间的线程数倍。相反，对于未并行化的循环（例如 Fortran 示例中的第二个循环），预期的 CPU 时间应与墙钟时间相当。但实际情况未必如此：例如，我们曾在使用 Intel ifort 编译器的 Intel 系统上运行该 Fortran 示例，发现第二个循环记录的 CPU 时间约为墙钟时间的线程数倍，尽管只有一个线程在执行该循环。因此，比较 OpenMP 计算的 CPU 时间与墙钟时间，无法可靠地衡量 OpenMP 带来的加速效果。

## 大型数组的 STREAMS 基准测试详析

下面详细介绍我们在一台 Intel Icelake 系统上的测试结果。该系统使用 Intel(R) Xeon(R) Platinum 8362 CPU @ 2.80 GHz 处理器，在两个插槽上各有 32 个核心；每个插槽包含一个 NUMA 区域，因此系统共有两个 NUMA 区域。它配备 48 MB L3 缓存和 32 个 1.25 MB L2 缓存，每个 L2 缓存由两个核心共享。系统运行 Rocky Linux 8.8 (Green Obsidian) 发行版。测试使用的编译器包括 GNU 12.2、Intel(R) oneAPI Compiler 2023.0.0（含 icc 和 icx）以及 NVIDIA nvhpc/23.1。除 nvhpc 使用 MPI 3.15 外，其余测试使用 OpenMPI 4.0.7。编译器选项如下：

- gcc -O3 -march=native
- icc -O3 -march=native
- icx -O3 -ffinite-math-only（未使用 -xHost；该选项用于替代 -march=native，但会导致编译器崩溃）
- nvc -O3 -march=native

我们首先使用长度为 $1.6\times10^8$ 的大型双精度数组运行 STREAMS 基准测试；数组规模足够大，可以排除缓存效应。图 {any}`fig_streams` 展示了 gcc、icc、icx 和 nvc 使用 MPI 和 OpenMP 时测得的带宽。测试采用各自的默认绑定方式，也采用 MPI 绑定选项 `--bind-to core --map-by numa` 和 OpenMP 绑定选项 `spread`。

:::{figure} /images/manual/streams.svg
:alt: STREAMS 基准测试
:name: fig_streams

Intel 系统上的 STREAMS 综合性能
:::

注意图 {any}`fig_gcc_streams` 中 gcc 使用 OpenMP 绑定时出现的两处性能低谷。使用 `spread` 绑定时，核心数较少的情况下性能更好，但核心数较多时性能反而较差。这是 gcc 的 `spread` 选项存在缺陷所致：线程在两个 NUMA 域中的分布不均。例如，gcc 的 `OMP_DISPLAY_AFFINITY` 输出显示，28 个线程中有 12 个被放置在 NUMA 区域 1，另外 16 个被放置在另一个 NUMA 区域。其他编译器则会将线程均匀分布在两个 NUMA 域中。

图 {any}`fig_icc_streams` 展示了使用 icc 编译器时的性能。icc 为该基准测试生成的代码明显快于其他编译器，因此尽管其性能更高，测得的 STREAMS 加速比却较小。使用 icc、icx 和 nvc 时，OpenMP 绑定下没有显著的性能低谷；例如，`OMP_DISPLAY_AFFINITY` 输出确认，28 个线程中有 14 个分配到每个 NUMA 域，这与 gcc 的情况不同。使用 OpenMP 选项 `OMP_PLACES`，让 gcc 采用 icc 使用的确切线程放置方式后，gcc 的 OpenMP 绑定结果中的大部分性能低谷便消失了。因此我们得出结论：在此系统上，由于 gcc 的这一缺陷，`spread` 选项并不总能实现最佳的线程放置。

:::{figure} /images/manual/icc_streams.svg
:alt: icc 的 STREAMS 基准测试
:name: fig_icc_streams

icc 的 STREAMS 基准测试
:::

图 {any}`fig_icx_streams` 展示了使用 icx 编译器时的性能。

:::{figure} /images/manual/icx_streams.svg
:alt: STREAMS benchmark icx
:name: fig_icx_streams

STREAMS 基准测试：icx
:::

:::{figure} /images/manual/nvc_streams.svg
:alt: STREAMS benchmark nvc
:name: fig_nvc_streams

STREAMS 基准测试：nvc
:::

为了解释使用 icc 时 STREAMS 性能为何不同，我们采用能够产生与 gcc 和 icx 相同结果的最高优化级别重新运行测试：使用 `-O1`，但不使用 `-march=native`。结果见图 {any}`fig_icc_O1_streams`。果然，此时的结果与 gcc 和 icx 的结果一致。

:::{figure} /images/manual/icc_O1_streams.svg
:alt: STREAMS benchmark icc -O1
:name: fig_icc_O1_streams

STREAMS 基准测试：icc（`-O1`）
:::

接下来，{any}`fig_streams_pe` 展示使用 gcc 测得的 STREAMS 结果，其中采用并行效率而非加速比作为指标。

:::{figure} /images/manual/gcc_streams_pe.svg
:alt: STREAMS parallel efficiency
:name: fig_streams_pe

STREAMS 并行效率：gcc
:::

观察结果：

- 对于 MPI，在此系统上，默认绑定和映射的效果与指定绑定和映射一样好。但许多系统并非如此！
- 对于使用 gcc 的 OpenMP，默认绑定优于 `spread`，因为 `spread` 存在缺陷。对于其他编译器，在超过 32 个核心上获得良好性能，`spread` 至关重要。
- 我们不清楚为什么 gcc、icx 和 nvc 的加速比提升在 32 到 48 个核心之间放缓，随后又迅速提高；我们认为此处使用的绑定是合适的。

接下来，我们在 Apple MacBook Pro M2 Max 上对上述分析进行简化研究。测试使用 MPICH 4.1、通过 Homebrew 安装的 gcc 13.2、XCode 15.0.1 和 `-O3` 优化选项，问题规模较小（N = 80,000,000）。macOS 没有用于设置或控制亲和性的公开 API，因此无法为 MPI 或 OpenMP 设置绑定。此外，M2 同时包含性能核心和能效核心，而我们无法控制这些核心的使用情况。

图 {any}`fig_m2_gcc_streams` 给出了结果。根据图中部的平台段，我们推测 MPICH 使用的核心编号方式并非最佳绑定方式。

:::{figure} /images/manual/m2_gcc_streams.svg
:alt: STREAMS benchmark on Apple M2
:name: fig_m2_gcc_streams

Apple M2 上的 STREAMS 基准测试

OpenMPI（通过 Homebrew 安装）产生了类似的结果。
:::

## 应用程序的详细研究

接下来，我们使用一个 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex45.c.html">PETSc 应用程序</a>。该程序在单位立方体上求解三维 Poisson 问题：问题采用有限差分离散化，所得线性方程组使用 PETSc 的代数多重网格预条件器 `PCGAMG` 和 Krylov 加速器 GMRES 求解。我们采用强扩展性测试，并与 STREAMS 基准测试进行比较，测量构造预条件器、使用预条件器求解线性方程组以及执行矩阵-向量乘法所需的时间。结果见图 {any}`fig_gamg`。运行时选项为
`-da_refine 6 -pc_type gamg -log_view`。本研究未尝试调整 `PCGAMG` 的默认参数。
各编译器的加速比非常接近，因此这里只展示 gcc 的结果。

:::{figure} /images/manual/gamg.svg
:alt: GAMG speedup
:name: fig_gamg

GAMG 加速比
:::

:::{figure} /images/manual/gamg_pe.svg
:alt: GAMG parallel efficiency
:name: fig_gamg_pe

GAMG 并行效率
:::

在某些核心数下出现的性能下降在不同编译器的结果中一致。这些下降源于三维并行网格布局不同所形成的通信模式，以及该模式所需的 MPI 通信量。

接下来展示 Apple MacBook Pro M2 Max 上 GAMG 的结果，见图 {any}`fig_m2_gamg`。对于求解器的各个部分，实际性能均优于 STREAMS 基准测试所预测的性能。

:::{figure} /images/manual/m2_gamg.svg
:alt: GAMG speedup on Apple M2
:name: fig_m2_gamg

Apple M2 上 GAMG 的加速比
:::

(sec_pcmpi_study)=

## 使用 MPI 线性求解器服务器的应用

现在，我们使用 MPI 线性求解器服务器模式运行相同的 PETSc 应用，该模式通过 `-mpi_linear_solver_server` 选项启用。不同编译器的性能大致相同，因此这里只展示 gcc 的结果。图 {any}`fig_gamg_server` 展示加速比，图 {any}`fig_gamg_server_pe` 展示并行效率。可以看到，使用服务器模式的性能远低于不使用服务器的并行求解。不过，这些运行中的数据分发耗时始终不到完整求解时间的 3%。性能较差的原因是：纯 MPI 版本直接根据三维网格划分向量，将立方体划分为近似的子立方体，从而尽量减少进程间通信，尤其是矩阵-向量乘积中的通信。而在服务器模式下，向量按照立方体的自然顺序排列，再将连续的向量子段分配给各 MPI 进程。因此，矩阵-向量乘积的浮点运算速率显著高于纯 MPI 版本。这说明，若不考虑矩阵和向量的布局，直接使用 MPI 线性求解器服务器，性能就难以达到通过预先划分网格、协调矩阵和向量布局所能达到的水平。例如，若使用 OpenMP 生成矩阵，可以将域划分为若干子立方体，并让每个 OpenMP 线程负责一个子立方体对应的连续向量段。当然，这需要编写复杂得多的 OpenMP 代码，并采用类似 MPI 的并行方式和数据划分方式。

`PCMPI` 提供两种分发线性方程组数据的方法。第一种使用 `MPI_Scatterv()`，将矩阵和向量条目从初始计算进程发送到所有服务器进程。不幸的是，`MPI_Scatterv()` 随 MPI 进程数增加时扩展性不佳，因此求解时间受其限制。为消除此限制，第二种方法使用 Unix 共享内存 `shmget()`。`PCMPI` 在此方法中分配共享内存，服务器中的所有 MPI 进程都可以访问各自所需的矩阵和向量数据。服务器处理仍有一定开销（但现在已小得多）：初始以 `MATSEQAIJ` 格式存储的串行矩阵仍须转换为 `MATMPIAIJ` 格式。对于向量，则使用 `VecPlaceArray()` 将串行向量的数据关联到 MPI 向量，因此这一操作没有开销，甚至无需复制数据。

:::{figure} /images/manual/gamg_server.svg
:alt: GAMG 服务器模式加速比
:name: fig_gamg_server

GAMG 服务器加速比
:::

:::{figure} /images/manual/gamg_server_pe.svg
:alt: GAMG 服务器模式并行效率
:name: fig_gamg_server_pe

GAMG 服务器并行效率
:::

:::{figure} /images/manual/gamg_server_pe_streams.svg
:alt: GAMG server parallel efficiency
:name: fig_gamg_server_pe_streams

GAMG 服务器并行效率与 STREAMS 基准测试对比
:::

在 {any}`fig_gamg_server_pe_streams` 中，我们对比了线性求解和 STREAMS 基准测试的并行效率，两者的变化趋势相近。此示例表明，STREAMS 基准测试可用于预测共享内存 Linux 系统上内存带宽受限应用的加速比（并行效率）。

对于 Apple M2，我们在 {any}`fig_m2_gamg_server_shared_speedup` 中展示了通过 Unix 共享内存向服务器进程传递矩阵和向量的结果。要运行此示例，必须先按照 `PetscShmgetAllocateArray()` 中的说明，将机器配置为使用共享内存。

:::{figure} /images/manual/m2_gamg_server_shared_speedup.svg
:alt: GAMG solver speedup
:name: fig_m2_gamg_server_shared_speedup

Apple M2 上 GAMG 服务器求解器的加速比
:::

此示例表明，在内存带宽较高的机器上，PETSc 的 **MPI 线性求解器服务器功能可以提升线性求解器的性能**。不过，不应期望加速比接近计算节点的核心总数。

```{rubric} 脚注
```

[^achievable-footnote]: 可实现的内存带宽是实际能够达到的带宽，而非根据硬件规格计算出的理论峰值。

[^memorymigration-footnote]: 操作系统也可能在计算过程中将数据迁移到不同的内存插槽，但本文讨论中不考虑这种情况。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
