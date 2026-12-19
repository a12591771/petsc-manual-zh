(doc_nonlinsolve)=

# PETSc 中可用的非线性求解器摘要

有关算法的详细介绍，请参见论文 [Composing Scalable Nonlinear Algebraic Solvers](https://www.mcs.anl.gov/papers/P2010-0112.pdf)。

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 关联类型
  - 说明
* - 牛顿法
  - `SNESNEWTONLS`
  - 使用 `-snes_mf` 启用无矩阵线性求解
* - 牛顿信赖域法
  - `SNESNEWTONTR`
  -
* - 牛顿弧长延拓法
  - `SNESNEWTONAL`
  -
* - 单次线性化
  - `SNESKSPONLY`
  - 本质上是不带线搜索的一步牛顿法
* - 拟牛顿法（BFGS）
  - `SNESQN`
  -
* - 非线性共轭梯度法
  - `SNESNCG`
  - 雅可比矩阵近似对称时，才能获得良好的收敛效果
* - 非线性 GMRES
  - `SNESNGMRES`
  -
* - 安德森混合
  - `SNESANDERSON`
  -
* - 非线性 Richardson 法
  - `SNESNRICHARDSON`
  -
* - 非线性 Gauss-Seidel 法
  - `SNESNGS`
  -
* - 全近似格式（非线性多重网格）
  - `SNESFAS`
  -
* - 非线性加性 Schwarz 法
  - `SNESNASM`
  -
* - 非线性加性 Schwarz 预条件非精确牛顿法（ASPIN）
  - `SNESASPIN`
  -
* - 复合求解器（组合多个非线性求解器）
  - `SNESCOMPOSITE`
  -
* - 多阶段平滑器
  - `SNESMS`
  -
* - 非线性预条件求解器
  - \-\-\-
  - 参见 `SNESGetNPC()`/ `SNESSetNPC()`。它可与多种求解器组合使用，以加快求解速度
```

