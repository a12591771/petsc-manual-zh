(doc_linsolve)=

# PETSc 中可用的稀疏线性求解器概述

## 预条件器

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - 算法
  - 关联类型
  - 矩阵类型
  - 外部包
  - 并行
  - 复数
* - Generic
  - Jacobi
  - `PCJACOBI`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`, `MATDENSE`
  - \-\-\-
  - X
  - X
* -
  - 点块 Jacobi
  - `PCPBJACOBI`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`, `MATKAIJ`, `MATMPISELL`, `MATIS`
  - \-\-\-
  - X
  - X
* -
  - 可变点块 Jacobi
  - `PCVPBJACOBI`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`
  - \-\-\-
  - X
  - X
* -
  - 块 Jacobi
  - `PCBJACOBI`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`
  - \-\-\-
  - X
  - X
* -
  - SOR
  - `PCSOR`
  - `MATAIJ`, `MATSEQDENSE`, `MATSEQSBAIJ`
  - \-\-\-
  - X
  - X
* -
  - 点块 SOR
  -
  - `MATSEQBAIJ`（仅适用于 `bs` = 2,3,4,5）
  - \-\-\-
  - X
  - X
* -
  - Kaczmarz
  - `PCKACZMARZ`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 加性 Schwarz
  - `PCASM`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`
  - \-\-\-
  - X
  - X
* -
  - Vanka/重叠块
  - `PCPATCH`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 收缩
  - `PCDEFLATION`
  - 全部
  - \-\-\-
  - X
  - X
* - Incomplete
  - ILU
  - `PCILU`
  - `MATSEQAIJ`, `MATSEQBAIJ`
  - \-\-\-
  -
  - X
* -
  - 带丢弃容差的 ILU
  - `PCILU`
  - `MATSEQAIJ`
  - <a href="../../manualpages/Mat/MATSOLVERSUPERLU.html">SuperLU 串行 ILU 求解器</a>
  -
  - X
* -
  -
  - `PCILU`
  - `MATAIJ`
  - Euclid/hypre（`PCHYPRE`）
  - X
  -
* -
  - ICholesky
  - `PCICC`
  - `MATSEQAIJ`, `MATSEQBAIJ`, `MATSEQSBAIJ`
  - \-\-\-
  -
  - X
* -
  - 代数递归多级
  - `PCPARMS`
  - `MATSEQAIJ`
  - [pARMS](https://www-users.cse.umn.edu/~saad/software/pARMS/)
  -
  - X
* - Matrix Free
  - 基础设施
  - `PCSHELL`
  - 全部
  - \-\-\-
  - X
  - X
* - Multigrid
  - 基础设施
  - `PCMG`
  - 全部
  - \-\-\-
  - X
  - X
* -
  - 几何
  -
  - 全部
  - \-\-\-
  - X
  - X
* -
  - 平滑聚集
  - `PCGAMG`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 平滑聚集（ML）
  - `PCML`
  - `MATAIJ`
  - [ML/Trilinos](https://trilinos.github.io/ml.html)
  - X
  - X
* -
  - 结构化几何
  - `PCPFMG`, `PCSYSPFMG`, `PCSMG`
  - `MATHYPRESTRUCT`
  - [hypre](https://hypre.readthedocs.io/en/latest/solvers-smg-pfmg.html)
  - X
  -
* -
  - 经典代数
  - `PCHYPRE`, `PCAMGX`
  - `MATAIJ`
  - [BoomerAMG/hypre](https://hypre.readthedocs.io/en/latest/solvers-boomeramg.html), [AmgX](https://developer.nvidia.com/amgx)
  - X
  -
* -
  - 基于归约的（AIR，非对称）
  - `PCAIR`
  - `MATAIJ`
  - [PFLARE](https://github.com/PFLAREProject/PFLARE)
  - X
  -
* -
  - 多组 MG
  - `PCHMG`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 区域分解
  - `PCHPDDM`
  - `MATAIJ`, `MATBAIJ`, `MATSBAIJ`, `MATIS`
  - [HPDDM](https://github.com/hpddm/hpddm)
  - X
  - X
* - Hierarchical matrices
  - $\mathcal H^2$
  - `PCH2OPUS`
  - `MATHTOOL`, `MATH2OPUS`
  - [H2OPUS](https://github.com/ecrc/h2opus)
  - X
  -
* - Physics-based Splitting
  - 松弛与 Schur 补
  - `PCFIELDSPLIT`
  - `MATAIJ`, `MATBAIJ`, `MATNEST`
  - \-\-\-
  - X
  - X
* -
  - Galerkin 复合
  - `PCGALERKIN`
  - 任意
  - \-\-\-
  - X
  - X
* -
  - Additive/multiplicative
  - `PCCOMPOSITE`
  - 任意
  - \-\-\-
  - X
  - X
* -
  - 最小二乘交换子
  - `PCLSC`
  - `MATSCHURCOMPLEMENT`
  - \-\-\-
  - X
  - X
* - Parallel transformation
  - 重分布
  - `PCREDISTRIBUTE`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 伸缩通信器
  - `PCTELESCOPE`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 为 MPI 分布
  - `PCMPI`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* - Approximate Inverse
  - AIV
  - `PCHYPRE`, `PCSPAI`
  - `MATAIJ`
  - [Parasails/hypre](https://hypre.readthedocs.io/en/latest/solvers-parasails.html), [SPAI](https://epubs.siam.org/doi/abs/10.1137/S1064827595294691?journalCode=sjoce3)
  - X
  -
* -
  - 近似逆（多项式或稀疏方法）
  - `PCPFLAREINV`
  - `MATAIJ`
  - [PFLARE](https://github.com/PFLAREProject/PFLARE)
  - X
  -
* - Substructuring
  - 平衡 Neumann-Neumann
  - `PCNN`
  - `MATIS`
  - \-\-\-
  - X
  - X
* -
  - 平衡区域分解
  - `PCBDDC`
  - `MATIS`
  - \-\-\-
  - X
  - X
* -
  - 两层 Schwarz 线框
  - `PCEXOTIC`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
```

