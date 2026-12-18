(ch_dt)=

# PetscDT：PETSc 中的离散化技术

本章讨论支持 PETSc 中更高层离散化的底层基础设施，其中包括求积和概率分布等内容。

## 求积

## 概率分布

概率分布函数（PDF）返回给定位置 $P(x)$ 处的概率密度，因此位置位于 $[x, x+dx]$ 中的事件的概率为 $P(x) dx$。这意味着我们必须有归一化条件，

$$
\int_\Omega P(x) dx = 1.
$$

其中 :math:Omega 是 $x$ 的定义域。这要求 PDF 的单位必须是体积形式 $dx$ 的倒数，这意味着它在缩放之下是 $d$ 阶齐次的

$$
pdf(x) = \lambda^d P(\lambda x).
$$

我们可以使用归一化条件来检查这一点，

$$
\begin{aligned}
  \int_\Omega P(x) dx &= \int_\Omega P(\lambda s) \lambda^d ds \\
                      &= \int_\Omega P(s) \lambda^{-d} \lambda^d ds \\
                      &= \int_\Omega P(s) ds \\
                      &= 1
\end{aligned}
$$

累积分布函数（CDF）是 PDF 的不完全积分，

$$
C(x) = \int^x_{x_-} P(s) ds
$$

其中 $x_-$ 是我们定义域的下限。我们可以利用这一定义推导出缩放对 CDF 的影响，

$$
\begin{aligned}
  C(\lambda x) &= \int^{\lambda x}_{x_-} P(s) ds \\
               &= \int^{x}_{x_-} \lambda^d P(\lambda t) dt \\
               &= \int^{x}_{x_-} P(t) dt \\
               &= C(x)
\end{aligned}
$$

因此 CDF 本身是尺度不变且无量纲的。

在 PETSc 中，我们不为 PDF 添加尺度参数，因为所有变量都被假定为无量纲。这意味着输入到 PDF 和 CDF 的量应按 $x$ 单位的适当因子进行缩放，并且如果输出在库外使用，可以重新缩放。
