(ch_ts)=

# TS：可扩展的 ODE 与 DAE 求解器

`TS` 库为可扩展地求解由含时偏微分方程（PDE）离散化得到的常微分方程（ODE）和微分代数方程（DAE）提供了框架。

**简单示例：** 考虑 PDE

$$
u_t = u_{xx}
$$

在空间方向采用中心有限差分离散，得到半离散方程：

$$
\begin{aligned}
          (u_i)_t & =  & \frac{u_{i+1} - 2 u_{i} + u_{i-1}}{h^2}, \\
           u_t      &  = & \tilde{A} u;\end{aligned}
$$

或在空间方向采用分段线性有限元近似
$u(x,t) \doteq \sum_i \xi_i(t) \phi_i(x)$，得到半离散方程

$$
B {\xi}'(t) = A \xi(t)
$$

采用后向欧拉法可得

$$
( B - dt^n A  ) u^{n+1} = B u^n,
$$

其中

$$
{u^n}_i = \xi_i(t_n) \doteq u(x_i,t_n),
$$

$$
{\xi}'(t_{n+1}) \doteq \frac{{u^{n+1}}_i - {u^{n}}_i }{dt^{n}},
$$

$A$ 是刚度矩阵；对于有限差分，$B$ 是单位矩阵；对于有限元方法，$B$ 是质量矩阵。

PETSc 的含时问题求解接口假定问题写成如下形式：

$$
F(t,u,\dot{u}) = G(t,u), \quad u(t_0) = u_0.
$$

一般而言，这是一个微分代数方程（DAE）[^id5]。对于具有非平凡质量矩阵的 ODE（例如有限元方法中出现的 ODE），隐式/DAE 接口允许用户组装经过正确移位的矩阵，从而显著降低为代数求解器（`SNES`/`KSP`）准备系统的开销。因此，该接口也适用于 ODE 系统。

求解 ODE 或 DAE 时使用：

- 函数 $F(t,u,\dot{u})$

  ```
  TSSetIFunction(TS ts, Vec R, PetscErrorCode (*f)(TS, PetscReal, Vec, Vec, Vec, PetscCtx), PetscCtxfunP);
  ```

  向量 `R` 是可选的残差存储位置。函数 `f()` 的参数依次为时间步上下文、当前时间、输入状态 $u$、输入时间导数 $\dot{u}$，以及（可选的）用户提供的上下文 `funP`。如果 $F(t,u,\dot{u}) = \dot{u}$，则无需调用此函数。

- 如果函数 $G(t,u)$ 不恒为零，则通过以下函数提供它：

  ```
  TSSetRHSFunction(TS ts, Vec R, PetscErrorCode (*f)(TS, PetscReal, Vec, Vec, PetscCtx), PetscCtxfunP);
  ```

- 雅可比


  $\sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n)$

  如果使用全隐式或半隐式（IMEX）方法，还可以提供 $F$ 的适当（近似）雅可比矩阵：


  函数 $F()$

。

  ```
  TSSetIJacobian(TS ts, Mat A, Mat B, PetscErrorCode (*fjac)(TS, PetscReal, Vec, Vec, PetscReal, Mat, Mat, PetscCtx), PetscCtx jacP);
  ```

  函数 `fjac()` 的参数依次为时间步上下文、当前时间、输入状态 $u$、输入导数 $\dot{u}$、输入移位 $\sigma$、矩阵 $A$、用于构造预条件器的矩阵 $B$，以及（可选的）用户上下文 `jacP`。

  根据链式法则，非线性系统所需的雅可比为

  $$
  \begin{aligned}
      \frac{d F}{d u^n} &  = &  \frac{\partial F}{\partial \dot{u}}|_{u^n} \frac{\partial \dot{u}}{\partial u}|_{u^n} + \frac{\partial F}{\partial u}|_{u^n}.\end{aligned}
  $$

  对于任何 ODE 积分方法，$\dot{u}$ 的近似都是关于 $u^n$ 的线性函数，因此
  $\frac{\partial \dot{u}}{\partial u}|_{u^n} = \sigma$。移位 $\sigma$ 取决于 ODE 积分器和时间步，
  与被积分的函数无关。因此

  $$
  \begin{aligned}
      \frac{d F}{d u^n} &  = &    \sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n).\end{aligned}
  $$

  这说明，对于所有积分方法，用户提供的雅可比都采用上述形式。也可以通过以下方式推导该公式：注意到

  $$
  F(t^n,u^n,\dot{u}^n) = F(t^n,u^n,w+\sigma \, u^n)
  $$

  其中 $w$ 是由 $u$ 在先前时刻的解构成的某个线性组合，因此

  $$
  \frac{d F}{d u^n} = \sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n)
  $$

  同样可由链式法则得到。

  例如，考虑将后向欧拉法应用于 ODE
  $F(t, u, \dot{u}) = \dot{u} - f(t, u)$。此时
  $\dot{u} = (u^n - u^{n-1})/\delta t$，且
  $\frac{\partial \dot{u}}{\partial u}|_{u^n} = 1/\delta t$，从而得到

  $$
  \begin{aligned}
      \frac{d F}{d u^n} & = &   (1/\delta t)F_{\dot{u}} + F_u(t^n,u^n,\dot{u}^n).\end{aligned}
  $$

  但在这个特殊情况下，$F_{\dot{u}} = 1$，因此得到预期的雅可比矩阵 $I/\delta t - f_u(t,u^n)$。

- 雅可比矩阵

  $G_u$

  如果采用全隐式方法，并提供函数

  $G()$

  ，还可以为该函数提供一个合适的（近似）雅可比矩阵

  $G()$。
  

  ```
  TSSetRHSJacobian(TS ts, Mat A, Mat B, 
  PetscErrorCode (*fjac)(TS, PetscReal, Vec, Mat, Mat, PetscCtx), PetscCtx jacP);
  ```

  `fjac()` 函数的参数依次为时间步上下文、当前时间、输入状态 $u$、矩阵 $A$、用于构造预条件器的矩阵 $B$，以及（可选的）用户提供的上下文 `jacP`。

为问题提供合适的 $F()$ 和 $G()$，即可在运行时轻松切换显式、半隐式（IMEX）和全隐式方法。

(sec_ts_basic)=

## TS 基本选项

首先，使用以下命令创建 `TS` 对象：

```
int TSCreate(MPI_Comm comm,TS *ts);
```

```
int TSSetProblemType(TS ts,TSProblemType problemtype);
```

`TSProblemType` 的取值为 `TS_LINEAR` 或 `TS_NONLINEAR`。

要使用 `TS` 求解 ODE，必须先设置初始条件：

```
TSSetSolution(TS ts, Vec initialsolution);
```

使用以下例程设置求解方法：

```
TSSetType(TS ts,TSType type);
```

目前支持的类型包括 `TSEULER`、`TSRK`（Runge–Kutta）、`TSBEULER`、`TSCN`（Crank–Nicolson）、`TSTHETA`、`TSGLLE`（广义线性方法）和 `TSPSEUDO`。也可以通过选项数据库中的 `-ts_type euler, rk, beuler, cn, theta, gl, pseudo, sundials, eimex, arkimex, rosw` 选项设置求解方法。可用方法列表见 {any}`integrator_table`。

使用以下命令设置初始时间：

```
TSSetTime(TS ts,PetscReal time);
```

使用以下命令更改时间步长：

```
TSSetTimeStep(TS ts,PetscReal dt);
```

