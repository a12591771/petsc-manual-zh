(integrator_table)=

# PETSc 中可用的时间积分器概述

```{list-table} 时间积分方案
:name: tab_TSPET
:header-rows: 1

* - TS 名称
  - 参考方法
  - 类别
  - 类型
  - 阶数
* - euler
  - 前向欧拉法
  - 单步法
  - 显式
  - $1$
* - ssp
  - 多级 SSP {cite}`ketcheson_2008`
  - Runge-Kutta
  - 显式
  - $\le 4$
* - rk*
  - 多尺度
  - Runge-Kutta
  - 显式
  - $\ge 1$
* - beuler
  - 后向欧拉法
  - 单步法
  - 隐式
  - $1$
* - cn
  - Crank-Nicolson 法
  - 单步法
  - 隐式
  - $2$
* - theta*
  - θ 方法
  - 单步法
  - 隐式
  - $\le 2$
* - bdf
  - 后向差分公式
  - 单步法
  - 隐式
  - $\le 6$
* - alpha
  - α 方法 {cite}`jansen_2000`
  - 单步法
  - 隐式
  - $2$
* - glle
  - 一般线性方法 {cite}`butcher_2007`
  - 多步多级法
  - 隐式
  - $\le 3$
* - eimex
  - 外推 IMEX {cite}`constantinescu_a2010a`
  - 单步法
  - IMEX
  - $\ge 1$，自适应
* - dirk
  - DIRK
  - 对角隐式 Runge-Kutta
  - 隐式
  - $\ge 1$
* - arkimex
  - 参见 {any}`tab_IMEX_RK_PETSc`
  - IMEX Runge-Kutta
  - IMEX
  - $1-5$
* - rosw
  - 参见 {any}`tab_IMEX_RosW_PETSc`
  - Rosenbrock-W
  - 线性隐式
  - $1-4$
* - glee
  - 参见 {any}`tab_IMEX_GLEE_PETSc`
  - 带全局误差估计的广义线性方法
  - 显式和隐式
  - $1-3$
* - mprk
  - 多速率分区 Runge-Kutta
  - 多速率
  - 显式
  - $2-3$
* - basicsymplectic
  - 可分 Hamilton 系统的基本辛积分器
  - 半隐式欧拉法和速度 Verlet 法
  - 显式
  - $1-2$
* - irk
  - 全隐式 Runge-Kutta
  - Gauss-Legendre
  - 隐式
  - $2s$
```

```{bibliography} /petsc.bib
:filter: docname in docnames
```

