(ch_ts)=

# TS：可扩展的 ODE 和 DAE 求解器

`TS` 库为求解由含时 PDE 离散化产生的 ODE 和 DAE 的可扩展求解提供了框架。

**简单示例：** 考虑 PDE

$$
u_t = u_{xx}
$$

在空间上用中心有限差分离散，得到半离散方程

$$
\begin{aligned}
          (u_i)_t & =  & \frac{u_{i+1} - 2 u_{i} + u_{i-1}}{h^2}, \\
           u_t      &  = & \tilde{A} u;\end{aligned}
$$

或在空间上用分段线性有限元近似
$u(x,t) \doteq \sum_i \xi_i(t) \phi_i(x)$ 得到
半离散方程

$$
B {\xi}'(t) = A \xi(t)
$$

现在应用后向欧拉法得到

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

$A$ 是刚度矩阵，而 $B$ 是单位矩阵，适用于
有限差分，或在有限元方法中为质量矩阵。

PETSc 用于求解含时问题的接口假定问题写成如下形式

$$
F(t,u,\dot{u}) = G(t,u), \quad u(t_0) = u_0.
$$

一般而言，这是微分代数方程（DAE）[^id5]。对于具有 FEM 中出现的非平凡质量矩阵的 ODE，隐式/DAE 接口通过让用户组装正确移位的矩阵，显著减少了为代数求解器（`SNES`/`KSP`）准备系统的开销。因此，该接口对 ODE 系统也很有用。

求解 ODE 或 DAE 时使用：

- 函数 $F(t,u,\dot{u})$

  ```
  TSSetIFunction(TS ts, Vec R, PetscErrorCode (*f)(TS, PetscReal, Vec, Vec, Vec, PetscCtx), PetscCtxfunP);
  ```

  向量 `R` 是用于存储残差的可选位置。
  函数 `f()` 的参数是时间步上下文、当前
  时间、输入状态 $u$、输入时间导数 $\dot{u}$，
  以及（可选的）用户提供上下文 `funP`。如果
  $F(t,u,\dot{u}) = \dot{u}$ 则无需调用此
  函数。

- 函数 $G(t,u)$，如果它非零，则提供
  函数

  ```
  TSSetRHSFunction(TS ts, Vec R, PetscErrorCode (*f)(TS, PetscReal, Vec, Vec, PetscCtx), PetscCtxfunP);
  ```

- 雅可比


  $\sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n)$

  如果使用全隐式或半隐式（IMEX）方法，还可以
  提供适当的（近似）雅可比矩阵


  $F()$

  .

  ```
  TSSetIJacobian(TS ts, Mat A, Mat B, PetscErrorCode (*fjac)(TS, PetscReal, Vec, Vec, PetscReal, Mat, Mat, PetscCtx), PetscCtx jacP);
  ```

  函数 `fjac()` 的参数是时间步上下文、
  当前时间、输入状态 $u$、输入导数
  $\dot{u}$、输入移位 $\sigma$、矩阵 $A$，
  用于构造预条件器的矩阵 $B$，以及（可选的）用户提供的
  上下文 `jacP`。

  非线性系统所需的雅可比，根据链式法则，为

  $$
  \begin{aligned}
      \frac{d F}{d u^n} &  = &  \frac{\partial F}{\partial \dot{u}}|_{u^n} \frac{\partial \dot{u}}{\partial u}|_{u^n} + \frac{\partial F}{\partial u}|_{u^n}.\end{aligned}
  $$

  对于任何 ODE 积分方法，$\dot{u}$ 的近似
  关于 $u^n$ 是线性的，因此
  $\frac{\partial \dot{u}}{\partial u}|_{u^n} = \sigma$，其中
  移位 $\sigma$ 取决于 ODE 积分器和时间步，
  但不取决于被积分的函数。因此

  $$
  \begin{aligned}
      \frac{d F}{d u^n} &  = &    \sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n).\end{aligned}
  $$

  这解释了为什么用户提供的雅可比采用给定形式以适用于
  所有积分方法。推导该公式的等价方式是
  注意到

  $$
  F(t^n,u^n,\dot{u}^n) = F(t^n,u^n,w+\sigma \, u^n)
  $$

  其中 $w$ 是先前时间解的某种线性组合
  $u$ 的，因此

  $$
  \frac{d F}{d u^n} = \sigma F_{\dot{u}}(t^n,u^n,\dot{u}^n) + F_u(t^n,u^n,\dot{u}^n)
  $$

  再次根据链式法则。

  例如，考虑将后向欧拉法应用于 ODE
  $F(t, u, \dot{u}) = \dot{u} - f(t, u)$，其中
  $\dot{u} = (u^n - u^{n-1})/\delta t$ 且
  $\frac{\partial \dot{u}}{\partial u}|_{u^n} = 1/\delta t$
  得到

  $$
  \begin{aligned}
      \frac{d F}{d u^n} & = &   (1/\delta t)F_{\dot{u}} + F_u(t^n,u^n,\dot{u}^n).\end{aligned}
  $$

  但 $F_{\dot{u}} = 1$，在这种特殊情况下，得到
  预期的雅可比 $I/\delta t - f_u(t,u^n)$。

- 雅可比

  $G_u$

  如果使用全隐式方法且该函数

  $G()$

   被
  提供，则还可以提供适当的（近似）
  雅可比矩阵

  $G()$.
  

  ```
  TSSetRHSJacobian(TS ts, Mat A, Mat B, 
  PetscErrorCode (*fjac)(TS, PetscReal, Vec, Mat, Mat, PetscCtx), PetscCtx jacP);
  ```

  函数 `fjac()` 的参数是时间步上下文、
  当前时间、输入状态 $u$、矩阵 $A$，
  用于构造预条件器的矩阵 $B$，以及（可选的）用户提供的
  上下文 `jacP`。

为你的问题提供适当的 $F()$ 和 $G()$，可以轻松在运行时在显式、半隐式
（IMEX）和全隐式方法之间切换。

(sec_ts_basic)=

## 基本 TS 选项

用户首先使用以下命令创建 `TS` 对象

```
int TSCreate(MPI_Comm comm,TS *ts);
```

```
int TSSetProblemType(TS ts,TSProblemType problemtype);
```

`TSProblemType` 是 `TS_LINEAR` 或 `TS_NONLINEAR` 之一。

要为求解 ODE 设置 `TS`，必须使用以下命令设置 ODE 的“初始条件”

```
TSSetSolution(TS ts, Vec initialsolution);
```

