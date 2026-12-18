# 按物理领域划分的教程

```{highlight} none
```

下面我们列出模拟特定物理问题的示例，以便对某组控制方程感兴趣的用户能够轻松找到相关示例。PETSc 通常会有多个示例针对同一物理问题，使用不同的数值工具，例如不同的离散化方法、网格划分策略、闭合模型或参数区间。

## 泊松

泊松方程

$$
-\Delta u = f
$$

用于模拟静电学、稳态扩散及其他物理过程。许多 PETSc 示例都求解该方程。

> 有限差分：:2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex5.c.html">SNES 示例 5</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ksp/ksp/tutorials/ex45.c.html">KSP example 45</a>
>
> 有限元：:2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex12.c.html">SNES 示例 12</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex12.c.html">SNES example 12</a>

## 弹性静力学

弹性静力学方程使体力与物体内的应力相平衡

$$
-\nabla\cdot \bm \sigma = \bm f
$$

其中 $\bm\sigma$ 是应力张量。描述无穷小应变的线性各向同性弹性具有以下特定的应力-应变关系

$$
-\nabla\cdot \left( \lambda I \operatorname{trace}(\bm\varepsilon) + 2\mu \bm\varepsilon \right) = \bm f
$$

其中应变张量 $\bm \varepsilon$ 由下式给出

$$
\bm \varepsilon = \frac{1}{2} \left(\nabla \bm u + (\nabla \bm u)^T \right)
$$

其中 $\bm u$ 是物体的无穷小位移。由此得到的离散化使用 PETSc 的非线性求解器

有限元：:2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex17.c.html">SNES 示例 17</a>
  :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex17.c.html">SNES example 17</a>
  :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex56.c.html">SNES example 56</a>

如果允许物体发生有限应变，我们可以用变形梯度的雅可比来表示应力-应变关系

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

在示例中，所有内容都用 $F$ 的行列式和余子式表示。

> 有限元：

## 斯托克斯

{doc}`physics/guide_to_stokes`

## Euler

尚未开发

## 热方程

瞬态热方程

$$
\frac{\partial u}{\partial t} - \Delta u = f
$$

用于模拟热流、时间相关扩散及其他物理过程。

> 有限元：:2D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex45.c.html">TS 示例 45</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex45.c.html">TS example 45</a>

## 纳维-斯托克斯

时间相关的不可压缩纳维-斯托克斯方程

$$
\begin{aligned}
\frac{\partial u}{\partial t} + u\cdot\nabla u - \nabla \cdot \left(\mu \left(\nabla u + \nabla u^T\right)\right) + \nabla p + f &= 0 \\
\nabla\cdot u &= 0 \end{aligned}
$$

适用于低至中等雷诺数的不可压缩流体流动。

> 有限元：：2D：<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex46.c.html">TS 示例 46</a>
>   :3D: <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex46.c.html">TS example 46</a>