使用以下例程获取当前时间步长：

```
TSGetTimeStep(TS ts,PetscReal* dt);
```

这里的“当前”指尝试将解从 $u^n$ 推进到 $u^{n+1}$ 时所用的时间步长。

使用以下命令设置要运行的总时间步数或总时长（以先达到的限制为准）：

```
TSSetMaxSteps(TS ts,PetscInt maxsteps);
TSSetMaxTime(TS ts,PetscReal maxtime);
```

使用以下命令设置接近最终时刻时的处理方式：

```
TSSetExactFinalTime(TS ts,TSExactFinalTimeOption eftopt);
```

其中，`eftopt` 可以是 `TS_EXACTFINALTIME_STEPOVER`、
`TS_EXACTFINALTIME_INTERPOLATE` 或 `TS_EXACTFINALTIME_MATCHSTEP`。
使用以下命令执行指定数量的时间步：

```
TSSolve(TS ts,Vec U);
```

调用求解器时会隐式设置时间步上下文；也可以使用以下命令显式设置：

```
TSSetUp(TS ts);
```

使用以下命令销毁时间步上下文：

```
TSDestroy(TS *ts);
```

使用以下命令查看时间步上下文：

```
TSView(TS ts,PetscViewer viewer);
```

也可以不调用 `TSSolve()`，而使用以下命令执行单个时间步：

```
TSStep(TS ts);
```

(sec_imex)=

## DAE 表述

