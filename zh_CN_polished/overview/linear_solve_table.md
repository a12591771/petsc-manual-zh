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
  - 外部软件包
  - 并行
  - 复数
* - 通用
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
  - Vanka/重叠子块
  - `PCPATCH`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 消胀
  - `PCDEFLATION`
  - 全部
  - \-\-\-
  - X
  - X
* - 不完全分解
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
  - 不完全 Cholesky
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
* - 矩阵自由
  - 基础设施
  - `PCSHELL`
  - 全部
  - \-\-\-
  - X
  - X
* - 多重网格
  - 基础设施
  - `PCMG`
  - 全部
  - \-\-\-
  - X
  - X
* -
  - 几何多重网格
  -
  - 全部
  - \-\-\-
  - X
  - X
* -
  - 平滑聚合
  - `PCGAMG`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 平滑聚合（ML）
  - `PCML`
  - `MATAIJ`
  - [ML/Trilinos](https://trilinos.github.io/ml.html)
  - X
  - X
* -
  - 结构化几何多重网格
  - `PCPFMG`, `PCSYSPFMG`, `PCSMG`
  - `MATHYPRESTRUCT`
  - [hypre](https://hypre.readthedocs.io/en/latest/solvers-smg-pfmg.html)
  - X
  -
* -
  - 经典代数多重网格
  - `PCHYPRE`, `PCAMGX`
  - `MATAIJ`
  - [BoomerAMG/hypre](https://hypre.readthedocs.io/en/latest/solvers-boomeramg.html), [AmgX](https://developer.nvidia.com/amgx)
  - X
  -
* -
  - 基于归约的多重网格（AIR，非对称）
  - `PCAIR`
  - `MATAIJ`
  - [PFLARE](https://github.com/PFLAREProject/PFLARE)
  - X
  -
* -
  - 多群组多重网格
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
* - 分层矩阵
  - $\mathcal H^2$
  - `PCH2OPUS`
  - `MATHTOOL`, `MATH2OPUS`
  - [H2OPUS](https://github.com/ecrc/h2opus)
  - X
  -
* - 基于物理的分裂
  - 松弛与 Schur 补
  - `PCFIELDSPLIT`
  - `MATAIJ`, `MATBAIJ`, `MATNEST`
  - \-\-\-
  - X
  - X
* -
  - Galerkin 组合
  - `PCGALERKIN`
  - 任意
  - \-\-\-
  - X
  - X
* -
  - 加法型/乘法型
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
* - 并行变换
  - 重新分布
  - `PCREDISTRIBUTE`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - 收缩通信器
  - `PCTELESCOPE`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* -
  - MPI 分布
  - `PCMPI`
  - `MATAIJ`
  - \-\-\-
  - X
  - X
* - 近似逆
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
* - 子结构法
  - 平衡 Neumann–Neumann
  - `PCNN`
  - `MATIS`
  - \-\-\-
  - X
  - X
* -
  - 平衡域分解
  - `PCBDDC`
  - `MATIS`
  - \-\-\-
  - X
  - X
* -
  - 两层 Schwarz 线框法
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
  - 外部软件包
  - 并行
  - 复数支持
* - 直接 LU 分解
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
* - 直接 Cholesky 分解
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
* - 直接 SVD
  - 奇异值分解
  - `PCSVD`
  - 任意
  - \-\-\-
  - X
  - X
* - 直接 QR
  - QR 分解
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

* - 算法
  - 关联类型
  - 外部软件包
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
* - 柔性 GMRES
  - `KSPFGMRES`
  - \-\-\-
  - X
  - X
* - LGMRES
  - `KSPLGMRES`
  - \-\-\-
  - X
  - X
* - 消去分量的 GMRES
  - `KSPDGMRES`
  - \-\-\-
  - X
  -
* - 两阶段最小二乘残差极小化方法
  - `KSPTSIRM`
  - \-\-\-
  - X
  - X
* - 共轭梯度法
  - `KSPCG`
  - \-\-\-
  - X
  - X
* - 共轭梯度平方法
  - `KSPCGS`
  - \-\-\-
  - X
  - X
* - 最小二乘共轭梯度法
  - `KSPCGLS`
  - \-\-\-
  - X
  - X
* - 正规方程共轭梯度法
  - `KSPCGNE`
  - \-\-\-
  - X
  - X
* - 带信赖域约束的 Nash 共轭梯度法
  - `KSPNASH`
  - \-\-\-
  - X
  - X
* - 带信赖域约束的共轭梯度法
  - `KSPSTCG`
  - \-\-\-
  - X
  - X
* - 带信赖域约束的 Gould 等人共轭梯度法
  - `KSPGLTR`
  - \-\-\-
  - X
  - X
* - 带信赖域约束的 Steihaug 共轭梯度法
  - `KSPQCG`
  - \-\-\-
  - X
  - X
* - 左共轭方向法
  - `KSPLCD`
  - \-\-\-
  - X
  - X
* - 双共轭梯度法
  - `KSPBICG`
  - \-\-\-
  - X
  - X
* - 稳定双共轭梯度法
  - `KSPBCGS`
  - \-\-\-
  - X
  - X
* - 改进稳定双共轭梯度法
  - `KSPIBCGS`
  - \-\-\-
  - X
  - X
* - 无转置 QMR
  - `KSPTFQMR`
  - \-\-\-
  - X
  - X
* - Tony Chan 提出的无转置 QMR 变体
  - `KSPTCQMR`
  - \-\-\-
  - X
  - X
* - QMR BiCGStab
  - `KSPQMRCGS`
  - \-\-\-
  - X
  - X
* - 柔性共轭梯度法
  - `KSPFCG`
  - \-\-\-
  - X
  - X
* - 柔性稳定双共轭梯度法
  - `KSPFBCGS`
  - \-\-\-
  - X
  - X
* - 减少归约次数的柔性稳定双共轭梯度法
  - `KSPFBCGSR`
  - \-\-\-
  - X
  - X
* - 长度为 $\ell$ 的递推稳定双共轭梯度法
  - `KSPBCGSL`
  - \-\-\-
  - X
  - X
* - IDR(s)——诱导维数约简法
  - `KSPIDR`
  - \-\-\-
  - X
  - X
* - 多个移位系统的扩展 Krylov 子空间法
  - `KSPEKSM`
  - \-\-\-
  - X
  - X
* - 共轭残量法
  - `KSPCR`
  - \-\-\-
  - X
  - X
* - 广义共轭残量法
  - `KSPGCR`
  - \-\-\-
  - X
  - X
* - 广义共轭残量法（内归一化并采用消去式重启）
  - `KSPHPDDM`
  - [HPDDM](https://github.com/hpddm/hpddm)
  - X
  - X
* - 最小残量法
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
* - FETI-DP（约化为对偶—原始子问题）
  - `KSPFETIDP`
  - \-\-\-
  - X
  - X
* - Gropp 重叠归约流水线共轭梯度法
  - `KSPGROPPCG`
  - \-\-\-
  - X
  - X
* - 流水线共轭梯度法
  - `KSPPIPECG`
  - \-\-\-
  - X
  - X
* - 带残差替换的流水线共轭梯度法
  - `KSPPIPECGRR`
  - \-\-\-
  - X
  - X
* - 深度为 $\ell$ 的流水线共轭梯度法
  - `KSPPIPELCG`
  - \-\-\-
  - X
  - X
* - 预测并重计算流水线共轭梯度法
  - `KSPPIPEPRCG`
  - \-\-\-
  - X
  - X
* - 按迭代对执行的流水线共轭梯度法
  - `KSPPIPECG2`
  - \-\-\-
  - X
  - X
* - 流水线柔性共轭梯度法
  - `KSPPIPEFCG`
  - \-\-\-
  - X
  - X
* - 流水线稳定双共轭梯度法
  - `KSPPIPEBCGS`
  - \-\-\-
  - X
  - X
* - 流水线共轭残量法
  - `KSPPIPECR`
  - \-\-\-
  - X
  - X
* - 流水线柔性 GMRES
  - `KSPPIPEFGMRES`
  - \-\-\-
  - X
  - X
* - 流水线广义共轭残差法
  - `KSPPIPEGCR`
  - \-\-\-
  - X
  - X
* - 流水线 GMRES
  - `KSPPGMRES`
  - \-\-\-
  - X
  - X
```
