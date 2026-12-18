---
html_theme.sidebar_secondary.remove: 'true'
---

(ch_streams)=

# STREAMS：示例研究

PETSc中的大多数算法受内存带宽限制。模拟的速度更多地取决于计算机可实现的总[^achievable-footnote]内存带宽，而不是速度
（或数量）浮点单元。
STREAMS基准测试是我们领域的关键工具，通过测量可实现的内存带宽，对于深入了解并行性能（扩展性）非常宝贵。PETSc包含`triad` STREAMS基准测试的多种实现：包括一个
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/benchmarks/streams/OpenMPVersion.c.html">OpenMP version</a> and an
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/benchmarks/streams/MPIVersion.c.html">MPI version</a>.

```
for (int j = 0; j < n; ++j) a[j] = b[j]+scalar*c[j]
```

STREAMS测量在数组的非重叠内存区域上运行`n`个独立线程或进程时可实现的总内存带宽，该数组总长度为
`N`（位于共享内存节点上）。
然后带宽按`3*n*sizeof(double)/min(time[])`计算。计时使用`MPI_Wtime()`完成。调用计时器耗时小于3e-08秒，显著小于基准测试时间。STREAMS基准测试有意设计为易并行，即每个线程或进程处理自己的数据，完全独立于其他线程或进程的数据。尽管真实模拟具有更复杂的内存访问模式，但大多数PDE计算具有大段私有数据，仅沿幽灵（晕）区域共享数据。因此，完全独立、非重叠内存的STREAMS模型仍然提供有用信息。

随着添加更多线程或进程，实现的带宽在某个`n`处开始饱和，通常小于节点上的核心数。带宽饱和的速度以及在给定系统上获得的加速比（或并行效率）表明了内存带宽受限计算的预期性能。

图{any}`fig_gcc_streams`绘制了在Intel系统上运行所实现的总内存带宽和加速比，其详细信息见下文。最初，实现的带宽随着核心数增加而迅速增加，但随着使用更多核心，增幅变小。另外请注意，增加更多核心时，改进可能非直观地不是单调的。这是由于核心及其各级缓存之间的复杂互连，以及线程或进程如何分配到核心。

:::{figure} /images/manual/gcc_streams.svg
:alt: STREAMS benchmark gcc
:name: fig_gcc_streams

STREAMS基准测试 gcc
:::

理解内存带宽受限计算需要三个重要概念。

- 线程或进程**绑定**到共享内存节点的硬件子集。Unix操作系统允许线程和进程在节点的核心之间迁移
  在计算期间。这种迁移由操作系统（OS）管理。[^memorymigration-footnote]
  当线程或进程被迁移时，原本“靠近”某些数据的线程或进程可能突然远离该数据。
  将线程或进程绑定到硬件单元可防止或限制迁移。
- 当使用更多线程或进程时，线程或进程**映射**（分配）到硬件子集。物理内存分为多个不同单元，每个单元可以
  独立提供一定的内存带宽。不同核心可能更紧密地连接到不同的内存单元。这导致
  非统一内存访问（**NUMA**），意味着任何特定核心的内存延迟或带宽取决于所请求内存的物理地址。
  当从一个线程或进程增加到两个时，显然希望第二个线程
  或进程使用不同的内存单元
  而不是与第一个线程或进程共享同一单元。
  将每个新线程或进程映射到不与先前分配的核心共享内存单元的核心，可确保更高的总可实现带宽。
- 除映射外，还必须确保每个线程或进程**使用最近内存单元上的数据**。操作系统选择内存单元来放置新页面
  虚拟内存的，基于**首次触碰**：
  第一个触碰（读取或写入）某内存地址的线程或进程所在的核心，决定该数据页被分配到哪个内存单元。对于多个进程，这是自动的，因为只有一个进程（在特定核心上）会触碰其数据。对于线程，必须注意线程要计算的数据应由该线程首次触碰。
  例如，如果第一个线程初始化整个数组而多个线程随后访问它，性能会受损。
  对于留在缓存中的小数据数组，首次触碰可能不会产生性能差异。

