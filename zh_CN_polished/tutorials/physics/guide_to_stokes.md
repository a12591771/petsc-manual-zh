--- orphan: true ---

(tut_stokes)=

# 有限元 Stokes 方程指南

Stokes 方程

$$
\begin{aligned}
-\nabla \cdot \left(\mu \left(\nabla u + \nabla u^T \right)\right) + \nabla p + f &= 0 \\
\nabla\cdot u &= 0 \end{aligned}
$$

描述不可压缩流体的缓慢流动，其中 $u$ 为速度，$p$ 为压力，$f$ 为体力。

本指南配套介绍 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex62.c.html">SNES 示例 62</a> 和 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex69.c.html">SNES 示例 69</a>。

流体的 Stokes 方程是 Navier–Stokes 方程的稳态形式。与弹性静力学一样，它以动量平衡方程为基础：

$$
\nabla \cdot \sigma + f = 0,
$$

其中，$\sigma$ 是应力张量，$f$ 是体力；此外还要满足质量守恒方程：

$$
\nabla \cdot (\rho u) = 0,
$$

其中，$\rho$ 是密度，$u$ 是流体速度。假设密度恒定（即流体不可压缩），且流体为牛顿流体，也就是说，黏性应力与局部应变率成正比，则有：

$$
\begin{aligned}
  \nabla \cdot \mu \left( \nabla u + \nabla u^T \right) - \nabla p + f &= 0 \\
  \nabla \cdot u &= 0
\end{aligned}
$$

其中，$p$ 是压力，$\mu$ 是动力黏度，单位为 $N\cdot s/m^2$ 或 $Pa\cdot s$。若将方程除以恒定密度，则可改用运动黏度 $\nu$，并将力改为单位质量上的力。第二个方程要求速度场无散，表明流动不可压缩。在这种情况下，压力可视为用于施加不可压缩约束的 Lagrange 乘子。对于可压缩流体，则需要状态方程将压力与密度（以及可能的温度）联系起来。

我们将采用有限元方法离散 Stokes 方程，首先写出方程的变分弱形式。采用 Ritz–Galerkin 方法，令速度 $u \in V$、压力 $p \in Q$，则有

$$
\begin{aligned}
  \left< \nabla v, \mu \left( \nabla u + \nabla u^T \right) \right> + \left< v, \frac{\partial\sigma}{\partial n} \right>_\Gamma - \left< \nabla\cdot v, p \right> - \left< v, f \right> &= 0 & \text{for all} \ v \in V\\
  \left< q, -\nabla \cdot u \right> &= 0 & \text{for all} \ q \in Q
\end{aligned}
$$

分部积分后，弱形式中出现应力法向分量（面力）的边界积分；自然边界条件对应无应力边界。为保持对称性，我们将连续性方程乘以了负一。

## 方程的定义

试验函数 $v, q$ 及其导数由离散化决定，而被积项的形式则由物理模型决定。给定计算弱式积分所用的求积规则后，只需根据各场及其导数的取值，在求积点上计算物理模型对应的被积项即可。完整方案详见 {cite}`knepleybrownruppsmith13`。与试验函数相乘的核记为 $f_0$，与试验函数梯度相乘的核记为 $f_1$。

