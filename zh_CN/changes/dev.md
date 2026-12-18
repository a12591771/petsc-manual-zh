# 更改：开发

% 样式指南：% * 句子首字母大写 % * 使用祈使语气，例如 Add、Improve、Change 等 % * 条目末尾不要使用句号（.） % * 如需多个句子，使用句号或分号分隔句子，但最后一句末尾不要使用 % * 同一节内的条目之间不要空行；保留节标题周围的空行

```{rubric} General:
```

- 移除 IRIX、Solaris、SunOS 4 和 IBM RS6000 浮点陷阱实现及其配置检查
- 移除 `xldb` 调试器选项

```{rubric} Configure/Build:
```

- 添加 `--download-cudss` 和 `--with-cudss-dir` 配置选项，以支持 NVIDIA cuDSS GPU 加速稀疏直接求解器库
- 添加 `--download-cutest` 和 `--download-sifdecode`，用于 CUTEst 优化测试环境和 SIF 问题解码器
- 添加 Meson 软件包构建、`--download-meson` 和 `--download-package-meson-arguments`，用于指定额外的 Meson 设置参数
- 添加 `--download-ninja` 和 `--with-ninja-exec`，用于 Meson 软件包构建所使用的 Ninja 后端
- 添加 `--with-meson-exec`，用于选择现有的 Meson 可执行文件
- 添加 `--with-cmake-debug-find`，用于控制是否将 `--debug-find` 传递给已下载软件包的 CMake 配置；该选项默认开启，并且需要 CMake 3.17 或更高版本
- 为SDL3和SDL3_ttf库添加`--with-sdl3`（这些库由`PETSC_DRAW_SDL3`使用）；配置默认会查找它们。
- 将CUDA/HIP的OpenMP目标卸载改为要求`--with-openmp-target-offload`，而不再自动启用。
- 使用`-O0`构建petsc4py、mpi4py和slepc4py以缩短构建时间；绑定代码不再优化。
- 修复在Microsoft Windows上使用Intel ifx时的`--with-shared-libraries=1`，此前Fortran代码无法链接。
- 要求HIP/ROCm 5.2.0或更高版本。
- 移除`PETSC_HAVE_CUDA_VERSION_11PLUS`配置宏；所有受支持的CUDA版本均为11.4或更高版本。
- 将Microsoft Windows上配合Microsoft和Intel编译器使用的预构建`win32fe.exe`替换为需要Cygwin `python3`的Python移植版；`win32fe_*`包装器名称和选项不变。有关相对于C++版本的变更，请参见`$PETSC_DIR/lib/petsc/bin/win32fe/python/README.md`。
- 在Cygwin上使用GNU编译器时，通过`PETSC_EXTERN`声明自有函数或变量的应用代码，现在必须使用`PETSC_EXTERN_EXPORT`（当`PetscDLSym()`查找这些符号时）；或者对于直接C/C++引用，使用`EXTERN_C_BEGIN`和`EXTERN_C_END`之间的普通声明。

```{rubric} Sys:
```

