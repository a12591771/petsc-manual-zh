(roadmap)=

# PETSc 开发路线图

PETSc 计划重点推进以下几个开发方向。

- 持续实现先进算法，为大规模非线性问题提供一流的问题求解基础设施。

- 支持 GPU，包括 NVIDIA、AMD 和 Intel 平台。

- 可微软件。加强 PETSc 各组件及基于 PETSc 的仿真对导数信息的生成和传递的支持，使用户及 PyTorch、JAX、TensorFlow 等机器学习软件能够使用这些信息。相关方法可包括算法求导（例如 `TSAdjoint`）和自动微分。

- 批处理。利用可能的多层并行，高效地联合求解结构相似的问题。

- 改进语言绑定。

  - 提升 Python 的易用性，包括与 **NumPy**、PyTorch、JAX 和 TensorFlow 的无缝互操作。
  - 提供 Julia 绑定。
  - 提供 Rust 绑定。

