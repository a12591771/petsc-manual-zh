(doc_vector)=

# PETSc 中可用的向量类型概述

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 格式
  - 向量类型
  - 外部软件包
  - 说明
* - 稠密数组
  - `VECSTANDARD`
  - BLAS
  -
* -
  - `VECCUDA`
  - NVIDIA 的 cuBLAS
  - NVIDIA GPU
* -
  - `VECHIP`
  - AMD 的 RocBLAS
  - AMD GPU
* -
  - `VECKOKKOS`
  - Kokkos
  - GPU、CPU、OpenMP
* - 嵌套向量
  - `VECNEST`
  -
  - 可高效访问内层向量
```