- 添加`PETSC_DRAW_SDL3`（一个使用SDL3和SDL3_ttf库实现的`PetscDraw`图形设备）和`PetscDrawOpenSDL3()`；当Microsoft Windows图形和X Windows都不可用时，`PetscDrawSetFromOptions()`默认选择它。
- 添加`PETSC_TLS`，用于在使用`--with-threadsafety=1`配置时将变量声明为线程局部变量。
- 更改`PetscObjectRegisterDestroy()`，使得直接销毁已注册对象（例如`PETSC_VIEWER_STDOUT_SELF`配合`PetscViewerDestroy()`）会产生错误。
- 添加`PETSC_EXTERN_EXPORT`，用于为`PetscDLSym()`声明具有C链接和导出可见性的应用定义符号。
- 为每个线程维护单独的`PetscStack`，当使用`--with-debugging=1 --with-threadsafety=1`配置时。
- 添加使用`hwloc`的拓扑感知GPU绑定；要求`hwloc`版本2.0或更高。
- 更改`PetscPopSignalHandler()`，以恢复被对应`PetscPushSignalHandler()`替换的信号处理程序（包括在`PetscInitialize()`之前安装的处理程序），而不是将信号重置为默认操作。
- 为外部库（如ParMETIS和PT-SCOTCH）添加`PetscCommCreateNonempty()`和`PetscCommDestroyNonempty()`，这些库要求其通信器的每个进程都拥有数据。
- 将`PETSC_PI`、`PETSC_PHI`、`PETSC_SQRT2`、`PETSC_E`、`PETSC_MAX_REAL`、`PETSC_REAL_MIN`、`PETSC_MACHINE_EPSILON`、`PETSC_SQRT_MACHINE_EPSILON`和`PETSC_SMALL`从宏改为`static const PetscReal`对象，在C++中为`constexpr`，以便它们可用于常量表达式和设备代码；对`PETSC_MIN_REAL`、`PETSC_INFINITY`和`PETSC_NINFINITY`也做同样更改，但在使用Microsoft、Intel classic和NVHPC编译器的C语言中例外，它们仍为宏。
- 将双精度中的 `PETSC_REAL_MIN` 从最大的次正规值改为 `DBL_MIN`，即其文档中记录的最小正规格化值
- 将双精度中的 `PETSC_SQRT_MACHINE_EPSILON` 改为可精确表示的 `1.4901161193847656e-08`，它比之前的值小一个 ulp；有限差分步长也随之改变
- 减少许多公共头文件的包含依赖
- 若干公共头文件现在只包含对应的 `petsc*types.h`，而不再包含完整的 API 头文件：`petscdmproduct.h`、`petscdmredundant.h` 和 `petscspace.h` 不再提供 `DM` API，`petsctaolinesearch.h` 不再提供 `Tao` API，`petscdmda.h`、`petscfeceed.h` 和 `petscfvceed.h` 不再提供 `PetscFE`/`PetscFV` API，`petsclayouthdf5.h` 不再提供 `IS` API；原先通过这些头文件之一获取上述 API 的代码，现在还必须包含相应的 API 头文件
- `petscsys.h` 不再包含 `petscpkg_version.h`；要使用 `PETSC_PKG_*_VERSION_*()` 宏，请直接包含它
- `petscviewer.h`、`petscoptions.h`、`petsclog.h`、`petscstring.h`、`petsctime.h` 和 `petscdevicetypes.h` 不再包含 `petscsys.h`（请直接包含 `petscsys.h`，而不是这些单独的文件），并且 `petscdstypes.h` 不再提供 `DMLabel` API
- `PetscCitationsList` 不再在公共头文件中声明；请使用 `PetscCitationsRegister()` 注册引用
- 将 PETSc 内存管理 API（`PetscMalloc()`、`PetscFree()` 及相关例程）移入新头文件 `petscmem.h`；该 API 仍可通过 `petscsys.h` 使用
- 将 `PetscPreLoad*` 功能移入 `petscpreload.h`
- 移除 `--with-serialize-functions` 配置选项及相关的函数指针序列化功能（`PETSC_SERIALIZE_FUNCTIONS`）
- 移除 `PetscDefaultCudaStream` 和 `PetscDefaultHipStream`；改为从具体的 `PetscDeviceContext` 通过 `PetscDeviceContextGetStreamHandle()` 获取原生流
- 移除 `WaitForCUDA()` 和 `WaitForHIP()`；使用带显式上下文的 `PetscDeviceContextSynchronize()` 进行流同步，或在需要同步整个设备时使用 `cudaDeviceSynchronize()`/`hipDeviceSynchronize()`
- 移除编译时选项 `PETSC_PREFER_DCOPY_FOR_MEMCPY`、`PETSC_PREFER_COPY_FOR_MEMCPY`、`PETSC_PREFER_FORTRAN_FORMEMCPY`、`PETSC_PREFER_ZERO_FOR_MEMZERO`、`PETSC_PREFER_FORTRAN_FOR_MEMZERO` 和 `PETSC_PREFER_BZERO`；`PetscMemcpy()` 现在始终调用 `memcpy()`，`PetscMemzero()` 始终调用 `memset()`
- 在设备上下文和设备内存 API 中，将隐式的 `NULL` 上下文替换为 `PetscDeviceContextDefault`，以保留默认流选择，或传入显式上下文。新增 `PetscDeviceContextGetDefaultContext()` 和 petsc4py `DeviceContext.getDefault()`，用于捕获当前设备的默认上下文。缓存的默认上下文现在命名为 `default context N`，选项前缀为 `default_context_N_`，而不是 `null context N` 和 `null_context_N_`
- 在 petsc4py `DeviceContext.setCurrent()`、对 `DeviceContext.current` 的赋值以及 `DeviceContext.waitFor()` 中拒绝 `None`，并在 `DeviceContext.join()` 列表中拒绝 `None` 条目。使用 `DeviceContext.getDefault()` 作为默认流上下文；若要恢复之前的当前上下文，请使用 `DeviceContext.getCurrent()` 保存它，并将其传给 `DeviceContext.setCurrent()`
- 在 `PetscDeviceMalloc()` 和 `PetscDeviceCalloc()` 的输出指针之前添加一个对齐参数；传递 `PETSC_DECIDE` 以保留推断的对齐方式，或传递一个正的 2 的幂以请求更强的对齐
- 添加 `PetscDeviceContextDelay()`，用于排队一个带计时的主机回调，以测试 CUDA 和 HIP 流顺序
- 新增 `PetscModuloInt()`

