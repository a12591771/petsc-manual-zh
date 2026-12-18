(ch_profiling)=

# 性能分析

PETSc包含一个一致、轻量级的方案，用于对应用程序进行性能分析。如果在运行时指定了某些选项，PETSc例程会自动记录性能数据。用户还可以记录有关应用程序代码的信息，以获得完整的性能图景。

此外，如{any}`sec_ploginfo`所述，PETSc提供了一种打印有关计算的信息性消息的机制。{any}`sec_profbasic`介绍了PETSc中的各种性能分析选项，而本章其余部分则侧重于诸如监控应用程序代码和精确性能分析技巧等细节。

(sec_profbasic)=

## 基本性能分析信息

性能分析选项包括以下内容：

- `-log_view  [:filename]` - 打印性能数据的ASCII版本于
  程序结束时。这些统计信息全面且简洁
  且开销很小；因此，`-log_view`旨在作为
  监控PETSc代码性能的主要手段。参见{any}`sec_ploginfo`
- `-info [infofile]` - 将有关代码的详细输出打印到
  stdout或可选文件。此选项提供有关
  算法、数据结构等的详细信息。由于打印此类
  输出的开销会降低代码速度，因此在评估
  程序性能时不应使用此选项。参见{any}`sec_PetscInfo`
- `-log_trace [logfile]` - 跟踪所有
  PETSc事件的开始和结束。此选项可与
  `-info`结合使用，有助于查看程序在哪里挂起而无需
  在调试器中运行。参见`PetscLogTraceBegin()`。

如{any}`sec_mpelogs`所述，可以使用MPE进行额外的性能分析。

(sec_ploginfo)=

### 解释`-log_view`输出：基础

如{any}`listing <listing_exprof>`在{any}`sec_profiling_programs`中所示，选项`-log_view` `[:filename]`会在程序结束时激活将性能分析数据打印到标准输出或ASCII文件。有关所有可能的输出选项，请参见`PetscLogView()`。

我们为每个例程打印性能数据，按PETSc库组织，随后是任何用户定义的事件（在{any}`sec_profileuser`中讨论）。对于每个例程，输出数据包括所有进程上的最大时间和浮点运算（flop）速率。还包括有关并行性能的信息，如下一节所述。

为了PETSc浮点运算计数的目的，我们将一个*flop*定义为以下任一类型的一次运算：乘法、除法、加法或减法。例如，一次
`VecAXPY()`操作，计算$y = \alpha x + y$（针对
长度为$N$的向量），需要$2N$次浮点运算（由
$N$次加法和$N$次乘法组成）。请记住，
flop速率仅提供有限的性能视图，因为内存加载和存储才是真正的性能障碍。

为简单起见，本讨论的其余部分侧重于解释`KSP`库的性能分析数据，该库提供位于PETSc包核心的线性求解器。回想PETSc库的层次结构，如{any}`fig_library`所示。每个`KSP`求解器由一个`PC`（预条件器）和一个`KSP`（Krylov子空间）部分组成，它们又构建在`Mat`（矩阵）和`Vec`（向量）模块之上。因此，`KSP`模块中的操作由这些包中的较低级操作组成。还要注意，非线性求解器库`SNES`构建在`KSP`模块之上，而时间步进库`TS`又构建在`SNES`之上。

我们简要讨论{any}`listing <listing_exprof>`中示例输出的解释，该输出是通过在一个进程上使用重启的GMRES和ILU预条件求解一个线性方程组生成的。`KSP`中的线性求解器由两个基本阶段组成，`KSPSetUp()`和`KSPSolve()`，每个阶段包含各种操作，具体取决于特定的求解技术。对于使用`PCILU`预条件器和`KSPGMRES`Krylov子空间方法的情况，PETSc例程的分解如下所列。如缩进级别所示，`KSPSetUp()`中的操作包括`PCSetUp()`内的所有操作，后者又包括`MatILUFactor()`，依此类推。

- `KSPSetUp` - 设置线性求解器

  - `PCSetUp` - 设置预条件器

    - `MatILUFactor` - 分解矩阵

      - `MatILUFactorSymbolic` - 符号分解阶段
      - `MatLUFactorNumeric` - 数值分解阶段