例如，连续性方程中与压力试验函数相乘的核称为 `f0_p`，如下所示：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: '}'
:start-at: static void f0_p(
```

我们用 $u$ 的雅可比分量构造其散度。对于不含体积力的动量平衡方程，则与试验函数的梯度相乘，如 `f1_u` 所示：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: '}'
:start-at: static void f1_u(
```

注意，压力 $p$ 通过 `u[uOff[1]]` 引用，这样就能处理分量数各不相同的多个场。`DMPlex` 使用这些点核函数构造残差；构造雅可比时也会使用一组类似的点核函数。物理模型定义的最后一步，是用制造解法（MMS）构造精确解。

## MMS 解

选择 MMS 解，既可以展示问题的某些性质，也可以检验问题是否得到精确求解，因为误差可以显式计算。对于这个 Stokes 问题，我们先选取一个速度为二次函数、压力为线性函数的解，

$$
u = \begin{pmatrix} x^2 + y^2 \\ 2 x^2 - 2 x y \end{pmatrix} \quad \mathrm{or} \quad \begin{pmatrix} 2 x^2 + y^2 + z^2 \\ 2 x^2 - 2xy \\ 2 x^2 - 2xz \end{pmatrix}
$$

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: return 0;
:start-at: static PetscErrorCode quadratic_u
```

$$
p = x + y - 1 \quad \mathrm{or} \quad x + y + z - \frac{3}{2}
$$

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: return 0;
:start-at: static PetscErrorCode quadratic_p
```

将上述解代入方程，并令所选速度场无散度，即可求出使其满足 Stokes 方程所需的体力。对于上述二次解，有

$$
f = \begin{pmatrix} 1 - 4\mu \\ 1 - 4\mu \end{pmatrix} \quad \mathrm{or} \quad \begin{pmatrix} 1 - 8\mu \\ 1 - 4\mu \\ 1 - 4\mu \end{pmatrix}
$$

对应的逐点核已实现为 `f0_quadratic_u`：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: '}'
:start-at: static void f0_quadratic_u
```

将这些解注册为 PETSc 的精确解：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: PetscCall(PetscDSSetExactSolution(ds, 1
:start-at: PetscCall(PetscDSSetExactSolution(ds, 0
```

这些解可由 $P_2-P_1$ 有限元空间精确表示。使用 `-dmsnes_check` 选项可以启用函数空间检查。该检查会计算精确解的 $L_2$ 误差（即*离散化*误差），还会将精确解插值到有限元空间后计算残差，并通过泰勒检验检查雅可比与残差是否一致。对于一般问题，误差应呈二阶收敛；对于 Stokes 这类线性方程，则应得到精确结果。源文件末尾的 PETSc 测试部分运行了这一 $P_2-P_1$ 测例。

```{literalinclude} /../src/snes/tutorials/ex62.c
:lines: 1-3
:start-at: 'suffix: 2d_p2_p1_check'
```

```{literalinclude} /../src/snes/tutorials/ex62.c
:lines: 1-3
:start-at: 'suffix: 3d_p2_p1_check'
```

这些测试的输出如下：

```{literalinclude} /../src/snes/tutorials/output/ex62_2d_p2_p1_check.out
:language: none
```

```{literalinclude} /../src/snes/tutorials/output/ex62_3d_p2_p1_check.out
:language: none
```

对 $Q_2-Q_1$ 单元也可以进行同样的测试：

```{literalinclude} /../src/snes/tutorials/ex62.c
:lines: 1-2
:start-at: 'suffix: 2d_q2_q1_check'
```

```{literalinclude} /../src/snes/tutorials/ex62.c
:lines: 1-2
:start-at: 'suffix: 3d_q2_q1_check'
```

不过，二次多项式解不足以检验离散化是否达到预期的收敛阶，尤其是对高阶单元。因此，我们再定义一个基于三角函数的解。

$$
u = \begin{pmatrix} \sin(\pi x) + \sin(\pi y) \\ -\pi \cos(\pi x) y \end{pmatrix} \quad \mathrm{or} \quad
    \begin{pmatrix} 2 \sin(\pi x) + \sin(\pi y) + \sin(\pi z) \\ -\pi \cos(\pi x) y \\ -\pi \cos(\pi x) z \end{pmatrix}
$$

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: return 0;
:start-at: static PetscErrorCode trig_u
```

$$
p = \sin(2 \pi x) + \sin(2 \pi y) \quad \mathrm{or} \quad \sin(2 \pi x) + \sin(2 \pi y) + \sin(2 \pi z)
$$

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: return 0;
:start-at: static PetscErrorCode trig_p
```

$$
f = \begin{pmatrix} 2 \pi \cos(2 \pi x) + \mu \pi^2 \sin(\pi x) + \mu \pi^2 \sin(\pi y) \\ 2 \pi \cos(2 \pi y) - \mu \pi^3 \cos(\pi x) y \end{pmatrix} \quad \mathrm{or} \quad
\begin{pmatrix} 2 \pi \cos(2 \pi x) + 2\mu \pi^2 \sin(\pi x) + \mu \pi^2 \sin(\pi y) + \mu \pi^2 \sin(\pi z) \\ 2 \pi \cos(2 \pi y) - \mu \pi^3 \cos(\pi x) y \\ 2 \pi \cos(2 \pi z) - \mu \pi^3 \cos(\pi x) z \end{pmatrix}
$$

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: '}'
:start-at: static void f0_quadratic_u
```

现在可以使用 `-snes_convergence_estimate` 估计离散格式的收敛阶。该选项会在一系列逐步加密的网格上求解问题，计算各网格上的误差，并根据误差随网格尺度变化的对数斜率估计收敛阶。例如，下面的测试使用 `-convest_num_refine 2`，在二维情形下将网格连续加密两次。

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-before: 'test:'
:start-at: 'suffix: 2d_p2_p1_conv'
```

不过，这项测试要求线性系统求解精确。稀疏 LU 分解通常不会进行完全主元选取，因此必须显式处理压力块的零空间。这里使用 `PCFIELDSPLIT` 预条件器，并采用完整的 Schur 补分解；但还需要为 Schur 补 $B^T A^{-1} B$ 指定预条件器。虽然可以让 PETSc 自动构造该预条件矩阵，但问题规模增大时，构造代价会迅速上升。我们改为利用 Schur 补在谱意义上等价于压力质量矩阵 $M_p$ 这一性质。为此，可以构造一个包含预条件器所需对角块的矩阵，并告知 PETSc：通过 `-pc_fieldsplit_off_diag_use_amat` 从原始系统矩阵获取非对角块，同时通过 `-pc_use_amat` 使用原始矩阵构造 Schur 补，

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: PetscCall(PetscDSSetJacobianPreconditioner(ds, 1
:start-at: PetscCall(PetscDSSetJacobianPreconditioner(ds, 0
```

综合以上设置，并对子块采用精确求解器后，我们得到：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-before: 'test:'
:start-at: 'suffix: 2d_p2_p1_conv'
```

结果表明，该方法收敛；其中压力的收敛阶高于预期，

```{literalinclude} /../src/snes/tutorials/output/ex62_2d_p2_p1_conv.out
```

将网格加密 3 次（`-dm_refine 3`）后，收敛阶变为 `[3.0, 2.1]`。

## 处理参数

与许多物理问题一样，Stokes 问题的解受动力黏度参数控制。为在 PETSc 中处理这一参数，我们先定义一个 C 结构体来保存它：

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: '} Parameter;'
:start-at: typedef struct
```

然后，在应用程序上下文中添加一个 `PetscBag` 对象，并对其进行设置：

```{literalinclude} /../src/snes/tutorials/ex62.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:start-at: static PetscErrorCode SetupParameters
```

这样就可以通过命令行选项 `-mu` 设置该参数。`PetscBag` 还支持使用 `PetscBagLoad/View()` 将参数保存到磁盘或从磁盘读取。我们也可以通过 `PetscDS` 对象，将这些值作为常量传递给逐点函数。

```{literalinclude} /../src/snes/tutorials/ex62.c
:end-at: '}'
:start-after: /* Make constant values
```

## 考察收敛性

为了考察更具挑战性的问题的收敛性，我们来看 `SNES ex69`。该示例为变黏度 Stokes 方程构造了一个精确解。黏度的剧烈变化可用于考察求解器和离散化的收敛性。具体而言，我们在单位正方形上构造一个黏度剧烈变化的场，并将其叠加到具有给定基频的背景压力场上。例如，可以构造一个周期为二分之一、黏度为 $e^{2 B x}$ 的例子（solKx）。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_refine 5 -dm_view hdf5:$PETSC_DIR/sol.h5 -snes_view_solution hdf5:$PETSC_DIR/sol.h5::append -exact_vec_view hdf5:$PETSC_DIR/sol.h5::append -m 2 -n 2 -B 1"
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_refine 5 -dm_view hdf5:$PETSC_DIR/sol.h5 -snes_view_solution hdf5:$PETSC_DIR/sol.h5::append -exact_vec_view hdf5:$PETSC_DIR/sol.h5::append -m 2 -n 2 -B 3.75"
```

结果如下图所示。

````{list-table}
* - ```{figure} /images/tutorials/physics/ex69_sol_m_2_n_2_B_1.png

    $m=2$、$n=2$、$B=1$ 时的解
    ```
  - ```{figure} /images/tutorials/physics/ex69_sol_m_2_n_2_B_375.png

    $m=2$、$n=2$、$B=3.75$ 时的解
    ```
````

### 调试

如果能在问题的 `PetscDS` 对象中提供精确解函数，PETSc 就可以帮助我们调试离散化和求解器。我们可以使用 `PetscConvEst` 对象自动检查单元的收敛性。例如，使用 `-snes_convergence_estimate` 选项时，PETSc 会在一系列逐步加密的网格上求解非线性方程，根据精确解计算各网格上的误差，再在双对数坐标中拟合误差曲线的斜率，以估计收敛率：

```{literalinclude} /../src/snes/tutorials/ex69.c
:end-before: 'test:'
:start-at: 'suffix: p2p1_conv'
```

如果先用 `-dm_refine 2` 将网格加密两次，则得到：

> $L_2$ 收敛率：[3.0, 2.2]

这正是采用 $P_2-P_1$ 离散时速度和压力的预期收敛率。对于 $Q_1-P_0$ 离散，

```{literalinclude} /../src/snes/tutorials/ex69.c
:end-before: 'test:'
:start-at: 'suffix: q1p0_conv'
```

得到：

> $L_2$ 收敛率：[2.0, 1.0]

这是检验求解过程是否正常的一项有效检查。如果结果不符合预期，可以用 `-dmsnes_check` 选项进行更细致的诊断。将该选项用于 $P_2-P_1$ 示例（即 `p2p1` 测试），得到：

```{literalinclude} /../src/snes/tutorials/output/ex69_p2p1.out
```

第一行给出了精确解的离散化误差：将精确解投影到有限元空间后，计算精确解与投影解之差的 $L_2$ 范数，并分别报告各个场的结果。接着，PETSc 以投影后的精确解为输入计算残差。该残差应当很小，并且随着网格加密趋近于零。最后，PETSc 通过泰勒检验考察线性模型误差随扰动 $h$ 的变化规律。因此，对于非线性问题，我们预期：

> 泰勒近似以 2.0 阶收敛

本例中，黏度不依赖于速度场或压力场，因此检验结果表明线性模型是精确的：

> 函数似乎是线性的

假设雅可比矩阵中存在错误。例如，我们可能误将动量方程雅可比矩阵中压力项的符号写反。

```{literalinclude} /../src/snes/tutorials/ex69.c
:end-at: '}'
:start-at: static void stokes_momentum_pres_J
```

运行时，非线性求解器未能收敛。检查结果表明雅可比矩阵有误：泰勒近似仅以 1 阶收敛，而预期应为 2 阶。这说明模型中的线性化不正确。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_monitor -ksp_monitor_true_residual -ksp_converged_reason"
L_2 Error: [0.000439127, 0.0376629]
L_2 Residual: 0.0453958
Taylor approximation converging at order 1.00
  0 SNES Function norm 1.170604545948e-01
    0 KSP preconditioned resid norm 4.965098891419e-01 true resid norm 1.170604545948e-01 ||r(i)||/||b|| 1.000000000000e+00
    1 KSP preconditioned resid norm 9.236805404733e-11 true resid norm 1.460082233654e-12 ||r(i)||/||b|| 1.247289051378e-11
  Linear solve converged due to CONVERGED_ATOL iterations 1
[0]PETSC ERROR: --------------------- Error Message --------------------------------------------------------------
[0]PETSC ERROR:
[0]PETSC ERROR: SNESSolve has not converged
```

要进一步定位问题，可以使用 `-snes_test_jacobian`，计算雅可比矩阵的有限差分近似，并与解析雅可比矩阵进行比较。雅可比矩阵测试会运行多次；我们先不看第一次测试的结果，而看第一次牛顿迭代时的测试结果。此时 Frobenius 范数的相对误差约为 1%，表明雅可比矩阵确实存在问题。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -snes_test_jacobian"
L_2 Error: [0.000439127, 0.0376629]
L_2 Residual: 0.0453958
  ---------- Testing Jacobian -------------
  Run with -snes_test_jacobian_view and optionally -snes_test_jacobian <threshold> to show difference
    of hand-coded and finite difference Jacobian entries greater than <threshold>.
  Testing hand-coded Jacobian, if (for double precision runs) ||J - Jfd||_F/||J||_F is
    O(1.e-8), the hand-coded Jacobian is probably correct.
  ||J - Jfd||_F/||J||_F = 136.793, ||J - Jfd||_F = 136.793
  ---------- Testing Jacobian for preconditioner -------------
  ||J - Jfd||_F/||J||_F = 136.793, ||J - Jfd||_F = 136.793
Taylor approximation converging at order 1.00
  0 SNES Function norm 1.170604545948e-01
  ---------- Testing Jacobian -------------
  ||J - Jfd||_F/||J||_F = 0.0119377, ||J - Jfd||_F = 1.63299
  ---------- Testing Jacobian for preconditioner -------------
  ||J - Jfd||_F/||J||_F = 0.008471, ||J - Jfd||_F = 1.15873
    0 KSP preconditioned resid norm 4.965098891419e-01 true resid norm 1.170604545948e-01 ||r(i)||/||b|| 1.000000000000e+00
    1 KSP preconditioned resid norm 9.236804064319e-11 true resid norm 1.460031196842e-12 ||r(i)||/||b|| 1.247245452699e-11
  Linear solve converged due to CONVERGED_ATOL iterations 1
[0]PETSC ERROR: --------------------- Error Message --------------------------------------------------------------
[0]PETSC ERROR:
[0]PETSC ERROR: SNESSolve has not converged
```

这时可以回头检查代码。PETSc 还提供了更直接的诊断方式：使用 `-snes_test_jacobian_view`，打印解析雅可比矩阵、有限差分近似矩阵及二者之差（此处省略）；用于构造预条件器的矩阵也会以同样方式输出（此处省略）。从结果中可以看出，雅可比矩阵的 $u-p$ 块存在错误。再查看第 15 行，会发现差值只是符号相反，因此可以迅速定位问题。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -snes_test_jacobian"
        Hand-coded minus finite-difference Jacobian with tolerance 1e-05 ----------
Mat Object: 1 MPI process
  type: seqaij
row 0:
row 1:
row 2:
row 3:
row 4:
row 5:
row 6:
row 7:
row 8:
row 9:
row 10:
row 11:
row 12:
row 13:
row 14:
row 15: (0, 0.166667)  (2, -0.166667)
row 16: (0, 0.166667)  (2, -0.166667)  (5, 0.166667)  (8, -0.166667)
row 17: (0, 0.166667)  (2, 0.166667)  (5, -0.166667)  (8, -0.166667)
row 18: (0, 0.166667)  (5, -0.166667)
row 19: (5, 0.166667)  (8, -0.166667)  (11, 0.166667)  (13, -0.166667)
row 20: (5, 0.166667)  (8, 0.166667)  (11, -0.166667)  (13, -0.166667)
row 21: (5, 0.166667)  (11, -0.166667)
row 22: (5, 0.333333)  (8, -0.333333)
row 23: (2, 0.166667)  (5, 0.166667)  (8, -0.166667)  (11, -0.166667)
row 24: (2, 0.166667)  (3, -0.166667)  (5, 0.166667)  (8, -0.166667)
row 25: (2, 0.333333)  (8, -0.333333)
row 26: (2, 0.166667)  (3, -0.166667)  (8, 0.166667)  (10, -0.166667)
row 27: (2, 0.166667)  (3, 0.166667)  (8, -0.166667)  (10, -0.166667)
row 28: (3, 0.166667)  (10, -0.166667)
row 29: (8, 0.333333)  (10, -0.333333)
row 30: (3, 0.166667)  (8, 0.166667)  (10, -0.166667)  (13, -0.166667)
row 31: (2, 0.166667)  (3, -0.166667)
row 32: (8, 0.166667)  (10, -0.166667)  (13, 0.166667)  (14, -0.166667)
row 33: (8, 0.166667)  (10, 0.166667)  (13, -0.166667)  (14, -0.166667)
row 34: (10, 0.166667)  (14, -0.166667)
row 35: (13, 0.166667)  (14, -0.166667)
row 36: (8, 0.166667)  (10, -0.166667)  (11, 0.166667)  (13, -0.166667)
row 37: (8, 0.333333)  (13, -0.333333)
row 38: (11, 0.166667)  (13, -0.166667)
          0 KSP preconditioned resid norm 4.965098891419e-01 true resid norm 1.170604545948e-01 ||r(i)||/||b|| 1.000000000000e+00
          1 KSP preconditioned resid norm 9.236804067326e-11 true resid norm 1.460031196842e-12 ||r(i)||/||b|| 1.247245452699e-11
        Linear solve converged due to CONVERGED_ATOL iterations 1
      [0]PETSC ERROR: --------------------- Error Message --------------------------------------------------------------
      [0]PETSC ERROR:
      [0]PETSC ERROR: SNESSolve has not converged
```

我们能否从中看出 Q1-P0 的 Schur 补是病态的？

### 求解器调优

要查看实际使用的求解器，可以启用 `-snes_view` 选项。检查 $P_2-P_1$ 的收敛性时，我们使用的是精确求解器。由于雅可比矩阵具有鞍点结构，该求解器需要由多个部件组成。通过测试系统传入额外选项后，输出如下：

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
SNES Object: 1 MPI process
  type: newtonls
  maximum iterations=50, maximum function evaluations=10000
  tolerances: relative=1e-08, absolute=1e-50, solution=1e-08
  total number of linear solver iterations=1
  total number of function evaluations=2
  norm schedule ALWAYS
  SNESLineSearch Object: 1 MPI process
    type: bt
      interpolation: cubic
      alpha=1.000000e-04
    maxstep=1.000000e+08, minlambda=1.000000e-12
    tolerances: relative=1.000000e-08, absolute=1.000000e-15, lambda=1.000000e-08
    maximum iterations=40
  KSP Object: 1 MPI process
    type: gmres
      restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
      happy breakdown tolerance=1e-30
    maximum iterations=10000, initial guess is zero
    tolerances: relative=1e-09, absolute=1e-10, divergence=10000.
    left preconditioning
    using PRECONDITIONED norm type for convergence test
  PC Object: 1 MPI process
    type: fieldsplit
      FieldSplit with Schur preconditioner, factorization FULL
      Preconditioner for the Schur complement formed from A11
      Split info:
      Split number 0 Defined by IS
      Split number 1 Defined by IS
      KSP solver for A00 block
        KSP Object: (fieldsplit_velocity_) 1 MPI process
          type: gmres
            restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
            happy breakdown tolerance=1e-30
          maximum iterations=10000, initial guess is zero
          tolerances: relative=1e-05, absolute=1e-50, divergence=10000.
          left preconditioning
          收敛判据使用预条件残差范数
        PC Object: (fieldsplit_velocity_) 1 MPI process
          type: lu
            out-of-place factorization
            tolerance for zero pivot 2.22045e-14
            matrix ordering: nd
            factor fill ratio given 5., needed 1.15761
              Factored matrix:
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=30, cols=30
                  package used to perform factorization: petsc
                  total: nonzeros=426, allocated nonzeros=426
                    using I-node routines: found 17 nodes, limit used is 5
          linear system matrix followed by matrix used to construct the preconditioner:
          Mat Object: 1 MPI process
            type: seqaij
            rows=30, cols=30
            total: nonzeros=368, allocated nonzeros=368
            total number of mallocs used during MatSetValues calls=0
              using I-node routines: found 20 nodes, limit used is 5
          Mat Object: (fieldsplit_velocity_) 1 MPI process
            type: seqaij
            rows=30, cols=30
            total: nonzeros=368, allocated nonzeros=368
            total number of mallocs used during MatSetValues calls=0
              using I-node routines: found 20 nodes, limit used is 5
      KSP solver for S = A11 - A10 inv(A00) A01
        KSP Object: (fieldsplit_pressure_) 1 MPI process
          type: gmres
            restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
            happy breakdown tolerance=1e-30
          maximum iterations=10000, initial guess is zero
          tolerances: relative=1e-09, absolute=1e-50, divergence=10000.
          left preconditioning
          using PRECONDITIONED norm type for convergence test
        PC Object: (fieldsplit_pressure_) 1 MPI process
          type: lu
            out-of-place factorization
            tolerance for zero pivot 2.22045e-14
            matrix ordering: nd
            factor fill ratio given 5., needed 1.2439
              Factored matrix:
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=9
                  package used to perform factorization: petsc
                  total: nonzeros=51, allocated nonzeros=51
                    not using I-node routines
          linear system matrix followed by matrix used to construct the preconditioner:
          Mat Object: (fieldsplit_pressure_) 1 MPI process
            type: schurcomplement
            rows=9, cols=9
              has attached null space
              Schur complement A11 - A10 inv(A00) A01
              A11
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=9
                  total: nonzeros=41, allocated nonzeros=41
                  total number of mallocs used during MatSetValues calls=0
                    has attached null space
                    not using I-node routines
              A10
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=30
                  total: nonzeros=122, allocated nonzeros=122
                  total number of mallocs used during MatSetValues calls=0
                    not using I-node routines
              KSP solver for A00 block viewable with the additional option -fc_fieldsplit_velocity_ksp_view
              A01
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=30, cols=9
                  total: nonzeros=122, allocated nonzeros=122
                  total number of mallocs used during MatSetValues calls=0
                    using I-node routines: found 20 nodes, limit used is 5
          Mat Object: (fieldsplit_pressure_) 1 MPI process
            type: seqaij
            rows=9, cols=9
            total: nonzeros=41, allocated nonzeros=41
            total number of mallocs used during MatSetValues calls=0
              not using I-node routines
    linear system matrix followed by matrix used to construct the preconditioner:
    Mat Object: 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=653, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        has attached null space
        using I-node routines: found 24 nodes, limit used is 5
    Mat Object: (prec_) 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=653, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        using I-node routines: found 24 nodes, limit used is 5
```

逐项查看这些输出，可以了解求解器的各个组成部分。最外层是一个采用牛顿法的 `SNES`。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
SNES Object: 1 MPI process
  type: newtonls
  maximum iterations=50, maximum function evaluations=10000
  tolerances: relative=1e-08, absolute=1e-50, solution=1e-08
  total number of linear solver iterations=1
  total number of function evaluations=2
  norm schedule ALWAYS
  SNESLineSearch Object: 1 MPI process
    type: bt
      interpolation: cubic
      alpha=1.000000e-04
    maxstep=1.000000e+08, minlambda=1.000000e-12
    tolerances: relative=1.000000e-08, absolute=1.000000e-15, lambda=1.000000e-08
    maximum iterations=40
```

在每个非线性迭代步中，我们使用 `KSPGMRES` 求解牛顿方程，并通过 `PCFIELDSPLIT` 进行预条件。根据 `DM` 提供的信息，问题被划分为两个块，再通过舒尔补将这两个块组合起来。分解类型设为 `FULL`，因此使用完整的舒尔补分解。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
  KSP Object: 1 MPI process
    type: gmres
      restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
      happy breakdown tolerance=1e-30
    maximum iterations=10000, initial guess is zero
    tolerances: relative=1e-09, absolute=1e-10, divergence=10000.
    left preconditioning
    using PRECONDITIONED norm type for convergence test
  PC Object: 1 MPI process
    type: fieldsplit
      FieldSplit with Schur preconditioner, factorization FULL
      Preconditioner for the Schur complement formed from A11
      Split info:
      Split number 0 Defined by IS
      Split number 1 Defined by IS
```

舒尔补的预条件器由预条件器矩阵的(1,1)块构造；该块设置为黏度加权质量矩阵。

```{literalinclude} /../src/snes/tutorials/ex69.c
:end-before: /*
:start-at: static void stokes_identity_J_kx
```

第一个块表示速度，其求解器采用GMRES迭代法和LU预条件。注意，前缀`fieldsplit_velocity_`由DM中的字段名自动生成。另外，这里有两个矩阵：一个来自原始矩阵，另一个来自用于构造预条件器的矩阵；两者完全相同。在经过优化、可扩展的求解器中，这个块很可能会采用其他方法求解；这里使用LU是为了验证。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
      KSP solver for A00 block
        KSP Object: (fieldsplit_velocity_) 1 MPI process
          type: gmres
            restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
            happy breakdown tolerance=1e-30
          maximum iterations=10000, initial guess is zero
          tolerances: relative=1e-05, absolute=1e-50, divergence=10000.
          left preconditioning
          using PRECONDITIONED norm type for convergence test
        PC Object: (fieldsplit_velocity_) 1 MPI process
          type: lu
            out-of-place factorization
            tolerance for zero pivot 2.22045e-14
            matrix ordering: nd
            factor fill ratio given 5., needed 1.15761
              Factored matrix:
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=30, cols=30
                  package used to perform factorization: petsc
                  total: nonzeros=426, allocated nonzeros=426
                    using I-node routines: found 17 nodes, limit used is 5
          linear system matrix followed by matrix used to construct the preconditioner:
          Mat Object: 1 MPI process
            type: seqaij
            rows=30, cols=30
            total: nonzeros=368, allocated nonzeros=368
            total number of mallocs used during MatSetValues calls=0
              using I-node routines: found 20 nodes, limit used is 5
          Mat Object: (fieldsplit_velocity_) 1 MPI process
            type: seqaij
            rows=30, cols=30
            total: nonzeros=368, allocated nonzeros=368
            total number of mallocs used during MatSetValues calls=0
              using I-node routines: found 20 nodes, limit used is 5
```

第二个块对应压力，前缀为 `fieldsplit_pressure_`，其求解器同样是 GMRES/LU。不过，由于我们从未显式组装舒尔补算子，因此无法对其进行分解。为此，我们在压力空间上组装黏度加权质量矩阵，用作近似。注意，舒尔补中包含速度块的求解器。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
      KSP solver for S = A11 - A10 inv(A00) A01
        KSP Object: (fieldsplit_pressure_) 1 MPI process
          type: gmres
            restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
            happy breakdown tolerance=1e-30
          maximum iterations=10000, initial guess is zero
          tolerances: relative=1e-09, absolute=1e-50, divergence=10000.
          left preconditioning
          using PRECONDITIONED norm type for convergence test
        PC Object: (fieldsplit_pressure_) 1 MPI process
          type: lu
            out-of-place factorization
            tolerance for zero pivot 2.22045e-14
            matrix ordering: nd
            factor fill ratio given 5., needed 1.2439
              Factored matrix:
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=9
                  package used to perform factorization: petsc
                  total: nonzeros=51, allocated nonzeros=51
                    not using I-node routines
          linear system matrix followed by matrix used to construct the preconditioner:
          Mat Object: (fieldsplit_pressure_) 1 MPI process
            type: schurcomplement
            rows=9, cols=9
              has attached null space
              Schur complement A11 - A10 inv(A00) A01
              A11
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=9
                  total: nonzeros=41, allocated nonzeros=41
                  total number of mallocs used during MatSetValues calls=0
                    has attached null space
                    not using I-node routines
              A10
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=9, cols=30
                  total: nonzeros=122, allocated nonzeros=122
                  total number of mallocs used during MatSetValues calls=0
                    not using I-node routines
              KSP of A00
                KSP Object: (fieldsplit_velocity_) 1 MPI process
                  type: gmres
                    restart=30, using classical (unmodified) Gram-Schmidt orthogonalization with no iterative refinement
                    happy breakdown tolerance=1e-30
                  maximum iterations=10000, initial guess is zero
                  tolerances: relative=1e-05, absolute=1e-50, divergence=10000.
                  left preconditioning
                  using PRECONDITIONED norm type for convergence test
                PC Object: (fieldsplit_velocity_) 1 MPI process
                  type: lu
                    out-of-place factorization
                    tolerance for zero pivot 2.22045e-14
                    matrix ordering: nd
                    factor fill ratio given 5., needed 1.15761
                      Factored matrix:
                        Mat Object: 1 MPI process
                          type: seqaij
                          rows=30, cols=30
                          package used to perform factorization: petsc
                          total: nonzeros=426, allocated nonzeros=426
                            using I-node routines: found 17 nodes, limit used is 5
                  linear system matrix followed by matrix used to construct the preconditioner:
                  Mat Object: 1 MPI process
                    type: seqaij
                    rows=30, cols=30
                    total: nonzeros=368, allocated nonzeros=368
                    total number of mallocs used during MatSetValues calls=0
                      using I-node routines: found 20 nodes, limit used is 5
                  Mat Object: (fieldsplit_velocity_) 1 MPI process
                    type: seqaij
                    rows=30, cols=30
                    total: nonzeros=368, allocated nonzeros=368
                    total number of mallocs used during MatSetValues calls=0
                      using I-node routines: found 20 nodes, limit used is 5
              A01
                Mat Object: 1 MPI process
                  type: seqaij
                  rows=30, cols=9
                  total: nonzeros=122, allocated nonzeros=122
                  total number of mallocs used during MatSetValues calls=0
                    using I-node routines: found 20 nodes, limit used is 5
          Mat Object: (fieldsplit_pressure_) 1 MPI process
            type: seqaij
            rows=9, cols=9
            total: nonzeros=41, allocated nonzeros=41
            total number of mallocs used during MatSetValues calls=0
              not using I-node routines
```

最后，SNES 的查看输出会列出系统矩阵以及用于构造预条件器的矩阵。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view"
    linear system matrix followed by matrix used to construct the preconditioner:
    Mat Object: 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=653, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        has attached null space
        using I-node routines: found 24 nodes, limit used is 5
    Mat Object: (prec_) 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=653, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        using I-node routines: found 24 nodes, limit used is 5
```

可以看到，两个矩阵的非零模式相同，尽管用于构造预条件器的矩阵只包含对角块。这是因为插入的零也被计入非零结构。若要移除这些非零项，可以设置 DM，使其在预分配时不插入零，并设置矩阵在组装时忽略零值。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_view -dm_preallocate_only -prec_mat_ignore_zero_entries"
    linear system matrix followed by matrix used to construct the preconditioner:
    Mat Object: 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=653, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        has attached null space
        using I-node routines: found 24 nodes, limit used is 5
    Mat Object: (prec_) 1 MPI process
      type: seqaij
      rows=39, cols=39
      total: nonzeros=409, allocated nonzeros=653
      total number of mallocs used during MatSetValues calls=0
        using I-node routines: found 29 nodes, limit used is 5
```

如果安装支持 X 窗口可视化，我们可以查看系统矩阵和预条件矩阵的稀疏结构。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-ksp_view_mat draw -prec_mat_view draw -draw_pause -1"
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-ksp_view_mat draw -prec_mat_view draw -draw_save $PETSC_DIR/mat.png"
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_preallocate_only -mat_ignore_zero_entries -prec_mat_ignore_zero_entries -ksp_view_mat draw -prec_mat_view draw -draw_save $PETSC_DIR/mat_sparse.png"
```

````{list-table}
* - ```{figure} /images/tutorials/physics/stokes_p2p1_sys_mat.png

    系统矩阵
    ```
  - ```{figure} /images/tutorials/physics/stokes_p2p1_sys_mat_sparse.png

    System matrix with sparse stencil
    ```
* - ```{figure} /images/tutorials/physics/stokes_p2p1_prec_mat.png

    用于构造预条件子的矩阵
    ```
  - ```{figure} /images/tutorials/physics/stokes_p2p1_prec_mat_sparse.png

    用于构造预条件子的矩阵（稀疏模板）
    ```
````

我们还可以通过选项检查求解器的收敛情况。线性和非线性求解器都在一次迭代内收敛，这正是我们期望的结果。为此，需要将外层 KSP 求解器和内层舒尔补求解器的容差都设得足够小。注意，舒尔补求解器会被调用两次，每次都在 7 次迭代后收敛。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason"
0 SNES Function norm 1.170604545948e-01
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 7
  0 KSP preconditioned resid norm 4.965098891419e-01 true resid norm 1.170604545948e-01 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 7
  1 KSP preconditioned resid norm 9.236813926190e-11 true resid norm 1.460072673561e-12 ||r(i)||/||b|| 1.247280884579e-11
Linear solve converged due to CONVERGED_ATOL iterations 1
1 SNES Function norm 1.460070661322e-12
```

通过细化网格，可以考察求解器的可扩展性。结果表明，舒尔补求解对网格细化具有良好的鲁棒性。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_refine 2 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason"
0 SNES Function norm 3.503062983054e-02
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  0 KSP preconditioned resid norm 9.943095979973e-01 true resid norm 3.503062983054e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  1 KSP preconditioned resid norm 1.148772629230e-10 true resid norm 2.693482255004e-13 ||r(i)||/||b|| 7.688934706664e-12
Linear solve converged due to CONVERGED_RTOL iterations 1
1 SNES Function norm 2.693649920420e-13
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_refine 4 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason"
0 SNES Function norm 8.969202737759e-03
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 6
  0 KSP preconditioned resid norm 3.322375727167e+00 true resid norm 8.969202737759e-03 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 6
  1 KSP preconditioned resid norm 6.112282404006e-10 true resid norm 8.543800889926e-14 ||r(i)||/||b|| 9.525708292843e-12
Linear solve converged due to CONVERGED_RTOL iterations 1
1 SNES Function norm 8.543893996362e-14
```

从精确求解器入手，可以检验离散化、方程和边界条件是否正确。此外，与稀疏直接求解相比，采用舒尔补形式为逐步提升可扩展性提供了路径。首先，我们将用可扩展性更好的方法替代动量算子的直接求解，因为后者的计算代价随 $N$ 超线性增长。尽管黏度存在变化，该算子仍为椭圆型，因此可以考虑采用多重网格。我们先使用代数多重网格：它能较好地处理系数变化，虽然设置时间比几何多重网格更长。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1" EXTRA_OPTIONS="-dm_refine 2 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_velocity_pc_type gamg -fieldsplit_velocity_ksp_converged_reason"
0 SNES Function norm 3.503062983054e-02
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 10
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  0 KSP preconditioned resid norm 9.943097452179e-01 true resid norm 3.503062983054e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 10
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  1 KSP preconditioned resid norm 1.503326145261e-05 true resid norm 1.089276827085e-06 ||r(i)||/||b|| 3.109498265814e-05
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 10
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 10
  2 KSP preconditioned resid norm 1.353007845554e-10 true resid norm 6.056095141823e-11 ||r(i)||/||b|| 1.728799959098e-09
Linear solve converged due to CONVERGED_RTOL iterations 2
1 SNES Function norm 6.056096909907e-11
```

这看起来还不错，但迭代次数会随网格细化而增加：细化3次、4次和5次时，迭代次数分别为16、30和70。将平滑器的迭代次数增至4次（`-fieldsplit_velocity_mg_levels_ksp_max_it 4`）可以减少迭代次数，但仍无法阻止其随网格细化而增长。改用 W 循环或全多重网格也没有帮助。这很可能是因为 MIS 生成的粗网格不适合 $P_2$ 离散化。

我们也可以改用几何多重网格，以期获得更准确的粗网格。选项 `-dm_refine_hierarchy` 会生成由细化网格组成的层次结构，并自动设置多重网格层数。这样，我们只需指定 `-fieldsplit_velocity_pc_type mg`，如下面的测试所示：

```{literalinclude} /../src/snes/tutorials/ex69.c
:end-before: 'test:'
:start-at: 'suffix: p2p1_gmg'
```

对于初始网格，这种方法表现良好：

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 2 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_velocity_ksp_converged_reason"
0 SNES Function norm 3.503062983054e-02
  0 KSP unpreconditioned resid norm 3.503062983054e-02 true resid norm 3.503062983054e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  1 KSP unpreconditioned resid norm 4.643855168829e-06 true resid norm 4.643855168807e-06 ||r(i)||/||b|| 1.325655630878e-04
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  2 KSP unpreconditioned resid norm 1.520240889941e-11 true resid norm 1.520239396618e-11 ||r(i)||/||b|| 4.339743258890e-10
Linear solve converged due to CONVERGED_ATOL iterations 2
1 SNES Function norm 1.520237877998e-11
```

而且，网格进一步细化后，这种方法仍然稳定。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 4 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_velocity_ksp_converged_reason"
0 SNES Function norm 3.503062983054e-02
  0 KSP unpreconditioned resid norm 3.503062983054e-02 true resid norm 3.503062983054e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 8
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  1 KSP unpreconditioned resid norm 4.643855168829e-06 true resid norm 4.643855168807e-06 ||r(i)||/||b|| 1.325655630878e-04
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 4
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 9
  Linear fieldsplit_velocity_ solve converged due to CONVERGED_RTOL iterations 5
  2 KSP unpreconditioned resid norm 1.520240889941e-11 true resid norm 1.520239396618e-11 ||r(i)||/||b|| 4.339743258890e-10
Linear solve converged due to CONVERGED_ATOL iterations 2
1 SNES Function norm 1.520237877998e-11
```

最后，我们可以简化压力子问题的求解器。`ILU(0)` 已足以在网格细化时保持迭代次数不变。还可以调整内层多重网格和舒尔补求解的容差，进一步优化预条件器：减少内层迭代次数，但可能增加外层迭代次数。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 2 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_pressure_pc_type ilu"
0 SNES Function norm 3.503062983054e-02
  0 KSP unpreconditioned resid norm 3.503062983054e-02 true resid norm 3.503062983054e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  1 KSP unpreconditioned resid norm 4.643855785779e-06 true resid norm 4.643855785812e-06 ||r(i)||/||b|| 1.325655807011e-04
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  2 KSP unpreconditioned resid norm 1.521944777036e-11 true resid norm 1.521942998859e-11 ||r(i)||/||b|| 4.344606437913e-10
Linear solve converged due to CONVERGED_ATOL iterations 2
1 SNES Function norm 1.521943449163e-11
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 4 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_pressure_pc_type ilu"
0 SNES Function norm 8.969202737759e-03
  0 KSP unpreconditioned resid norm 8.969202737759e-03 true resid norm 8.969202737759e-03 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  1 KSP unpreconditioned resid norm 2.234849111673e-05 true resid norm 2.234849111674e-05 ||r(i)||/||b|| 2.491692045566e-03
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  2 KSP unpreconditioned resid norm 1.205594722917e-10 true resid norm 1.205594316079e-10 ||r(i)||/||b|| 1.344148807121e-08
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  3 KSP unpreconditioned resid norm 1.461086575333e-15 true resid norm 2.284323415523e-15 ||r(i)||/||b|| 2.546852247977e-13
Linear solve converged due to CONVERGED_ATOL iterations 3
1 SNES Function norm 2.317901194143e-15
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 6 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_pressure_pc_type ilu"
0 SNES Function norm 2.252260693635e-03
  0 KSP unpreconditioned resid norm 2.252260693635e-03 true resid norm 2.252260693635e-03 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 9
  1 KSP unpreconditioned resid norm 1.220195757583e-05 true resid norm 1.220195757579e-05 ||r(i)||/||b|| 5.417648858445e-03
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  2 KSP unpreconditioned resid norm 2.683367607036e-09 true resid norm 2.683367591382e-09 ||r(i)||/||b|| 1.191410745197e-06
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 10
  3 KSP unpreconditioned resid norm 5.510932827474e-13 true resid norm 5.511665167379e-13 ||r(i)||/||b|| 2.447170162386e-10
Linear solve converged due to CONVERGED_ATOL iterations 3
1 SNES Function norm 5.511916500930e-13
```

我们可以通过增大波数和粘度扰动幅度来提高问题的难度。将参数 $B$ 设为 6.9 后，单元内的粘度相差达一百万倍。在这种情况下，雅可比矩阵计算的精度损失已足以导致泰勒检验失败，但问题仍能高效求解。

```console
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 2 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_pressure_pc_type ilu -m 2 -n 2 -B 6.9"
L_2 Error: [4.07817e-06, 0.0104694]
L_2 Residual: 0.0145403
Taylor approximation converging at order 1.00
0 SNES Function norm 3.421266970274e-02
  0 KSP unpreconditioned resid norm 3.421266970274e-02 true resid norm 3.421266970274e-02 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 21
  1 KSP unpreconditioned resid norm 2.066264276201e-05 true resid norm 2.066264276201e-05 ||r(i)||/||b|| 6.039471032675e-04
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 20
  2 KSP unpreconditioned resid norm 1.295461366009e-10 true resid norm 1.295461419342e-10 ||r(i)||/||b|| 3.786496144842e-09
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 20
  3 KSP unpreconditioned resid norm 1.954355290546e-15 true resid norm 1.954135246291e-15 ||r(i)||/||b|| 5.711729786858e-14
Linear solve converged due to CONVERGED_ATOL iterations 3
1 SNES Function norm 1.946196473520e-15
$ make -f ./gmakefile test search="snes_tutorials-ex69_p2p1_gmg" EXTRA_OPTIONS="-dm_refine_hierarchy 6 -snes_monitor -ksp_monitor_true_residual -ksp_converged_reason -fieldsplit_pressure_ksp_converged_reason -fieldsplit_pressure_pc_type ilu -m 2 -n 2 -B 6.9"
L_2 Error: [1.52905e-09, 4.72606e-05]
L_2 Residual: 7.18836e-06
Taylor approximation converging at order 1.00
0 SNES Function norm 2.252034794902e-03
  0 KSP unpreconditioned resid norm 2.252034794902e-03 true resid norm 2.252034794902e-03 ||r(i)||/||b|| 1.000000000000e+00
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 19
  1 KSP unpreconditioned resid norm 1.843225742581e-05 true resid norm 1.843225742582e-05 ||r(i)||/||b|| 8.184712539768e-03
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 19
  2 KSP unpreconditioned resid norm 1.410472862037e-09 true resid norm 1.410472860342e-09 ||r(i)||/||b|| 6.263104209294e-07
  Linear fieldsplit_pressure_ solve converged due to CONVERGED_RTOL iterations 19
  3 KSP unpreconditioned resid norm 1.051996270409e-14 true resid norm 1.064465321443e-14 ||r(i)||/||b|| 4.726682393419e-12
Linear solve converged due to CONVERGED_ATOL iterations 3
1 SNES Function norm 1.063917948054e-14
```

## 参考文献

```{bibliography} /petsc.bib
:filter: docname in docnames
```

