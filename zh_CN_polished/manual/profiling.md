(ch_profiling)=

# 性能分析

PETSc提供了一套统一且开销较低的应用程序性能分析机制。运行时指定特定选项后，PETSc例程会自动记录性能数据。用户也可以记录应用程序代码的相关信息，从而全面了解程序性能。

此外，如{any}`sec_ploginfo`所述，PETSc还提供了输出计算过程相关信息的机制。{any}`sec_profbasic`介绍PETSc中的各项性能分析选项；本章其余部分将进一步讨论如何监控应用程序代码，以及如何准确地进行性能分析。

(sec_profbasic)=

## 基本性能分析信息

性能分析选项包括以下内容：

- `-log_view  [:filename]` - 在程序结束时，以ASCII格式输出性能数据。这些统计信息全面、简洁，且开销很小。因此，`-log_view`是监控PETSc代码性能的主要手段。参见{any}`sec_ploginfo`
- `-info [infofile]` - 将代码的详细信息输出到标准输出或指定文件。此选项可提供有关算法、数据结构等的信息。输出这些信息会带来开销并降低程序运行速度，因此评估程序性能时不应使用此选项。参见{any}`sec_PetscInfo`
- `-log_trace [logfile]` - 记录所有PETSc事件的开始和结束。此选项可与`-info`配合使用，无需在调试器中运行程序，也能帮助定位程序挂起的位置。参见`PetscLogTraceBegin()`。

如{any}`sec_mpelogs`所述，还可以使用MPE进行额外的性能分析。

(sec_ploginfo)=

### 解读`-log_view`输出：基础知识

如{any}`sec_profiling_programs`中的{any}`listing <listing_exprof>`所示，使用选项`-log_view` `[:filename]`，可在程序结束时将性能数据输出到标准输出或ASCII文件。所有可用的输出选项请参见`PetscLogView()`。

性能数据按PETSc库分类，分别列出各个例程，之后列出用户定义的事件（见{any}`sec_profileuser`）。每个例程的数据包括所有进程中的最大耗时和浮点运算速率。下一节还将介绍并行性能相关信息。

在PETSc的浮点运算计数中，一个*flop*指一次乘法、除法、加法或减法。例如，`VecAXPY()`计算长度为$N$的向量上的$y = \alpha x + y$，需要$2N$个flop：$N$次加法和$N$次乘法。需要注意的是，flop速率只能反映性能的一部分；内存读取和写入才是真正的性能瓶颈。

为便于说明，下面重点介绍如何解读`KSP`库的性能分析数据。`KSP`库提供PETSc核心的线性求解器。PETSc库的层次结构如{any}`fig_library`所示：每个`KSP`求解器由`PC`（预条件器）和`KSP`（Krylov子空间）两部分组成，而这两部分又构建在`Mat`（矩阵）和`Vec`（向量）模块之上。因此，`KSP`模块中的操作由这些模块中的底层操作构成。非线性求解器库`SNES`构建在`KSP`之上，而时间步进库`TS`又构建在`SNES`之上。

下面简要说明如何解读{any}`listing <listing_exprof>`中的示例输出。该输出是在单进程上使用重启式GMRES和ILU预条件器求解线性方程组时生成的。`KSP`线性求解器的工作分为两个基本阶段：`KSPSetUp()`和`KSPSolve()`。每个阶段执行的操作各不相同，具体取决于所采用的求解方法。使用`PCILU`预条件器和`KSPGMRES`Krylov子空间方法时，PETSc例程的调用层次如下所示。缩进表示调用层次：`KSPSetUp()`中的操作包括`PCSetUp()`中的所有操作，而`PCSetUp()`又包括`MatILUFactor()`中的操作，依此类推。

- `KSPSetUp` - 设置线性求解器

  - `PCSetUp` - 设置预条件器

    - `MatILUFactor` - 对矩阵进行ILU分解

      - `MatILUFactorSymbolic` - 符号分解阶段
      - `MatLUFactorNumeric` - 数值分解阶段

- `KSPSolve` - 求解线性方程组

  - `PCApply` - 应用预条件器

    - `MatSolve` - 前代和回代

  - `KSPOrthogonalize` - GMRES正交化

    - `VecDot`或`VecMDot` - 计算内积
    - `VecAXPY`或`VecMAXPY` - 更新向量

  - `MatMult` - 矩阵-向量乘法

  - `MatMultAdd` - 矩阵-向量乘法并加上向量

    - `VecScale`、`VecNorm`、`VecAXPY`、`VecCopy`等