关于DAE的讨论见{cite}`ascherpetzold1998`或[Scholarpedia](http://www.scholarpedia.org/article/Differential-algebraic_equations)。在PETSc中，TS处理的是方程的半离散形式，也就是说，空间变量已经离散化。如果DAE显式依赖坐标$x$，那么$x$只会作为方程中的其他数据出现，而不会作为显式参数。因此，方程可写为

$$
F(t, u, \dot{u}) = 0
$$

对于这种形式，只有全隐式求解器才适用。不过，PETSc也支持针对特定受限形式DAE的专用求解器。下面考虑在ODE中加入变量代数约束的情形。

### Hessenberg 指数-1 DAE

> 这是一个半显式指数-1 DAE，其形式为

$$
\begin{aligned}
  \dot{u} &= f(t, u, z) \\
        0 &= h(t, u, z)
\end{aligned}
$$

其中，$z$是新增的约束变量，雅可比矩阵$\frac{dh}{dz}$处处非奇异。由于$x$在此不起作用，我们省略了对$x$的依赖。利用雅可比矩阵的非奇异性和隐函数定理，可以将$z$表示为$u$的函数。原则上，我们可以将$z(u)$代入第一个方程，从而得到一个普通ODE；不过，实际采用的数值方法并非如此。下面将介绍如何用IMEX格式求解这类DAE。

### Hessenberg 指数-2 DAE

> 该 DAE 具有形式

$$
\begin{aligned}
  \dot{u} &= f(t, u, z) \\
        0 &= h(t, u)
\end{aligned}
$$

注意，约束方程$h$不依赖约束变量$z$，因此不能像指数-1情形那样直接求解出$z$。我们将对约束方程关于时间求导，把该DAE转化为指数-1 DAE。这大致体现了指数的含义：需要对约束求导多少次，才能得到ODE。对约束方程关于时间求导后，可以利用ODE将其化简：

$$
\begin{aligned}
        0 &= \dot{h}(t, u) \\
          &= \frac{dh}{du} \dot{u} + \frac{\partial h}{\partial t} \\
          &= \frac{dh}{du} f(t, u, z) + \frac{\partial h}{\partial t}
\end{aligned}
$$

如果雅可比 $\frac{dh}{du} \frac{df}{dz}$ 非奇异，那么该方程组就是半显式指数-1 DAE，因此仍可使用 PETSc 的 IMEX 工具求解。不可压缩 Navier–Stokes 方程是指数-2 DAE 的常见例子，因为连续性方程 $\nabla\cdot u = 0$ 不含压力变量。对该方程采用上述转换并使用 PETSc IMEX 方法，相当于应用 Segregated Runge-Kutta 方法 {cite}`colomesbadia2016`。

## 使用隐式-显式 (IMEX) 方法

对于“刚性”问题或具有多个时间尺度的问题，使用 TSARKIMEX 等 IMEX 方法时，$F()$ 将采用适用于刚性问题的方法进行隐式处理，而 $G()$ 将显式处理。$F()$ 通常是线性或弱非线性的，而 $G()$ 可能具有很强的非线性，例如双曲型 PDE 的非振荡方法中出现的非线性。用户需要提供以下三项信息；相应 API 已在上文介绍。

- “慢”部分 $G(t,u)$，使用 `TSSetRHSFunction()`。
- “刚性”部分 $F(t,u,\dot u)$，使用 `TSSetIFunction()`。
- 雅可比 $F_u + \sigma F_{\dot u}$，使用 `TSSetIJacobian()`。

如果问题是隐式的，用户需要将 `TSSetEquationType()` 设置为 `TS_EQ_IMPLICIT` 或更高；例如，
$F(t,u,\dot u) = M \dot u - f(t,u)$，其中 $M$ 不是
单位矩阵：

- 问题是隐式 ODE（通过以下方式隐式定义
  `TSSetIFunction()`）或
- 正在求解 DAE。

通过设置 `TSARKIMEXSetFullyImplicit()`，可以将 IMEX 问题表述为完全隐式形式。注意，完全隐式情形下不能使用多层预条件器（例如 `PCMG`）。如果同时指定了两个雅可比，任何其他要求完全隐式表述的 `TS` 类型也有同样的限制。

在 PETSc 中，DAE 和 ODE 均表述为 $F(t,u,\dot{u})=G(t,u)$，其中 $F()$ 由隐式方法积分，$G()$ 由显式方法积分。对于 $M\dot{u}=f(t,u)+g(t,u)$ 这样的 IMEX 表述，用户需要提供 $M^{-1}g(t,u)$ 作为 $G(t,u)$，或者求解 $g(t,u)-Mx=0$，以此代替 $G(t,u)$。对于 $F(t,u,\dot{u})=G(t,u)$ 这样的一般情形，IMEX Runge-Kutta 方法并不适用，但可以使用完全隐式方法求解。`TSARKIMEX` 的一些用例见 {numref}`tab_DE_forms`；各方法及其性质摘要见 {any}`tab_IMEX_RK_PETSc`。

:::{list-table} `TSARKIMEX` 用例示例
:name: tab_DE_forms
:widths: 40 40 80

* - $\dot{u} = g(t,u)$
  - 非刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= \dot{u} \\ G(t,u) &= g(t,u)\end{aligned}$
* - $M \dot{u} = g(t,u)$
  - 带质量矩阵的非刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= \dot{u} \\ G(t,u) &= M^{-1} g(t,u)\end{aligned}$
* - $\dot{u} = f(t,u)$
  - 刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= \dot{u} - f(t,u) \\ G(t,u) &= 0\end{aligned}$
* - $M \dot{u} = f(t,u)$
  - 带质量矩阵的刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= M \dot{u} - f(t,u) \\ G(t,u) &= 0\end{aligned}$
* - $\dot{u} = f(t,u) + g(t,u)$
  - 刚性与非刚性项并存的 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= \dot{u} - f(t,u) \\ G(t,u) &= g(t,u)\end{aligned}$
* - $M \dot{u} = f(t,u) + g(t,u)$
  - 带质量矩阵、刚性与非刚性项并存的 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= M\dot{u} - f(t,u) \\ G(t,u) &= M^{-1} g(t,u)\end{aligned}$
* - $\begin{aligned}\dot{u} &= f(t,u,z) + g(t,u,z)\\0 &= h(t,y,z)\end{aligned}$
  - 半显式微分指数为 1 的 DAE
  - $\begin{aligned}F(t,u,\dot{u}) &= \begin{pmatrix}\dot{u} - f(t,u,z)\\h(t, u, z)\end{pmatrix}\\G(t,u) &= g(t,u)\end{aligned}$
* - $f(t,u,\dot{u})=0$
  - 完全隐式 ODE/DAE
  - $\begin{aligned}F(t,u,\dot{u}) &= f(t,u,\dot{u})\\G(t,u) &= 0\end{aligned}$；此时用户需要将 `TSSetEquationType()` 设置为 `TS_EQ_IMPLICIT` 或更高
:::

{numref}`tab_IMEX_RK_PETSc` 列出了当前可用的 IMEX Runge–Kutta 格式。表中给出了各格式对应的 `-ts_arkimex_type` 名称、参考文献、总阶段数（含隐式阶段数）、阶数（含阶段阶数）、隐式稳定性性质 (IM)、刚性精确性 (SA)、是否提供嵌入格式以及是否支持稠密输出 (DO)。

```{list-table} IMEX Runge–Kutta 格式
:name: tab_IMEX_RK_PETSc
:header-rows: 1

* - 名称
  - 参考文献
  - 阶段数 (IM)
  - 阶数 (阶段)
  - IM
  - SA
  - 嵌入格式
  - DO
  - 备注
* - a2
  - 基于 CN
  - 2 (1)
  - 2 (2)
  - A-稳定
  - 是
  - 是 (1)
  - 是 (2)
  -
* - l2
  - SSP2(2,2,2) {cite}`pareschi_2005`
  - 2 (2)
  - 2 (1)
  - L-稳定
  - 是
  - 是 (1)
  - 是 (2)
  - SSP SDIRK
* - ars122
  - ARS122 {cite}`ascher_1997`
  - 2 (1)
  - 3 (1)
  - A-稳定
  - 是
  - 是 (1)
  - 是 (2)
  -
* - 2c
  - {cite}`giraldo_2013`
  - 3 (2)
  - 2 (2)
  - L-稳定
  - 是
  - 是 (1)
  - 是 (2)
  - SDIRK
* - 2d
  - {cite}`giraldo_2013`
  - 3 (2)
  - 2 (2)
  - L-稳定
  - 是
  - 是 (1)
  - 是 (2)
  - SDIRK
* - 2e
  - {cite}`giraldo_2013`
  - 3 (2)
  - 2 (2)
  - L-稳定
  - 是
  - 是 (1)
  - 是 (2)
  - SDIRK
* - prssp2
  - PRS(3,3,2) {cite}`pareschi_2005`
  - 3 (3)
  - 3 (1)
  - L-稳定
  - 是
  - 否
  - 否
  - SSP
* - 3
  - {cite}`kennedy_2003`
  - 4 (3)
  - 3 (2)
  - L-稳定
  - 是
  - 是 (2)
  - 是 (2)
  - SDIRK
* - bpr3
  - {cite}`boscarino_tr2011`
  - 5 (4)
  - 3 (2)
  - L-稳定
  - 是
  - 否
  - 否
  - SDIRK
* - ars443
  - {cite}`ascher_1997`
  - 5 (4)
  - 3 (1)
  - L-稳定
  - 是
  - 否
  - 否
  - SDIRK
* - 4
  - {cite}`kennedy_2003`
  - 6 (5)
  - 4 (2)
  - L-稳定
  - 是
  - 是 (3)
  - 是
  - SDIRK
* - 5
  - {cite}`kennedy_2003`
  - 8 (7)
  - 5 (2)
  - L-稳定
  - 是
  - 是 (4)
  - 是 (3)
  - SDIRK
```

ROSW 是一类线性隐式 Runge–Kutta 方法，称为 Rosenbrock W 方法。其公式可以使用近似雅可比矩阵。下表 {numref}`tab_IMEX_RosW_PETSc` 列出了 PETSc 提供的这类方法。表中给出了各方法的参考文献、总阶段数（其中隐式阶段数见括号）、格式阶数和阶段阶数、隐式稳定性性质 (IM)、刚性精确性 (SA)、是否有嵌入格式、是否支持稠密输出 (DO)、是否可使用近似雅可比矩阵 (-W)，以及是否支持对微分代数方程进行高阶积分 (PDAE)。

```{list-table} Rosenbrock W 格式
:name: tab_IMEX_RosW_PETSc
:header-rows: 1

* - TS
  - 参考文献
  - 阶段数（隐式阶段数）
  - 格式阶数（阶段阶数）
  - IM
  - SA
  - 嵌入格式
  - DO
  - -W
  - PDAE
  - 备注
* - theta1
  - 经典
  - 1(1)
  - 1(1)
  - L-稳定
  - \-
  - \-
  - \-
  - \-
  - \-
  - \-
* - theta2
  - 经典
  - 1(1)
  - 2(2)
  - A-稳定
  - \-
  - \-
  - \-
  - \-
  - \-
  - \-
* - 2m
  - Zoltan
  - 2(2)
  - 2(1)
  - L-稳定
  - 否
  - 是(1)
  - 是(2)
  - 是
  - 否
  - SSP
* - 2p
  - Zoltan
  - 2(2)
  - 2(1)
  - L-稳定
  - 否
  - 是(1)
  - 是(2)
  - 是
  - 否
  - SSP
* - ra3pw
  - {cite}`rang_2005`
  - 3(3)
  - 3(1)
  - A-稳定
  - 否
  - 是
  - 是(2)
  - 否
  - 是(3)
  - \-
* - ra34pw2
  - {cite}`rang_2005`
  - 4(4)
  - 3(1)
  - L-稳定
  - 是
  - 是
  - 是(3)
  - 是
  - 是(3)
  - \-
* - rodas3
  - {cite}`sandu_1997`
  - 4(4)
  - 3(1)
  - L-稳定
  - 是
  - 是
  - 否
  - 否
  - 是
  - \-
* - sandu3
  - {cite}`sandu_1997`
  - 3(3)
  - 3(1)
  - L-稳定
  - 是
  - 是
  - 是(2)
  - 否
  - 否
  - \-
* - assp3p3s1c
  - 未发表
  - 3(2)
  - 3(1)
  - A-稳定
  - 否
  - 是
  - 是(2)
  - 是
  - 否
  - SSP
* - lassp3p4s2c
  - 未发表
  - 4(3)
  - 3(1)
  - L-稳定
  - 否
  - 是
  - 是(3)
  - 是
  - 否
  - SSP
* - lassp3p4s2c
  - 未发表
  - 4(3)
  - 3(1)
  - L-稳定
  - 否
  - 是
  - 是(3)
  - 是
  - 否
  - SSP
* - ark3
  - 未发表
  - 4(3)
  - 3(1)
  - L-稳定
  - 否
  - 是
  - 是(3)
  - 是
  - 否
  - IMEX-RK
```

## 快慢系统的IMEX方法

考虑一个快慢ODE系统

$$
\begin{aligned}
\dot{u}^{slow} & = f^{slow}(t, u^{slow},u^{fast}) \\
M \dot{u}^{fast} & = g^{fast}(t, u^{slow},u^{fast}) + f^{fast}(t, u^{slow},u^{fast})
\end{aligned}
$$

其中，$u^{slow}$和$u^{fast}$分别表示慢分量和快分量。快分量可按前文所述进行加性分裂。因此，使用TSARKIMEX时，我们希望将$f^{slow}()$和$f^{fast}()$显式处理，其余项隐式处理。可通过以下API实现：

- `TSARKIMEXSetFastSlowSplit()`：通知PETSc使用ARKIMEX求解快慢系统。
- `TSRHSSplitSetIS()`：指定慢、快分量对应的索引集。
- `TSRHSSplitSetRHSFunction()`：指定显式处理的部分$f^{slow}()$和$f^{fast}()$。
- `TSRHSSplitSetIFunction()`和`TSRHSSplitSetIJacobian()`：指定隐式部分及其雅可比矩阵。

注意，也可以在隐式部分补零，再使用标准IMEX方法求解该ODE系统。不过，这种做法需要提供全维雅可比矩阵；而快慢分裂只需提供部分雅可比矩阵，因此在存储和计算速度方面更高效。

(sec_ts_glee)=

## GLEE方法

本节介绍{cite}`constantinescu_tr2016b`中提出的、带全局误差估计的显式和隐式时间步进方法。GLEE方法的解向量可以是\[$y$, $\tilde{y}$\]或\[$y$,$\varepsilon$\]，其中$y$是解，$\tilde{y}$是“辅助解”，$\varepsilon$是误差。`TSGLEE`使用的工作向量$Y$可以是\[$y$,$\tilde{y}$\]或\[$y$,$\varepsilon$\]。GLEE方法由以下内容定义：

- $(p,r,s)$：分别表示阶数、步数和阶段数；
- $\gamma$：表示全局误差比的因子；
- $A, U, B, V$：方法系数；
- $S$：启动方法，用于根据解（例如时间积分开始时的解）计算工作向量，使得$Y = Sy$；
- $F$：收尾方法，用于根据工作向量计算解：$y = FY$；
- $F_\text{embed}$：用于根据工作向量计算辅助解$\tilde{y}$的系数，即$\tilde{y} = F_\text{embed} Y$；
- $F_\text{error}$：用于根据工作向量计算误差估计向量的系数，即$\varepsilon = F_\text{error} Y$；
- $S_\text{error}$：用于根据给定的误差向量$\varepsilon$初始化辅助解（$\tilde{y}$或$\varepsilon$）的系数。目前仅实现了$r = 2$的情形。此时，$y_\text{aux} = S_{error}[0] \varepsilon + S_\text{error}[1] y$，其中$y_\text{aux}$是工作向量$Y$的第二个分量。

这些方法有两种形式：同时推进两个分量（“$y\tilde{y}$ 形式”），或同时推进解及其估计误差（“$y\varepsilon$ 形式”）。`TSGLEE` 不会显式指定采用哪种形式；具体采用哪种形式取决于 $B, U, S, F, F_{embed}$ 和 $F_{error}$ 的取值。

该 `TS` 方法使用的 API 包括：

- `TSGetSolutionComponents`：获取工作向量中的所有解分量。

  ```
  PetscCall(TSGetSolutionComponents(TS, int*, Vec*))
  ```

  将最后一个参数设为 `NULL` 调用此函数，可获取工作向量 $Y$ 中的分量总数（即 $r$，而不是 $r-1$）；随后再次调用，可获取第 $i$ 个解分量。

- `TSGetAuxSolution`：返回辅助解
  $\tilde{y}$（由 $F_\text{embed} Y$ 计算得到）

  ```
  PetscCall(TSGetAuxSolution(TS, Vec*))
  ```

- `TSGetTimeError`：返回估计误差向量
  $\varepsilon$。当 $n=0$ 时，返回值由 $F_\text{error} Y$ 计算得到；当 $n=-1$ 时，恢复上一步结束时保存的误差估计。

  ```
  PetscCall(TSGetTimeError(TS, PetscInt n, Vec*))
  ```

- `TSSetTimeError`：根据指定的初始误差，初始化辅助解
  （$\tilde{y}$ 或 $\varepsilon$）。

  ```
  PetscCall(TSSetTimeError(TS, Vec))
  ```

局部误差估计为 $\varepsilon(n+1)-\varepsilon(n)$，用于误差控制。对于 $y\tilde{y}$ GLEE，误差为
$\varepsilon(n) = \frac{1}{1-\gamma} (\tilde{y}(n) - y(n))$。

注意，$y$ 和 $\tilde{y}$ 会传递给 `TSAdapt`
`basic`（`TSADAPTBASIC`），因此该方法计算的局部误差为
$\varepsilon_{loc} = (\tilde{y} - y)$。不过，实际的局部误差为
$\varepsilon_{loc} = \varepsilon_{n+1} - \varepsilon_n = \frac{1}{1-\gamma} [(\tilde{y} - y)_{n+1} - (\tilde{y} - y)_n]$。

{numref}`tab_IMEX_GLEE_PETSc`列出了目前可用的、带有全局误差估计的GL方案{cite}`constantinescu_tr2016b`。

```{list-table} 带全局误差估计的GL方案
:name: tab_IMEX_GLEE_PETSc
:header-rows: 1

* - TS
  - 参考文献
  - IM/EX
  - $(p,r,s)$
  - $\gamma$
  - 形式
  - 备注
* - `TSGLEEi1`
  - `BE1`
  - IM
  - $(1,3,2)$
  - $0.5$
  - $y\varepsilon$
  - 基于后向欧拉法
* - `TSGLEE23`
  - `23`
  - EX
  - $(2,3,2)$
  - $0$
  - $y\varepsilon$
  -
* - `TSGLEE24`
  - `24`
  - EX
  - $(2,4,2)$
  - $0$
  - $y\tilde{y}$
  -
* - `TSGLEE25I`
  - `25i`
  - EX
  - $(2,5,2)$
  - $0$
  - $y\tilde{y}$
  -
* - `TSGLEE35`
  - `35`
  - EX
  - $(3,5,2)$
  - $0$
  - $y\tilde{y}$
  -
* - `TSGLEEEXRK2A`
  - `exrk2a`
  - EX
  - $(2,6,2)$
  - $0.25$
  - $y\varepsilon$
  -
* - `TSGLEERK32G1`
  - `rk32g1`
  - EX
  - $(3,8,2)$
  - $0$
  - $y\varepsilon$
  -
* - `TSGLEERK285EX`
  - `rk285ex`
  - EX
  - $(2,9,2)$
  - $0.25$
  - $y\varepsilon$
  -
```

## 使用全隐式方法

要使用`TSTHETA`、`TSBDF`或`TSDIRK`等全隐式方法，必须提供$F()$的雅可比矩阵（如果提供了$G()$，也必须提供$G()$的雅可比矩阵）；或者使用能够提供着色信息的`DM`，以便通过有限差分高效计算雅可比矩阵。

## 使用可变步长显式Runge-Kutta时间步进器

显式欧拉法和Runge-Kutta方法要求ODE具有以下形式：

$$
\dot{u} = G(u,t).
$$

用户可以调用`TSSetRHSFunction()`，也可以调用`TSSetIFunction()`（前提是传给`TSSetIFunction()`的函数等价于$\dot{u} + \tilde{F}(t,u)$），但无需提供雅可比矩阵。[^id6]

具有可变时间步长的显式 Runge-Kutta 时间步进器采用标准 Runge-Kutta 方法及其嵌入方法。每个时间步的误差通过两种方法所得解之差的 2-范数估计。默认方法是带有 2 阶嵌入方法的 3 阶 Bogacki-Shampine 方法（`TSRK3BS`）。其他可用方法包括：带有 4 阶嵌入方法的 5 阶 Fehlberg RK 方案（`TSRK5F`）、带有 4 阶嵌入方法的 5 阶 Dormand-Prince RK 方案（`TSRK5DP`）、带有 4 阶嵌入方法的 5 阶 Bogacki-Shampine RK 方案（`TSRK5BS`），以及分别带有 5 阶、6 阶和 7 阶嵌入方法的 6 阶、7 阶和 8 阶稳健 Verner RK 方案（`TSRK6VR`、`TSRK7VR`、`TSRK8VR`）。不带嵌入方法的 RK 方案不支持可变时间步长，包括 `TSRK1FE`（1 阶、1 阶段前向 Euler）、`TSRK2A`（2 阶、2 阶段 RK 方案）、`TSRK3`（3 阶、3 阶段 RK 方案）和 `TSRK4`（4 阶、4 阶段 RK 方案）。

## 特殊情况

- $\dot{u} = A u.$ 先计算矩阵 $A$，然后调用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetRHSFunction(ts,NULL,TSComputeRHSFunctionLinear,NULL);
  TSSetRHSJacobian(ts,A,A,TSComputeRHSJacobianConstant,NULL);
  ```

  或调用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetIFunction(ts,NULL,TSComputeIFunctionLinear,NULL);
  TSSetIJacobian(ts,A,A,TSComputeIJacobianConstant,NULL);
  ```

- $\dot{u} = A(t) u.$ 使用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetRHSFunction(ts,NULL,TSComputeRHSFunctionLinear,NULL);
  TSSetRHSJacobian(ts,A,A,YourComputeRHSJacobian, &appctx);
  ```

  其中，`YourComputeRHSJacobian()` 是由你提供的函数，用于计算随时间变化的矩阵 $A$。也可以调用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetIFunction(ts,NULL,TSComputeIFunctionLinear,NULL);
  TSSetIJacobian(ts,A,A,YourComputeIJacobian, &appctx);
  ```

## 解的监控与可视化

- `-ts_monitor` - 每次迭代时输出当前时间和时间步长。
- `-ts_adapt_monitor` - 每次迭代时输出时间步长自适应的信息。
- `-ts_monitor_lg_timestep` - 绘制各时间步长的大小，调用 `TSMonitorLGTimeStep()`。
- `-ts_monitor_lg_solution` - 对于分量较少的 ODE（而非由 PDE 离散化得到的系统），绘制解随时间的变化，调用 `TSMonitorLGSolution()`。
- `-ts_monitor_lg_error` - 对于分量较少的 ODE，且已提供 `TSSetSolutionFunction()` 时，绘制误差随时间的变化，调用 `TSMonitorLGError()`。
- `-ts_monitor_draw_solution` - 每次迭代时绘制解，调用 `TSMonitorDrawSolution()`。
- `-ts_monitor_draw_error` - 仅当已提供 `TSSetSolutionFunction()` 时，才在每次迭代时绘制误差，调用 `TSMonitorDrawSolution()`。
- `-ts_monitor_solution binary[:filename]` - 每次迭代时将解保存到二进制文件，调用 `TSMonitorSolution()`。解查看器也支持其他可感知时间信息的格式，例如 `-ts_monitor_solution cgns:sol.cgns`。添加 `-ts_monitor_solution_interval 10` 可每 10 个时间步输出一次解；使用 `-ts_monitor_solution_interval -1` 则仅在时间循环结束时输出数据。
- `-ts_monitor_solution_vtk filename-%03D.vts` - 每次迭代时将解保存到 VTK 格式文件，调用 `TSMonitorSolutionVTK()`。


(sec_ts_error_control)=

## 可变时间步长的误差控制

PETSc 中的大多数时间步进方法都提供误差估计和误差控制机制。该机制通过调整时间步长，使误差保持在用户指定的绝对和相对容差范围内。负责误差控制的 PETSc 对象是 `TSAdapt`。下表列出了可用的 `TSAdapt` 类型。

:::{list-table} `TSAdapt`：可用的自适应控制器
:name: tab_adaptors
:header-rows: 1

* - ID
  - 名称
  - 说明
* - `TSADAPTNONE`
  - `none`
  - 不进行自适应
* - `TSADAPTBASIC`
  - `basic`
  - 默认的自适应控制器
* - `TSADAPTGLEE`
  - `glee`
  - 基本自适应控制器的扩展，将 ${\rm Tol}_{\rm A}$ 和 ${\rm Tol}_{\rm R}$ 作为独立准则处理。如果积分器（例如 `TSGLEE`）提供全局误差信息，该控制器也可控制全局误差
* - `TSADAPTDSP`
  - `dsp`
  - 基于数字信号处理的时间步长自适应控制器
:::

使用 `TSADAPTBASIC`（默认适配器）时，用户通常通过调用 `TSSetTolerances()`，或在命令行中指定 `-ts_atol` 和 `-ts_rtol`，设置所需的绝对误差容差 ${\rm Tol}_{\rm A}$ 和相对误差容差 ${\rm Tol}_{\rm R}$。误差估计基于局部截断误差。每一步中，算法都会检查估计的局部截断误差是否满足用户指定的容差，并据此计算下一步的步长。对于多级方法，局部截断误差通过比较解 $y$ 与低一阶的近似解 $\widehat{y}$ 得到，其中方法的阶数为 $p$，而 $\widehat{y}$ 的阶数为 $\widehat{p}=p-1$。

自适应控制器在第 $n$ 步计算容差水平

$$
\begin{aligned}
Tol_n(i)&=&{\rm Tol}_{\rm A}(i) +  \max(y_n(i),\widehat{y}_n(i)) {\rm Tol}_{\rm R}(i)\,,\end{aligned}
$$

并据此计算可接受误差水平

$$
\begin{aligned}
\rm wlte_n&=& \frac{1}{m} \sum_{i=1}^{m}\sqrt{\frac{\left\|y_n(i)
  -\widehat{y}_n(i)\right\|}{Tol(i)}}\,,\end{aligned}
$$

其中误差按分量计算，$m$ 是 $y$ 的维数，且 `-ts_adapt_wnormtype` 的值为 `2`（默认值）。如果 `-ts_adapt_wnormtype` 的值为 `infinity`（最大范数），则

$$
\begin{aligned}
\rm wlte_n&=& \max_{1\dots m}\frac{\left\|y_n(i)
  -\widehat{y}_n(i)\right\|}{Tol(i)}\,.\end{aligned}
$$

当 $\rm wlte\le 1.0$ 时，误差满足容差要求。

根据此误差估计，下一步的步长按下式确定：

$$
\begin{aligned}
 \Delta t_{\rm new}(t)&=&\Delta t_{\rm{old}} \min(\alpha_{\max},
 \max(\alpha_{\min}, \beta (1/\rm wlte)^\frac{1}{\widehat{p}+1}))\,,\end{aligned}
$$ (hnew)

其中，$\alpha_{\min}=$`-ts_adapt_clip`[0] 和 $\alpha_{\max}$=`-ts_adapt_clip`[1] 限制步长 $\Delta t$ 的变化幅度；$\beta<1$ 通过 `-ts_adapt_safety` 设置，用于留出一定余量以满足容差，并降低步长被拒绝的概率。

该自适应控制器按以下方式工作。完成步骤 $k$ 后，如果 $\rm wlte_{k+1} \le 1.0$，则接受该步，并根据 {eq}`hnew` 修改下一步；否则，拒绝该步，并使用在 {eq}`hnew` 中计算的步长重新执行。

(sec_ts_event)=

## 不连续性的处理

对于右端项不连续的问题，可以定义事件函数 $g(t,u)$，由 PETSc 检测并定位不连续时刻，即 $g(t,u)$ 的零点。事件通过以下事件监测例程定义：

```
TSSetEventHandler(TS ts,PetscInt nevents,PetscInt *direction,PetscBool *terminate,PetscErrorCode (*indicator)(TS,PetscReal,Vec,PetscScalar*,PetscCtx eventP),PetscErrorCode (*postevent)(TS,PetscInt,PetscInt[],PetscReal,Vec,PetscBool,PetscCtx eventP),PetscCtxeventP);
```

其中，`nevents` 表示事件数；`direction` 指定要检测的过零方向（+1 表示由负到正，-1 表示由正到负，0 表示两个方向都检测）；`terminate` 指定定位到事件后是否终止时间步进；`eventmonitor` 是用户定义的例程，用于描述事件；`postevent` 是可选的用户定义例程，用于在事件发生后执行特定操作。

`indicator()` 的参数依次为时间步上下文、当前时间、输入状态 $u$、事件函数值数组，以及可选的用户提供上下文 `eventP`。

`postevent()` 的参数依次为时间步上下文、已发生事件的数量、这些事件的索引、当前时间、输入状态 $u$、指示当前为正向求解（1）还是伴随求解（0）的布尔标志，以及可选的用户提供上下文 `eventP`。

(sec_tchem)=

## 带有限元质量矩阵的显式积分器

离散有限元问题通常具有形式 $M \dot u = G(t, u)$，其中 $M$ 为质量矩阵。此类问题可通过 `DMTSSetIFunction()` 配合隐式积分器求解。当 $M$ 非奇异（即问题是 ODE 而非 DAE）时，也可以使用显式积分器求解 $\dot u = M^{-1} G(t, u)$ 或 $\dot u = \hat M^{-1} G(t, u)$，其中 $\hat M$ 为集中质量矩阵。真实质量矩阵的逆通常是稠密矩阵，因此需要通过迭代方法求解；集中质量矩阵则为对角矩阵，例如可通过配点求积或对 $M$ 的各行求和得到。若要让 PETSc 自动创建并应用（集中）质量矩阵，先调用 `DMTSSetRHSFunction()` 指定 $G$，再通过 `DMAddField()` 和 `DMCreateDS()` 设置 `PetscFE`，然后调用 `DMTSCreateRHSMassMatrix()` 或 `DMTSCreateRHSMassMatrixLumped()`，自动创建质量矩阵以及用于应用 $M^{-1}$ 的 `KSP`。可使用 `"mass_"` 前缀配置该 `KSP`。

(section_sa)=

## 使用 TS 的 ODE 求解器进行灵敏度分析

`TS` 库提供了一个基于离散伴随模型的框架，用于分析 ODE 和 DAE 的灵敏度。求解 ODE/DAE 的过程（下文称为正向运行）可根据问题性质，选用 `TS` 中的显式或隐式求解器。目前支持的显式方法类型为 `TSRK`（Runge-Kutta），支持的隐式方法类型为 `TSTHETA`，包括 `TSBEULER` 和 `TSCN`。

### 使用离散伴随方法

考虑 ODE/DAE

$$
F(t,y,\dot{y},p) = 0, \quad y(t_0)=y_0(p) \quad t_0 \le t \le t_F
$$

以及代价函数

$$
\Psi_i(y_0,p) = \Phi_i(y_F,p) + \int_{t_0}^{t_F} r_i(y(t),p,t)dt \quad i=1,...,n_\text{cost}.
$$

PETSc 的 `TSAdjoint` 例程可计算

$$
\frac{\partial \Psi_i}{\partial y_0} = \lambda_i
$$

以及

$$
\frac{\partial \Psi_i}{\partial p} = \mu_i + \lambda_i (\frac{\partial y_0}{\partial p}).
$$

执行离散伴随灵敏度分析时，首先像常规正向运行那样设置 `TS` 对象，但还需额外调用一次

```
TSSetSaveTrajectory(TS ts),
```

然后按通常方式调用 `TSSolve()`。

必须创建两个各含 $n_\text{cost}$ 个向量的数组，分别存放 $\lambda$ 和 $\mu$。（如果没有参数 $p$，$\mu$ 数组可以设为 `NULL`。）每个 $\lambda$ 向量的维度和并行布局都必须与 ODE 的解向量相同；每个 $\mu$ 向量的维度为 $p$。当 $p$ 较小时，通常所有分量都存放在第一个 MPI 进程上，其他进程上的向量为空。$\lambda_i$ 和 $\mu_i$ 应分别初始化为 $d\Phi_i/dy|_{t=t_F}$ 和 $d\Phi_i/dp|_{t=t_F}$。然后调用

```
TSSetCostGradients(TS ts,PetscInt numcost, Vec *lambda,Vec *mu);
```

其中，`numcost` 表示 $n_\text{cost}$。如果 $F()$ 依赖于 $p$，还必须提供雅可比 $-F_p$，调用

```
TSSetRHSJacobianP(TS ts,Mat Amat,PetscErrorCode (*fp)(TS,PetscReal,Vec,Mat,PetscCtx),PetscCtx ctx)
```

或

```
TSSetIJacobianP(TS ts,Mat Amat,PetscErrorCode (*fp)(TS,PetscReal,Vec,Vec,PetscReal,Mat,PetscCtx),PetscCtx ctx)
```

也可以两者都调用，具体取决于定义 ODE 时采用的形式。如果两者都调用，必须为它们提供不同的矩阵，因为这两个矩阵分别存储参数雅可比中的不同项。

函数 `fp()` 的参数依次为时间步上下文、当前时刻、$y$ 以及可选的用户上下文。

如果代价函数中含有积分项，即 $r$ 非零，可以将该项转化为另一个 ODE，并将其与原 ODE 增广。要计算该积分，需调用以下函数创建一个子 `TS`，用于计算积分目标：

```
TSCreateQuadratureTS(TS ts,PetscBool fwd,TS *quadts);
```

并通过以下函数提供 ODE 的右端项函数，以计算被积函数 $r$：

```
TSSetRHSFunction(TS quadts,Vec R,PetscErrorCode (*rf)(TS,PetscReal,Vec,Vec,PetscCtx),PetscCtxctx)
```

与原 ODE 的设置类似，也可以提供被积函数的雅可比：

```
TSSetRHSJacobian(TS quadts,Vec DRDU,Vec DRDU,PetscErrorCode (*drdyf)(TS,PetscReal,Vec,Vec*,PetscCtx),PetscCtxctx)
TSSetRHSJacobianP(TS quadts,Vec DRDU,Vec DRDU,PetscErrorCode (*drdyp)(TS,PetscReal,Vec,Vec*,PetscCtx),PetscCtxctx)
```

其中，$\mathrm{drdyf}= dr /dy$，$\mathrm{drdpf} = dr /dp$。由于积分项是代价函数的加项，其梯度信息将计入 $\lambda$ 和 $\mu$。

最后，调用以下函数启动反向求解：

```
TSAdjointSolve(TS ts).
```

调用以下函数可以获取积分项的值：

```
TSGetCostIntegral(TS ts,Vec *q).
```

也可以直接访问 `quadts` 使用的解向量。

如果在调用 `TSSolve()` 之前调用了 `TSSetCostGradients()` 和 `TSSetCostIntegrand()`，则可以通过 `TSCreateQuadratureTS()` 的第二个参数选择在正向运行期间（即 `TSSolve()` 内）还是反向运行期间（即 `TSAdjointSolve()` 内）计算积分项。注意，即使不使用伴随求解器，也可以计算该积分。

为了更好地说明如何使用伴随求解器，下面介绍一个简单示例，对应于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/ex3sa.c.html">TS Power Grid Tutorial ex3sa</a>。
该问题研究电力系统在可能发生短路、发电机故障、输电线路故障或负荷丢失等情况下的动态安全性。动态安全约束包括以离散微分方程表示的等式约束，以及对系统轨迹施加边界的不等式约束。系统的控制方程为

$$
\begin{aligned}
    \phi' &= &\omega_B (\omega - \omega_S)  \\
    2H/\omega_S \, \omega' & =& p_m - p_{max} sin(\phi) -D (\omega - \omega_S), \quad t_0 \leq t \leq t_F,\end{aligned}
$$

其中，$\phi$ 表示相角，$\omega$ 表示频率。

在初始时刻 $t_0$，初始条件为

$$
\begin{aligned}
\phi(t_0) &=& \arcsin \left( p_m / p_{max} \right), \\
w(t_0) & =& 1.\end{aligned}
$$

当系统正常运行时，$p_{max}$ 为正数。在故障发生或清除等事件期间，$p_{max}$ 会暂时变为 $0$，故障修复后则恢复为原值。目标是在满足上述 ODE 约束且所有时刻均有 $\phi<\phi_S$ 的条件下，最大化 $p_m$。为处理这一不等式约束，我们希望计算代价函数关于参数 $p_m$ 的灵敏度：

$$
\Psi(p_m,\phi) = -p_m + c \int_{t_0}^{t_F} \left( \max(0, \phi - \phi_S ) \right)^2 dt
$$

$numcost$ 为 $1$，因为代价函数是标量。

求解 ODE 时，PETSc 要求用户提供函数来计算系统 $F(t,y,\dot{y},p)$（通过 `TSSetIFunction()` 设置）及其对应的雅可比矩阵 $F_y + \sigma F_{\dot y}$（通过 `TSSetIJacobian()` 设置）。这里的解状态为 $y=[ \phi \;  \omega ]^T$。进行灵敏度分析时，需要通过 `TSSetRHSJacobianP()` 提供计算 $\mathrm{f}_p=[0 \; 1]^T$ 的例程；还需要通过 `TSSetCostIntegrand()` 提供三个例程，分别计算被积函数 $r=c \left( \max(0, \phi - \phi_S ) \right)^2$、$r_p = [0 \; 0]^T$ 和 $r_y= [ 2 c \left( \max(0, \phi - \phi_S ) \right) \; 0]^T$。

进行伴随计算时，在终止时刻 $t_F$，将 $\lambda$ 和 $\mu$ 分别初始化为 $[ 0 \;  0 ]^T$ 和 $[-1]$。调用 `TSAdjointSolve()` 后，代价函数关于初始条件的灵敏度可直接由时刻 $t_0$ 的灵敏度变量 $\lambda$ 得到。用户还可按下式计算代价函数关于参数 $p_m$ 的灵敏度：

$$
\frac{\mathrm{d} \Psi}{\mathrm{d} p_m} = \mu(t_0) + \lambda(t_0)  \frac{\mathrm{d} \left[ \phi(t_0) \; \omega(t_0) \right]^T}{\mathrm{d} p_m}  .
$$

对于显式方法，正向求解时可能不需要提供雅可比矩阵 $F_u$，但反向求解仍需要该矩阵，因此必须调用

```
TSSetRHSJacobian(TS ts,Mat Amat, Mat Pmat,PetscErrorCode (*f)(TS,PetscReal,Vec,Mat,Mat,PetscCtx),PetscCtxfP);
```

示例包括：

- 针对 ODE 问题，采用显式和隐式时间步进方法进行离散伴随灵敏度分析：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20adj.c.html">TS Tutorial ex20adj</a>,
- 使用离散伴随模型求解优化问题：对非刚性 ODE 使用 ERK 方法，对刚性 DAE 使用 Theta 方法：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20opt_ic.c.html">TS Tutorial ex20opt_ic</a>
  以及
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20opt_p.c.html">TS Tutorial ex20opt_p</a>,
- 对 ODE 约束优化问题，使用 Theta 方法的离散伴随模型处理含积分项的代价函数：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/ex3opt.c.html">TS Power Grid Tutorial ex3opt</a>,
- 针对含不连续点的 DAE，采用 Crank-Nicolson 方法进行离散伴随灵敏度分析：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/stability_9bus/ex9busadj.c.html">TS Power Grid Stability Tutorial ex9busadj</a>,
- 对 DAE 约束优化问题，使用 Crank-Nicolson 方法的离散伴随模型处理含积分项的代价函数：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/stability_9bus/ex9busopt.c.html">TS Power Grid Tutorial ex9busopt</a>,
- 针对 PDE 问题，采用 Crank-Nicolson 方法进行离散伴随灵敏度分析：
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/advection-diffusion-reaction/ex5adj.c.html">TS Advection-Diffusion-Reaction Tutorial ex5adj</a>.

### 检查点

离散伴随模型需要状态值（对于多阶段时间步进方法，还需要各阶段的值），以便在伴随（反向）计算过程中评估雅可比矩阵。默认情况下，PETSc 会将完整轨迹以二进制文件的形式存储到磁盘；每个文件包含一个时间步的信息，包括状态、时间，以及可选的阶段值。也可以使用选项 `-ts_trajectory_type memory` 将轨迹存储在内存中。不过，对于大规模问题和长时间积分，内存容量可能不足。

要解决这一问题，需要采用检查点方案：在选定的时间步存储检查点，并重新计算缺失的信息。PETSc 的 `TSTrajectory` 使用 `revolve` 库生成最优的检查点调度，在可用检查点数量受限时尽量减少重计算次数。可使用以下选项指定可用检查点的数量：
`-ts_trajectory_max_cps_ram [maximum number of checkpoints in RAM]`
注意，一个检查点对应一个时间步。

`revolve` 库还提供一种最优的多阶段检查点方案，同时使用内存和磁盘存储检查点。若同时使用以下两个选项，PETSc 会自动选择该方案：
`-ts_trajectory_max_cps_ram [maximum number of checkpoints in RAM]`
`-ts_trajectory_max_cps_disk [maximum number of checkpoints on disk]`

下面列出其他一些有用的选项。

- `-ts_trajectory_view` 输出重计算的总次数；
- `-ts_monitor` 和 `-ts_adjoint_monitor` 可用于监视伴随计算流程的进度；
- `-ts_trajectory_type visualization` 可用于保存完整轨迹以供可视化。该选项保存解和时间，但不保存阶段值。生成的二进制文件可通过脚本 `$PETSC_DIR/share/petsc/matlab/PetscReadBinaryTrajectory.m` 读入 MATLAB。

(sec_sundials)=

## 在 PETSc 中使用 Sundials

Sundials 是由 LLNL 的 Hindmarsh 等人开发的并行 ODE 求解器。`TS` 库提供了一个接口，可直接在 PETSc 中使用 Sundials 的 CVODE 组件。（有关如何配置 PETSc 以使用 Sundials，请参见安装指南：`installation/index.htm`。）

要使用 Sundials 积分器，请调用

```
TSSetType(TS ts,TSType TSSUNDIALS);
```

也可以使用命令行选项 `-ts_type` `sundials`。

Sundials 的 CVODE 求解器提供两类主要积分方法：Adams 法和 BDF（后向差分公式）法。可以通过以下方式选择：

```
TSSundialsSetType(TS ts,TSSundialsLmmType [SUNDIALS_ADAMS,SUNDIALS_BDF]);
```

也可以使用命令行选项 `-ts_sundials_type (adams|bdf)` 进行选择。默认使用 BDF。

Sundials 的非线性求解器不使用 PETSc 的 `SNES` 库，因此无法通过 `SNES` 设置非线性求解器选项。Sundials 使用的则是 PETSc `PC` 包中的预条件器，可通过以下方式访问：

```
TSSundialsGetPC(TS ts,PC *pc);
```

随后，用户可以直接设置预条件器选项；也可以使用常规运行时选项 `-pc_xxx`。

最后，可以通过以下方式设置 Sundials 的容差：

```
TSSundialsSetTolerance(TS ts,double abs,double rel);
```

其中，`abs` 表示绝对容差，`rel` 表示相对容差。

其他 PETSc-Sundials 选项包括

```
TSSundialsSetGramSchmidtType(TS ts,TSSundialsGramSchmidtType type);
```

其中，`type` 可以是 `SUNDIALS_MODIFIED_GS` 或
`SUNDIALS_CLASSICAL_GS`。也可以通过选项数据库中的
`-ts_sundials_gramschmidt_type (modified|classical)` 进行设置。

还可以使用以下例程：

```
TSSundialsSetMaxl(TS ts,PetscInt restart);
```

设置 GMRES 使用的 Krylov 子空间中的向量数。也可以在选项数据库中通过 `-ts_sundials_maxl` 指定 `maxl`。

## 在 PETSc 中使用 TChem

TChem [^id7] 最初由 Sandia National Laboratory 开发，可读取 CHEMKIN [^id8] 数据文件，并计算反应 ODE 系统的右端函数及其 Jacobian。要使用 PETSc 的 ODE 求解器求解这类系统，首先在配置 PETSc 时添加 `--download-tchem` 选项。目前提供了两个使用示例：一个模拟单个单元中的反应，另一个模拟带周期边界条件、所有组分均发生扩散的“人工”一维问题。这两个示例分别是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/extchem.c.html">The TS tutorial extchem</a>
和
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/extchemfield.c.html">The TS tutorial extchemfield</a>。

[^id5]: 若矩阵 $F_{\dot{u}}(t) = \partial F / \partial \dot{u}$ 非奇异，则该系统是一个 ODE，可以将其变换为标准显式形式；但这种变换未必能带来高效的算法。

[^id6]: PETSc 会自动将提供的函数转换为相应的形式。

[^id7]: [bitbucket.org/jedbrown/tchem](https://bitbucket.org/jedbrown/tchem)

[^id8]: [en.wikipedia.org/wiki/CHEMKIN](https://en.wikipedia.org/wiki/CHEMKIN)

```{raw} html
<hr>
```

# 使用伪时间步进求解稳态问题

**简单示例：** `TS` 提供了通用的伪时间步进实现，可在每个物理网格点使用不同的时间步长。例如，我们可以不直接求解稳态问题

$$
G(u) = 0,
$$

可以改用伪瞬态延拓，通过求解

$$
u_t = G(u).
$$

采用时间差分

$$
u_t \doteq \frac{{u^{n+1}} - {u^{n}} }{dt^{n}}
$$

采用后向欧拉法，可得到一系列伪时间步上的非线性方程：

$$
\frac{1}{dt^n} B (u^{n+1} - u^{n} ) = G(u^{n+1}).
$$

对于这个问题，用户必须提供 $G(u)$、时间步长 $dt^{n}$ 和左端矩阵 $B$。如果时间步长与位置无关且 $B$ 是单位矩阵，也可以提供一个标量时间步长。此外，用户还可以选择提供 $G(u)$ 的雅可比矩阵。

更一般地，伪时间步进也可用于瞬态形式为下式的隐式 ODE 和 DAE：

$$
F(u,\dot{u}) = 0.
$$

使用伪时间步进求解稳态问题时，按以下步骤进行。

- 使用以下例程提供函数 `G(u)`：

  ```
  TSSetRHSFunction(TS ts,Vec r,PetscErrorCode (*f)(TS,PetscReal,Vec,Vec,PetscCtx),PetscCtxfP);
  ```

  函数 `f()` 的参数依次为时间步上下文、当前时间、函数输入、函数输出，以及（可选的）用户提供的上下文变量 `fP`。

- 提供 `G(u)` 的（近似）雅可比矩阵，并提供一个在每次牛顿迭代中计算该矩阵的函数。使用以下命令设置：

  ```
  TSSetRHSJacobian(TS ts,Mat Amat, Mat Pmat,PetscErrorCode (*f)(TS,PetscReal,Vec,Mat,Mat,PetscCtx),PetscCtxfP);
  ```

  函数 `f()` 的参数依次为时间步上下文、当前时间、用于计算雅可比矩阵的点、（近似）雅可比矩阵、用于构造预条件器的另一个（近似）雅可比矩阵，以及（可选的）用户上下文 `fP`。用户必须以矩阵形式提供雅可比矩阵；因此，若采用无矩阵方法，则必须创建一个 `MATSHELL` 矩阵。

此外，用户还必须提供计算伪时间步长的例程。具体接口取决于伪时间步长是在整个网格上保持恒定，还是随空间位置变化。

- 对于与位置无关的伪时间步进，使用以下例程：

  ```
  TSPseudoSetTimeStep(TS ts,PetscInt(*dt)(TS,PetscReal*,PetscCtx),PetscCtx dtctx);
  ```

  函数 `dt` 由用户提供，用于计算
  下一个伪时间步长。默认情况下，可将
  `TSPseudoTimeStepDefault(TS,PetscReal*,PetscCtx)` 用作 `dt`。
  该例程采用以下两种策略之一更新伪时间步长。默认策略为

  $$
  dt^{n} = dt_{\mathrm{increment}} dt^{n-1} \frac{\| F(u^{n-1}) \|}{\| F(u^{n})\|}
  $$

  或采用另一种策略：

  $$
  dt^{n} = dt_{\mathrm{increment}} dt^{0} \frac{\| F(u^{0}) \|}{\| F(u^{n})\|}
  $$

  可通过调用以下函数

  ```
  TSPseudoIncrementDtFromInitialDt(TS ts);
  ```

  或使用选项 `-ts_pseudo_increment_dt_from_initial_dt` 来设置。参数
  $dt_{\mathrm{increment}}$ 的默认值为 $1.1$，可通过调用以下函数重设：

  ```
  TSPseudoSetTimeStepIncrement(TS ts,PetscReal inc);
  ```

  或使用选项 `-ts_pseudo_increment inc` 设置。

- 对于随位置变化的伪时间步进，目前尚未提供相应的接口函数。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
