(ch_blas_lapack)=

# BLAS和LAPACK在PETSc及外部库中的使用

1. BLAS 1操作（及GPU等价物）——诸如`VecNorm()`、`VecAXPY()`和`VecScale()`的向量操作在PETSc中广泛使用。取决于
   模拟，向量的大小可能从数百个条目到数百万个。
2. BLAS 2操作——稠密矩阵与向量操作，通常稠密矩阵非常小。
3. 特征值和SVD计算，通常用于非常小的矩阵
4. 诸如MUMPS和SuperLU_DIST的外部包使用BLAS 3操作（可能还有BLAS 1和2）。该
   稠密矩阵可能具有中等大小，最多可达数千行和列。

对于大多数PETSc模拟（即不使用某些外部包），使用优化的BLAS/LAPACK例程集仅能带来适度的性能改进。对于某些外部包，使用优化的BLAS/LAPACK可以带来显著的性能改进。

## 32位或64位BLAS/LAPACK整数

BLAS/LAPACK库可能使用32位或64位整数。只要BLAS/LAPACK例程的参数设置为类型`PetscBLASInt`，PETSc的配置和编译会自动处理这一点。例程`PetscBLASIntCast`(`PetscInt`, `PetscBLASInt` \*)将`PetscInt`转换为BLAS/LAPACK大小。如果BLAS/LAPACK大小不够大，则会产生错误。对于绝大多数模拟，即使是非常大的模拟，也不需要64位BLAS/LAPACK整数，即使使用64位PETSc整数时也是如此。

配置选项`--with-64-bit-blas-indices`尝试定位并使用64位整数版本的BLAS/LAPACK库。除MKL Cluster PARDISO外，大多数外部包不支持使用64位BLAS/LAPACK整数，因此如果使用此类包，则不能使用64位BLAS/LAPACK整数。

配置选项`--with-64-bit-indices`和`--with-64-bit-blas-indices`是独立的。`--with-64-bit-indices`并不意味着BLAS/LAPACK库使用64位索引。

## 共享内存BLAS/LAPACK并行性

一些BLAS/LAPACK库可以在函数调用内利用共享内存并行性，通常使用OpenMP，或者可能使用PThreads。如果启用此功能，它是在PETSc正在使用的基于MPI的并行性之外的额外并行。因此，它可能导致硬件资源过度订阅。例如，如果系统有16个核，并且PETSc以MPI大小为16运行，那么每个核分配一个MPI进程。但是，如果BLAS/LAPACK以OpenMP运行且每个进程4个线程，这将导致64个线程竞争使用16个核，性能会很差。

如果选择同时使用MPI并行性和共享内存BLAS/LAPACK并行性，应确保它们不会过度订阅硬件资源。由于PETSc原生不使用OpenMP，这意味着计算中不使用BLAS/LAPACK的阶段将处于订阅不足状态，从而未充分利用系统。对于不使用外部包的PETSc模拟，使用并行BLAS/LAPACK通常没有好处。环境变量`OMP_NUM_THREADS`可用于设置每个MPI进程用于其共享内存并行BLAS/LAPACK的线程数。可能还需要适当地设置额外的环境变量`OMP_PROC_BIND`和`OMP_PLACES`，以便系统获得良好的BLAS/LAPACK并行性能。配置选项`--with-openmp`将触发PETSc尝试定位并使用并行BLAS/LAPACK库。

某些外部包（如MUMPS）可能受益于使用并行BLAS/LAPACK操作。有关如何在运行MUMPS时限制MPI进程数以利用并行BLAS/LAPACK的详细信息，请参见手册页`MATSOLVERMUMPS`。

(ch_blas_lapack_avail_libs)=

## 可用的BLAS/LAPACK库

大多数系统（除Microsoft Windows外）预装了BLAS/LAPACK，对于许多PETSc模拟来说令人满意。

免费提供的Intel MKL数学库提供BLAS/LAPACK，其性能通常优于系统提供的库，并且通常适合大多数用户。

对于不提供BLAS/LAPACK的系统（如Microsoft Windows），PETSc提供Fortran参考版本
`--download-fblaslapack`以及f2c生成的C版本`--download-f2cblaslapack`（它也支持128位实数计算）。
这些库优化程度较低，但有助于轻松开始使用PETSc。

PETSc还通过配置选项`--download-openblas`提供对OpenBLAS的访问。OpenBLAS使用一些高度优化的操作，但对许多其他操作回退到参考例程。有关更多信息，请参见OpenBLAS手册。配置选项`--download-openblas`提供完整的BLAS/LAPACK实现。

BLIS不捆绑LAPACK，因此如果选择`--download-blis`，PETSc的配置会尝试定位一个兼容的系统LAPACK库来使用。可以使用`--download-f2cblaslapack --download-blis`。这被推荐为可移植的高性能选项。有可能出现这种情况：如果使用`--download-blis`而没有`--download-f2cblaslapack`，已安装的BLIS库将**不会**被使用！相反，PETSc将链接某个LAPACK实现以及该实现附带的BLAS！

(ch_blas_lapack_mkl_on_amd)=

## 在 AMD CPU 上使用 Intel MKL 的 BLAS/LAPACK 库

Intel MKL 可能在运行时检测 CPU 厂商，并在非 Intel 处理器上选择优化程度较低的代码路径。一种常见的变通方法是拦截 MKL 的 CPU 检测函数（`mkl_serv_intel_cpu_true()` 或 `mkl_serv_get_cpu_true()`），并强制它们报告该处理器是 Intel CPU。PETSc 提供了一个宏来帮助有此需求的用户。详情请参阅 `PetscOverrideIntelMKLCPUVendorDetection()` 的手册页。
