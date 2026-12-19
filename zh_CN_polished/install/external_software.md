(doc_externalsoftware)=

# 支持的外部软件

PETSc 可与许多可选外部软件包进行接口集成。有关这些软件的下载和安装方法，参见 {ref}`installing packages <doc_config_externalpack>`；有关各软件适用场景的更多信息，参见 {doc}`linear solver table </overview/linear_solve_table>`。

## 部分外部软件列表

- [AMD](https://github.com/DrTimothyAldenDavis/SuiteSparse/tree/dev/AMD) 近似最小度排序。
- [BLAS/LAPACK](https://www.netlib.org/lapack/lug/node11.html) 用于优化线性代数内核（始终可用）。
- [CUDA](https://developer.nvidia.com/cuda-toolkit) NVIDIA 创建的并行计算平台及应用程序编程接口模型。
- [Chaco](https://bitbucket.org/petsc/pkg-chaco) 图划分软件包，由桑迪亚国家实验室的 Bruce Hendrickson 和 Robert Leland 开发，现由 PETSc 维护。
- [ESSL](https://www.ibm.com/support/knowledgecenter/en/SSFHY8/essl_welcome.html) IBM 数学库，可快速执行稀疏直接 LU 分解。
- [FFTW](https://www.fftw.org/) “西方最快的傅里叶变换”（Fastest Fourier Transform in the West），由 MIT 的 Matteo Frigo 和 Steven G. Johnson 开发。
- [Git](https://git-scm.com/) 分布式版本控制系统。
- [HDF5](https://www.hdfgroup.org/solutions/hdf5/) 用于存储和管理数据的数据模型、库和文件格式。
- [Hypre](https://computing.llnl.gov/projects/hypre-scalable-linear-solvers-multigrid-methods) LLNL 的预条件器库。
- [Kokkos](https://github.com/kokkos/kokkos) C++ 编程模型，用于编写可在各类主流 HPC 平台上高效运行的应用程序。
- [LUSOL](https://web.stanford.edu/group/SOL/software/lusol/) MINOS 中用于稀疏 LU 分解和求解的部分，由斯坦福大学系统优化实验室的 Michael Saunders 开发。
- [Mathematica](https://www.wolfram.com/) Wolfram Research 开发的通用多范式计算语言。
- [MATLAB](https://www.mathworks.com/) MathWorks 开发的专有多范式编程语言和数值计算环境。
- [MUMPS](https://mumps-solver.org/) 大规模并行多前沿稀疏直接求解器。
- [MeTis](https://github.com/KarypisLab/METIS) 和 [ParMeTiS](https://github.com/KarypisLab/PARMETIS) 串行和并行图划分器。
- [Party](https://www.researchgate.net/publication/2736581_PARTY_-_A_software_library_for_graph_partitioning) 图划分软件包。
- [PaStiX](https://solverstack.gitlabpages.inria.fr/pastix/) 并行 LU 和 Cholesky 求解器软件包。
- [PFLARE](https://github.com/PFLAREProject/PFLARE) 基于归约的代数多重网格（AIR）方法，以及用于非对称系统的近似逆预条件器（`PCAIR`、`PCPFLAREINV`）。
- [PTScotch](https://www.labri.fr/perso/pelegrin/scotch/) 图划分软件包。
- [SPAI](https://link.springer.com/referenceworkentry/10.1007%2F978-0-387-09766-4_144) 并行稀疏近似逆预条件器。
- [SPRNG](https://www.cs.fsu.edu/~sprng/) 可扩展并行随机数生成器库。
- [SUNDIALS/CVODE](https://computing.llnl.gov/projects/sundials) LLNL 的非线性与微分/代数方程求解器套件。
- [SuperLU](https://github.com/xiaoyeli/superlu) 和 [SuperLU_DIST](https://github.com/xiaoyeli/superlu_dist) 稳健高效的串行与并行稀疏直接求解器。
- [Trilinos/ML](https://trilinos.github.io/) 多级预条件软件包。
- [SuiteSparse，包括 KLU、UMFPACK 和 CHOLMOD](https://github.com/DrTimothyAldenDavis/SuiteSparse) 由 Timothy A. Davis 开发的稀疏直接求解器。
- [ViennaCL](https://github.com/viennacl/viennacl-dev) 一个已停止维护的线性代数库，使用 OpenMP、CUDA 和 OpenCL 提供矩阵与向量运算。

## 其他软件

PETSc 包含对以下软件中例程的修改：

- LINPACK（矩阵分解与求解；使用 f2c 转换为 C，然后针对小矩阵进行了手工优化）
- MINPACK（用于有限差分雅可比矩阵求值的串行矩阵着色例程；使用 f2c 转换为 C）
- SPARSPAK（矩阵重排序例程，使用 f2c 转换为 C；这是 SPARSPAK 的公共领域版本）
- libtfs（由 Henry Tufo 和 Paul Fischer 创建并编写的可扩展并行直接求解器）。

PETSc 的插桩：

- 可以使用 [TAU](https://www.cs.uoregon.edu/research/tau/home.php) 软件包对 PETSc 进行插桩（请参阅 {ref}`installation <doc_config_tau>` 说明）。

PETSc 文档使用以下工具生成：

- [Sowing](https://bitbucket.org/petsc/pkg-sowing)
- [c2html](https://sources.debian.org/copyright/license/c2html/)
- [Python](https://www.python.org/)
- [Sphinx](https://www.sphinx-doc.org/en/master/)

