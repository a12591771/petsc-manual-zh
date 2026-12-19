(ch_blas_lapack)=

# PETSc及外部库中BLAS和LAPACK的使用

1. BLAS 1操作（及其GPU对应操作）：PETSc广泛使用`VecNorm()`、`VecAXPY()`和`VecScale()`等向量操作。根据模拟规模，向量可能包含数百个到数百万个元素。
2. BLAS 2操作：对稠密矩阵和向量进行运算，通常涉及的稠密矩阵很小。
3. 特征值和SVD计算：通常针对很小的矩阵。
4. MUMPS和SuperLU_DIST等外部软件包会使用BLAS 3操作（也可能使用BLAS 1和BLAS 2操作）。这些操作涉及的稠密矩阵规模可能较大，最多可达数千行、数千列。

对于大多数PETSc模拟（即不使用某些外部软件包的模拟），采用经过优化的BLAS/LAPACK例程通常只能小幅提升性能。而对于某些外部软件包，使用优化的BLAS/LAPACK则可能显著提升性能。

## 32位或64位BLAS/LAPACK整数

BLAS/LAPACK库可能使用32位或64位整数。只要传给BLAS/LAPACK例程的参数使用`PetscBLASInt`类型，PETSc的配置和编译过程就会自动处理整数位数。例程`PetscBLASIntCast`(`PetscInt`, `PetscBLASInt` \*)可将`PetscInt`转换为`PetscBLASInt`；如果BLAS/LAPACK所用整数类型的取值范围不足，则会报错。绝大多数模拟（即使规模很大）都不需要使用64位BLAS/LAPACK整数，即便PETSc使用64位整数也是如此。

配置选项`--with-64-bit-blas-indices`会尝试查找并使用采用64位整数的BLAS/LAPACK库。除MKL Cluster PARDISO外，大多数外部软件包都不支持使用64位BLAS/LAPACK整数，因此使用这类软件包时不能采用64位BLAS/LAPACK整数。

配置选项`--with-64-bit-indices`和`--with-64-bit-blas-indices`互相独立。启用`--with-64-bit-indices`并不意味着BLAS/LAPACK库也使用64位索引。

## 共享内存上的BLAS/LAPACK并行

某些BLAS/LAPACK库可以在函数调用中利用共享内存并行，通常通过OpenMP实现，也可能使用PThreads。如果启用了这类并行，它会叠加在PETSc使用的MPI并行之上，因而可能造成硬件资源超额使用。例如，系统有16个核，PETSc以16个MPI进程运行时，每个核分配一个进程。如果BLAS/LAPACK使用OpenMP，且每个进程启动4个线程，那么就会有64个线程争用16个核，导致性能很差。

如果同时使用MPI并行和共享内存上的BLAS/LAPACK并行，应确保硬件资源不会超额使用。PETSc本身不使用OpenMP，因此在计算中未调用BLAS/LAPACK的阶段，线程数会不足，系统资源也就无法得到充分利用。对于不使用外部软件包的PETSc模拟，使用并行BLAS/LAPACK通常没有收益。可以通过环境变量`OMP_NUM_THREADS`设置每个MPI进程在共享内存并行BLAS/LAPACK中使用的线程数。为获得良好的BLAS/LAPACK并行性能，可能还需要根据系统情况适当设置`OMP_PROC_BIND`和`OMP_PLACES`。配置选项`--with-openmp`会使PETSc尝试查找并使用支持并行的BLAS/LAPACK库。

某些外部包（如 MUMPS）可能会受益于并行 BLAS/LAPACK 运算。有关如何在运行 MUMPS 时限制 MPI 进程数，以便利用并行 BLAS/LAPACK 的详细信息，请参见手册页 `MATSOLVERMUMPS`。

(ch_blas_lapack_avail_libs)=

## 可用的BLAS/LAPACK库

大多数系统（Microsoft Windows 除外）都预装了 BLAS/LAPACK，足以满足许多 PETSc 模拟的需求。

免费提供的 Intel MKL 数学库包含 BLAS/LAPACK，其性能通常优于系统自带的库，适合大多数用户。

对于不提供 BLAS/LAPACK 的系统（如 Microsoft Windows），PETSc 提供 Fortran 参考实现 `--download-fblaslapack`，以及由 f2c 生成的 C 版本 `--download-f2cblaslapack`（后者还支持 128 位实数计算）。这些库的优化程度较低，但便于用户开始使用 PETSc。

PETSc 还提供配置选项 `--download-openblas`，可用于获取 OpenBLAS。OpenBLAS 对部分运算采用了高度优化的实现，但许多其他运算仍使用参考例程。更多信息请参见 OpenBLAS 手册。配置选项 `--download-openblas` 会提供完整的 BLAS/LAPACK 实现。

BLIS 不包含 LAPACK，因此选择 `--download-blis` 时，PETSc 的配置过程会尝试查找兼容的系统 LAPACK 库。也可以同时使用 `--download-f2cblaslapack --download-blis`；这是兼具可移植性和高性能的推荐方案。若使用 `--download-blis` 而不使用 `--download-f2cblaslapack`，已安装的 BLIS 库可能**不会**被使用！此时 PETSc 会链接某个 LAPACK 实现，以及该实现自带的 BLAS。

(ch_blas_lapack_mkl_on_amd)=

## 在 AMD CPU 上使用 Intel MKL 的 BLAS/LAPACK 库

Intel MKL 可能会在运行时检测 CPU 厂商，并在非 Intel 处理器上选择优化程度较低的代码路径。一种常见的变通方法是拦截 MKL 的 CPU 检测函数（`mkl_serv_intel_cpu_true()` 或 `mkl_serv_get_cpu_true()`），强制其报告处理器为 Intel CPU。PETSc 提供了一个宏，供有此需求的用户使用。详情请参见 `PetscOverrideIntelMKLCPUVendorDetection()` 手册页。