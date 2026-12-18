# PETSc

PETSc（Portable, Extensible Toolkit for Scientific Computation，可移植可扩展科学计算工具包），发音为 PET-see（[/ˈpɛt-siː/](https://en.wikipedia.org/wiki/Help:IPA/English#Key)），用于可扩展（并行）求解由偏微分方程（PDE）建模的科学应用。它提供 C、Fortran 和 Python（通过 petsc4py）绑定。PETSc 还包含 TAO（Toolkit for Advanced Optimization，高级优化工具包）软件库。它们支持 MPI，并通过 CUDA、HIP、Kokkos 或 OpenCL 支持 GPU，以及 MPI-GPU 混合并行；它们还支持 NEC-SX Tsubasa 向量引擎。立即上手运行 PETSc 和 TAO 代码 {any}`handson`。

## 新闻

2026 年 PETSc 年度用户会议于 2026 年 6 月 1 日至 3 日在英国牛津举行。它与 Firedrake 会议联合举办。更多信息请访问 {any}`community/meetings/meeting`。

PETSc 社区于 2026 年 2 月 11 日举办了线上 Birds-of-a-Feather（BoF）交流会，作为 [CASS BoF Days](https://cass.community/news/2026-02-10-cass-bof-days.html) 的一部分。本次交流会未录制。议程和幻灯片可在 {any}`here<2026-feb-cass-petsc-bof>` 获取。

由于 Hong Zhang 女士退休，经 PETSc 理事会一致投票通过，Pierre Jolivet 接替 Hong Zhang 女士担任 NumFOCUS 签署人。{any}`Current list of NumFOCUS signatories<numfocus-signatories>`。

[SIAM News 文章](https://www.siam.org/publications/siam-news/articles/opencarp-personalized-computational-model-of-the-heart-examines-cardiac-rhythm/)，介绍由 PETSc 提供支持的 [OpenCarp](https://opencarp.org/) 心脏电生理模拟器。

## 图书

> **PETSc 偏微分方程：C 和 Python 数值解**，Ed Bueler 著。
>
> - [SIAM 出版社图书](https://my.siam.org/Store/Product/viewproduct/?ProductId=32850137)
> - [Google Play 电子书](https://play.google.com/store/books/details/Ed_Bueler_PETSc_for_Partial_Differential_Equations?id=tgMHEAAAQBAJ)

## 主要主题

```{toctree}
:maxdepth: 1

overview/index
install/index
tutorials/index
manual/index
manualpages/index
petsc4py/index
faq/index
community/index
developers/index
miscellaneous/index
```

<a href="./manual/manual.pdf">PETSc/TAO 用户手册（PDF）</a>

(doc_toolkits_use_petsc)=

## 使用 PETSc 的工具包/库

- [ADflow](https://github.com/mdolab/adflow) 面向空气动力学与多学科优化的开源计算流体力学求解器
- [BOUT++](https://boutproject.github.io) 曲线坐标系中的等离子体模拟
- [Chaste](https://www.cs.ox.ac.uk/chaste/) 癌症、心脏和软组织环境
- [code_aster](https://www.code-aster.org/V2/spip.php?rubrique2) 面向固体与结构力学的开源通用有限元代码
- [code_saturne](https://www.code-saturne.org) 面向流体动力学的开源通用代码
- [COOLFluiD](https://github.com/andrealani/COOLFluiD) CFD、等离子体与多物理场模拟软件包
- [DAFoam](https://dafoam.github.io) 结合 [OpenFOAM](https://openfoam.com) 的离散伴随求解器，用于空气动力学优化
- [DAMASK](https://damask-multiphysics.org) 统一多物理场晶体塑性模拟软件包
- [DEAL.II](https://www.dealii.org/) 基于 C++ 的有限元模拟软件包
- [DUNE-FEM](https://dune-project.org/sphinx/content/sphinx/dune-fem/) 基于 Python 和 C++ 的有限元模拟软件包
- [Feel++](https://docs.feelpp.org) 用于可扩展的基于 Galerkin 的有限元与降阶仿真的 C++ 框架，提供单物理场和多物理场工具箱
- [FEniCS](https://fenicsproject.org/) 基于 Python 的有限元仿真软件包
- [Firedrake](https://www.firedrakeproject.org/) 基于 Python 的有限元仿真软件包
- [Fluidity](https://fluidityproject.github.io/) 有限元/有限体积流体代码
- [FreeFEM](https://freefem.org/) 带有嵌入式领域特定语言的有限元和边界元 PDE 求解器
- [GetDP](https://www.getdp.info/) 用于处理离散问题的通用环境
- [Gridap](https://gridap.github.io/Gridap.jl/stable/) 通过 [GridapPETSc](https://github.com/gridap/GridapPETSc.jl) 插件实现的基于 Julia 的有限元仿真软件包
- [hIPPYlib](https://hippylib.github.io) 基于 [FEniCS](https://fenicsproject.org/) 的工具包，用于求解由 PDE 支配的确定性和贝叶斯反问题
- [libMesh](https://libmesh.github.io) 自适应有限元库
- [MFEM](https://mfem.org/) 轻量级、可扩展的有限元方法 C++ 库
- [MLSVM](https://github.com/esadr/mlsvm)，使用 PETSc 的多级支持向量机。
- [MoFEM](http://mofem.eng.gla.ac.uk/mofem/html)，开源并行有限元库
- [MOOSE - Multiphysics Object-Oriented Simulation Environment](https://mooseframework.inl.gov/) 有限元框架，构建于 [libMesh](https://libmesh.github.io) 之上。
- [OOFEM](http://www.oofem.org) 面向对象的有限元库
- [OpenCarp](https://opencarp.org/) 心脏电生理仿真器
- [OpenFOAM](https://develop.openfoam.com/modules/external-solver) 可作为 OpenFOAM 线性求解器的扩展使用
- [OpenFPM](https://openfpm.mpi-cbg.de/) 用于粒子和网格仿真的框架
- [OpenFVM](http://openfvm.sourceforge.net/) 基于有限体积法的 CFD 求解器
- [PermonSVM](http://permon.vsb.cz/permonsvm.htm) 支持向量机与 [PermonQP](http://permon.vsb.cz/permonqp.htm) 二次规划
- [PetIGA](https://github.com/dalcinl/PetIGA) 高性能等几何分析框架
- [PFLOTRAN](https://pflotran.org/) 开源且先进的代码，用于地下流动、反应输运、地质力学和电阻率层析成像的大规模并行仿真
- [PHAML](https://math.nist.gov/phaml/) 并行分层自适应多级项目
- [preCICE](https://www.precice.org) - 用于分区多物理场仿真的完全并行耦合库
- [PyClaw](https://www.clawpack.org/pyclaw/) 大规模并行、高阶精度双曲型 PDE 求解器
- [SLEPc](https://slepc.upv.es/) 可扩展特征值问题库
- [tmm4py](https://github.com/samarkhatiwala/tmm) 用于模拟海洋生物地球化学过程的传输矩阵法
- [Underworld3](https://www.underworldcode.org/underworld3-come-and-get-it/) 面向地球动力学的 Python 数学自描述建模

(doc_index_citing_petsc)=

## 引用 PETSc

运行 PETSc 程序时，可使用 `-citations` 选项打印该程序所用软件和算法的相应引用信息。

PETSc 的一般引用请使用以下内容：

```{literalinclude} /petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: petsc-web-page
```

```{literalinclude} /petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: petsc-user-ref
```

```{literalinclude} /petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: petsc-efficient
```

使用 petsc4py 时请引用

```{literalinclude} /petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: dalcinpazklercosimo2011
```

在 GPU 上使用 PETSc 时请引用

```{literalinclude} /petsc.bib
:append: '}'
:end-at: author
:language: none
:start-at: mills2021
```

对于 `PetscSF`（即 PETSc 中的并行通信），请引用

```{literalinclude} /petsc.bib
:append: '}'
:end-at: pages
:language: none
:start-at: petscsf2022
```

如果您使用 PETSc 的 `TS` 组件，请引用以下内容：

```{literalinclude} petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: abhyankaretal2018
```

如果您使用 `TS` 伴随求解器，请引用

```{literalinclude} /petsc.bib
:append: '}'
:end-at: year
:language: none
:start-at: zhang2022tsadjoint
```

