# PETSc 概览

参见 {any}`handson`，立即上手并运行 PETSc 代码。

PETSc/TAO 是用于编写、分析和优化大规模数值模拟的工具。

```{image} /images/manual/library_structure.svg
:align: center
:alt: PETSc Structure Diagram
```

## 代数对象

- {any}`Vectors <ch_vectors>` - 用于存放模拟解、线性系统右端项等的容器（`Vec`）。

- {any}`Matrices <ch_matrices>` - 包含定义线性系统的雅可比矩阵和算子（`Mat`）。

  - {any}`Multiple sparse and dense matrix storage formats<doc_matrix>`，
  - {any}`Limited memory variable metric representations<sec_matlmvm>`，
  - {any}`block<sec_block_matrices>` 和 {any}`nested<sec_matnest>` 表示形式，
  - {any}`Easy, efficient matrix assembly and interface <sec_matcreate>`。

- 索引——用于访问向量和矩阵的各个部分，例如 {1,2,4} 或 1:10（`IS`）。

## 求解器

- {any}`Linear solvers<ch_ksp>`，基于预条件器（`PC`）和Krylov子空间方法（`KSP`）。

- {any}`Nonlinear solvers <ch_snes>`（`SNES`）。

- {any}`Time integrators <ch_ts>`，（ODE/PDE），显式、隐式、IMEX，（`TS`）

  - 局部和全局误差估计器
  - {any}`section_sa`。

- 带等式和不等式约束的 {any}`Optimization <ch_tao>`，一阶和二阶（Newton）方法（`Tao`）。

- 用于回归和分类问题的 {any}`PetscRegressor <ch_regressor>`（`PetscRegressor`）。

- 软件包 [SLEPc](https://slepc.upv.es) 中的特征值/特征向量及相关算法。

- 用于数据同化问题的 {any}`PETSc data assimilation <ch_da>`（`PetscDA`）。目前支持基于集合的方法。

## 模型/离散化与求解器的接口

- 简单结构网格，`DMDA`。
- 交错网格，{any}`ch_stag`，`DMSTAG`。
- 非结构网格，{any}`ch_unstructured`，`DMPLEX`。
- 网络/图，例如电网、河网、神经系统，{any}`ch_network`，`DMNETWORK`。
- 四叉树或八叉树网格，`DMFOREST`。
- 粒子，`DMSWARM`。

:::{seealso}
完整功能列表请参见：

- {ref}`Vector table <doc_vector>`
- {ref}`Matrix table <doc_matrix>`
- {ref}`Linear solvers table <doc_linsolve>`
- {ref}`Nonlinear solvers table <doc_nonlinsolve>`
- {ref}`ODE integrators table <integrator_table>`
- {ref}`Optimizers table <doc_taosolve>`
- {ref}`Model/discretization interfaces to solvers table <dm_table>`
:::

## 仿真/求解器的实用工具

运行时

- 通过 {any}`runtime options <sec_options>` 控制仿真
- 通过 {any}`viewers <sec_viewers>` 可视化解算器与模拟，
- 解进展的 {any}`monitoring <sec_kspmonitor>`，
- 性能的 {any}`profiling <ch_profiling>`，
- 稳健的 {any}`error handling <sec_errors>`。

