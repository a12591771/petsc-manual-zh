(doc_matrix)=

# PETSc 中可用的矩阵类型摘要

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* - 格式
  - 矩阵类型
  - 构造函数
  - 外部软件包
  - 说明
* - CSR
  - `MATAIJ`
  - `MatCreateAIJ()`
  -
  - 压缩稀疏行
* -
  - `MATAIJMKL`
  - `MatCreateMPIAIJMKL()`
  - Intel oneAPI MKL
  - 支持 OpenMP
* -
  - `MATAIJSELL`
  - `MatCreateMPIAIJSELL()`
  -
  - SIMD 加速
* -
  - `MATAIJPERM`
  - `MatCreateMPIAIJPERM()`
  -
  - 向量化实现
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
* - 固定行长
  - `MATAIJCRL`
  - `MatCreateMPIAIJCRL()`
  -
  - 向量化实现
* - 单个 `MATAIJ` 的多次应用
  - `MATMAIJ`
  - `MatCreateMAIJ()`
  -
  - 常用于对多分量向量的各分量执行相同的插值
* - 稀疏矩阵 $A$ 的 Kronecker 积；$I \otimes S + A \otimes T$
  - `MATKAIJ`
  - `MatCreateKAIJ()`
  -
  -
* - 切片式 Ellpack
  - `MATSELL`
  - `MatCreateSELL()`
  -
  - SIMD 和 GPU 加速
* - 块 CSR
  - `MATBAIJ`
  - `MatCreateBAIJ()`
  -
  - 块压缩稀疏行
* - 对称块 CSR
  - `MATSBAIJ`
  - `MatCreateSBAIJ()`
  -
  - 上三角压缩稀疏行
* - 稠密矩阵
  - `MATDENSE`
  - `MatCreateDense()`
  -
  - 列主序存储
* -
  - `MATELEMENTAL`
  - 先调用 `MatCreate()`，再调用 `MatSetType()`
  - Jack Poulson 开发的 Elemental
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
* - 通过对函数进行有限差分来实现 `MatMult()`
  - `MATMFFD`，参见 {any}`sec_nlmatrixfree`
  - `MatCreateMFFD()`；另请参见 `MatCreateSNESMF()`
  -
  - 仅提供矩阵-向量乘积
* - 用户提供的运算
  - `MATSHELL`，另请参见 {any}`sec_matrixfree`
  - `MatCreateShell()`
  -
  -
* - 低秩更新
  - `MATLMVM`, `MATLMVMDFP`, `MATLMVMBFGS`, `MATLMVMSR1`, ...
  - `MatCreateLMVMBFGS()`, `MatCreateLMVMDFP()`, `MatCreateLMVMSR1()`, ...
  -
  - 有限记忆 BFGS 类矩阵
* -
  - `MATLRC`
  - `MatCreateLRC()`
  -
  - $A + UCV^T$
* - 快速傅里叶变换（FFT）
  - `MATFFTW`
  - `MatCreateFFT()`
  - FFTW
  -
* -
  - `MATSEQCUFFT`
  - `MatCreateSeqCUFFT()`
  - NVIDIA CuFFT
  - NVIDIA GPU
* - 层次矩阵
  - `MATHTOOL`
  - `MatCreateHtoolFromKernel()`
  - Htool
  -
* -
  - `MATH2OPUS`
  - `MatCreateH2OpusFromMat()`
  - $\mathcal H^2$ 矩阵
  -
* - 转置矩阵，$A^T$，虚拟
  - `MATTRANSPOSEVIRTUAL`
  - `MatCreateTranspose()`
  -
  -
* - 共轭转置矩阵，$A^H$，虚拟
  - `MATHERMITIANTRANSPOSEVIRTUAL`
  - `MatCreateHermitianTranspose()`
  -
  -
* - 正规矩阵，$A^TA$，虚拟
  - `MATNORMAL`
  - `MatCreateNormal()`
  -
  -
* - Hermitian 正规矩阵，$A^HA$，虚拟
  - `MATNORMALHERMITIAN`
  - `MatCreateNormalHermitian()`
  -
  -
* - Schur 补
  - `MATSCHURCOMPLEMENT`
  - `MatCreateSchurComplement()`, `MatGetSchurComplement()`
  -
  -
* - 子矩阵，虚拟
  - `MATSUBMATRIX`
  - `MatCreateSubMatrixVirtual()`
  -
  - 提供 `MatMult()` 等操作
* -
  - `MATLOCALREF`
  - `MatCreateLocalRef()`
  -
  - 用于矩阵组装
* - 嵌套矩阵
  - `MATNEST`
  - `MatCreateNest()`
  -
  -
* - 散射算子
  - `MATSCATTER`
  - `MatCreateScatter()`
  -
  -
* - 中心化算子
  - `MATCENTERING`
  - `MatCreateCentering()`
  -
  - $I - \frac{1}{N}e e^T$, $e=[1,\dots,1]^T$
* - 分块矩阵
  - `MATBLOCKMAT`
  - `MatCreateBlockMat()`
  -
  -
```