- `KSPSolve` - 求解线性方程组

  - `PCApply` - 应用预条件器

    - `MatSolve` - 前向/后向三角求解

  - `KSPOrthogonalize` - GMRES中的正交化

    - `VecDot`或`VecMDot` - 内积
    - `VecAXPY`或`VecMAXPY` - 向量更新

  - `MatMult` - 矩阵-向量乘积

  - `MatMultAdd` - 矩阵-向量乘积 + 向量加法

    - `VecScale`, `VecNorm`, `VecAXPY`, `VecCopy`, ...

通过`-log_view`打印的汇总反映了这种例程层次结构。例如，特定高级例程（如`KSPSolve()`）的性能汇总包括构成该例程的较低级组件中累积的所有操作。

使用`-log_view`生成的输出是扁平的，这意味着PETSc操作的层次结构并不完全清晰。对于特定问题，用户通常应该了解其实现所需的基本操作（例如，如上所述，使用GMRES和ILU时执行哪些操作），因此解释`-log_view`数据应该相对直接。如果这有问题，也可以以嵌套格式检查性能分析信息。更多信息请参见{any}`sec_nestedevents`。

(sec_profgpu)=

### GPU 工作和数据传输

对于 GPU 运行，`-log_view` 为每个事件包含 `CpuToGpu` 和 `GpuToCpu` 列。`Count` 是 MPI 进程间记录的最大传输次数；
`Size` 是它们以兆字节计的体积（$10^6$ 字节），在进程间取平均。重复的
求解器内部的传输通常表明 CPU 和 GPU 交替访问同一数据；参见 {any}`ch_device` 了解内存模型。`GPU %F` 报告事件记录的浮点运算在 GPU 上执行的百分比。

使用 `-log_view -log_view_gpu_time` 收集 GPU 计时。如果没有 GPU 计时，许多事件时间和 GPU 浮点运算率会报告为 `n/a`。使用 `-log_view_gpu_time` 对单个 GPU 操作计时可能会减慢计算；参见
`PetscLogGpuTime()`.

(sec_parperformance)=

### 解释 `-log_view` 输出：并行性能

