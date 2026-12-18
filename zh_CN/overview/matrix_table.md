(doc_matrix)=

# PETSc 中可用的矩阵类型摘要

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - Format
  - 矩阵类型
  - 构造函数
  - 外部包
  - 详情
* - CSR
  - `MATAIJ`
  - `MatCreateAIJ()`
  -
  - 压缩稀疏行
* -
  - `MATAIJMKL`
  - `MatCreateMPIAIJMKL()`
  - Intel oneAPI MKL
  - OpenMP 支持
* -
  - `MATAIJSELL`
  - `MatCreateMPIAIJSELL()`
  -
  - SIMD 加速
* -
  - `MATAIJPERM`
  - `MatCreateMPIAIJPERM()`
  -
  - 向量化版本
* -
  - `MATAIJCUSPARSE`
  - `MatCreateAIJCUSPARSE()`
  - NVIDIA cuSPARSE 库
  - NVIDIA GPU 加速
* -
  - `MATAIJHIPSPARSE`
  - `MatCreateAIJHIPSPARSE()`
  - AMD hipSPARSE 库
  - AMD GPU 加速
* -
  - `MATAIJKOKKOS`
  - `MatCreateAIJKokkos()`
  - Kokkos
  - GPU 加速
* - Constant row length
  - `MATAIJCRL`
  - `MatCreateMPIAIJCRL()`
  -
  - 向量化版本
* - Multiple applications of single `MATAIJ`
  - `MATMAIJ`
  - `MatCreateMAIJ()`
  -
  - 常用于对多分量向量的每个分量执行相同的插值
* - Kronecker product of sparse matrix $A$; $I \otimes S + A \otimes T$
  - `MATKAIJ`
  - `MatCreateKAIJ()`
  -
  -
* - Sliced Ellpack
  - `MATSELL`
  - `MatCreateSELL()`
  -
  - SIMD 与 GPU 加速
* - Block CSR
  - `MATBAIJ`
  - `MatCreateBAIJ()`
  -
  - 块压缩稀疏行
* - Symmetric Block CSR
  - `MATSBAIJ`
  - `MatCreateSBAIJ()`
  -
  - 上三角压缩稀疏行
* - Dense
  - `MATDENSE`
  - `MatCreateDense()`
  -
  - 列主序存储
* -
  - `MATELEMENTAL`
  - `MatCreate()` 后接 `MatSetType()`
  - 由 Jack Poulson 开发的 Elemental
  - 块循环存储
* -
  - `MATSCALAPACK`
  - `MatCreateScaLAPACK()`
  - ScaLAPACK
  - 块循环存储
* -
  - `MATDENSECUDA`
  - `MatCreateDenseCUDA()`
  -
  - NVIDIA GPU 加速
* -
  - `MATDENSEHIP`
  - `MatCreateDenseHIP()`
  -
  - AMD GPU 加速
* - `MatMult()` via finite differencing of a function
  - `MATMFFD`，参见 {any}`sec_nlmatrixfree`
  - `MatCreateMFFD()`，另请参见 `MatCreateSNESMF()`
  -
  - 仅提供矩阵-向量乘积
* - User-provided operations
  - `MATSHELL`，另请参见 {any}`sec_matrixfree`
  - `MatCreateShell()`
  -
  -
* - Low-rank updates
  - `MATLMVM`, `MATLMVMDFP`, `MATLMVMBFGS`, `MATLMVMSR1`, ...
  - `MatCreateLMVMBFGS()`, `MatCreateLMVMDFP()`, `MatCreateLMVMSR1()`, ...
  -
  - 有限内存 BFGS 风格矩阵
* -
  - `MATLRC`
  - `MatCreateLRC()`
  -
  - $A + UCV^T$
* - FFT
  - `MATFFTW`
  - `MatCreateFFT()`
  - FFTW
  -
* -
  - `MATSEQCUFFT`
  - `MatCreateSeqCUFFT()`
  - NVIDIA 的 CuFFT
  - NVIDIA GPU
* - Hierarchical
  - `MATHTOOL`
  - `MatCreateHtoolFromKernel()`
  - Htool
  -
* -
  - `MATH2OPUS`
  - `MatCreateH2OpusFromMat()`
  - $\mathcal H^2$ 矩阵
  -
* - Transpose, $A^T$, virtual
  - `MATTRANSPOSEVIRTUAL`
  - `MatCreateTranspose()`
  -
  -
* - Hermitian Transpose, $A^H$, virtual
  - `MATHERMITIANTRANSPOSEVIRTUAL`
  - `MatCreateHermitianTranspose()`
  -
  -
* - Normal, $A^TA$, virtual
  - `MATNORMAL`
  - `MatCreateNormal()`
  -
  -
* - Hermitian Normal, $A^HA$, virtual
  - `MATNORMALHERMITIAN`
  - `MatCreateNormalHermitian()`
  -
  -
* - Schur complement
  - `MATSCHURCOMPLEMENT`
  - `MatCreateSchurComplement()`, `MatGetSchurComplement()`
  -
  -
* - Sub-matrix, virtual
  - `MATSUBMATRIX`
  - `MatCreateSubMatrixVirtual()`
  -
  - 提供 `MatMult()` 及类似操作
* -
  - `MATLOCALREF`
  - `MatCreateLocalRef()`
  -
  - 用于矩阵组装
* - Nested matrix
  - `MATNEST`
  - `MatCreateNest()`
  -
  -
* - Scatter operator
  - `MATSCATTER`
  - `MatCreateScatter()`
  -
  -
* - Centering operator
  - `MATCENTERING`
  - `MatCreateCentering()`
  -
  - $I - \frac{1}{N}e e^T$, $e=[1,\dots,1]^T$
* - Block matrix
  - `MATBLOCKMAT`
  - `MatCreateBlockMat()`
  -
  -
```