MPI和OpenMP提供了绑定和映射进程与核心的方法。它们还提供了显示当前映射的方法。

- MPI，用于`mpiexec`的选项

  - --bind-to hwthread | core | l1cache | l2cache | l3cache | socket | numa | board
  - --map-by hwthread | core | socket | numa | board | node
  - --report-bindings
  - --cpu-list 核心列表
  - --cpu-set 核心集合列表

- OpenMP，环境变量

  - OMP_NUM_THREADS=n
  - OMP_PROC_BIND=close | spread
  - OMP_PLACES="核心集合列表"，例如 \{0:2\},\{2:2\},\{32:2\},\{34:2}
  - OMP_DISPLAY_ENV=false | true
  - OMP_DISPLAY_AFFINITY=false | true

提供适当的值可能对高性能至关重要；默认值可能产生较差的结果。STREAMS 基准测试的最佳绑定通常也是大型 PETSc 应用程序的最佳绑定。Linux 命令 `lscpu` 和 `numactl -H` 提供有关硬件配置的有用信息。

MPI 初始化（包括使用 `mpiexec`）可能会改变默认的 OpenMP 绑定/映射行为，从而严重影响应用程序运行时间。 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69.c.html">C</a> 和 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69f.F90.html">Fortran</a>）示例证明了这一点。

我们运行
`ex69f` 使用四个 OpenMP 线程而不使用 `mpiexec`，并看到几乎完美的扩展。
进程的 CPU 时间（对进程中的四个线程求和）与墙钟时间相同，表明每个线程都如期望那样运行在不同的核心上。

```
$ OMP_NUM_THREADS=4  ./ex69f
  CPU time reported by cpu_time()               6.1660000000000006E-002
  Wall clock time reported by system_clock()    1.8335562000000000E-002
  Wall clock time reported by omp_get_wtime()   1.8330062011955306E-002
```

在 `mpiexec` 下运行给出了非常不同的墙钟时间，表明所有四个线程都运行在同一个核心上。

```
$ OMP_NUM_THREADS=4 mpiexec -n 1  ./ex69f
  CPU time reported by cpu_time()               7.2290999999999994E-002
  Wall clock time reported by system_clock()    7.2356641999999999E-002
  Wall clock time reported by omp_get_wtime()   7.2353694995399565E-002
```

如果我们向 `mpiexec` 添加一些绑定/映射选项，我们得到

```
$ OMP_NUM_THREADS=4 mpiexec --bind-to numa -n 1 --map-by core ./ex69f
  CPU time reported by cpu_time()               7.0021000000000000E-002
  Wall clock time reported by system_clock()    1.8489282999999999E-002
  Wall clock time reported by omp_get_wtime()   1.8486462999135256E-002
```

因此我们得出结论，这个 `mpiexec` 实现默认将进程（包括其所有线程）绑定到单个核心。还要考虑 `mpiexec` 选项 `--map-by socket:pe=$OMP_NUM_THREADS` 以确保每个线程获得自己的核心进行计算。

注意，设置
仅 `OMP_PROC_BIND=spread` 并不能解决问题，如下面的输出所示。

```
$ OMP_PROC_BIND=spread OMP_NUM_THREADS=4 mpiexec -n 1  ./ex69f
  CPU time reported by cpu_time()               7.2841999999999990E-002
  Wall clock time reported by system_clock()    7.2946015000000003E-002
  Wall clock time reported by omp_get_wtime()   7.2942997998325154E-002
```

