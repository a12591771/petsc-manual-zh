(doc_nonlinsolve)=

# PETSc 中可用的非线性求解器摘要

有关算法详情，请参见论文 [Composing Scalable Nonlinear Algebraic Solvers](https://www.mcs.anl.gov/papers/P2010-0112.pdf)。

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 说明
* - Newton's method
  - `SNESNEWTONLS`
  - 对于无矩阵线性求解器，使用 `-snes_mf`
* - Newton's method with trust region
  - `SNESNEWTONTR`
  -
* - Newton with Arc Length Continuation
  - `SNESNEWTONAL`
  -
* - Single linearization
  - `SNESKSPONLY`
  - 本质上是不带线搜索的一步牛顿法
* - Quasi-Newton method (BFGS)
  - `SNESQN`
  -
* - Nonlinear CG
  - `SNESNCG`
  - 需要近似对称的雅可比矩阵才能良好收敛
* - Nonlinear GMRES
  - `SNESNGMRES`
  -
* - Anderson mixing
  - `SNESANDERSON`
  -
* - Nonlinear Richardson
  - `SNESNRICHARDSON`
  -
* - Nonlinear Gauss-Seidel
  - `SNESNGS`
  -
* - Full Approximation Scheme (nonlinear multigrid)
  - `SNESFAS`
  -
* - Nonlinear additive Schwarz
  - `SNESNASM`
  -
* - Nonlinear additive Schwarz preconditioned inexact Newton (ASPIN) methods
  - `SNESASPIN`
  -
* - Composite (combine several nonlinear solvers)
  - `SNESCOMPOSITE`
  -
* - Multi-stage smoothers
  - `SNESMS`
  -
* - Preconditioned nonlinear solver
  - \-\-\-
  - 参见 `SNESGetNPC()`/ `SNESSetNPC()`，可组合使用以加速许多求解器
```