通过 `-log_view` 输出的汇总可以看出例程的层次结构。例如，高层例程 `KSPSolve()` 的性能汇总包含组成该例程的所有低层组件中累计的操作。

`-log_view` 输出采用扁平格式，因此 PETSc 操作之间的层次关系不够清晰。对于具体问题，用户通常了解实现所需的基本操作（例如上文所述使用 GMRES 和 ILU 时执行的操作），这样解读 `-log_view` 数据就比较直接。如果仍难以判断，也可以查看嵌套格式的性能分析信息。详见 {any}`sec_nestedevents`。

(sec_profgpu)=

### GPU 计算与数据传输

对于 GPU 运行，`-log_view` 会为每个事件列出 `CpuToGpu` 和 `GpuToCpu` 两列。`Count` 是各 MPI 进程记录的传输次数中的最大值；`Size` 是传输数据量，单位为兆字节（$10^6$ 字节），取各进程的平均值。在求解器内部反复传输数据，通常表明 CPU 和 GPU 交替访问同一数据；内存模型详见 {any}`ch_device`。`GPU %F` 表示该事件记录的浮点运算中由 GPU 执行的比例。

使用 `-log_view -log_view_gpu_time` 收集 GPU 计时信息。若未启用 GPU 计时，许多事件的耗时和 GPU 浮点运算率会显示为 `n/a`。使用 `-log_view_gpu_time` 对单个 GPU 操作计时可能会降低计算速度；详见 `PetscLogGpuTime()`。

(sec_parperformance)=

### 解读 `-log_view` 输出：并行性能