Fortran 例程 `cpu_time()` 在多线程运行时有时会产生误导性结果。再次考虑
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/tests/ex69f.F90.html">Fortran</a> example. For an OpenMP parallel loop with enough available cores and the proper binding of threads
到核心，人们期望进程的 CPU 时间大约是线程数乘以墙钟时间。然而，对于未并行化的循环（如 Fortran 示例中的第二个循环），人们期望的 CPU 时间应与墙钟时间匹配。然而，情况可能并非如此；例如，我们在带有 Intel ifort 编译器的 Intel 系统上运行了 Fortran 示例，并观察到第二个循环记录的 CPU 时间大约是线程数乘以墙钟时间，尽管只有一个线程在计算该循环。因此，将 CPU 时间与 OpenMP 计算的墙钟时间进行比较，并不能很好地衡量 OpenMP 产生的加速比。

## 大型数组的详细 STREAMS 研究

我们现在介绍对特定 Intel Icelake 系统的详细研究，即 Intel(R) Xeon(R) Platinum 8362 CPU @ 2.80GH。它在两个插槽上各有 32 个核心
（每个有一个 NUMA 区域，因此总共有两个 NUMA 区域），一个
48 MB L3 缓存和 32 个 1.25 MB L2 缓存，每个由 2 个核心共享。它运行 Rocky Linux 8.8 (Green Obsidian) 发行版。使用的编译器是 GNU 12.2、Intel(R) oneAPI Compiler 2023.0.0（包含 icc 和 icx）以及 NVIDIA nvhpc/23.1。MPI 实现是 OpenMPI 4.0.7，但 nvhpc 使用 3.15。编译器选项为

- gcc -O3 -march=native
- icc -O3 -march=native
- icx -O3 -ffinite-math-only（替换 -march=native 的 -xHost 选项使编译器崩溃，因此未使用）
- nvc -O3 -march=native

我们首先运行 STREAMS 基准测试，使用长度为 $1.6\times10^8$ 的大型双精度数组；选择的大小足以消除缓存效应。图 {any}`fig_streams` 显示了使用 MPI 和 OpenMP 时，gcc、icc、icx 和 nvc 在其默认绑定以及 MPI 绑定 `--bind-to core --map-by numa` 和 OpenMP 绑定 `spread` 下达到的带宽。

:::{figure} /images/manual/streams.svg
:alt: STREAMS benchmark
:name: fig_streams

Intel 系统上的综合 STREAMS 性能
:::

注意图 {any}`fig_gcc_streams` 中使用 OpenMP 和 gcc 绑定时性能出现的两个下降。请求 `spread` 绑定在小核心数时产生更好的结果，但在较大核心数时结果较差。这些是 gcc `spread` 选项中的一个错误导致的，它在一个 NUMA 域中放置的线程比另一个多。例如，使用 gcc 时，`OMP_DISPLAY_AFFINITY` 显示对于 28 个线程，12 个被放置在 NUMA 区域 1，16 个被放置在另一个 NUMA 区域。其他编译器均匀分布核心。

图 {any}`fig_icc_streams` 显示了使用 icc 编译器的性能。注意 icc 编译器为该基准测试生成的代码明显快于其他编译器，因此其 STREAMS 加速比较小，尽管它提供了更好的性能。使用 icc、icx 和 nvc 时，OpenMP 绑定没有出现显著下降；例如，使用 `OMP_DISPLAY_AFFINITY` 确认 14 个线程（共 28 个）被分配到每个 NUMA 域，这与 gcc 不同。使用 OpenMP `OMP_PLACES` 选项采用 icc 与 gcc 一起使用的确切线程放置，消除了 gcc OpenMP 绑定结果中的大部分下降。因此，我们得出结论，在此系统上，`spread` 选项由于 gcc 的错误，并不总是给出最佳的线程放置。

:::{figure} /images/manual/icc_streams.svg
:alt: STREAMS benchmark icc
:name: fig_icc_streams

STREAMS 基准测试 icc
:::

图 {any}`fig_icx_streams` 显示了使用 icx 编译器的性能。

:::{figure} /images/manual/icx_streams.svg
:alt: STREAMS benchmark icx
:name: fig_icx_streams

STREAMS 基准测试 icx
:::

:::{figure} /images/manual/nvc_streams.svg
:alt: STREAMS benchmark nvc
:name: fig_nvc_streams

