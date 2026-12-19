(doc_taosolve)=

# Tao 解算器汇总

## 无约束优化

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
  - 梯度
  - Hessian 矩阵
  - 约束
  - Jacobian 矩阵
* - Nelder–Mead 方法
  - `TAONM`
  - X
  -
  -
  -
  -
* - 共轭梯度法
  - `TAOCG`
  - X
  - X
  -
  -
  -
* - 有限记忆变度量法（拟牛顿法）
  - `TAOLMVM`
  - X
  - X
  -
  -
  -
* - 正交象限有限记忆法（拟牛顿法）
  - `TAOOWLQN`
  - X
  - X
  -
  -
  -
* - 正则化风险最小化束方法
  - `TAOBMRM`
  - X
  - X
  -
  -
  -
* - Newton 线搜索法
  - `TAONLS`
  - X
  - X
  - X
  -
  -
* - Newton 信赖域法
  - `TAONTR`
  - X
  - X
  - X
  -
  -
```

______________________________________________________________________

## 有界约束优化

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
  - 梯度
  - Hessian 矩阵
  - 约束
  - Jacobian 矩阵
  - 约束类型
* - 有界共轭梯度法
  - `TAOBNCG`
  - X
  - X
  -
  -
  -
  - 盒约束
* - 有界有限记忆变度量法（拟牛顿法）
  - `TAOBLMVM`
  - X
  - X
  -
  -
  -
  - 盒约束
* - 有界拟牛顿线搜索法
  - `TAOBQNLS`
  - X
  - X
  -
  -
  -
  - 盒约束
* - 有界 Newton 线搜索法
  - `TAOBNLS`
  - X
  - X
  - X
  -
  -
  - 盒约束
* - 有界 Newton 信赖域法
  - `TAOBNTR`
  - X
  - X
  - X
  -
  -
  - 盒约束
* - 梯度投影共轭梯度法
  - `TAOGPCG`
  - X
  - X
  -
  -
  -
  - 盒约束
* - 有界二次规划内点法
  - `TAOBQPIP`
  - X
  - X
  -
  -
  -
  - 盒约束
* - Tron 方法
  - `TAOTRON`
  - X
  - X
  - X
  -
  -
  - 盒约束
```

______________________________________________________________________

## 互补问题

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - 活动集可行线搜索
  - `TAOASFLS`
  -
  -
  -
  - X
  - X
  - 互补约束
* - 活动集不可行线搜索
  - `TAOASILS`
  -
  -
  -
  - X
  - X
  - 互补约束
* - 半光滑可行线搜索
  - `TAOSSFLS`
  -
  -
  -
  - X
  - X
  - 互补约束
* - 半光滑不可行线搜索
  - `TAOSSILS`
  -
  -
  -
  - X
  - X
  - 互补约束
```

______________________________________________________________________

## 非线性最小二乘

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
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

## PDE 约束优化

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
  - 梯度
  - Hessian 矩阵
  - 约束
  - 雅可比矩阵
  - 约束类型
* - 线性约束拉格朗日法
  - `TAOLCL`
  - X
  - X
  - X
  - X
  - X
  - PDE 约束
```

______________________________________________________________________

## 受约束优化

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 算法
  - 对应类型
  - 目标函数
  - 梯度
  - Hessian 矩阵
  - 约束
  - Jacobian 矩阵
  - 约束类型
* - 内点法
  - `TAOIPM`
  - X
  - X
  - X
  - X
  - X
  - 一般约束
* - 障碍函数型原始-对偶内点法
  - `TAOPDIPM`
  - X
  - X
  - X
  - X
  - X
  - 一般约束
```