______________________________________________________________________

## 直接求解器

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - 算法
  - 关联类型
  - 矩阵类型
  - 外部包
  - 并行
  - 复数
* - Direct LU
  - LU
  - `PCLU`
  - `MATSEQAIJ`, `MATSEQBAIJ`
  - \-\-\-
  -
  - X
* -
  -
  -
  - `MATSEQAIJ`
  - [MATLAB](https://www.mathworks.com/products/matlab.html)
  -
  - X
* -
  -
  -
  - `MATAIJ`
  - [PaStiX](http://pastix.gforge.inria.fr/files/README-txt.html)
  - X
  - X
* -
  -
  -
  - `MATAIJ`
  - [SuperLU](https://portal.nersc.gov/project/sparse/superlu/)
  - X
  - X
* -
  -
  -
  - `MATAIJ`, `MATBAIJ`, `MATSEQSELL`, `MATDENSE`, `MATNEST`
  - [MUMPS](https://mumps-solver.org/)
  - X
  - X
* -
  -
  -
  - `MATSEQAIJ`
  - [ESSL](https://www.ibm.com/support/knowledgecenter/en/SSFHY8/essl_welcome.html)
  -
  -
* -
  -
  -
  - `MATSEQAIJ`
  - [UMFPACK (SuiteSparse)](https://people.engr.tamu.edu/davis/suitesparse.html)
  -
  - X
* -
  -
  -
  - `MATSEQAIJ`
  - [KLU (SuiteSparse)](https://people.engr.tamu.edu/davis/suitesparse.html)
  -
  - X
* -
  -
  -
  - `MATSEQAIJ`
  - [LUSOL](https://web.stanford.edu/group/SOL/software/lusol/)
  -
  -
* -
  -
  -
  - `MATSEQAIJ`, `MATSEQBAIJ`
  - [MKL PARDISO](https://software.intel.com/content/www/us/en/develop/documentation/onemkl-developer-reference-c/top.html)
  -
  - X
* -
  -
  -
  - `MATMPIAIJ`, `MATMPIBAIJ`
  - [MKL Cluster PARDISO](https://software.intel.com/content/www/us/en/develop/documentation/onemkl-developer-reference-c/top.html)
  - X
  - X
* -
  -
  -
  - `MATDENSE`
  - [Elemental](https://github.com/elemental/Elemental)
  - X
  - X
* - Direct Cholesky
  - Cholesky
  - `PCCHOLESKY`
  - `MATSEQAIJ`, `MATSEQSBAIJ`
  - \-\-\-
  -
  - X
* -
  -
  -
  - `MATSBAIJ`
  - [PaStiX](http://pastix.gforge.inria.fr/files/README-txt.html)
  - X
  - X
* -
  -
  -
  - `MATAIJ`, `MATSBAIJ`, `MATDENSE`, `MATNEST`
  - [MUMPS](https://mumps-solver.org/)
  - X
  - X
* -
  -
  -
  - `MATSEQAIJ`, `MATSEQSBAIJ`
  - [CHOLMOD (SuiteSparse)](https://people.engr.tamu.edu/davis/suitesparse.html)
  -
  - X
* -
  -
  -
  - `MATDENSE`
  - [Elemental](https://github.com/elemental/Elemental)
  - X
  - X
* -
  -
  -
  - `MATSEQSBAIJ`
  - [MKL PARDISO](https://software.intel.com/content/www/us/en/develop/documentation/onemkl-developer-reference-c/top.html)
  -
  -
* -
  -
  -
  - `MATMPIAIJ`, `MATMPIBAIJ`
  - [MKL CPardiso](https://software.intel.com/content/www/us/en/develop/documentation/onemkl-developer-reference-c/top.html)
  - X
  -
* - Direct SVD
  - 奇异值分解
  - `PCSVD`
  - 任意
  - \-\-\-
  - X
  - X
* - Direct QR
  - QR
  - `PCQR`
  - `MATSEQAIJ`
  - [SuiteSparse QR](https://people.engr.tamu.edu/davis/suitesparse.html)
  -
  -
* -
  - XXt 和 XYt
  -
  - `MATAIJ`
  - \-\-\-
  - X
  -
```

______________________________________________________________________

## Krylov 方法

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 外部包
  - 并行
  - 复数
* - Richardson
  - `KSPRICHARDSON`
  - \-\-\-
  - X
  - X
* - Chebyshev
  - `KSPCHEBYSHEV`
  - \-\-\-
  - X
  - X
* - GMRES
  - `KSPGMRES`
  - \-\-\-
  - X
  - X
* - Flexible GMRES
  - `KSPFGMRES`
  - \-\-\-
  - X
  - X
* - LGMRES
  - `KSPLGMRES`
  - \-\-\-
  - X
  - X
* - Deflated GMRES
  - `KSPDGMRES`
  - \-\-\-
  - X
  -
* - Two-stage with least squares residual minimization
  - `KSPTSIRM`
  - \-\-\-
  - X
  - X
* - Conjugate Gradient
  - `KSPCG`
  - \-\-\-
  - X
  - X
* - Conjugate Gradient Squared
  - `KSPCGS`
  - \-\-\-
  - X
  - X
* - Conjugate Gradient for Least Squares
  - `KSPCGLS`
  - \-\-\-
  - X
  - X
* - Conjugate Gradient on Normal Equations
  - `KSPCGNE`
  - \-\-\-
  - X
  - X
* - Nash Conjugate Gradient with trust region constraint
  - `KSPNASH`
  - \-\-\-
  - X
  - X
* - Conjugate Gradient with trust region constraint
  - `KSPSTCG`
  - \-\-\-
  - X
  - X
* - Gould et al Conjugate Gradient with trust region constraint
  - `KSPGLTR`
  - \-\-\-
  - X
  - X
* - Steihaug Conjugate Gradient with trust region constraint
  - `KSPQCG`
  - \-\-\-
  - X
  - X
* - Left Conjugate Direction
  - `KSPLCD`
  - \-\-\-
  - X
  - X
* - Bi-Conjugate Gradient
  - `KSPBICG`
  - \-\-\-
  - X
  - X
* - Stabilized Bi-Conjugate Gradient
  - `KSPBCGS`
  - \-\-\-
  - X
  - X
* - Improved Stabilized Bi-Conjugate Gradient
  - `KSPIBCGS`
  - \-\-\-
  - X
  - X
* - Transpose-free QMR
  - `KSPTFQMR`
  - \-\-\-
  - X
  - X
* - Transpose-free variant of QMR developed by Tony Chan
  - `KSPTCQMR`
  - \-\-\-
  - X
  - X
* - QMR BiCGStab
  - `KSPQMRCGS`
  - \-\-\-
  - X
  - X
* - Flexible Conjugate Gradients
  - `KSPFCG`
  - \-\-\-
  - X
  - X
* - Flexible stabilized Bi-Conjugate Gradients
  - `KSPFBCGS`
  - \-\-\-
  - X
  - X
* - Flexible stabilized Bi-Conjugate Gradients with fewer reductions
  - `KSPFBCGSR`
  - \-\-\-
  - X
  - X
* - Stabilized Bi-Conjugate Gradients with length $\ell$ recurrence
  - `KSPBCGSL`
  - \-\-\-
  - X
  - X
* - IDR(s) - Induced Dimension Reduction
  - `KSPIDR`
  - \-\-\-
  - X
  - X
* - Extended Krylov Subspace Method for multiple shifted systems
  - `KSPEKSM`
  - \-\-\-
  - X
  - X
* - Conjugate Residual
  - `KSPCR`
  - \-\-\-
  - X
  - X
* - Generalized Conjugate Residual
  - `KSPGCR`
  - \-\-\-
  - X
  - X
* - Generalized Conjugate Residual (with inner normalization and deflated restarts)
  - `KSPHPDDM`
  - [HPDDM](https://github.com/hpddm/hpddm)
  - X
  - X
* - Minimum Residual
  - `KSPMINRES`
  - \-\-\-
  - X
  - X
* - LSQR
  - `KSPLSQR`
  - \-\-\-
  - X
  - X
* - SYMMLQ
  - `KSPSYMMLQ`
  - \-\-\-
  - X
  - X
* - FETI-DP (reduction to dual-primal sub-problem)
  - `KSPFETIDP`
  - \-\-\-
  - X
  - X
* - Gropp's overlapped reduction pipelined Conjugate Gradient
  - `KSPGROPPCG`
  - \-\-\-
  - X
  - X
* - Pipelined Conjugate Gradient
  - `KSPPIPECG`
  - \-\-\-
  - X
  - X
* - Pipelined Conjugate Gradient with residual replacement
  - `KSPPIPECGRR`
  - \-\-\-
  - X
  - X
* - Pipelined depth $\ell$ Conjugate Gradient
  - `KSPPIPELCG`
  - \-\-\-
  - X
  - X
* - Pipelined predict-and-recompute Conjugate Gradient
  - `KSPPIPEPRCG`
  - \-\-\-
  - X
  - X
* - Pipelined Conjugate Gradient over iteration pairs
  - `KSPPIPECG2`
  - \-\-\-
  - X
  - X
* - Pipelined flexible Conjugate Gradient
  - `KSPPIPEFCG`
  - \-\-\-
  - X
  - X
* - Pipelined stabilized Bi-Conjugate Gradients
  - `KSPPIPEBCGS`
  - \-\-\-
  - X
  - X
* - Pipelined Conjugate Residual
  - `KSPPIPECR`
  - \-\-\-
  - X
  - X
* - Pipelined flexible GMRES
  - `KSPPIPEFGMRES`
  - \-\-\-
  - X
  - X
* - Pipelined Generalized Conjugate Residual
  - `KSPPIPEGCR`
  - \-\-\-
  - X
  - X
* - Pipelined GMRES
  - `KSPPGMRES`
  - \-\-\-
  - X
  - X
```