```{rubric} Event Logging:
```

- 更改 `-log_view` 的 `CpuToGpu Count` 列和 `GpuToCpu Count` 列，使其报告各进程上的最大值而不是平均值；当副本总数少于进程数的一半时，平均值会舍入为 0。大小列仍报告平均值

```{rubric} PetscViewer:
```

```{rubric} PetscDraw:
```

```{rubric} AO:
```

```{rubric} IS:
```

```{rubric} VecScatter / PetscSF:
```

- 当可用时优先使用原生 CUDA/HIP `PetscSF` 后端，使通信遵循当前设备上下文；保留 Kokkos 作为回退方案，并可通过 `-sf_backend kokkos` 显式选择

```{rubric} PF:
```

```{rubric} Vec:
```

- 为 `VECKOKKOS` 添加 `VecSqrtAbs()` 的设备端实现；此前该实现会将向量复制到主机端
- 当两个输入向量均为 `VECKOKKOS` 时，为 `VECKOKKOS` 添加 `VecPointwiseMax()`、`VecPointwiseMin()` 和 `VecPointwiseMaxAbs()` 的设备端实现；此前这些实现会将向量复制到主机端
- 更改 `VecGetState()` 以返回 `VecState`，并添加 `VecStateCompare()`、`VecStateCompareUpdate()` 和 `VecStateInvalidate()`
- 使 `VecStrideMin()` 和 `VecStrideMax()` 在传播 NaN 时使用最小的全局 NaN 索引，在存在空进程时处理 IEEE 无穷大，并且无论是否返回索引都返回相同的值
- 添加 `VecGetArrayAndMemTypeAsync()`、`VecGetArrayReadAndMemTypeAsync()` 和 `VecGetArrayWriteAndMemTypeAsync()`，分别用于获取读/写、只读和只写访问的向量存储，而无需等待当前设备上下文上的 CUDA 和 HIP 传输
- 添加 `VecReplaceZeros()`，用于将向量中每个零条目设置为给定值，并可选择返回被替换条目的全局数量

```{rubric} PetscSection:
```

```{rubric} PetscPartitioner:
```

```{rubric} Mat:
```

