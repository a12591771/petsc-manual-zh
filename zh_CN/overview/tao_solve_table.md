(doc_taosolve)=

# Tao 解算器汇总

## 无约束

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
* - Nelder-Mead
  - `TAONM`
  - X
  -
  -
  -
  -
* - Conjugate Gradient
  - `TAOCG`
  - X
  - X
  -
  -
  -
* - Limited Memory Variable Metric (quasi-Newton)
  - `TAOLMVM`
  - X
  - X
  -
  -
  -
* - Orthant-wise Limited Memory (quasi-Newton)
  - `TAOOWLQN`
  - X
  - X
  -
  -
  -
* - Bundle Method for Regularized Risk Minimization
  - `TAOBMRM`
  - X
  - X
  -
  -
  -
* - Newton Line Search
  - `TAONLS`
  - X
  - X
  - X
  -
  -
* - Newton Trust Region
  - `TAONTR`
  - X
  - X
  - X
  -
  -
```

______________________________________________________________________

## 有界约束

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - Bounded Conjugate Gradient
  - `TAOBNCG`
  - X
  - X
  -
  -
  -
  - 盒式约束
* - Bounded Limited Memory Variable Metric (Quasi-Newton)
  - `TAOBLMVM`
  - X
  - X
  -
  -
  -
  - 盒式约束
* - Bounded Quasi-Newton Line Search
  - `TAOBQNLS`
  - X
  - X
  -
  -
  -
  - 盒式约束
* - Bounded Newton Line Search
  - `TAOBNLS`
  - X
  - X
  - X
  -
  -
  - 盒式约束
* - Bounded Newton Trust-Region
  - `TAOBNTR`
  - X
  - X
  - X
  -
  -
  - 盒式约束
* - Gradient Projection Conjugate Gradient
  - `TAOGPCG`
  - X
  - X
  -
  -
  -
  - 盒式约束
* - Bounded Quadratic Interior Point
  - `TAOBQPIP`
  - X
  - X
  -
  -
  -
  - 盒式约束
* - Tron
  - `TAOTRON`
  - X
  - X
  - X
  -
  -
  - 盒式约束
```

______________________________________________________________________

## 互补性

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - Active-Set Feasible Line Search
  - `TAOASFLS`
  -
  -
  -
  - X
  - X
  - 互补性
* - Active-Set Infeasible Line Search
  - `TAOASILS`
  -
  -
  -
  - X
  - X
  - 互补性
* - Semismooth Feasible Line Search
  - `TAOSSFLS`
  -
  -
  -
  - X
  - X
  - 互补性
* - Semismooth Infeasible Line Search
  - `TAOSSILS`
  -
  -
  -
  - X
  - X
  - 互补性
```

______________________________________________________________________

## 非线性最小二乘

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - POUNDERS
  - `TAOPOUNDERS`
  - X
  -
  -
  -
  -
  - 盒式约束
```

______________________________________________________________________

## PDE 约束

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - Linearly Constrained Lagrangian
  - `TAOLCL`
  - X
  - X
  - X
  - X
  - X
  - PDE 约束
```

______________________________________________________________________

## 受约束

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Algorithm
  - 关联类型
  - 目标
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - Interior Point Method
  - `TAOIPM`
  - X
  - X
  - X
  - X
  - X
  - 一般约束
* - Barrier-Based Primal-Dual Interior Point
  - `TAOPDIPM`
  - X
  - X
  - X
  - X
  - X
  - 一般约束
```
