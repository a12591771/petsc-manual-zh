# PETSc 简介

参见 {any}`handson`，快速上手并运行 PETSc 代码。

PETSc/TAO 是用于编写、分析和优化大规模数值模拟的工具集。

```{image} /images/manual/library_structure.svg
:align: center
:alt: PETSc 结构示意图
```

## 代数对象

- {any}`向量 <ch_vectors>`（`Vec`）：存放模拟解、线性系统右端项等数据的容器。

- {any}`矩阵 <ch_matrices>`（`Mat`）：存放定义线性系统的雅可比矩阵和算子。

  - {any}`多种稀疏和稠密矩阵存储格式<doc_matrix>`；
  - {any}`有限内存变度量表示<sec_matlmvm>`；
  - {any}`分块<sec_block_matrices>`和{any}`嵌套<sec_matnest>`表示形式；
  - {any}`简便高效的矩阵组装接口 <sec_matcreate>`。

- 索引（`IS`）：用于访问向量或矩阵的部分元素，例如 {1,2,4} 或 1:10。

## 求解器

- {any}`线性求解器<ch_ksp>`（`KSP`）：基于预条件器（`PC`）和 Krylov 子空间方法。

- {any}`非线性求解器 <ch_snes>`（`SNES`）。

- {any}`时间积分器 <ch_ts>`（`TS`）：用于常微分方程（ODE）和偏微分方程（PDE），支持显式、隐式和 IMEX 方法。

  - 局部和全局误差估计器
  - {any}`section_sa`。

- {any}`Optimization <ch_tao>`（`Tao`）：支持等式和不等式约束，以及一阶和二阶（Newton）方法。

- {any}`PetscRegressor <ch_regressor>`（`PetscRegressor`）：用于回归和分类问题。

- 特征值、特征向量及相关算法由软件包 [SLEPc](https://slepc.upv.es) 提供。

- {any}`PETSc data assimilation <ch_da>`（`PetscDA`）：用于数据同化问题，目前支持基于集合的方法。

## 模型/离散化与求解器的接口

- 简单结构网格：`DMDA`。
- 交错网格：{any}`ch_stag`，`DMSTAG`。
- 非结构网格：{any}`ch_unstructured`，`DMPLEX`。
- 网络/图，例如电网、河网和神经系统：{any}`ch_network`，`DMNETWORK`。
- 四叉树或八叉树网格：`DMFOREST`。
- 粒子：`DMSWARM`。

:::{seealso}
完整功能列表请参见：

- {ref}`向量一览表 <doc_vector>`
- {ref}`矩阵一览表 <doc_matrix>`
- {ref}`线性求解器一览表 <doc_linsolve>`
- {ref}`非线性求解器一览表 <doc_nonlinsolve>`
- {ref}`ODE 积分器一览表 <integrator_table>`
- {ref}`优化器一览表 <doc_taosolve>`
- {ref}`模型/离散化与求解器接口一览表 <dm_table>`
:::

## 仿真与求解器实用工具

运行时工具：

- 通过 {any}`runtime options <sec_options>` 控制仿真；
- 通过 {any}`viewers <sec_viewers>` 查看求解器和仿真结果；
- 通过 {any}`monitoring <sec_kspmonitor>` 监测求解进度；
- 通过 {any}`profiling <ch_profiling>` 分析性能；
- 通过 {any}`error handling <sec_errors>` 实现稳健的错误处理。