STREAMS 基准测试 nvc
:::

为了理解使用 icc 时 STREAMS 性能的差异，我们以能产生与 gcc 和 icx 相同结果的最高优化级别重新运行它：`-O1` 不带 `-march=native`。结果展示在图 {any}`fig_icc_O1_streams` 中；果然，结果现在与 gcc 和 icx 的匹配。

:::{figure} /images/manual/icc_O1_streams.svg
:alt: STREAMS benchmark icc -O1
:name: fig_icc_O1_streams

STREAMS 基准测试 icc -O1
:::

接下来我们在 {any}`fig_streams_pe` 中展示使用 gcc 的 STREAMS 结果，用并行效率代替加速比

:::{figure} /images/manual/gcc_streams_pe.svg
:alt: STREAMS parallel efficiency
:name: fig_streams_pe

STREAMS 并行效率 gcc
:::

观察结果：

- 对于 MPI，此系统上的默认绑定和映射产生的结果与提供特定绑定和映射一样好。在许多系统上并非如此！
- 对于 OpenMP gcc，默认绑定优于使用 `spread`，因为 `spread` 有一个缺陷。对于其他编译器，使用 `spread` 对于在超过 32 个核心上获得良好性能至关重要。
- 我们没有任何解释说明为什么 gcc、icx 和 nvc 的加速比改进在 32 到 48 核之间变慢，然后迅速提高，因为我们认为正在使用适当的绑定。

我们现在在 Apple MacBook Pro M2 Max 上展示上述分析的有限版本，使用 MPICH 4.1 版、gcc 13.2 版（通过 Homebrew 安装）、XCode 15.0.1 和 -O3 优化标志，并使用较小的 N 值 80,000,000。macOS 不包含用于设置或控制亲和性的公共 API，因此无法为 MPI 或 OpenMP 设置绑定。此外，M2 具有性能核心和效率核心的组合，我们无法控制其使用。

图 {any}`fig_m2_gcc_streams` 提供了结果。根据图中间的平稳段，我们假设 MPICH 使用的核心编号不会产生最佳绑定。

:::{figure} /images/manual/m2_gcc_streams.svg
:alt: STREAMS benchmark on Apple M2
:name: fig_m2_gcc_streams

Apple M2 上的 STREAMS 基准测试

OpenMPI（通过 Homebrew 安装）产生了类似的结果。
:::

## 使用应用的详细研究

我们现在转向一个 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex45.c.html">PETSc 应用</a>，它求解单位立方体上的三维 Poisson 问题，该问题用有限差分离散化，其线性方程组用 PETSc 代数多重网格预条件器、`PCGAMG` 和 Krylov 加速器 GMRES 求解。强扩展性用于与 STREAMS 基准测试比较：测量构造预条件器的时间、用预条件器求解线性方程组的时间以及矩阵-向量乘积的时间。这些展示在图 {any}`fig_gamg` 中。运行时选项为
`-da_refine 6 -pc_type gamg -log_view`。本研究没有尝试调整默认的 `PCGAMG` 参数。
所有编译器的加速比非常相似，因此我们只展示 gcc 的结果。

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

在某些核心数下性能的下降在不同编译器之间是一致的，并且源于不同三维并行网格布局所产生的通信模式所需的 MPI 通信量。

我们现在展示 Apple MacBook Pro M2 Max 上的 GAMG。图 {any}`fig_m2_gamg` 提供了结果。对于求解器的所有部分，性能都优于 STREAMS 基准测试的预测。

:::{figure} /images/manual/m2_gamg.svg
:alt: GAMG speedup on Apple M2
:name: fig_m2_gamg

GAMG 加速比 Apple M2
:::

(sec_pcmpi_study)=

## 使用 MPI 线性求解器服务器的应用