- 为 `MATMPIDENSE` 的转置乘积添加 `backend` 算法，使分布式归约和收集操作支持设备缓冲区
- 从 `MATPRODUCT_AB`、`MATPRODUCT_AtB` 和 `MATPRODUCT_ABt` 的相应操作数布局继承行和列块大小，包括调用方提供的结果
- 添加 `MATSOLVERCUDSS`，这是一种由 NVIDIA cuDSS 库支持的稀疏直接求解器类型，在 CUDA 设备上支持串行矩阵的 LU 和 Cholesky 分解；已为 `MATSEQAIJ` 和 `MATSEQAIJCUSPARSE` 注册
- 添加 `MatDensePlaceArrayWithMemType()` 和 `MatDenseResetArrayWithMemType()`，用于借用和恢复主机或设备上的稠密矩阵存储
- 允许 `NULL` 在 `MatDenseReplaceArrayWithMemType()` 中释放矩阵的当前存储
- 添加 `MatNorm()` 的设备实现，支持 `NORM_1`、`NORM_FROBENIUS` 和 `NORM_INFINITY`，用于 `MATAIJKOKKOS`；此前所有范数都会将矩阵值复制到主机
- 添加 `-mat_spd`，用于从选项数据库设置 `MAT_SPD`（在 `MatSetFromOptions()` 中）
- 修改 `MatSetOption()`，当与对称性相关的选项与已知属性矛盾时改为报错
- 添加对 `MatZeroRows()` 和 `MatZeroRowsColumns()` 的支持，用于 `MATIS`（其本地矩阵未实现 `MatSetValues()`）上的非零对角值，例如 `MATSHELL`
- 修改 `MatSetValuesCOO()`，使 `MATAIJ` 及其设备子类型在非零模式自 `MatSetPreallocationCOO()` 以来发生变化时报错，例如因为 `MatSetValues()` 插入了新的非零元；在此类事件序列中，以前会将值写入错误位置
- 修改 `MatAXPY()` 在 `DIFFERENT_NONZERO_PATTERN` 下针对 `MATSEQAIJ` 和 `MATMPIAIJ` 的行为，当 `X` 的非零元是 `Y` 的非零元的子集时改为原地相加，保留 `Y` 的非零模式和非零状态，以及组装后仍保留的选项（如 `MAT_SYMMETRY_ETERNAL`）
- 添加 `MatGetRowSumAbs()`（用于 `MATHYPRE`，覆盖主机和设备），以及 `MatGetRowSumAbs()` 的设备实现（用于 `MATAIJCUSPARSE`、`MATAIJHIPSPARSE` 和 `MATAIJKOKKOS`）；此前 AIJ 设备类型会将矩阵值复制到主机
- 修改 `MatSetRandom()`，使其不再在接口处执行组装；`MATOP_SETRANDOM` 实现必须让矩阵保持已组装状态且状态已递增
- 修改 `MatCreateSubMatricesMPI()`，使其返回与输入矩阵具有相同 `MATAIJ` 子类型的并行子矩阵（例如 `MATAIJCUSPARSE`），而不是始终返回 `MATMPIAIJ`
- 添加 `MatCreateSubMatricesMPI()` 对 `MATMPIBAIJ` 和 `MATMPISBAIJ` 的支持
- 添加 `MatPermute()` 对 `MATMPISBAIJ` 的支持
- 添加 `MATPRODUCT_AtB` 的设备支持，使其可处理 `MATMPIAIJCUSPARSE`、`MATMPIAIJHIPSPARSE` 或 `MATMPIAIJKOKKOS` 矩阵与 `MATMPIDENSECUDA` 或 `MATMPIDENSEHIP` 矩阵，并支持 `-matproduct_batch_size`；此前 `MATMAIJ` 乘积会将稠密矩阵复制到主机
- 修改 `MATPRODUCT_AtB`，使其对 `MATDIAGONAL` 矩阵与 `MATDENSECUDA` 或 `MATDENSEHIP` 矩阵改为在设备上缩放行；此前会对列循环 `MatMultTranspose()`
- 使 `MatKAIJGetS()`、`MatKAIJGetT()`、`MatKAIJRestoreS()` 和 `MatKAIJRestoreT()` 成为逻辑上的集体操作，因此每个进程都必须调用它们
- 添加 `MatCreateKAIJAB()`、`MatKAIJSetB()` 和 `MatKAIJGetB()`，用于 `MATKAIJ` 矩阵，其形式为 $(A \otimes T) + (B \otimes S)$
- 弃用 `MatKAIJGetAIJ()` 和 `MatKAIJSetAIJ()`，改用 `MatKAIJGetA()` 和 `MatKAIJSetA()`
- 添加 `MatFactorGetOrdering()` 和 petsc4py `Mat.getFactorOrdering()`，用于在符号阶段之后获取分解的排序；目前只有 `MATSOLVERMUMPS` 提供该功能
- 修改 `MatLUFactorSymbolic()` 和 `MatCholeskyFactorSymbolic()` 在带 `MATSOLVERMUMPS` 时的行为：在单个 MPI 进程上使用外部排序，在并行时若给出排序则报错，在排序被使用时关闭块压缩（`-mat_mumps_icntl_15`），并在请求 Schur 补时忽略排序

