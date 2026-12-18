(roadmap)=

# PETSc路线图

PETSc开发计划的主要重点领域包括以下内容。

- 继续实现先进算法，为大规模非线性问题提供最先进的问题求解基础设施。

- GPU支持，包括NVIDIA、AMD和Intel系统。

- 可微软件。即在 PETSc 的所有组件和 PETSc 模拟中提供更多支持，用于提供和传递导数信息，并使其可供用户以及 PyTorch、JAX 和 TensorFlow 等机器学习软件使用。这可以包括算法微分（例如 `TSAdjoint`）和自动微分。

- 批处理。使用可能的多级并行性，高效地一起求解结构相似的问题。

- 增强的语言绑定。

  - 更易用的 Python 使用方式，包括与 **NumPy**、PyTorch、JAX 和 TensorFlow 的透明互操作。
  - Julia 绑定。
  - Rust 绑定。