可以使用例程设置求解方法

```
TSSetType(TS ts,TSType type);
```

当前支持的一些类型有 `TSEULER`、`TSRK`（Runge-Kutta）、`TSBEULER`、`TSCN`（Crank-Nicolson）、`TSTHETA`、`TSGLLE`（广义线性）和 `TSPSEUDO`。它们也可以通过选项数据库选项 `-ts_type euler, rk, beuler, cn, theta, gl, pseudo, sundials, eimex, arkimex, rosw` 设置。可用方法列表见 {any}`integrator_table`。

使用以下命令设置初始时间

```
TSSetTime(TS ts,PetscReal time);
```

可以使用以下命令更改时间步

```
TSSetTimeStep(TS ts,PetscReal dt);
```

可以使用例程确定当前时间步

```
TSGetTimeStep(TS ts,PetscReal* dt);
```

这里，“当前”指用于尝试将解从 $u^n$ 推进到 $u^{n+1}.$ 的时间步

可以设置要运行的总时间步数或总运行时间
（以先到者为准），使用以下命令

```
TSSetMaxSteps(TS ts,PetscInt maxsteps);
TSSetMaxTime(TS ts,PetscReal maxtime);
```

并使用以下命令确定最终时间附近的行为

```
TSSetExactFinalTime(TS ts,TSExactFinalTimeOption eftopt);
```

其中 `eftopt` 是以下之一：
`TS_EXACTFINALTIME_STEPOVER`、`TS_EXACTFINALTIME_INTERPOLATE` 或
`TS_EXACTFINALTIME_MATCHSTEP`。执行所请求数量的
时间步，使用

```
TSSolve(TS ts,Vec U);
```

求解调用会隐式设置时间步上下文；这可以通过以下命令显式完成

```
TSSetUp(TS ts);
```

使用以下命令销毁上下文

```
TSDestroy(TS *ts);
```

并使用以下命令查看它

```
TSView(TS ts,PetscViewer viewer);
```

可以使用以下命令代替 `TSSolve()` 迈出单个时间步

```
TSStep(TS ts);
```

(sec_imex)=

## DAE 形式

