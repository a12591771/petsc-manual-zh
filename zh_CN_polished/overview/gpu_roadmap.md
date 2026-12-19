(doc_gpu_roadmap)=

# GPU 支持路线图

PETSc 提供 GPU 向量和矩阵实现：NVIDIA GPU 可使用 CUDA，AMD GPU 可使用 HIP；Kokkos 则可分别通过 CUDA、HIP 或 SYCL 支持 NVIDIA、AMD 和 Intel GPU。ViennaCL 提供的 OpenCL 支持也可作为 {ref}`旧版后端 <doc_config_accel_opencl>` 使用。

请参阅 FAQ 中的 {ref}`相关主题 <doc_faq_gpuhowto>`，了解如何启用 GPU 后端。

:::{note}
PETSc 采用单一源代码编程模型；求解器后端通过**运行时**选项和配置选项选择，无需更改 API。

理想情况下，用户无需修改源代码，即可使用新的后端实现。
:::

以下后端提供向量和矩阵运算。具体支持范围因运算和矩阵类型而异。

```{list-table}
:widths: auto
:header-rows: 1

* - 编程模型
  - 支持包
  - `Vec` 状态
  - `Mat` 状态
  - 支持的 GPU 类型
* - CUDA
  - cuBLAS/cuSPARSE
  - 支持
  - 支持
  - NVIDIA GPU
* - HIP
  - ROCm
  - 支持
  - 支持
  - AMD GPU
* - SYCL
  - Kokkos 和 Kokkos Kernels
  - 通过 Kokkos 支持
  - 通过 Kokkos 支持
  - Intel GPU
* - OpenCL
  - ViennaCL
  - 旧版支持
  - 旧版支持
  - NVIDIA、AMD、Intel GPU
* - Kokkos
  - Kokkos 和 Kokkos Kernels
  - 支持
  - 支持
  - NVIDIA、AMD、Intel GPU
```

______________________________________________________________________

大多数 Krylov 方法使用所选的向量和矩阵实现执行线性代数运算。预条件器能否在 GPU 上执行，取决于其各个组件，包括平滑器和粗网格求解器。仅选择 GPU 向量和矩阵，并不会使应用程序的残差或雅可比回调在 GPU 上执行。

`MatSetPreallocationCOO()` 和 `MatSetValuesCOO()` 支持使用 `MATAIJCUSPARSE`、`MATAIJHIPSPARSE` 和 `MATAIJKOKKOS` 在 GPU 上组装矩阵。应用程序可以在设备上计算矩阵值，再将其传给 `MatSetValuesCOO()`。使用 `-log_view` 检查 GPU 上的计算活动及主机与设备之间的数据传输；流执行顺序和当前限制请参阅 {any}`ch_device`。

:::{important}
:class: yellow

欢迎您协助我们进一步完善 PETSc 的 GPU 支持。请参阅 PETSc 开发者{ref}`文档 <ind_developers>`。我们的 [GitLab](https://gitlab.com/petsc/petsc) 仓库使用 `GPU` 标签标记所有与 GPU 相关的工作。
:::