接下来我们讨论并行程序的性能摘要，如 {any}`listing <listing_exparprof>` 和 {any}`listing <listing_exparprof2>` 所示，其中展示了由 `-log_view` 选项生成的输出。生成此数据的程序是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex10.c.html">KSP Tutorial ex10</a>.
该代码从二进制文件加载矩阵和右端向量，然后求解所得线性方程组；程序随后对第二个线性方程组重复此过程。这个特定案例在 Intel x86_64 Linux 集群的四个处理器上运行，使用重启的 GMRES 和块 Jacobi 预条件器，其中每个块用 ILU 求解。两个输入文件 `medium` 和 `arco6` 可以从 [datafiles](https://gitlab.com/petsc/datafiles) 获得，参见 {any}`petsc_repositories`。

第一个 {any}`listing <listing_exparprof>` 给出总体性能摘要，包括时间、浮点运算、计算速率和消息传递活动（例如发送消息的数量和大小以及集体操作）。也给出了各种用户定义的监控阶段（如 {any}`sec_profstages` 中所讨论）的摘要。随后是关于计算各阶段的信息（此处单独显示在第二个 {any}`listing <listing_exparprof2>` 中）。最后给出了对象创建和销毁的摘要。

(listing_exparprof)=

```none
mpiexec -n 4 ./ex10 -f0 medium -f1 arco6 -ksp_orthogonalization cgs -log_view -mat_type baij \
            -matload_block_size 3 -pc_type bjacobi -options_left

Number of iterations = 19
Residual norm 1.088292e-05
Number of iterations = 59
Residual norm 3.871022e-02
---------------------------------------------- PETSc Performance Summary: ----------------------------------------------

./ex10 on a intel-bdw-opt named beboplogin4 with 4 processors, by jczhang Mon Apr 23 13:36:54 2018
Using PETSc Development Git Revision: v3.9-163-gbe3efd42 Git Date: 2018-04-16 10:45:40 -0500

                         Max       Max/Min        Avg      Total
Time (sec):           1.849e-01      1.00002   1.849e-01
Objects:              1.060e+02      1.00000   1.060e+02
Flops:                2.361e+08      1.00684   2.353e+08  9.413e+08
Flops/sec:            1.277e+09      1.00685   1.273e+09  5.091e+09
MPI Msg Count:        2.360e+02      1.34857   2.061e+02  8.245e+02
MPI Msg Len (bytes):  1.256e+07      2.24620   4.071e+04  3.357e+07
MPI Reductions:       2.160e+02      1.00000

Summary of Stages:   ----- Time ------  ----- Flop -----  --- Messages ---  -- Message Lengths --  -- Reductions --
                        Avg     %Total     Avg     %Total   counts   %Total     Avg         %Total   counts   %Total
 0:      Main Stage: 5.9897e-04   0.3%  0.0000e+00   0.0%  0.000e+00   0.0%  0.000e+00        0.0%  2.000e+00   0.9%
 1:   Load System 0: 2.9113e-03   1.6%  0.0000e+00   0.0%  3.550e+01   4.3%  5.984e+02        0.1%  2.200e+01  10.2%
 2:      KSPSetUp 0: 7.7349e-04   0.4%  9.9360e+03   0.0%  0.000e+00   0.0%  0.000e+00        0.0%  2.000e+00   0.9%
 3:      KSPSolve 0: 1.7690e-03   1.0%  2.9673e+05   0.0%  1.520e+02  18.4%  1.800e+02        0.1%  3.900e+01  18.1%
 4:   Load System 1: 1.0056e-01  54.4%  0.0000e+00   0.0%  3.700e+01   4.5%  5.657e+05       62.4%  2.200e+01  10.2%
 5:      KSPSetUp 1: 5.6883e-03   3.1%  2.1205e+07   2.3%  0.000e+00   0.0%  0.000e+00        0.0%  2.000e+00   0.9%
 6:      KSPSolve 1: 7.2578e-02  39.3%  9.1979e+08  97.7%  6.000e+02  72.8%  2.098e+04       37.5%  1.200e+02  55.6%

------------------------------------------------------------------------------------------------------------------------

.... [Summary of various phases, see part II below] ...

------------------------------------------------------------------------------------------------------------------------

Object Type          Creations   Destructions    (Reports information only for process 0.)
...
--- Event Stage 3: KSPSolve 0

              Matrix     0              4
              Vector    20             30
           Index Set     0              3
         Vec Scatter     0              1
       Krylov Solver     0              2
      Preconditioner     0              2
```

接下来我们关注计算各阶段的摘要，如下面的 {any}`listing <listing_exparprof2>` 中的表格所示。每个阶段的摘要给出所有进程中的最大时间和浮点运算率，以及所有进程的最大与最小时间和浮点运算率之比。比率约为 1 表明给定阶段内的计算在各进程间良好平衡；随着比率增大，平衡性越来越差。此外，阶段摘要表的最后一列给出了每个阶段的总计算速率（单位为 MFlop/sec）。

$$
{\rm Total\: Mflop/sec} \:=\: 10^{-6} ({\rm sum\; of\; flop\; over\; all\; processors})/({\rm max\; time\; over\; all\; processors})
$$

*注意*：总计算速率 $<$ 1 MFlop 被列为 0，在
阶段摘要表的这一列中。每个阶段的附加统计包括发送的消息总数、平均消息长度和全局归约次数。

(listing_exparprof2)=

```none
mpiexec -n 4 ./ex10 -f0 medium -f1 arco6 -ksp_orthogonalization cgs -log_view -mat_type baij \
            -matload_block_size 3 -pc_type bjacobi -options_left

---------------------------------------------- PETSc Performance Summary: ----------------------------------------------
.... [Overall summary, see part I] ...

Phase summary info:
   Count: number of times phase was executed
   Time and Flop/sec: Max - maximum over all processors
                       Ratio - ratio of maximum to minimum over all processors
   Mess: number of messages sent
   AvgLen: average message length
   Reduct: number of global reductions
   Global: entire computation
   Stage: optional user-defined stages of a computation. Set stages with PetscLogStagePush() and PetscLogStagePop().
      %T - percent time in this phase         %F - percent flop in this phase
      %M - percent messages in this phase     %L - percent message lengths in this phase
      %R - percent reductions in this phase
   Total Mflop/s: 10^6 * (sum of flop over all processors)/(max time over all processors)
------------------------------------------------------------------------------------------------------------------------
Phase              Count      Time (sec)       Flop/sec                          --- Global ---  --- Stage ----  Total
                            Max    Ratio      Max    Ratio  Mess AvgLen  Reduct  %T %F %M %L %R  %T %F %M %L %R Mflop/s
------------------------------------------------------------------------------------------------------------------------
...

--- Event Stage 5: KSPSetUp 1

MatLUFactorNum         1 1.0 3.6440e-03 1.1 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  2  2  0  0  0  62100  0  0  0  5819
MatILUFactorSym        1 1.0 1.7111e-03 1.4 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  1  0  0  0  0  26  0  0  0  0     0
MatGetRowIJ            1 1.0 1.1921e-06 1.2 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
MatGetOrdering         1 1.0 3.0041e-05 1.1 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   1  0  0  0  0     0
KSPSetUp               2 1.0 6.6495e-04 1.5 0.00e+00 0.0 0.0e+00 0.0e+00 2.0e+00  0  0  0  0  1   9  0  0  0100     0
PCSetUp                2 1.0 5.4271e-03 1.2 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  3  2  0  0  0  90100  0  0  0  3907
PCSetUpOnBlocks        1 1.0 5.3999e-03 1.2 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  3  2  0  0  0  90100  0  0  0  3927

--- Event Stage 6: KSPSolve 1

MatMult               60 1.0 2.4068e-02 1.1 6.54e+07 1.0 6.0e+02 2.1e+04 0.0e+00 12 27 73 37  0  32 28100100  0 10731
MatSolve              61 1.0 1.9177e-02 1.0 5.99e+07 1.0 0.0e+00 0.0e+00 0.0e+00 10 25  0  0  0  26 26  0  0  0 12491
VecMDot               59 1.0 1.4741e-02 1.3 4.86e+07 1.0 0.0e+00 0.0e+00 5.9e+01  7 21  0  0 27  18 21  0  0 49 13189
VecNorm               61 1.0 3.0417e-03 1.4 3.29e+06 1.0 0.0e+00 0.0e+00 6.1e+01  1  1  0  0 28   4  1  0  0 51  4332
VecScale              61 1.0 9.9802e-04 1.0 1.65e+06 1.0 0.0e+00 0.0e+00 0.0e+00  1  1  0  0  0   1  1  0  0  0  6602
VecCopy                2 1.0 5.9128e-05 1.4 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
VecSet                64 1.0 8.0323e-04 1.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   1  0  0  0  0     0
VecAXPY                3 1.0 7.4387e-05 1.1 1.62e+05 1.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0  8712
VecMAXPY              61 1.0 8.8558e-03 1.1 5.18e+07 1.0 0.0e+00 0.0e+00 0.0e+00  5 22  0  0  0  12 23  0  0  0 23393
VecScatterBegin       60 1.0 9.6416e-04 1.8 0.00e+00 0.0 6.0e+02 2.1e+04 0.0e+00  0  0 73 37  0   1  0100100  0     0
VecScatterEnd         60 1.0 6.1543e-03 1.2 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  3  0  0  0  0   8  0  0  0  0     0
VecNormalize          61 1.0 4.2675e-03 1.3 4.94e+06 1.0 0.0e+00 0.0e+00 6.1e+01  2  2  0  0 28   5  2  0  0 51  4632
KSPOrthogonalize      59 1.0 2.2627e-02 1.1 9.72e+07 1.0 0.0e+00 0.0e+00 5.9e+01 11 41  0  0 27  29 42  0  0 49 17185
KSPSolve               1 1.0 7.2577e-02 1.0 2.31e+08 1.0 6.0e+02 2.1e+04 1.2e+02 39 98 73 37 56  99100100100100 12673
PCSetUpOnBlocks        1 1.0 9.5367e-07 0.0 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
PCApply               61 1.0 2.0427e-02 1.0 5.99e+07 1.0 0.0e+00 0.0e+00 0.0e+00 11 25  0  0  0  28 26  0  0  0 11726
------------------------------------------------------------------------------------------------------------------------
.... [Conclusion of overall summary, see part I] ...
```

如前节所讨论，更高级 PETSc 例程的性能摘要包括构成它们的较低层级的统计信息。例如，矩阵-向量乘积 `MatMult()` 内的通信由向量散射操作组成，如例程 `VecScatterBegin()` 和
`VecScatterEnd()`.

最后给出的数据是各种统计量的百分比
（时间（`%T`）、浮点运算/秒（`%F`）、消息（`%M`）、平均消息
长度（`%L`）和归约（`%R`）），针对每个事件相对于总计算以及任何用户定义阶段（在 {any}`sec_profstages` 中讨论）的百分比。这些统计信息有助于优化性能，因为它们指出了可能受益于各种调优的代码段。{any}`ch_performance` 给出了使用 PETSc 代码获得良好性能的建议。

附加选项 `-log_view_memory` 会显示关于每个记录事件期间分配和释放了多少内存的附加信息列。这对于理解计算的哪些阶段需要最多内存很有用。

(sec_mpelogs)=

### 将 `-log_mpe` 与 Jumpshot 一起使用

还可以使用 *Jumpshot* 包 {cite}`upshot` 来可视化 PETSc 事件。该包随 MPE 软件提供，MPE 软件是 MPI 的 MPICH {cite}`mpich-web-page` 实现的一部分。该选项

```none
-log_mpe [logfile]
```

创建一个适合用 *Jumpshot* 查看的事件日志文件。用户可以使用默认日志文件，或通过以下方式指定名称：
`logfile`。事件可以如所述停用，在
{any}`sec_deactivate`.

用户还可以记录 MPI 事件。为此，只需将 PETSc 应用程序视为任何 MPI 应用程序，并遵循 MPI 实现中关于记录 MPI 调用的说明。例如，使用 MPICH 时，这只需将 `-llmpich` 添加到库列表*之前*
`-lmpich`.

(sec_nestedevents)=

### 分析嵌套事件

可以以嵌套格式输出 PETSc 日志信息，其中事件的层次结构是显式的。此输出可以生成为 XML 文件，或生成为适合作为火焰图查看的文本文件。

可以通过传递选项 `-log_view :[logfilename]:ascii_xml` 来生成 XML 输出。将 `${PETSC_DIR}/share/petsc/xml/performance_xml2html.xsl` 复制到当前目录，然后在浏览器中打开日志文件即可查看。

可以使用选项 `-log_view :[logfile]:ascii_flamegraph` 生成火焰图输出。随后可用 [FlameGraph](https://github.com/brendangregg/FlameGraph) 或 [speedscope](https://www.speedscope.app) 进行可视化。例如，可以使用以下方式直接从 stdout 可视化火焰图，
`ImageMagick's display utility <https://imagemagick.org/script/display.php>`:

```
cd $PETSC_DIR/src/sys/tests
make ex30
mpiexec -n 2 ./ex30 -log_view ::ascii_flamegraph | flamegraph | display
```

注意，使用此嵌套格式时，用户定义的阶段（参见 {any}`sec_profstages`）将被忽略。

(sec_profileuser)=

## 分析应用程序代码

PETSc 会自动记录库例程的对象创建、耗时和浮点计数。用户也可以通过分析其应用程序代码轻松补充这些信息。记录用户定义的代码部分（称为
*事件*）所涉及的基本步骤如以下代码片段所示：

```
PetscLogEvent  USER_EVENT;
PetscClassId   classid;
PetscLogDouble user_event_flops;

PetscClassIdRegister("class name",&classid);
PetscLogEventRegister("User event name",classid,&USER_EVENT);
PetscLogEventBegin(USER_EVENT,0,0,0,0);
/* code segment to monitor */
PetscLogFlops(user_event_flops);
PetscLogEventEnd(USER_EVENT,0,0,0,0);
```

必须通过调用 `PetscLogEventRegister()` 注册事件，该调用会分配一个唯一整数，用于标识该事件以供性能分析：

```
PetscLogEventRegister(const char string[],PetscClassId classid,PetscLogEvent *e);
```

这里 `string` 是用户定义的事件名称，`color` 是可选的自定义事件颜色（用于 *Jumpshot* 日志记录；参见 {any}`sec_mpelogs`）；详情请参阅手册页。随后应将 `e` 中返回的参数传递给
`PetscLogEventBegin()` 和 `PetscLogEventEnd()` 例程。

使用以下一对调用记录事件

```
PetscLogEventBegin(int event,PetscObject o1,PetscObject o2,PetscObject o3,PetscObject o4);
PetscLogEventEnd(int event,PetscObject o1,PetscObject o2,PetscObject o3,PetscObject o4);
```

这四个对象是与该事件最密切相关的 PETSc 对象。例如，在矩阵-向量乘积中，它们将是矩阵和两个向量。可以通过为 `o1` - `o4` 指定 0 来省略这些对象。这两个例程调用之间的代码将被自动计时并记录为指定事件的一部分。

事件默认在 `o1` 的通信器上（如果存在）是集合性的。可以使用 `PetscLogEventSetCollective()` 将其设为非集合性。在优化构建中，除非使用命令行选项 `-log_sync`，否则不会对集合性事件执行同步；但是，我们会在调试模式下检查集合性语义。

用户可以通过调用以下例程来记录此代码段的浮点运算次数

```
PetscLogFlops(number of flop for this code segment);
```

在 `PetscLogEventBegin()` 与
`PetscLogEventEnd()` 的调用之间。该值将自动添加到
整个程序的全局浮点运算计数器。

(sec_profstages)=

## 分析多个代码段

默认情况下，性能分析会为程序中 `PetscInitialize()` 和 `PetscFinalize()` 调用之间的所有代码生成一组统计信息。可以通过使用以下命令在各个阶段之间切换，独立监控多个代码“阶段”

```
PetscLogStagePush(PetscLogStage stage);
PetscLogStagePop();
```

详情请参阅手册页。命令

```
PetscLogStageRegister(const char *name,PetscLogStage *stage)
```

允许将一个名称与某个阶段关联；每当使用 `-log_view` 生成摘要时，都会打印这些名称。以下代码片段在程序内使用了三个性能分析阶段。

```
PetscInitialize(int *argc,char ***args,0,0);
/* stage 0 of code here */
PetscLogStageRegister("Stage 0 of Code", &stagenum0);
for (i=0; i<ntimes; i++) {
    PetscLogStageRegister("Stage 1 of Code", &stagenum1);
    PetscLogStagePush(stagenum1);
    /* stage 1 of code here */
    PetscLogStagePop();
    PetscLogStageRegister("Stage 2 of Code", &stagenum2);
    PetscLogStagePush(stagenum2);
    /* stage 2 of code here */
    PetscLogStagePop();
}
PetscFinalize();
```

以上清单显示了由
`-log_view` 为使用多个性能分析阶段的程序生成的输出。尤其
是，该程序被细分为六个阶段：从二进制文件加载矩阵和右端向量、设置预条件器，以及求解线性方程组；随后对第二个线性方程组重复此序列。为简单起见，第二个清单仅包含阶段 5 和 6（第二个方程组的线性求解）的输出，这部分计算是我们出于性能监控目的最感兴趣的。这种代码组织方式（先求解一个小线性方程组，再求解一个更大的方程组）能够克服通常相当可观的分页开销，从而为第二个方程组生成更准确的性能分析统计信息，如 {any}`sec_profaccuracy` 所述。

(sec_deactivate)=

## 限制事件日志记录

默认情况下，会记录所有 PETSc 操作。要启用或禁用单个事件的 PETSc 日志记录，可使用以下命令

```
PetscLogEventActivate(PetscLogEvent event);
PetscLogEventDeactivate(PetscLogEvent event);
```

`event` 可以是预定义的 PETSc 事件（如文件 `$PETSC_DIR/include/petsclog.h` 中所列），也可以是通过
`PetscLogEventRegister()` 获得的（如
{any}`sec_profileuser`).

PETSc 还提供用于停用（或启用）整个库组件日志记录的例程。目前，支持此类日志记录（停用）激活的组件有 `Mat`（矩阵）、`Vec`（向量）、
`KSP`（线性求解器，包括 `KSP` 和 `PC`），以及 `SNES`
（非线性求解器）：

```
PetscLogEventDeactivateClass(MAT_CLASSID);
PetscLogEventDeactivateClass(KSP_CLASSID); /* includes PC and KSP */
PetscLogEventDeactivateClass(VEC_CLASSID);
PetscLogEventDeactivateClass(SNES_CLASSID);
```

以及

```
PetscLogEventActivateClass(MAT_CLASSID);
PetscLogEventActivateClass(KSP_CLASSID);   /* includes PC and KSP */
PetscLogEventActivateClass(VEC_CLASSID);
PetscLogEventActivateClass(SNES_CLASSID);
```

(sec_petscinfo)=

## 解读 `-info` 输出：信息性消息

用户可以通过使用选项 `-info` 或调用 `PetscInfoAllow(PETSC_TRUE)` 来激活将有关算法、数据结构等的详细信息打印到屏幕。此类日志记录在整个 PETSc 库中均有使用，可帮助用户理解算法并调整程序性能。例如，如 {any}`sec_matsparse` 所述，`-info` 会激活矩阵组装期间内存分配信息的打印。

可以使用以下命令有选择地关闭有关任何基本 PETSc 对象（例如 `Mat`、`SNES`）的信息性消息

```
PetscInfoDeactivateClass(int object_classid)
```

其中 `object_classid` 是 `MAT_CLASSID`、`SNES_CLASSID` 等之一。可以使用以下命令重新激活消息

```
PetscInfoActivateClass(int object_classid)
```

当希望查看较高级别 PETSc 库（例如 `TS` 和 `SNES`）的信息而不想同时看到所有较低级别数据（例如 `Mat`）时，这种停用可能很有用。

可以在运行时打开或关闭特定类的日志记录

```console
-info [filename][:[~]<list,of,classnames>[:[~]self]]
```

`list,of,classnames` 是一个以逗号分隔且无空格的列表，列出希望查看其信息的类。例如 `vec,ksp`。所有其他类的信息将不会显示。~ 表示不显示类列表，而是显示所有其他类。

`self` 表示显示与 `PETSC_COMM_SELF` 关联的对象的信息，而 `~self` 表示仅显示并行对象的信息。

参见 `PetscInfo()` 获取所有可用信息操作的链接。

应用程序程序员也可以通过使用例程来记录自己的消息

```
PetscInfo(void* obj,char *message,...)
```

其中 `obj` 是与日志语句最密切关联的 PETSc 对象，`message`。例如，在线搜索牛顿方法中，我们使用如下语句

```
PetscInfo(snes,"Cubic step, lambda %g\n",lambda);
```

## 时间

PETSc 应用程序程序员可以直接使用命令访问挂钟时间

```
PetscLogDouble time;
PetscCall(PetscTime(&time));
```

该命令返回自纪元以来的当前时间（秒），通常用 `MPI_Wtime` 实现。返回浮点数以表示秒的分数。此外，如 {any}`sec_profileuser` 所述，PETSc 可以自动分析用户定义的代码段。

## 保存输出到文件

PETSc 程序的所有输出（包括信息消息、性能分析信息和收敛数据）都可以通过使用命令行选项 `-history [filename]` 保存到文件。如果未指定文件名，输出存储在文件
`${HOME}/.petschistory`。注意此选项仅保存输出
由 `PetscPrintf()` 和 `PetscFPrintf()` 命令打印的输出，而不是标准 `printf()` 和 `fprintf()` 语句。

(sec_profaccuracy)=

## 精确性能分析和分页开销

在对代码进行性能分析时，一个经常起重要作用的因素是操作系统的分页。通常，运行程序时，只有启动所需的少数页面被加载到内存中，而不是整个可执行文件。当执行进行到不在内存中的代码段时，会发生缺页，促使所需页面从磁盘加载（一个非常慢的过程）。这种活动会显著扭曲结果。（分页效应在 `-log_mpe` 生成的日志文件中很明显，这在 {any}`sec_mpelogs` 中描述。）

为了消除在分析程序性能时分页的影响，我们发现一个有效的程序是在运行实际感兴趣的问题之前，先在小型虚拟问题上运行*完全相同的代码*。因此我们确保求解器所需的所有代码在求解小问题时都已加载到内存中。当代码继续处理实际（更大）的感兴趣问题时，所有所需页面已经加载到主内存中，因此性能数字不会被扭曲。

当此过程与 {any}`sec_profstages` 中描述的用户定义的性能分析阶段结合使用时，我们可以轻松地关注感兴趣的问题。例如，我们在程序中使用了这种技术
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex10.c.html">KSP Tutorial ex10</a>
以生成 {any}`listing <listing_exparprof>` 和 {any}`listing <listing_exparprof2>` 中的计时。在这种情况下，感兴趣的受分析代码（求解较大问题的线性方程组）发生在事件阶段 5 和 6 内。{any}`sec_parperformance` 提供了有关解释此类性能分析数据的详细信息。

特别是，宏

```
PetscPreLoadBegin(PetscBool flag,char* stagename)
PetscPreLoadStage(char *stagename)
```

和

```
PetscPreLoadEnd()
```

可用于轻松地将常规 PETSc 程序转换为使用预加载的程序。命令行选项 `-preload` `true` 和
`-preload` `false` 可用于打开和关闭预加载，在运行
时用于使用这些宏的 PETSc 程序。

## NVIDIA Nsight Systems 性能分析

Nsight Systems 将使用 CUDA 可执行文件通过命令 `nsys` 生成性能分析数据。例如，在串行中

```console
$ nsys profile -t nvtx,cuda -o file --stats=true --force-overwrite true ./a.out
```

生成 `file.nsys-rep`，通常自动从中间
`file.qdstrm` 转换而来。用 `nsys-ui` 打开报告以检查内核、分配、传输和 PETSc 事件范围。
传输，以及 PETSc 事件范围。

对于 MPI 作业，每个 rank 都可以在 `nsys` 下运行；为每个 rank 使用不同的输出名称。例如，使用 Open MPI：

```console
$ mpiexec -n 4 nsys profile -t nvtx,cuda -o 'profile_%q{OMPI_COMM_WORLD_RANK}' ./a.out
```

或者，仅对一个 rank 进行性能分析以减少跟踪数据量。使用 MPICH 或 Open MPI：

```console
$ mpiexec -n 1 nsys profile -t nvtx,cuda -o file_name --stats=true --force-overwrite true ./a.out : -n 3 ./a.out
```

在计算节点上收集的报告可以在本地用相同或更新版本的 GUI 打开。导入未转换的 `.qdstrm` 需要版本匹配。使用 `nsys --version` 检查收集器版本。有关启动器特定示例和报告兼容性，请参阅 [Nsight Systems 用户指南](https://docs.nvidia.com/nsight-systems/UserGuide/index.html)。

## ROCProfiler 性能分析

对于 AMD GPU，注册到 PETSc 的日志事件可以在由 `rocprof` 生成的跟踪文件中显示为范围，方法是使用 `-log_roctx` 标志运行。请参阅 `rocprof` [文档](https://rocm.docs.amd.com/projects/rocprofiler-sdk/en/latest) 了解有关如何运行分析器的详细信息。至少需要：

```console
$ mpiexec -n 1 rocprofv3 --marker-trace -o file_name -- ./path/to/application -log_roctx
```


(sec_using_tau)=

## 使用 TAU

TAU 剖析文件可通过使用 perfstubs 包生成，无需插桩。PETSc 默认使用 `--with-tau-perfstubs` 配置。要使用 TAU 生成剖析文件，首先设置 TAU：

```console
$ wget http://tau.uoregon.edu/tau.tgz
$ ./configure -cc=mpicc -c++=mpicxx -mpi -bfd=download -unwind=download && make install
$ export PATH=/path/to/tau/x86_64/bin:$PATH
```

有关配置 TAU 的更多信息，请参见 [http://tau.uoregon.edu](http://tau.uoregon.edu). 接下来，使用 TAU 运行程序。例如，要对 `ex56` 进行性能剖析，

```console
$ cd $PETSC_DIR/src/snes/tutorials
$ make ex56
$ mpiexec -n 4 tau_exec -T mpi ./ex56 -log_perfstubs
```

这将生成四个 `profile.*` 文件，其中包含可用 `paraprof/pprof` 查看的剖析数据：

```text
Reading Profile files in profile.*

NODE 0;CONTEXT 0;THREAD 0:
---------------------------------------------------------------------------------------
%Time    Exclusive    Inclusive       #Call      #Subrs  Inclusive Name
              msec   total msec                          usec/call
---------------------------------------------------------------------------------------
100.0           26        1,838           1       41322    1838424 .TAU application
 73.2            1        1,345           2         168     672950 SNESSolve
 62.2            3        1,142           2        1282     571442 SNESJacobianEval
 62.0        1,136        1,138           2          76     569494 DMPlexJacobianFE
 60.1        0.046        1,105           1          32    1105001 Solve 1
 15.2           87          279           5       11102      55943 Mesh Setup
 13.2        0.315          241           1          32     241765 Solve 0
  7.8           80          144       38785       38785          4 MPI_Allreduce()
  7.0           69          128           6       43386      21491 DualSpaceSetUp
  6.2            1          114           4          54      28536 PCSetUp
  6.0           12          110           2         892      55407 PCSetUp_GAMG+
  3.9           70           70           1           0      70888 MPI_Init_thread()
  3.7           68           68       41747           0          2 MPI Collective Sync
  3.6            8           66           4        3536      16548 SNESFunctionEval
  2.6           45           48         171         171        281 MPI_Bcast()
  1.9           34           34        7836           0          4 MPI_Barrier()
  1.8        0.567           33           2          68      16912  GAMG Coarsen
```

```{raw} html
<hr>
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```