你可以在{cite}`ascherpetzold1998`或[Scholarpedia](http://www.scholarpedia.org/article/Differential-algebraic_equations)中找到关于DAE的讨论。在PETSc中，TS处理方程的半离散形式，因此空间已经被离散化。如果DAE显式依赖于坐标$x$，那么它只会作为方程的任何其他数据出现，而不是作为显式参数。因此我们有

$$
F(t, u, \dot{u}) = 0
$$

在这种形式下，只有全隐式求解器是合适的。然而，PETSc支持针对受限形式DAE的专用求解器。下面我们考虑一个ODE，它增加了变量的代数约束。

### Hessenberg 指数-1 DAE

> 这是一个半显式指数-1 DAE，其形式为

$$
\begin{aligned}
  \dot{u} &= f(t, u, z) \\
        0 &= h(t, u, z)
\end{aligned}
$$

其中 $z$ 是一个新的约束变量，且雅可比 $\frac{dh}{dz}$ 处处非奇异。我们已省略 $x$ 依赖，因为它在这里不起作用。利用雅可比矩阵的非奇异性与隐函数定理，我们可以求解 $z$，用 $u$ 表示。这意味着原则上我们可以将 $z(u)$ 代入第一个方程以得到一个简单的 ODE，即使这不是我们采用的数值过程。下面我们展示这类 DAE 可以与 IMEX 格式一起使用。

### Hessenberg 指数-2 DAE

> 该 DAE 具有形式

$$
\begin{aligned}
  \dot{u} &= f(t, u, z) \\
        0 &= h(t, u)
\end{aligned}
$$

注意约束方程 $h$ 不是约束变量 $z$ 的函数。这意味着我们不能像在指数-1情形中那样简单地求逆。我们的策略是通过时间导数将其转换为指数-1 DAE，这大致对应于指数是回到 ODE 所需导数次数的概念。如果我们将约束方程对时间求导，我们可以利用 ODE 来简化它，

$$
\begin{aligned}
        0 &= \dot{h}(t, u) \\
          &= \frac{dh}{du} \dot{u} + \frac{\partial h}{\partial t} \\
          &= \frac{dh}{du} f(t, u, z) + \frac{\partial h}{\partial t}
\end{aligned}
$$

如果雅可比 $\frac{dh}{du} \frac{df}{dz}$ 非奇异，那么我们就恰好得到一个半显式指数-1 DAE，并且我们可以再次使用 PETSc IMEX 工具来求解它。指数-2 DAE 的一个常见例子是不可压缩 Navier-Stokes 方程，因为连续性方程 $\nabla\cdot u = 0$ 不涉及压力。使用上述转换的 PETSc IMEX 则对应于应用于该方程 {cite}`colomesbadia2016` 的 Segregated Runge-Kutta 方法。

## 使用隐式-显式 (IMEX) 方法

对于“刚性”问题或具有多个时间尺度的问题，$F()$ 将使用适合刚性问题的方法隐式处理，并且
$G()$ 在使用如下 IMEX 方法时将被显式处理：
TSARKIMEX。$F()$ 通常是线性或弱非线性的，而
$G()$ 可能具有非常强的非线性，例如出现在
双曲型 PDE 的非振荡方法中。用户提供三部分信息，其 API 已在上文描述。

- “慢”部分 $G(t,u)$，使用 `TSSetRHSFunction()`。
- “刚性”部分 $F(t,u,\dot u)$，使用 `TSSetIFunction()`。
- 雅可比 $F_u + \sigma F_{\dot u}$，使用 `TSSetIJacobian()`。

如果问题是隐式的，用户需要将 `TSSetEquationType()` 设置为 `TS_EQ_IMPLICIT` 或更高；例如，
$F(t,u,\dot u) = M \dot u - f(t,u)$，其中 $M$ 不是
单位矩阵：

- 问题是隐式 ODE（通过以下方式隐式定义
  `TSSetIFunction()`）或
- 正在求解 DAE。

通过设置 `TSARKIMEXSetFullyImplicit()`，可以将 IMEX 问题表示变为隐式。注意多层预条件器（例如 `PCMG`）在完全隐式情形下将无法工作；对于任何其他需要完全隐式表述的 `TS` 类型，如果两个雅可比都指定，也同样如此。

在 PETSc 中，DAE 和 ODE 被表述为 $F(t,u,\dot{u})=G(t,u)$，其中 $F()$ 意指隐式积分，而 $G()$ 显式积分。像 $M\dot{u}=f(t,u)+g(t,u)$ 这样的 IMEX 表述要求用户提供 $M^{-1} g(t,u)$ 或求解 $g(t,u) - M x=0$ 以代替 $G(t,u)$。像 $F(t,u,\dot{u})=G(t,u)$ 这样的一般情形不适合 IMEX Runge-Kutta，但可以通过使用完全隐式方法求解。`TSARKIMEX` 的一些用例示例列于 {numref}`tab_DE_forms`，而方法列表及其性质摘要见 {any}`tab_IMEX_RK_PETSc`。

:::{list-table} `TSARKIMEX` 的用例示例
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
  - 刚性-非刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= \dot{u} - f(t,u) \\ G(t,u) &= g(t,u)\end{aligned}$
* - $M \dot{u} = f(t,u) + g(t,u)$
  - 带质量矩阵的刚性-非刚性 ODE
  - $\begin{aligned}F(t,u,\dot{u}) &= M\dot{u} - f(t,u) \\ G(t,u) &= M^{-1} g(t,u)\end{aligned}$
* - $\begin{aligned}\dot{u} &= f(t,u,z) + g(t,u,z)\\0 &= h(t,y,z)\end{aligned}$
  - 半显式指数-1 DAE
  - $\begin{aligned}F(t,u,\dot{u}) &= \begin{pmatrix}\dot{u} - f(t,u,z)\\h(t, u, z)\end{pmatrix}\\G(t,u) &= g(t,u)\end{aligned}$
* - $f(t,u,\dot{u})=0$
  - 完全隐式 ODE/DAE
  - $\begin{aligned}F(t,u,\dot{u}) &= f(t,u,\dot{u})\\G(t,u) &= 0\end{aligned}$；用户需要将 `TSSetEquationType()` 设置为 `TS_EQ_IMPLICIT` 或更高
:::

{numref}`tab_IMEX_RK_PETSc` 列出了当前可用的 IMEX Runge-Kutta 格式。对于每种方法，它给出 `-ts_arkimex_type` 名称、参考文献、总阶段数/隐式阶段数、阶数/阶段阶数、隐式稳定性性质 (IM)、刚性精度 (SA)、嵌入格式的存在性以及稠密输出 (DO)。

```{list-table} IMEX Runge-Kutta 格式
:name: tab_IMEX_RK_PETSc
:header-rows: 1

* - 名称
  - 参考文献
  - 阶段数 (IM)
  - 阶数 (阶段)
  - IM
  - SA
  - 嵌入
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

ROSW 是线性化隐式 Runge-Kutta 方法，称为 Rosenbrock W-方法。它们可以在其表述中容纳不精确的雅可比矩阵。PETSc 中可用的一系列方法列于下面的 {numref}`tab_IMEX_RosW_PETSc`。对于每种方法，它给出参考文献、总阶段数和隐式阶段数、格式阶数和阶段阶数、隐式稳定性性质 (IM)、刚性精度 (SA)、嵌入格式的存在性、稠密输出 (DO)、使用不精确雅可比矩阵的能力 (-W)，以及微分代数方程的高阶积分 (PDAE)。

```{list-table} Rosenbrock W格式
:name: tab_IMEX_RosW_PETSc
:header-rows: 1

* - TS
  - 参考文献
  - 级数（IM）
  - 阶数（级）
  - IM
  - SA
  - 嵌入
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

其中$u^{slow}$是慢分量，$u^{fast}$是快分量。快分量可以如上所述进行加性分区。因此我们希望处理$f^{slow}()$和
$f^{fast}()$显式，其他项隐式，当使用
TSARKIMEX。这通过使用以下API实现：

- `TSARKIMEXSetFastSlowSplit()`通知PETSc使用ARKIMEX求解快慢系统。
- `TSRHSSplitSetIS()`指定慢/快分量的索引集。
- `TSRHSSplitSetRHSFunction()`指定要显式处理的部分$f^{slow}()$和$f^{fast}()$。
- `TSRHSSplitSetIFunction()`和`TSRHSSplitSetIJacobian()`指定隐式部分及其雅可比矩阵。

注意，该ODE系统也可以通过隐式部分补零并使用标准IMEX方法求解。然而，需要提供全维雅可比矩阵，而快慢分裂只需要部分雅可比矩阵，这在存储和速度上更高效。

(sec_ts_glee)=

## GLEE方法

在本节中，我们描述在{cite}`constantinescu_tr2016b`中引入的具有全局误差估计的显式和隐式时间步进方法。GLEE方法的解向量是\[$y$, $\tilde{y}$\]或\[$y$,$\varepsilon$\]，其中$y$是解，
$\tilde{y}$是“辅助解”，而$\varepsilon$
是误差。`TSGLEE`使用的工作向量是$Y$ = \[$y$,$\tilde{y}$\]，或\[$y$,$\varepsilon$\]。GLEE方法由以下定义：

- $(p,r,s)$：（阶数、步数和级数），
- $\gamma$：表示全局误差比率的因子，
- $A, U, B, V$：方法系数，
- $S$：启动方法，从
  解（例如在时间积分开始时）计算工作向量，以便
  $Y = Sy$,
- $F$：最终确定从工作向量计算解的方法
  $y = FY$：用于从工作向量计算辅助
- 解$F_\text{embed}$的系数
  $\tilde{y}$：系数，用于计算估计误差
  ($\tilde{y} = F_\text{embed} Y$),
- $F_\text{error}$：用于计算估计误差的系数
  向量，来自工作向量
  ($\varepsilon = F_\text{error} Y$).
- $S_\text{error}$：根据给定的误差向量（$\varepsilon$）初始化辅助解（$\tilde{y}$ 或 $\varepsilon$）所用的系数。目前仅实现了 $r = 2$ 的情形。有 $y_\text{aux} =
  S_{error}[0] \varepsilon + S_\text{error}[1] y$，其中 $y_\text{aux}$ 是工作向量 $Y$ 的第二个分量。

这些方法有两种数学上等价的表述：同时推进两个分量（“$y\tilde{y}$ 形式”），或同时推进解及其估计误差（“$y\varepsilon$ 形式”）。`TSGLEE` 不显式指定这两种形式，而是由 $B, U, S, F, F_{embed}$ 和 $F_{error}$ 的具体取值决定采用 $y\tilde{y}$ 形式还是 $y\varepsilon$ 形式。

该 `TS` 方法使用的 API 包括：

- `TSGetSolutionComponents`：获取工作向量的所有解分量。

  ```
  PetscCall(TSGetSolutionComponents(TS, int*, Vec*))
  ```

  首次调用时将最后一个参数设为 `NULL`，以获取工作向量 $Y$ 的分量总数（即 $r$，而不是 $r-1$），然后再次调用以获取第 $i$ 个解分量。

- `TSGetAuxSolution`：返回辅助解
  $\tilde{y}$（计算为$F_\text{embed} Y$）

  ```
  PetscCall(TSGetAuxSolution(TS, Vec*))
  ```

- `TSGetTimeError`：返回估计误差向量
  $\varepsilon$（计算为$F_\text{error} Y$，如果
  如果$n=0$）
  $n=-1$：初始化辅助解

  ```
  PetscCall(TSGetTimeError(TS, PetscInt n, Vec*))
  ```

- `TSSetTimeError`：初始化辅助解
  （$\tilde{y}$或$\varepsilon$），用于指定的初始
  误差。

  ```
  PetscCall(TSSetTimeError(TS, Vec))
  ```

局部误差估计为$\varepsilon(n+1)-\varepsilon(n)$。这用于误差控制。$y\tilde{y}$ GLEE中的误差为
$\varepsilon(n) = \frac{1}{1-\gamma} (\tilde{y}(n) - y(n))$.

注意$y$和$\tilde{y}$被报告给`TSAdapt`
`basic`（`TSADAPTBASIC`），因此它将局部误差计算为
$\varepsilon_{loc} = (\tilde{y} -
y)$. However, the actual local error is $\varepsilon_{loc} = \varepsilon_{n+1} - \varepsilon_n = \frac{1}{1-\gamma} [(\tilde{y} - y)_{n+1} - (\tilde{y} - y)_n]$。

{numref}`tab_IMEX_GLEE_PETSc`列出了当前可用的具有全局误差估计{cite}`constantinescu_tr2016b`的GL方案。

```{list-table} 参考文献
:name: tab_IMEX_GLEE_PETSc
:header-rows: 1

* - TS
  - IM/EX
  - 形式
  - $(p,r,s)$
  - $\gamma$
  - 备注
  - 基于后向欧拉法
* - `TSGLEEi1`
  - `BE1`
  - IM
  - $(1,3,2)$
  - $0.5$
  - $y\varepsilon$
  - 使用全隐式方法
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

要使用像`TSTHETA`、`TSBDF`或`TSDIRK`这样的全隐式方法，要么提供$F()$的雅可比矩阵（以及$G()$，如果提供了$G()$），要么使用提供着色的`DM`，以便通过有限差分高效计算雅可比矩阵。

## 显式欧拉和Runge-Kutta方法要求ODE具有以下形式

显式Euler和Runge-Kutta方法要求ODE具有形式

$$
\dot{u} = G(u,t).
$$

`TSSetRHSFunction()`（只要提供给
`TSSetIFunction()`（只要提供给
`TSSetIFunction()`的函数等价于$\dot{u} + \tilde{F}(t,u)$）
但无需提供雅可比矩阵。[^id6]

具有可变时间步长的显式Runge-Kutta时间步进器是标准Runge-Kutta方法及其嵌入方法的一种实现。每个时间步的误差使用Runge-Kutta方法及其嵌入方法的解来计算（使用差值的2-范数）。默认方法是$3$阶Bogacki-Shampine方法，带有$2$阶嵌入方法（`TSRK3BS`）。其他可用方法是$5$阶Fehlberg RK方案，带有一个
$4$阶嵌入式方法（`TSRK5F`），
$5$阶Dormand-Prince RK方案，带有$4$阶
嵌入式方法（`TSRK5DP`），$5$阶Bogacki-Shampine RK方案，带有$4$阶嵌入式方法（`TSRK5BS`，以及$6$阶、$7$阶和$8$阶稳健Verner RK方案，分别带有$5$阶、$6$阶和$7$阶嵌入式方法（`TSRK6VR`、`TSRK7VR`、`TSRK8VR`）。变时间步长不能用于没有嵌入式方法的RK方案（`TSRK1FE` - $1$阶，$1$级前向Euler，`TSRK2A` - $2$阶，$2$级RK方案，`TSRK3` - $3$阶，$3$级RK方案，
`TSRK4` - $4$阶，$4$级RK方案）。

## 特殊情况

- $\dot{u} = A u.$ 先计算矩阵 $A$，然后调用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetRHSFunction(ts,NULL,TSComputeRHSFunctionLinear,NULL);
  TSSetRHSJacobian(ts,A,A,TSComputeRHSJacobianConstant,NULL);
  ```

  或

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

  其中 `YourComputeRHSJacobian()` 是您提供的函数，它
  计算 $A$ 作为时间的函数。或者使用

  ```
  TSSetProblemType(ts,TS_LINEAR);
  TSSetIFunction(ts,NULL,TSComputeIFunctionLinear,NULL);
  TSSetIJacobian(ts,A,A,YourComputeIJacobian, &appctx);
  ```

## 监控和可视化解

- `-ts_monitor` - 每次迭代时打印时间和时间步长。
- `-ts_adapt_monitor` - 打印有关时间步长的信息
  每次迭代时的自适应计算。
- `-ts_monitor_lg_timestep` - 绘制每个时间步长的大小，
  `TSMonitorLGTimeStep()`.
- `-ts_monitor_lg_solution` - 对于仅包含少量分量的ODE
  （不是由PDE离散化产生的）将解绘制为
  时间的函数，`TSMonitorLGSolution()`。
- `-ts_monitor_lg_error` - 对于仅包含少量分量的ODE，绘制
  误差作为时间的函数，仅当提供 `TSSetSolutionFunction()`
  时，`TSMonitorLGError()`。
- `-ts_monitor_draw_solution` - 在每次迭代时绘制解，
  `TSMonitorDrawSolution()`.
- `-ts_monitor_draw_error` - 仅在每次迭代时绘制误差
  如果提供了 `TSSetSolutionFunction()`，
  `TSMonitorDrawSolution()`.
- `-ts_monitor_solution binary[:filename]` - 在每个
  迭代中保存到二进制文件，`TSMonitorSolution()`。解查看器可处理
  其他时间感知格式，例如 `-ts_monitor_solution cgns:sol.cgns`，
  并且可以通过添加以下内容每10个时间步输出一个解
  `-ts_monitor_solution_interval 10`。使用 `-ts_monitor_solution_interval -1`
  仅在时间循环结束时输出数据。
- `-ts_monitor_solution_vtk filename-%03D.vts` - 保存解
  在每次迭代时保存到vtk格式的文件中，
  `TSMonitorSolutionVTK()`.


(sec_ts_error_control)=

## 通过可变时间步长进行误差控制

PETSc中可用的大多数时间步进方法具有误差估计和误差控制机制。该机制通过改变步长来实现，以维持用户指定的绝对和相对容差。负责误差控制的PETSc对象是
`TSAdapt`。可用的 `TSAdapt` 类型列在下表中。

:::{list-table} `TSAdapt`：可用的适配器
:name: tab_adaptors
:header-rows: 1

* - ID
  - 名称
  - 注释
* - `TSADAPTNONE`
  - `none`
  - 无自适应
* - `TSADAPTBASIC`
  - `basic`
  - 默认适配器
* - `TSADAPTGLEE`
  - `glee`
  - 基本适配器的扩展，将 ${\rm Tol}_{\rm A}$ 和 ${\rm Tol}_{\rm R}$ 作为单独准则处理。如果积分器（例如 `TSGLEE`）提供此信息，它还可以控制全局误差
* - `TSADAPTDSP`
  - `dsp`
  - 基于数字信号处理的时间步进自适应控制器
:::

使用 `TSADAPTBASIC`（默认）时，用户通常提供所需的绝对 ${\rm Tol}_{\rm A}$ 或相对
${\rm Tol}_{\rm R}$ 误差容差，通过调用
`TSSetTolerances()`，或在命令行中使用选项 `-ts_atol`
以及 `-ts_rtol`。误差估计基于局部截断误差，因此对于每一步，算法都会验证估计的局部截断误差是否满足用户提供的容差，并计算要采用的新步长。对于多级方法，局部截断误差通过将解 $y$ 与较低阶的 $\widehat{p}=p-1$ 近似 $\widehat{y}$ 进行比较来获得，其中
$p$ 是方法的阶数，而 $\widehat{p}$ 是阶数
$\widehat{y}$ 的阶数。

自适应控制器在步骤 $n$ 计算容差水平

$$
\begin{aligned}
Tol_n(i)&=&{\rm Tol}_{\rm A}(i) +  \max(y_n(i),\widehat{y}_n(i)) {\rm Tol}_{\rm R}(i)\,,\end{aligned}
$$

并形成可接受的误差水平

$$
\begin{aligned}
\rm wlte_n&=& \frac{1}{m} \sum_{i=1}^{m}\sqrt{\frac{\left\|y_n(i)
  -\widehat{y}_n(i)\right\|}{Tol(i)}}\,,\end{aligned}
$$

其中误差按分量计算，$m$ 是 $y$ 的维度，`-ts_adapt_wnormtype` 是 `2`（默认）。如果
`-ts_adapt_wnormtype` 是 `infinity`（最大范数），则

$$
\begin{aligned}
\rm wlte_n&=& \max_{1\dots m}\frac{\left\|y_n(i)
  -\widehat{y}_n(i)\right\|}{Tol(i)}\,.\end{aligned}
$$

当 $\rm wlte\le 1.0$ 时，误差容差得到满足。

下一个步长基于此误差估计，并由下式确定

$$
\begin{aligned}
 \Delta t_{\rm new}(t)&=&\Delta t_{\rm{old}} \min(\alpha_{\max},
 \max(\alpha_{\min}, \beta (1/\rm wlte)^\frac{1}{\widehat{p}+1}))\,,\end{aligned}
$$ (hnew)

其中 $\alpha_{\min}=$`-ts_adapt_clip`[0] 和
$\alpha_{\max}$=`-ts_adapt_clip`[1] 使变化保持在
$\Delta t$ 的某因子范围内，并且 $\beta<1$ 是
通过 `-ts_adapt_safety` 选择，以便存在一定余量使容差得到满足，并降低拒绝概率。

该自适应控制器按以下方式工作。完成步骤 $k$ 后，如果 $\rm wlte_{k+1} \le 1.0$，则接受该步，并根据 {eq}`hnew` 修改下一步；否则，拒绝该步，并使用在 {eq}`hnew` 中计算的步长重新执行。

(sec_ts_event)=

## 不连续性的处理

对于涉及不连续右端的问题，可以设置“事件”函数 $g(t,u)$，供PETSc检测并定位不连续时刻（$g(t,u)$ 的零点）。事件可通过事件监控例程定义

```
TSSetEventHandler(TS ts,PetscInt nevents,PetscInt *direction,PetscBool *terminate,PetscErrorCode (*indicator)(TS,PetscReal,Vec,PetscScalar*,PetscCtx eventP),PetscErrorCode (*postevent)(TS,PetscInt,PetscInt[],PetscReal,Vec,PetscBool,PetscCtx eventP),PetscCtxeventP);
```

这里，`nevents` 表示事件数量，`direction` 设置要为事件检测的过零类型（+1 表示正过零，-1 表示负过零，0 表示两者），
`terminate` 表示时间步进应继续还是停止
当定位到事件时，`eventmonitor` 是指定事件描述的用户定义例程，`postevent` 是可选用户定义例程，用于在事件发生后采取特定操作。

`indicator()` 的参数是时间步上下文、当前时间、输入状态 $u$、事件函数值数组，以及
（可选）用户提供的上下文 `eventP`。

`postevent()` 例程的参数是时间步上下文、已发生事件的数量、已发生事件的索引、当前时间、输入状态 $u$、指示正向求解（1）或伴随求解（0）的布尔标志，以及（可选）用户提供的上下文 `eventP`。

(sec_tchem)=

## 带有限元质量矩阵的显式积分器

离散化有限元问题通常具有形式 $M \dot u = G(t, u)$，其中 $M$ 是质量矩阵。此类问题可以使用隐式积分器通过 `DMTSSetIFunction()` 求解。当 $M$ 非奇异（即该问题是 ODE，而不是 DAE）时，显式积分器可应用于 $\dot u = M^{-1} G(t, u)$ 或 $\dot u = \hat M^{-1} G(t, u)$，其中 $\hat M$ 是集中质量矩阵。虽然真实质量矩阵通常具有稠密逆，因而必须迭代求解，但集中质量矩阵是对角的（例如，通过配点求积或 $M$ 的行和计算得到）。要让 PETSc 自动创建并应用（集中）质量矩阵，首先使用 `DMTSSetRHSFunction()` 指定 $G$，设置一个 `PetscFE`（使用 `DMAddField()` 和 `DMCreateDS()`），然后调用 `DMTSCreateRHSMassMatrix()` 或 `DMTSCreateRHSMassMatrixLumped()` 自动创建质量矩阵和一个 `KSP`（用于应用 $M^{-1}$）。这个 `KSP` 可以使用 `"mass_"` 前缀进行定制。

(section_sa)=

## 使用 TS ODE 求解器执行灵敏度分析

`TS` 库提供了一个基于离散伴随模型的框架，用于 ODE 和 DAE 的灵敏度分析。ODE/DAE 求解过程
（以下称为正向运行）可以通过使用以下任一方式获得
`TS` 中的显式或隐式求解器，取决于问题性质。当前支持的方法类型是 `TSRK`（Runge-Kutta）显式方法和 `TSTHETA` 隐式方法，其中包括
`TSBEULER` 和 `TSCN`。

### 使用离散伴随方法

考虑 ODE/DAE

$$
F(t,y,\dot{y},p) = 0, \quad y(t_0)=y_0(p) \quad t_0 \le t \le t_F
$$

以及代价函数

$$
\Psi_i(y_0,p) = \Phi_i(y_F,p) + \int_{t_0}^{t_F} r_i(y(t),p,t)dt \quad i=1,...,n_\text{cost}.
$$

PETSc 的 `TSAdjoint` 例程提供

$$
\frac{\partial \Psi_i}{\partial y_0} = \lambda_i
$$

以及

$$
\frac{\partial \Psi_i}{\partial p} = \mu_i + \lambda_i (\frac{\partial y_0}{\partial p}).
$$

要执行离散伴随灵敏度分析，首先为常规正向运行设置 `TS` 对象，但额外进行一次函数调用

```
TSSetSaveTrajectory(TS ts),
```

然后以通常方式调用 `TSSolve()`。

必须创建两个 $n_\text{cost}$ 向量数组
$\lambda$ 和 $\mu$（如果没有参数 $p$
那么可以将 `NULL` 用于 $\mu$ 数组。）该
$\lambda$ 向量与以下具有相同的维度和并行布局
ODE 的解向量，$\mu$ 向量的维度为
$p$；当 $p$ 很小时，通常其所有元素都位于
第一个 MPI 进程上，而这些向量在其他进程上没有条目。$\lambda_i$ 和 $\mu_i$ 应分别用值 $d\Phi_i/dy|_{t=t_F}$ 和 $d\Phi_i/dp|_{t=t_F}$ 初始化。然后调用

```
TSSetCostGradients(TS ts,PetscInt numcost, Vec *lambda,Vec *mu);
```

其中 `numcost` 表示 $n_\text{cost}$。如果 $F()$ 是 $p$ 的函数，还需要提供雅可比 $-F_p$，使用

```
TSSetRHSJacobianP(TS ts,Mat Amat,PetscErrorCode (*fp)(TS,PetscReal,Vec,Mat,PetscCtx),PetscCtx ctx)
```

或

```
TSSetIJacobianP(TS ts,Mat Amat,PetscErrorCode (*fp)(TS,PetscReal,Vec,Vec,PetscReal,Mat,PetscCtx),PetscCtx ctx)
```

或两者，取决于使用哪种形式定义 ODE。当两者都被调用时，必须给它们不同的矩阵，因为每个存储参数雅可比的一个单独项。

函数 `fp()` 的参数是时间步上下文、当前时间、$y$ 以及（可选）用户提供的上下文。

如果代价函数中存在积分项，即 $r$ 非零，则可以将其转换为另一个 ODE，并增广到原始 ODE。要计算该积分，需要创建一个子
`TS` 目标，通过调用

```
TSCreateQuadratureTS(TS ts,PetscBool fwd,TS *quadts);
```

并提供 ODE 右端函数（它计算被积函数
$r$），使用

```
TSSetRHSFunction(TS quadts,Vec R,PetscErrorCode (*rf)(TS,PetscReal,Vec,Vec,PetscCtx),PetscCtxctx)
```

与原始 ODE 的设置类似，被积函数的雅可比可以通过以下方式提供

```
TSSetRHSJacobian(TS quadts,Vec DRDU,Vec DRDU,PetscErrorCode (*drdyf)(TS,PetscReal,Vec,Vec*,PetscCtx),PetscCtxctx)
TSSetRHSJacobianP(TS quadts,Vec DRDU,Vec DRDU,PetscErrorCode (*drdyp)(TS,PetscReal,Vec,Vec*,PetscCtx),PetscCtxctx)
```

其中 $\mathrm{drdyf}= dr /dy$，$\mathrm{drdpf} = dr /dp$。由于积分项对代价函数是可加的，其梯度信息将包含在 $\lambda$ 和 $\mu$ 中。

最后，通过调用以下内容启动反向运行

```
TSAdjointSolve(TS ts).
```

可以通过调用以下内容获得积分项的值

```
TSGetCostIntegral(TS ts,Vec *q).
```

或直接访问 `quadts` 所使用的解向量。

`TSCreateQuadratureTS()` 的第二个参数允许选择积分项是在正向运行中计算（在
`TSSolve()` 内）还是在反向运行中计算（在 `TSAdjointSolve()` 内），当
`TSSetCostGradients()` 和 `TSSetCostIntegrand()` 在以下之前被调用
`TSSolve()`。注意，这也允许计算积分
而无需使用伴随求解器。

为了更好地理解伴随求解器的使用，我们介绍一个简单的例子，对应于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/ex3sa.c.html">TS Power Grid Tutorial ex3sa</a>.
该问题研究电力系统在存在可信事故（如短路或发电机、输电线路或负荷丢失）时的动态安全性。动态安全约束以离散微分方程形式的等式约束和轨迹边界的不等式约束纳入。支配 ODE 系统为

$$
\begin{aligned}
    \phi' &= &\omega_B (\omega - \omega_S)  \\
    2H/\omega_S \, \omega' & =& p_m - p_{max} sin(\phi) -D (\omega - \omega_S), \quad t_0 \leq t \leq t_F,\end{aligned}
$$

其中 $\phi$ 是相角，$\omega$ 是频率。

在时间 $t_0$ 的初始条件为

$$
\begin{aligned}
\phi(t_0) &=& \arcsin \left( p_m / p_{max} \right), \\
w(t_0) & =& 1.\end{aligned}
$$

当系统正常运行时，$p_{max}$ 是正数。
在诸如故障发生/清除之类的事件中，$p_{max}$ 将暂时变为 $0$，并在故障修复后恢复为原始值。目标是最大化 $p_m$，受上述 ODE 约束和所有时刻的 $\phi<\phi_S$ 约束。为适应不等式约束，我们希望计算代价函数的灵敏度

$$
\Psi(p_m,\phi) = -p_m + c \int_{t_0}^{t_F} \left( \max(0, \phi - \phi_S ) \right)^2 dt
$$

相对于参数 $p_m$。$numcost$ 是 $1$，因为它是标量函数。

对于 ODE 求解，PETSc 要求用户提供的函数来计算系统 $F(t,y,\dot{y},p)$（由 `TSSetIFunction()` 设置）及其相应的雅可比矩阵 $F_y + \sigma F_{\dot y}$（由
`TSSetIJacobian()`）。注意解状态 $y$ 是
$[ \phi \;  \omega ]^T$ 在这里。对于灵敏度分析，我们需要
提供一个例程来计算 $\mathrm{f}_p=[0 \; 1]^T$，使用
`TSSetRHSJacobianP()`，以及三个对应于
被积函数 $r=c \left( \max(0, \phi - \phi_S ) \right)^2$，
$r_p = [0 \; 0]^T$ 和
$r_y= [ 2 c \left( \max(0, \phi - \phi_S ) \right) \; 0]^T$，使用
`TSSetCostIntegrand()`.

在伴随运行中，$\lambda$ 和 $\mu$ 被初始化为
$[ 0 \;  0 ]^T$ 和 $[-1]$，在最终时间 $t_F$ 时。
在 `TSAdjointSolve()` 之后，代价函数关于初始条件的灵敏度由灵敏度变量 $\lambda$ 给出
（在时间 $t_0$）直接给出。并且代价函数的灵敏度
关于参数 $p_m$ 的灵敏度可由（用户）计算为

$$
\frac{\mathrm{d} \Psi}{\mathrm{d} p_m} = \mu(t_0) + \lambda(t_0)  \frac{\mathrm{d} \left[ \phi(t_0) \; \omega(t_0) \right]^T}{\mathrm{d} p_m}  .
$$

对于不需要提供雅可比矩阵的显式方法
$F_u$ 用于正向求解，仍然需要它用于
反向求解，因此必须调用

```
TSSetRHSJacobian(TS ts,Mat Amat, Mat Pmat,PetscErrorCode (*f)(TS,PetscReal,Vec,Mat,Mat,PetscCtx),PetscCtxfP);
```

示例包括：

- 针对 ODE 问题使用显式和隐式时间步进方法的离散伴随灵敏度
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20adj.c.html">TS Tutorial ex20adj</a>,
- 使用 ERK 的离散伴随模型（用于非刚性 ODE）的优化问题
  以及 Theta 方法（用于刚性 DAE）
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20opt_ic.c.html">TS Tutorial ex20opt_ic</a>
  以及
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex20opt_p.c.html">TS Tutorial ex20opt_p</a>,
- 使用离散伴随模型的 ODE 约束优化，这些模型来自
  用于带积分项的代价函数的 Theta 方法
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/ex3opt.c.html">TS Power Grid Tutorial ex3opt</a>,
- 针对带不连续性的 DAE 使用 Crank-Nicolson 方法的离散伴随灵敏度
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/stability_9bus/ex9busadj.c.html">TS Power Grid Stability Tutorial ex9busadj</a>,
- 使用 Crank-Nicolson 的离散伴随模型的 DAE 约束优化问题
  方法用于带积分项的代价函数
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/power_grid/stability_9bus/ex9busopt.c.html">TS Power Grid Tutorial ex9busopt</a>,
- 针对 PDE 问题使用 Crank-Nicolson 方法的离散伴随灵敏度
  <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/advection-diffusion-reaction/ex5adj.c.html">TS Advection-Diffusion-Reaction Tutorial ex5adj</a>.

### 检查点

离散伴随模型需要状态（在多级时间步进方法的背景下还包括阶段值）来在伴随（反向）运行期间计算雅可比矩阵。默认情况下，PETSc 将整个轨迹作为二进制文件存储到磁盘，每个文件包含单个时间步的信息，包括状态、时间和阶段值（可选）。还可以使用选项 `-ts_trajectory_type memory` 让 PETSc 将轨迹存储到内存中。然而，可能没有足够的内存容量，特别是对于大规模问题和长时间积分。

需要一种所谓的检查点方案来解决此问题。该方案在选定的时间步存储检查点，并重新计算缺失的信息。`revolve` 库由 PETSc 使用
`TSTrajectory` 来生成最优检查点调度，该调度
在可用检查点数量有限的情况下最小化重新计算次数。可以使用选项指定可用检查点的数量
`-ts_trajectory_max_cps_ram [maximum number of checkpoints in RAM]`.
注意，一个检查点对应一个时间步。

`revolve` 库还提供一种最优多级检查点方案，该方案同时使用 RAM 和磁盘进行存储。如果同时使用选项，则会自动选择此方案
`-ts_trajectory_max_cps_ram [maximum number of checkpoints in RAM]`
和选项
`-ts_trajectory_max_cps_disk [maximum number of checkpoints on disk]`.

下面列出了一些其他有用的选项。

- `-ts_trajectory_view` 打印重新计算的总次数，
- `-ts_monitor` 和 `-ts_adjoint_monitor` 允许用户监视
  伴随工作流程的进度，
- `-ts_trajectory_type visualization` 可用于保存整个
  轨迹以供可视化。它存储解和时间，
  但不存储阶段值。生成的二进制文件可读入
  MATLAB，通过脚本
  `$PETSC_DIR/share/petsc/matlab/PetscReadBinaryTrajectory.m`.

(sec_sundials)=

## 在 PETSc 中使用 Sundials

Sundials 是由 LLNL 的 Hindmarsh 等人开发的并行 ODE 求解器。`TS` 库提供了直接从 PETSc 使用 Sundials 的 CVODE 组件的接口。（要将 PETSc 配置为使用 Sundials，请参见安装指南，`installation/index.htm`。）

要使用 Sundials 积分器，请调用

```
TSSetType(TS ts,TSType TSSUNDIALS);
```

或使用命令行选项 `-ts_type` `sundials`。

Sundials 的 CVODE 求解器带有两个主要积分器系列：Adams 和 BDF（后向差分公式）。可以通过以下方式选择它们

```
TSSundialsSetType(TS ts,TSSundialsLmmType [SUNDIALS_ADAMS,SUNDIALS_BDF]);
```

或命令行选项 `-ts_sundials_type (adams|bdf)`。BDF 是默认值。

Sundials 的非线性求解器不使用 PETSc 内的 `SNES` 库，因此不能通过以下方式更改非线性求解器选项
`SNES`。相反，Sundials 使用 `PC` 内的预条件器
PETSc 的包，可通过以下方式访问

```
TSSundialsGetPC(TS ts,PC *pc);
```

然后用户可以直接设置预条件器选项；或者，可以通过 `-pc_xxx` 使用通常的运行时选项。

最后，可以通过以下方式设置 Sundials 容差

```
TSSundialsSetTolerance(TS ts,double abs,double rel);
```

其中 `abs` 表示绝对容差，`rel` 表示相对容

其他 PETSc-Sundials 选项包括

```
TSSundialsSetGramSchmidtType(TS ts,TSSundialsGramSchmidtType type);
```

其中 `type` 是 `SUNDIALS_MODIFIED_GS` 或
`SUNDIALS_CLASSICAL_GS`。这可以通过选项数据库设置
使用 `-ts_sundials_gramschmidt_type (modified|classical)`。

该例程

```
TSSundialsSetMaxl(TS ts,PetscInt restart);
```

设置 GMRES 使用的 Krylov子空间中向量的数量。这可以通过选项数据库使用 `-ts_sundials_maxl` `maxl` 设置。

## 从 PETSc 使用 TChem

TChem [^id7] 是一个最初由 Sandia National Laboratory 开发的软件包，它可以读入 CHEMKIN [^id8] 数据文件，并计算反应 ODE 系统的右端函数及其 Jacobian。为了将这些系统用于 PETSc 的 ODE 求解器，首先使用附加的 `configure` 选项 `--download-tchem` 安装 PETSc。我们目前提供两个使用示例；一个用于单细胞反应，另一个用于具有周期边界条件和所有组分扩散的“人工”一维问题。这些不言自明的示例是
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/extchem.c.html">The TS tutorial extchem</a>
并且
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/extchemfield.c.html">The TS tutorial extchemfield</a>.

[^id5]: 如果矩阵 $F_{\dot{u}}(t) = \partial F / \partial \dot{u}$ 非奇异，那么它是一个 ODE，并且可以转换为标准显式形式，尽管这种转换可能不会导致高效算法。

[^id6]: PETSc 会自动将提供的函数转换为适当的形式。

[^id7]: [bitbucket.org/jedbrown/tchem](https://bitbucket.org/jedbrown/tchem)

[^id8]: [en.wikipedia.org/wiki/CHEMKIN](https://en.wikipedia.org/wiki/CHEMKIN)

```{raw} html
<hr>
```

# 使用伪时间步进求解稳态问题

**简单示例：** `TS` 提供了一个通用代码，用于执行伪
时间步进，在每个物理节点处使用可变时间步长。例如，不直接求解稳态问题

$$
G(u) = 0,
$$

我们可以使用伪瞬态延拓，通过求解

$$
u_t = G(u).
$$

使用时间差分

$$
u_t \doteq \frac{{u^{n+1}} - {u^{n}} }{dt^{n}}
$$

采用后向欧拉法，我们在一系列伪时间步长处得到非线性方程

$$
\frac{1}{dt^n} B (u^{n+1} - u^{n} ) = G(u^{n+1}).
$$

对于这个问题，用户必须提供 $G(u)$，时间步长
$dt^{n}$ 以及左端矩阵 $B$（或者可选地，
如果时间步长与位置无关且 $B$ 是单位矩阵，则为标量时间步长），以及可选的雅可比矩阵
$G(u)$.

更一般地，这可以应用于隐式 ODE 和 DAE，其瞬态形式为

$$
F(u,\dot{u}) = 0.
$$

使用伪时间步进求解稳态问题时，可按如下步骤进行。

- 通过例程提供函数 `G(u)`

  ```
  TSSetRHSFunction(TS ts,Vec r,PetscErrorCode (*f)(TS,PetscReal,Vec,Vec,PetscCtx),PetscCtxfP);
  ```

  函数 `f()` 的参数是时间步上下文、
  当前时间、函数的输入、函数的输出
  以及（可选的）用户提供的上下文变量 `fP`。

- 提供 `G(u)` 的（近似）雅可比矩阵以及一个函数
  以在每个牛顿迭代中计算它。这通过该命令完成

  ```
  TSSetRHSJacobian(TS ts,Mat Amat, Mat Pmat,PetscErrorCode (*f)(TS,PetscReal,Vec,Mat,Mat,PetscCtx),PetscCtxfP);
  ```

  函数 `f()` 的参数是时间步上下文、
  当前时间、要计算雅可比矩阵的位置、
  （近似）雅可比矩阵、另一个近似雅可比
  矩阵（用于构造预条件器），以及可选的
  用户提供的上下文（以 `fP` 传入）。用户必须
  将雅可比矩阵作为矩阵提供；因此，如果使用无矩阵方法，则必须
  创建一个 `MATSHELL` 矩阵。

此外，用户必须提供一个计算伪时间步长的例程。这略有不同，取决于是在整个网格上使用恒定时间步长，还是时间步长随位置变化。

- 对于与位置无关的伪时间步进，使用例程

  ```
  TSPseudoSetTimeStep(TS ts,PetscInt(*dt)(TS,PetscReal*,PetscCtx),PetscCtx dtctx);
  ```

  函数 `dt` 是用户提供的函数，用于计算
  下一个伪时间步长。默认情况下可以使用
  `TSPseudoTimeStepDefault(TS,PetscReal*,PetscCtx)` 用于 `dt`。这
  例程使用两种策略之一更新伪时间步长：
  默认策略

  $$
  dt^{n} = dt_{\mathrm{increment}} dt^{n-1} \frac{\| F(u^{n-1}) \|}{\| F(u^{n})\|}
  $$

  或者替代策略，

  $$
  dt^{n} = dt_{\mathrm{increment}} dt^{0} \frac{\| F(u^{0}) \|}{\| F(u^{n})\|}
  $$

  可通过调用

  ```
  TSPseudoIncrementDtFromInitialDt(TS ts);
  ```

  或选项 `-ts_pseudo_increment_dt_from_initial_dt` 设置。该值
  $dt_{\mathrm{increment}}$ 默认为 $1.1$，但可以
  通过调用重置

  ```
  TSPseudoSetTimeStepIncrement(TS ts,PetscReal inc);
  ```

  或选项 `-ts_pseudo_increment inc`。

- 对于与位置相关的伪时间步进，接口函数
  尚未创建。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