我们现在使用通过 `-mpi_linear_solver_server` 设置的 MPI 线性求解器服务器模式运行相同的 PETSc 应用。所有编译器提供大致相同的性能，因此我们只展示 gcc 的结果。我们在图 {any}`fig_gamg_server` 中绘制加速比，在图 {any}`fig_gamg_server_pe` 中绘制并行效率。注意它远低于没有服务器的并行求解。然而，这些运行的分布时间始终小于完整求解时间的百分之三。性能较差的原因在于，在纯 MPI 版本中，向量直接由三维网格划分；立方体被划分为（近似）子立方体，这最小化了进程间通信，特别是在矩阵-向量乘积中。在服务器模式下，向量使用立方体的自然排序进行布局，然后每个 MPI 进程被分配向量的一个连续子集。因此，矩阵-向量乘积的浮点运算速率显著高于纯 MPI 版本。这表明，朴素地使用 MPI 线性求解器服务器不会产生与通过执行初始网格划分来考虑矩阵/向量布局的使用一样多的性能。例如，如果使用 OpenMP 生成矩阵，那么让每个 OpenMP 线程被分配映射到域的一个子立方体的连续向量将是合适的。当然，这将需要复杂得多的 OpenMP 代码，该代码使用类 MPI 并行性和数据分解编写。

`PCMPI` 有两种分配线性方程组的方法。第一种使用 `MPI_Scatterv()` 将矩阵和向量条目从初始计算进程通信到所有
服务器进程。不幸的是，`MPI_Scatterv()` 不能随更多 MPI 进程扩展；因此，求解时间受限于 `MPI_Scatterv()`。为了消除这一限制，第二种通信机制是 Unix 共享内存 `shmget()`。这里，`PCMPI` 分配共享内存，服务器中的所有 MPI 进程都可以从中访问它们所需的矩阵和向量的部分。仍然存在（现在小得多的）服务器处理开销，因为串行矩阵的初始数据存储（以 `MATSEQAIJ` 存储）仍然必须转换为 `MATMPIAIJ` 存储。`VecPlaceArray()` 用于将串行向量转换为 MPI 向量，因此此操作没有开销，甚至不需要复制。

:::{figure} /images/manual/gamg_server.svg
:alt: GAMG server speedup
:name: fig_gamg_server

GAMG 服务器加速比
:::

:::{figure} /images/manual/gamg_server_pe.svg
:alt: GAMG server parallel efficiency
:name: fig_gamg_server_pe

GAMG 服务器并行效率
:::

:::{figure} /images/manual/gamg_server_pe_streams.svg
:alt: GAMG server parallel efficiency
:name: fig_gamg_server_pe_streams

GAMG 服务器并行效率与 STREAMS 对比
:::

在 {any}`fig_gamg_server_pe_streams` 中，我们绘制了线性求解和 STREAMS 基准测试的并行效率，它们彼此跟踪得很好。此示例展示了 STREAMS 基准测试的 **实用性，用于预测共享内存 Linux 系统上内存带宽受限应用**的加速比（并行效率）。

对于 Apple M2，我们在 {any}`fig_m2_gamg_server_shared_speedup` 中展示了使用 Unix 共享内存将矩阵和向量通信到服务器进程的结果。要运行此程序，必须首先按照 `PetscShmgetAllocateArray()` 中所述设置机器以使用共享内存

:::{figure} /images/manual/m2_gamg_server_shared_speedup.svg
:alt: GAMG solver speedup
:name: fig_m2_gamg_server_shared_speedup

Apple M2 上的 GAMG 服务器求解器加速比
:::

此示例表明，PETSc 的 **MPI 线性求解器服务器功能可以在具有显著内存带宽的机器上在线性求解器**中产生合理的加速比。然而，不应期望加速比接近计算节点上的核心总数。

```{rubric} 脚注
```

[^achievable-footnote]: 可达到的内存带宽是实际可获得的带宽，而不是使用硬件规格计算出的理论峰值。

[^memorymigration-footnote]: 在计算过程中，OS 也可以在不同的内存插槽之间迁移数据，但在讨论中我们忽略这种可能性。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
