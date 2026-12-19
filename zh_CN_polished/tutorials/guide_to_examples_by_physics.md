# 按物理领域划分的教程

```{highlight} none
```

下面列出一些模拟特定物理问题的示例，方便需要求解特定控制方程的用户查找相关示例。PETSc 往往提供多个针对同一物理问题的示例，采用不同的数值方法，例如不同的离散化方法、网格划分策略、闭合模型或参数范围。

## 泊松方程

泊松方程

$$
-\Delta u = f
$$

该方程可用于描述静电学、稳态扩散等物理过程。PETSc 中有许多示例求解这一方程。

> 有限差分
> : :2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES 示例 5</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex45.c.html">KSP 示例 45</a>
>
> 有限元
> : :2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex12.c.html">SNES 示例 12</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex12.c.html">SNES 示例 12</a>

## 弹性静力学

弹性静力学方程描述物体内部应力与体力之间的平衡

$$
-\nabla\cdot \bm \sigma = \bm f
$$

其中，$\bm\sigma$ 为应力张量。对于小应变下的线性各向同性弹性，具体的应力–应变关系为

$$
-\nabla\cdot \left( \lambda I \operatorname{trace}(\bm\varepsilon) + 2\mu \bm\varepsilon \right) = \bm f
$$

其中，应变张量 $\bm \varepsilon$ 定义为

$$
\bm \varepsilon = \frac{1}{2} \left(\nabla \bm u + (\nabla \bm u)^T \right)
$$

其中，$\bm u$ 表示物体的无穷小位移。由此得到的离散化问题使用 PETSc 的非线性求解器求解。

> 有限元
> : :2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex17.c.html">SNES 示例 17</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex17.c.html">SNES 示例 17</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex56.c.html">SNES 示例 56</a>

若考虑物体的有限应变，则可用变形梯度的行列式表示应力—应变关系：

$$
J = \mathrm{det}(F) = \mathrm{det}\left(\nabla u\right)
$$

以及右 Cauchy-Green 变形张量

$$
C = F^T F
$$

从而

$$
\frac{\mu}{2} \left( \mathrm{Tr}(C) - 3 \right) + J p + \frac{\kappa}{2} (J - 1) = 0
$$

该示例将各项都表示为 $F$ 的行列式和余子式。

> 有限元
> :

## 斯托克斯方程

{doc}`physics/guide_to_stokes`

## 欧拉方程

尚未开发

## 热方程

随时间变化的热方程

$$
\frac{\partial u}{\partial t} - \Delta u = f
$$

该方程用于模拟热传导、随时间变化的扩散及其他物理过程。

> 有限元
> : :2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex45.c.html">TS 示例 45</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex45.c.html">TS 示例 45</a>

## 纳维–斯托克斯方程

随时间变化的不可压缩纳维–斯托克斯方程

$$
\begin{aligned}
\frac{\partial u}{\partial t} + u\cdot\nabla u - \nabla \cdot \left(\mu \left(\nabla u + \nabla u^T\right)\right) + \nabla p + f &= 0 \\
\nabla\cdot u &= 0 \end{aligned}
$$

该方程适用于低至中等雷诺数的不可压缩流体流动。

> 有限元
> : :2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex46.c.html">TS 示例 46</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex46.c.html">TS 示例 46</a>