下面结合 {any}`listing <listing_exparprof>` 和 {any}`listing <listing_exparprof2>` 中的输出，讨论并行程序的性能摘要。这些输出由 `-log_view` 选项生成，所用程序为
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex10.c.html">KSP Tutorial ex10</a>。
该程序从二进制文件中读取矩阵和右端向量，求解相应的线性方程组，然后对第二个线性方程组重复这一过程。此例在 Intel x86_64 Linux 集群的四个处理器上运行，使用重启 GMRES 和块 Jacobi 预条件器，每个块通过 ILU 求解。输入文件 `medium` 和 `arco6` 可从 [datafiles](https://gitlab.com/petsc/datafiles) 获取，详见 {any}`petsc_repositories`。

第一个 {any}`listing <listing_exparprof>` 给出总体性能摘要，包括耗时、浮点运算量、计算速率和消息传递活动（例如发送的消息数与消息大小，以及集体操作）。其中还列出了各个用户定义监控阶段的摘要，详见 {any}`sec_profstages`。随后给出计算各阶段的信息，第二个 {any}`listing <listing_exparprof2>` 单独展示了这些信息。最后是对象创建与销毁的摘要。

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

接下来我们来查看计算各阶段的摘要，见下方 {any}`listing <listing_exparprof2>` 中的表格。各阶段摘要列出了所有进程中的最大耗时和最大浮点运算率，以及最大值与最小值之比分别对应的耗时比和浮点运算率比。比值接近 1，表示该阶段在各进程间的负载较为均衡；比值越大，负载均衡性越差。阶段摘要表的最后一列还列出了各阶段的总计算速率，单位为 MFlop/sec。

$$
{\rm Total\: Mflop/sec} \:=\: 10^{-6} ({\rm sum\; of\; flop\; over\; all\; processors})/({\rm max\; time\; over\; all\; processors})
$$

*注意*：总计算速率低于 1 MFlop 的阶段，在阶段摘要表的这一列中记为 0。每个阶段还会列出其他统计信息，包括消息总数、平均消息长度和全局归约次数。

(listing_exparprof2)=

```none
mpiexec -n 4 ./ex10 -f0 medium -f1 arco6 -ksp_orthogonalization cgs -log_view -mat_type baij \
            -matload_block_size 3 -pc_type bjacobi -options_left

---------------------------------------------- PETSc 性能摘要：----------------------------------------------
.... [总体摘要，见第一部分] ...

各阶段摘要信息：
   Count：阶段执行次数
   Time 和 Flop/sec：Max - 所有进程中的最大值
                       Ratio - 所有进程中最大值与最小值之比
   Mess：发送的消息数
   AvgLen：平均消息长度
   Reduct：全局归约次数
   Global：整个计算过程
   Stage：计算过程中可选的用户自定义阶段。使用 PetscLogStagePush() 和 PetscLogStagePop() 设置阶段。
      %T - 此阶段耗时占比         %F - 此阶段浮点运算量占比
      %M - 此阶段消息数占比       %L - 此阶段消息长度占比
      %R - 此阶段归约次数占比
   Total Mflop/s：10^6 * (所有进程的浮点运算量之和)/(所有进程中的最大耗时)
------------------------------------------------------------------------------------------------------------------------
Phase              Count      Time (sec)       Flop/sec                          --- Global ---  --- Stage ----  Total
                            Max    Ratio      Max    Ratio  Mess AvgLen  Reduct  %T %F %M %L %R  %T %F %M %L %R Mflop/s
------------------------------------------------------------------------------------------------------------------------
...

--- 事件阶段 5：KSPSetUp 1

MatLUFactorNum         1 1.0 3.6440e-03 1.1 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  2  2  0  0  0  62100  0  0  0  5819
MatILUFactorSym        1 1.0 1.7111e-03 1.4 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  1  0  0  0  0  26  0  0  0  0     0
MatGetRowIJ            1 1.0 1.1921e-06 1.2 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   0  0  0  0  0     0
MatGetOrdering         1 1.0 3.0041e-05 1.1 0.00e+00 0.0 0.0e+00 0.0e+00 0.0e+00  0  0  0  0  0   1  0  0  0  0     0
KSPSetUp               2 1.0 6.6495e-04 1.5 0.00e+00 0.0 0.0e+00 0.0e+00 2.0e+00  0  0  0  0  1   9  0  0  0100     0
PCSetUp                2 1.0 5.4271e-03 1.2 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  3  2  0  0  0  90100  0  0  0  3907
PCSetUpOnBlocks        1 1.0 5.3999e-03 1.2 5.30e+06 1.0 0.0e+00 0.0e+00 0.0e+00  3  2  0  0  0  90100  0  0  0  3927

--- 事件阶段 6：KSPSolve 1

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

如前一节所述，高层 PETSc 例程的性能摘要也包含构成这些例程的底层操作的统计信息。例如，矩阵-向量乘法 `MatMult()` 中的通信由向量散射操作组成，这些操作由 `VecScatterBegin()` 和 `VecScatterEnd()` 例程完成。

最后给出各事件的统计数据占总计算量及各用户自定义阶段（见 {any}`sec_profstages`）的百分比，包括时间（`%T`）、浮点运算/秒（`%F`）、消息数（`%M`）、平均消息长度（`%L`）和归约次数（`%R`）。这些统计数据有助于优化性能，因为它们可以指出哪些代码段值得进行相应的调优。关于如何提升 PETSc 程序的性能，请参见 {any}`ch_performance`。

使用附加选项 `-log_view_memory`，输出中会增加若干列，显示每个记录事件期间分配和释放的内存量。这有助于了解计算中哪些阶段的内存需求最大。

(sec_mpelogs)=

### 使用 `-log_mpe` 和 Jumpshot

还可以使用 *Jumpshot* 包 {cite}`upshot` 可视化 PETSc 事件。该包随 MPE 软件提供，而 MPE 是 MPICH {cite}`mpich-web-page` MPI 实现的一部分。使用以下选项：

```none
-log_mpe [logfile]
```

该选项会生成可用 *Jumpshot* 查看事件的日志文件。用户可以使用默认日志文件，也可以通过 `logfile` 指定文件名。事件可按 {any}`sec_deactivate` 中所述停用。

用户还可以记录 MPI 事件。具体做法是将 PETSc 应用程序视为普通 MPI 应用程序，并按照所用 MPI 实现的说明记录 MPI 调用。例如，使用 MPICH 时，只需在库列表中将 `-llmpich` 放在 `-lmpich` *之前*。

(sec_nestedevents)=

### 分析嵌套事件

可以用嵌套格式输出 PETSc 日志信息，以明确显示事件的层次结构。输出可以是 XML 文件，也可以是适合生成火焰图的文本文件。

传递选项 `-log_view :[logfilename]:ascii_xml` 即可生成 XML 输出。将 `${PETSC_DIR}/share/petsc/xml/performance_xml2html.xsl` 复制到当前目录，再用浏览器打开日志文件即可查看。

传递选项 `-log_view :[logfile]:ascii_flamegraph` 即可生成火焰图格式的输出。可以使用 [FlameGraph](https://github.com/brendangregg/FlameGraph) 或 [speedscope](https://www.speedscope.app) 将其可视化。例如，可以将输出传给 `ImageMagick 的 display 工具 <https://imagemagick.org/script/display.php>`，直接从 stdout 显示火焰图：

```
cd $PETSC_DIR/src/sys/tests
make ex30
mpiexec -n 2 ./ex30 -log_view ::ascii_flamegraph | flamegraph | display
```

注意，使用这种嵌套格式时，用户定义的阶段（参见 {any}`sec_profstages`）将被忽略。

(sec_profileuser)=

## 分析应用程序代码

PETSc 会自动记录库例程中的对象创建、耗时和浮点运算次数。用户也可以对应用程序代码进行性能分析，以补充这些信息。下面的代码片段展示了记录用户定义代码段（称为*事件*）的基本步骤：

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

必须调用 `PetscLogEventRegister()` 注册事件。该函数会分配一个唯一整数，用于在性能分析中标识该事件：

```
PetscLogEventRegister(const char string[],PetscClassId classid,PetscLogEvent *e);
```

这里，`string` 是用户定义的事件名称，`color` 是可选的用户定义事件颜色（用于 *Jumpshot* 日志记录；参见 {any}`sec_mpelogs`）。详情请参阅手册页。随后应将通过 `e` 返回的事件标识传递给 `PetscLogEventBegin()` 和 `PetscLogEventEnd()`。

使用以下一对例程记录事件：

```
PetscLogEventBegin(int event,PetscObject o1,PetscObject o2,PetscObject o3,PetscObject o4);
PetscLogEventEnd(int event,PetscObject o1,PetscObject o2,PetscObject o3,PetscObject o4);
```

这四个对象是与该事件最密切相关的 PETSc 对象。例如，对于矩阵-向量乘法，它们是矩阵和两个向量。若要省略这些对象，可将 `o1` 至 `o4` 指定为 0。这两个例程调用之间的代码会自动计时，并作为指定事件的一部分记录。

默认情况下，事件在 `o1` 所属的通信器上（如果提供了 `o1`）按集体操作处理。调用 `PetscLogEventSetCollective()` 可将事件设为非集体。在优化构建中，除非使用命令行选项 `-log_sync`，否则不会对集体事件执行同步；但在调试模式下，PETSc 会检查集体语义。

用户可以在以下调用之间，记录此代码段执行的浮点运算次数：

```
PetscLogFlops(number of flop for this code segment);
```

将此调用放在 `PetscLogEventBegin()` 和 `PetscLogEventEnd()` 之间。指定的浮点运算次数会自动累加到整个程序的全局浮点运算计数器中。

(sec_profstages)=

## 分析多个代码阶段

默认情况下，性能分析会为程序中 `PetscInitialize()` 与 `PetscFinalize()` 之间的全部代码生成一组统计信息。若要分别监控多个代码“阶段”，可以使用以下命令在不同阶段之间切换：

```
PetscLogStagePush(PetscLogStage stage);
PetscLogStagePop();
```

使用以下命令为阶段指定名称：

```
PetscLogStageRegister(const char *name,PetscLogStage *stage)
```

可用该命令将名称与某个阶段关联。使用 `-log_view` 生成摘要时，会显示这些名称。以下代码片段展示了如何在程序中使用三个性能分析阶段。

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

以上清单展示了使用多个性能分析阶段的程序通过 `-log_view` 生成的输出。该程序将计算分为六个阶段：从二进制文件中加载矩阵和右端向量、设置预条件器、求解线性方程组，然后对第二个线性方程组重复这一流程。为简洁起见，第二个清单只列出阶段 5 和阶段 6（求解第二个线性方程组）的输出，因为这是我们最关注其性能的部分。这种代码组织方式先求解一个较小的线性方程组，再求解一个较大的线性方程组，可以减少分页带来的显著开销，从而获得更准确的第二个方程组的性能分析统计信息。详见 {any}`sec_profaccuracy`。

(sec_deactivate)=

## 限制事件日志记录

默认情况下，PETSc 会记录所有操作。要启用或禁用对单个事件的日志记录，可使用以下命令：

```
PetscLogEventActivate(PetscLogEvent event);
PetscLogEventDeactivate(PetscLogEvent event);
```

`event` 可以是预定义的 PETSc 事件（列于 `$PETSC_DIR/include/petsclog.h`），也可以是通过 `PetscLogEventRegister()` 注册的事件（详见 {any}`sec_profileuser`）。

PETSc 还提供了用于停用或启用整个库组件日志记录的例程。目前支持此类操作的组件包括 `Mat`（矩阵）、`Vec`（向量）、`KSP`（线性求解器，包括 `KSP` 和 `PC`）以及 `SNES`（非线性求解器）：

```
PetscLogEventDeactivateClass(MAT_CLASSID);
PetscLogEventDeactivateClass(KSP_CLASSID); /* includes PC and KSP */
PetscLogEventDeactivateClass(VEC_CLASSID);
PetscLogEventDeactivateClass(SNES_CLASSID);
```

启用这些组件的日志记录时，使用：

```
PetscLogEventActivateClass(MAT_CLASSID);
PetscLogEventActivateClass(KSP_CLASSID);   /* includes PC and KSP */
PetscLogEventActivateClass(VEC_CLASSID);
PetscLogEventActivateClass(SNES_CLASSID);
```

(sec_petscinfo)=

## 解读 `-info` 输出：诊断信息

用户可以通过选项 `-info` 或调用 `PetscInfoAllow(PETSC_TRUE)`，在屏幕上输出有关算法、数据结构等的详细信息。PETSc 库广泛使用这类信息，帮助用户理解算法并优化程序性能。例如，如 {any}`sec_matsparse` 所述，`-info` 会输出矩阵组装期间的内存分配信息。

可以使用以下命令，有选择地停用有关特定 PETSc 基本对象（如 `Mat`、`SNES`）的信息输出：

```
PetscInfoDeactivateClass(int object_classid)
```

其中，`object_classid` 可以是 `MAT_CLASSID`、`SNES_CLASSID` 等。使用以下命令可重新启用相应的信息输出：

```
PetscInfoActivateClass(int object_classid)
```

如果只想查看较高层级 PETSc 库（如 `TS` 和 `SNES`）的信息，而不希望同时看到所有较低层级对象（如 `Mat`）的相关信息，可以停用这些对象的信息输出。

可以在运行时筛选特定类的信息输出：

```console
-info [filename][:[~]<list,of,classnames>[:[~]self]]
```

`list,of,classnames` 是以逗号分隔、各项之间不含空格的类名列表，用于指定要查看哪些类的信息。例如，`vec,ksp` 表示只显示 `vec` 和 `ksp` 类的信息。`~` 表示不显示列表中指定的类，而显示其他所有类。

`self` 表示显示与 `PETSC_COMM_SELF` 关联的对象的信息，而 `~self` 表示仅显示并行对象的信息。

参见 `PetscInfo()`，其中列出了所有可用的信息操作。

应用程序也可以调用以下例程记录自定义消息：

```
PetscInfo(void* obj,char *message,...)
```

其中，`obj` 是与该日志语句最相关联的 PETSc 对象；`message` 是要记录的消息。例如，在线搜索牛顿法中，我们使用如下语句：

```
PetscInfo(snes,"Cubic step, lambda %g\n",lambda);
```

## 时间

PETSc 应用程序可以直接调用以下命令获取墙钟时间：

```
PetscLogDouble time;
PetscCall(PetscTime(&time));
```

该调用返回当前时间，即自 Unix 纪元以来经过的秒数；通常由 `MPI_Wtime` 实现。返回值为浮点数，以表示不足一秒的时间。此外，如 {any}`sec_profileuser` 所述，PETSc 还可以自动分析用户定义的代码段。

## 将输出保存到文件

PETSc 程序的所有输出（包括信息消息、性能分析信息和收敛数据）都可以通过命令行选项 `-history [filename]` 保存到文件。如果未指定文件名，输出将保存到 `${HOME}/.petschistory`。注意，此选项只保存通过 `PetscPrintf()` 和 `PetscFPrintf()` 打印的输出，不会保存标准 `printf()` 和 `fprintf()` 语句打印的内容。

(sec_profaccuracy)=

## 精确性能分析和分页开销

在对代码进行性能分析时，操作系统分页往往会显著影响结果。通常，程序启动时只有少数启动所需的页面会被加载到内存，而不是整个可执行文件。执行到尚未载入内存的代码段时，会发生缺页，操作系统随即从磁盘加载所需页面；这一过程非常缓慢，会显著扭曲性能分析结果。（分页的影响在 `-log_mpe` 生成的日志文件中很明显，详见 {any}`sec_mpelogs`。）

为了消除分页对程序性能分析的影响，我们发现一种有效做法：先在一个小型虚拟问题上运行*完全相同的代码*，再运行实际问题。这样，求解器所需的代码就会在求解小问题时载入内存。开始处理实际的较大问题时，所需页面已经全部载入主存，因此性能数据不会受到分页的干扰。

将此方法与 {any}`sec_profstages` 所述的用户自定义性能分析阶段结合使用，可以方便地聚焦于实际问题。例如，我们在程序
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex10.c.html">KSP Tutorial ex10</a>
中使用了这种方法，生成 {any}`listing <listing_exparprof>` 和 {any}`listing <listing_exparprof2>` 中的计时数据。在此例中，关注的代码段（求解较大问题对应的线性系统）位于事件阶段 5 和 6 中。关于如何解读这类性能分析数据，详见 {any}`sec_parperformance`。

特别是，宏

```
PetscPreLoadBegin(PetscBool flag,char* stagename)
PetscPreLoadStage(char *stagename)
```

和

```
PetscPreLoadEnd()
```

这些宏可用于将常规 PETSc 程序轻松改为使用预加载的程序。对于使用这些宏的 PETSc 程序，可以在运行时通过命令行选项 `-preload` `true` 和 `-preload` `false` 分别启用和禁用预加载。

## NVIDIA Nsight Systems 性能分析

对于使用 CUDA 的可执行文件，可通过 `nsys` 命令生成性能分析数据。例如，串行运行时可执行：

```console
$ nsys profile -t nvtx,cuda -o file --stats=true --force-overwrite true ./a.out
```

该命令会生成 `file.nsys-rep`，通常由中间文件 `file.qdstrm` 自动转换得到。使用 `nsys-ui` 打开报告，即可检查内核、内存分配、数据传输以及 PETSc 事件范围。

对于 MPI 作业，可以让每个 rank 都在 `nsys` 下运行，并为每个 rank 指定不同的输出名称。例如，使用 Open MPI：

```console
$ mpiexec -n 4 nsys profile -t nvtx,cuda -o 'profile_%q{OMPI_COMM_WORLD_RANK}' ./a.out
```

也可以只对一个 rank 进行性能分析，以减少跟踪数据量。使用 MPICH 或 Open MPI：

```console
$ mpiexec -n 1 nsys profile -t nvtx,cuda -o file_name --stats=true --force-overwrite true ./a.out : -n 3 ./a.out
```

在计算节点上收集的报告可以在本地使用相同版本或更新版本的 GUI 打开。导入尚未转换的 `.qdstrm` 文件时，版本必须匹配。使用 `nsys --version` 查看收集器版本。有关不同启动器的示例和报告兼容性，请参阅 [Nsight Systems 用户指南](https://docs.nvidia.com/nsight-systems/UserGuide/index.html)。

## 使用 ROCProfiler 进行性能分析

对于 AMD GPU，运行 `rocprof` 时加上 `-log_roctx` 标志，即可在生成的跟踪文件中将 PETSc 注册的日志事件显示为范围。有关如何运行分析器的详细信息，请参阅 `rocprof` [文档](https://rocm.docs.amd.com/projects/rocprofiler-sdk/en/latest)。至少需要运行以下命令：

```console
$ mpiexec -n 1 rocprofv3 --marker-trace -o file_name -- ./path/to/application -log_roctx
```


(sec_using_tau)=

## 使用 TAU

使用 perfstubs 包可以生成 TAU 性能分析数据，无需插桩。PETSc 默认以 `--with-tau-perfstubs` 配置。使用 TAU 生成性能分析数据前，先设置 TAU：

```console
$ wget http://tau.uoregon.edu/tau.tgz
$ ./configure -cc=mpicc -c++=mpicxx -mpi -bfd=download -unwind=download && make install
$ export PATH=/path/to/tau/x86_64/bin:$PATH
```

有关配置 TAU 的更多信息，请参阅 [http://tau.uoregon.edu](http://tau.uoregon.edu)。接下来，使用 TAU 运行程序。例如，要对 `ex56` 进行性能分析，

```console
$ cd $PETSC_DIR/src/snes/tutorials
$ make ex56
$ mpiexec -n 4 tau_exec -T mpi ./ex56 -log_perfstubs
```

运行后会生成四个 `profile.*` 文件，其中的剖析数据可用 `paraprof/pprof` 查看：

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
