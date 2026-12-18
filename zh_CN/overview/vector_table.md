(doc_vector)=

# PETSc 中可用的向量类型概述

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Format
  - 向量类型
  - 外部包
  - 详情
* - Dense array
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
* - Nested
  - `VECNEST`
  -
  - 提供对内层向量的高效访问
```