```{rubric} MatCoarsen:
```

```{rubric} PC:
```

- 添加 `PCHPDDMSetScaling()`，用于提供对角缩放 `Vec`，作用于通过 `PCHPDDMSetDeflationMat()` 设置的降维空间。若细层为 `PCASM`，其默认 `PCASMType` 设置为 `PC_ASM_WEIGHTED`，此时缩放会相应传递
- 修改 `PCPatchSetDiscretisationInfo()` 的接口，使其使用 `IS`s 而不是偏移量和块大小来寻址子空间自由度
- 弃用 `-pc_turn_off_second_balancing` 并改用 `-pc_nn_turn_off_second_balancing`，以适用于 `PCNN`
- 修改 `PCNN` 的选项 `-pc_is_damp_fixed` 和 `-pc_is_set_damping_factor_floating`，使其接受正的移位量作为值
- 添加 `PCGASMSetSubMatType()`、`PCGASMGetSubMatType()` 和 `-pc_gasm_sub_mat_type`，用于选择 `PCGASM` 子域求解的矩阵类型

```{rubric} KSP:
```

- 添加 `KSPGMRESSetVectorAllocationSize()`，用于指示每次为 GMRES 实现分配更多重启向量时还会额外分配多少个向量
- 添加 `KSPCGTRNormType`、`KSPCGSetTRNormType()` 和 `KSPCGGetTRNormType()`，用于在 `KSPCG`、`KSPSTCG`、`KSPNASH` 和 `KSPGLTR` 中选择信赖域范数
- 弃用 `KSPCGGetNormD()`，改用 `KSPCGGetTRSolutionNorm()`；弃用 `-ksp_cg_dtype`，改用 `-ksp_cg_tr_norm_type`
- 将 `KSPSTCG` 实现为 `KSPCG` 的一种特化，共享信赖域范数、可行的欧几里得初始猜测以及目标函数目标值
- 添加 `-ksp_cg_radius radius` 和 `KSPCGGetTRSolutionNorm()` 支持，使其可用于 `KSPCG`
- 添加 `KSPBuildSolutionFlexibleDefault()`，供 `KSPType` 的灵活实现用作其 `buildsolution` 操作

```{rubric} SNES:
```

- 在 `SNESSolve()` 中，当 `DMRefine()` 未细化 `DM` 时停止网格序列，而不是报错
- 修改 `SNESPatchSetDiscretisationInfo()` 的接口，使其使用 `IS`s 而不是偏移量和块大小来寻址子空间自由度
- 添加 `SNESNGMRESSetAdaptive()`、`SNESNGMRESGetAdaptive()`、`SNESNGMRESSetAdaptiveParameters()` 和 `SNESNGMRESGetAdaptiveParameters()`，以及选项 `-snes_ngmres_adaptive`、`-snes_ngmres_adaptive_m` 和 `-snes_ngmres_adaptive_tol`，以便在最小二乘问题预测残差下降时扩大 `SNESNGMRES` 的已存储解窗口

```{rubric} SNESLineSearch:
```

```{rubric} TS:
```

