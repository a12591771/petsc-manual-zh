(ch_dt)=

# PetscDT：PETSc 中的离散化技术

本章介绍 PETSc 中支持高层离散化的底层基础设施，包括求积和概率分布等。

## 求积

## 概率分布

概率分布函数（PDF）给出位置 $x$ 处的概率密度 $P(x)$，因此事件发生位置落在区间 $[x, x+dx]$ 内的概率为 $P(x) dx$。这意味着 PDF 必须满足归一化条件：

$$
\int_\Omega P(x) dx = 1.
$$

其中，:math:Omega 是 $x$ 的定义域。由此可知，PDF 的单位必须是体积元 $dx$ 的倒数；也就是说，在缩放下它是 $d$ 阶齐次的：

$$
pdf(x) = \lambda^d P(\lambda x).
$$

可以利用归一化条件验证这一点：

$$
\begin{aligned}
  \int_\Omega P(x) dx &= \int_\Omega P(\lambda s) \lambda^d ds \\
                      &= \int_\Omega P(s) \lambda^{-d} \lambda^d ds \\
                      &= \int_\Omega P(s) ds \\
                      &= 1
\end{aligned}
$$

累积分布函数（CDF）是 PDF 从定义域下限到给定位置的积分：

$$
C(x) = \int^x_{x_-} P(s) ds
$$

其中，$x_-$ 是定义域的下限。根据这个定义，可以推导缩放对 CDF 的影响：

$$
\begin{aligned}
  C(\lambda x) &= \int^{\lambda x}_{x_-} P(s) ds \\
               &= \int^{x}_{x_-} \lambda^d P(\lambda t) dt \\
               &= \int^{x}_{x_-} P(t) dt \\
               &= C(x)
\end{aligned}
$$

因此，CDF 本身具有尺度不变性，且无量纲。

PETSc 中的 PDF 不接受尺度参数，因为所有变量都假定为无量纲。因此，传给 PDF 和 CDF 的输入应按 $x$ 的单位采用相应的缩放因子；若在库外使用输出，则可对其重新缩放。