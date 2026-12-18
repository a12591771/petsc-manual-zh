(doc_gpu_roadmap)=

# GPU 支持路线图

PETSc 提供 GPU 向量和矩阵实现：对 NVIDIA GPU 使用 CUDA，对 AMD GPU 使用 HIP，以及针对 NVIDIA、AMD 或 Intel GPU 分别使用带 CUDA、HIP 或 SYCL 的 Kokkos。通过 ViennaCL 提供的 OpenCL 支持也可作为 {ref}`legacy backend <doc_config_accel_opencl>` 获得。

请参阅 FAQ {ref}`topic <doc_faq_gpuhowto>`，其中展示了如何启用 GPU 后端。

:::{note}
PETSc 采用单一源代码编程模型，其中求解器后端作为**运行时**选项和配置选项进行选择，无需更改 API。

用户（理想情况下）永远不必为了利用新的后端实现而更改源代码。
:::

以下后端提供向量和矩阵操作。覆盖范围因操作和矩阵类型而异。

```{list-table}
:widths: auto
:header-rows: 1

* - Programming Model
  - 支持包
  - `Vec` 状态
  - `Mat` 状态
  - 支持的 GPU 类型
* - CUDA
  - cuBLAS/cuSPARSE
  - SUPPORTED
  - SUPPORTED
  - NVIDIA GPU
* - HIP
  - ROCm
  - SUPPORTED
  - SUPPORTED
  - AMD GPU
* - SYCL
  - Kokkos 和 Kokkos Kernels
  - 通过 Kokkos 支持
  - 通过 Kokkos 支持
  - Intel GPU
* - OpenCL
  - ViennaCL
  - 传统支持
  - 传统支持
  - NVIDIA、AMD、Intel GPU
* - Kokkos
  - Kokkos 和 Kokkos Kernels
  - SUPPORTED
  - SUPPORTED
  - NVIDIA、AMD、Intel GPU
```

______________________________________________________________________

大多数 Krylov 方法使用所选向量和矩阵实现进行线性代数运算。预条件器的 GPU 执行取决于其组件，包括平滑器和粗求解器。选择 GPU 向量和矩阵并不会使应用程序的残差或雅可比回调在 GPU 上执行。

`MatSetPreallocationCOO()` 和 `MatSetValuesCOO()` 支持使用 `MATAIJCUSPARSE`、`MATAIJHIPSPARSE` 和 `MATAIJKOKKOS` 进行 GPU 矩阵组装。应用程序可以在设备上计算值并将其传递给 `MatSetValuesCOO()`。使用 `-log_view` 检查 GPU 工作和主机-设备传输，并参阅 {any}`ch_device` 了解流排序和当前限制。

:::{important}
:class: yellow

我们可以借助您的帮助进一步开发面向 GPU 的 PETSc；请参阅 PETSc 开发者 {ref}`documentation <ind_developers>`。标签 `GPU` 用于我们的 [GitLab](https://gitlab.com/petsc/petsc) 仓库中所有涉及 GPU 的活动。
:::