- 添加 `TSSetMassMatrix()`、`TSGetMassMatrix()`、`TSSetMassMatrixContextDestroy()`、`TSComputeMassMatrix()`、`TSHasMassMatrix()`、`TSSetMassMatrixConstant()`、`TSGetMassMatrixConstant()`、`TSMassMatrixFn`、`DMTSSetMassMatrix()`、`DMTSGetMassMatrix()` 和 `DMTSSetMassMatrixContextDestroy()`，以提供 DAE 的质量矩阵 $\partial F/\partial \dot U$
- 添加 `TSIRK`，以支持带质量矩阵的 DAE

```{rubric} TAO:
```

- 在 TAO 教程和测试中添加对 CUTEst 无约束问题的支持
- 将 `TAOSNES` 的收敛和发散原因映射到公开的 `TaoConvergedReasonFromSNES()`，并添加 `TaoSNESGetSNES()` 以访问底层求解器

```{rubric} TaoTerm:
```

```{rubric} PetscRegressor:
```

```{rubric} PetscDA:
```

```{rubric} DM:
```

- 修改 `DMComputeL2GradientDiff()`，使其在方向 `n` 为 `NULL` 时比较完整梯度，并像 `DMComputeL2Diff()` 那样插入本质边界值。当 `n` 等于 `NULL` 时，`funcs` 中的每个函数都必须返回完整梯度，并且 `DM` 不得进行基变换
- 为 `DMPolytopeMatchOrientation()`、`DMPolytopeMatchVertexOrientation()`、`DMPolytopeGetOrientation()` 和 `DMPolytopeGetVertexOrientation()` 添加一个参数实参。对 `DM_POLYTOPE_NGON` 传递锥体大小，对其他单元类型传递 `PETSC_DECIDE`
- 为参数化单元类型添加 `DMPolytopeTypeIsParameterized()`、`DMPolytopeTypeParameterizedGetArrangement()`、`DMPolytopeTypeParameterizedGetVertexArrangement()`、`DMPolytopeTypeParameterizedGetConeSize()`、`DMPolytopeTypeParameterizedGetNumVertices()`、`DMPolytopeTypeParameterizedGetNumArrangements()`、`DMPolytopeTypeParameterizedComposeOrientation()` 和 `DMPolytopeTypeParameterizedComposeOrientationInv()`
- 允许 `DMAddBoundary()` 在局部截面存在后添加自然边界条件，例如在来自 `DMCreateSubDM()` 的子 DM 上
- 添加 `DMLabelGetValues()` 和 `DMLabelSetValues()`，用于获取和设置连续点范围的值
- 修改 `DMP4EST` 和 `DMP8EST`，使其不再创建内部标签 `_forest_base_subpoint_map`

```{rubric} DMSwarm:
```

```{rubric} DMPlex:
```

- 为多边形单元添加 `DM_POLYTOPE_NGON`
- 添加 `DMPlexGetPolytopeParameterizations()` 和 `DMPlexRestorePolytopeParameterizations()`
- 添加 `-dm_plex_cell_ngon_sides`，用于设置 `DM_POLYTOPE_NGON` 参考单元的边数
- 修改 `DMPlexComputeCellTypes()`，使其为具有超过 4 个顶点或边的二维单元推断 `DM_POLYTOPE_NGON`
- 将 `DM_POLYTOPE_NGON` 支持添加到 `DMPlexComputeCellGeometryFVM()`

```{rubric} FE/FV:
```

```{rubric} DMNetwork:
```

```{rubric} DMStag:
```

```{rubric} DT:
```

- 修改 `PetscDSUpdateBoundaryLabels()`，使其还将每个边界的弱形式键移动到新的 `DMLabel`
- 添加 `PetscQuadratureGetPermutations()`，以允许缓存置换

```{rubric} Fortran:
```

- `PETSC_PI`、`PETSC_MAX_REAL`、`PETSC_MIN_REAL`、`PETSC_MACHINE_EPSILON`、`PETSC_SQRT_MACHINE_EPSILON`、`PETSC_INFINITY` 和 `PETSC_NINFINITY` 现在是 `parameter` 常量，并可用于常量表达式
- 添加 `PETSC_PHI`、`PETSC_SQRT2` 和 `PETSC_E`
- `PETSC_SMALL` 现在是 `protected`，且不能由用户代码修改

