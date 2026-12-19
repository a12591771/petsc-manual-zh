(acknowledgements)=

# 致谢

感谢所有 PETSc/Tao/petsc4py 用户提出的宝贵建议、报告程序错误并给予支持。

近期为 PETSc 做出贡献的人员可在[代码仓库](https://gitlab.com/petsc/petsc)中查看。贡献历史也可通过 [github.com/petsc/petsc/graphs/contributors](https://github.com/petsc/petsc/graphs/contributors)查看。

未记录在代码仓库中的早期 PETSc 贡献者包括：

- Asbjorn Hoiland Aarrestad，显式 Runge-Kutta 实现，`TSRK`。
- Guillaume Anciaux 和 Jose E. Roman，面向分区软件包 PTScotch、Chaco 和 Party 的接口。
- Allison Baker，`KSPFGMRES` 和 `KSPLGMRES`。
- Chad Carroll，Win32 图形。
- Ethan Coon，`PetscBag` 以及许多错误修复。
- Cameron Cooper，`VecScatter` 例程的部分内容。
- Patrick Farrell 和 Florian Wechsung，`PCPATCH` 与 `SNESPATCH`。
- Paulo Goldfeld，平衡 Neumann-Neumann 预条件器 `PCNN` 的早期版本。
- Matt Hille。
- Joel Malard，`KSPBCGS`。
- Paul Mullowney，对原始 CUDA GPU 接口部分内容的增强。
- Dave May，`KSPGCR`。
- Peter Mell，`DMDA` 例程的部分内容。
- Richard Mills，用于 Cray X1 的 `MATAIJPERM` 矩阵格式；通用 F90 数组接口；对 `KSPIBCGS` 的增强；`MATAIJMKL` 矩阵子类。
- Victor Minden，原始 CUDA GPU 接口。
- Todd Munson，`MATSOLVERLUSOL` 以及 `KSPNASH`、`KSPSTCG` 和 `KSPGLTR`。
- Robert Scheichl，原始 `KSPMINRES` 实现。
- Karen Toonen，设计并实现了原始 PETSc 网页的大部分内容。
- Desire Nuentsa Wakam，`KSPDGMRES`。
- Liyang Xu，PVODE（现为 Sundials/CVODE）的接口 `TSSUNDIALS`。

高级优化工具包（Tao）的开发者特别感谢 Jorge Moré 对 Tao 早期版本的领导、远见与付出。Tao 也受益于众多研究人员的工作，他们提供了求解器、测试问题和接口。我们特别感谢：Adam Denchfield、Elizabeth Dolan、Evan Gawlik、Michael Gertz、Xiang Huang、Lisa Grignon、Manojkumar Krishnan、Gabriel Lopez-Calva、Jarek Nieplocha、Boyana Norris、Hansol Suh、Stefan Wild、Limin Zhang 和 Yurii Zinchenko。

PETSc 源代码包含从以下公有领域软件包中修改而来的例程：

- LINPACK——稠密矩阵分解与求解例程。使用 `f2c` 转换为 C，并针对小规模矩阵和块矩阵数据结构进行了手工优化；
- MINPACK——用于有限差分雅可比矩阵计算的顺序矩阵着色例程。使用 `f2c` 转换为 C；
- SPARSPAK——矩阵重排序例程。使用 `f2c` 转换为 C；
- libtfs——Henry Tufo 和 Paul Fischer 开发的高效并行直接求解器，用于直接求解粗网格问题（即每个处理器上的自由度很少的线性系统）。

PETSc 提供了许多外部软件包的接口，包括：

- BLAS 和 LAPACK——数值线性代数库；
- Chaco——图划分软件包；
  <http://www.cs.sandia.gov/CRF/chac.html>
- Elemental——Jack Poulson 开发的并行稠密矩阵求解器软件包；
  <http://libelemental.org/>
- HDF5——用于存储和管理数据的数据模型、库和文件格式；
  <https://support.hdfgroup.org/HDF5/>
- hypre——LLNL 的预条件器库；
  <https://computation.llnl.gov/projects/hypre-scalable-linear-solvers-multigrid-methods>
- LUSOL——稀疏 LU 分解代码，是 MINOS 的一部分，由斯坦福大学系统优化实验室的 Michael Saunders 开发；
  <http://www.sbsi-sol-optimize.com/>
- MATLAB
- METIS/ParMETIS——并行图划分器；
  <https://www-users.cs.umn.edu/~karypis/metis/>
- MUMPS——多前沿大规模并行稀疏直接求解器，由 Patrick Amestoy、Iain Duff、Jacko Koster 和 Jean-Yves L’Excellent 开发；
  <https://mumps-solver.org/>
- Party——图划分软件包；
- PaStiX——并行稀疏 LU 和 Cholesky 求解器；
  <http://pastix.gforge.inria.fr/>
- PTScotch——图划分软件包；
  <http://www.labri.fr/Perso/~pelegrin/scotch/>
- SPAI——用于并行稀疏近似逆预条件；
  <https://cccs.unibas.ch/lehre/software-packages/>
- SuiteSparse——串行稀疏求解器，由 Timothy A. Davis 开发；
  <http://faculty.cse.tamu.edu/davis/suitesparse.html>
- SUNDIALS/CVODE——并行 ODE 积分器（此处使用的版本现已过时）；
  <https://computation.llnl.gov/projects/sundials>
- SuperLU 和 SuperLU_Dist——高效稀疏 LU 求解器，由 Jim Demmel、Xiaoye S. Li 和 John Gilbert 开发；
  <https://crd-legacy.lbl.gov/~xiaoye/SuperLU>
- STRUMPACK——STRUctured Matrix Package（结构化矩阵软件包）；
  <https://portal.nersc.gov/project/sparse/strumpack/>
- Triangle 和 Tetgen——网格生成软件包；
  <https://www.cs.cmu.edu/~quake/triangle.html>
  <http://wias-berlin.de/software/tetgen/>
- Trilinos/ML——Sandia 的主要多重网格预条件软件包；
  <https://trilinos.github.io/>
- Zoltan——Sandia National Laboratory 开发的图划分器；
  <http://www.cs.sandia.gov/zoltan/>

以上软件包均为可选项，使用 PETSc 无需安装。

PETSc 软件的开发与维护使用以下工具：

- [Git](https://git-scm.com/) 版本控制系统

PETSc 文档使用以下工具生成：

- <https://www.sphinx-doc.org>
- [由 Bill Gropp 开发的 Sowing 文本处理工具](http://wgropp.cs.illinois.edu/projects/software/sowing/)
- c2html

