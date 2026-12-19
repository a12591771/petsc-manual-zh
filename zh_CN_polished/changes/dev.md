# 更改：开发

% 样式指南：
% * 句首字母大写
% * 使用祈使语气，例如 Add、Improve、Change 等
% * 条目末尾不要使用句号（.）
% * 如需多个句子，用句号或分号分隔；最后一句末尾不加标点
% * 同一节内的条目之间不要留空行；保留各节标题前后的空行

```{rubric} 常规：
```

- 移除 IRIX、Solaris、SunOS 4 和 IBM RS6000 的浮点陷阱实现及相应的配置检查
- 移除 `xldb` 调试器选项

```{rubric} 配置与构建：
```

- 添加 `--download-cudss` 和 `--with-cudss-dir` 配置选项，以支持 NVIDIA cuDSS GPU 加速稀疏直接求解器库
- 添加 `--download-cutest` 和 `--download-sifdecode`，用于获取 CUTEst 优化测试环境和 SIF 问题解码器
- 添加 Meson 软件包构建支持，以及 `--download-meson` 和 `--download-package-meson-arguments` 选项，以指定额外的 Meson 设置参数
- 添加 `--download-ninja` 和 `--with-ninja-exec`，用于指定 Meson 软件包构建所用的 Ninja 后端
- 添加 `--with-meson-exec`，用于选择已有的 Meson 可执行文件
- 添加 `--with-cmake-debug-find`，用于控制是否在已下载软件包的 CMake 配置过程中传入 `--debug-find`；该选项默认启用，且要求 CMake 3.17 或更高版本
- 添加 `--with-sdl3`，用于启用 `PETSC_DRAW_SDL3` 所需的 SDL3 和 SDL3_ttf 库；配置过程默认会查找这两个库
- 将 CUDA/HIP 的 OpenMP 目标卸载改为必须通过 `--with-openmp-target-offload` 显式启用，不再自动开启
- 使用 `-O0` 构建 petsc4py、mpi4py 和 slepc4py，以缩短构建时间；因此绑定代码不再进行优化
- 修复 Microsoft Windows 上使用 Intel ifx 时 `--with-shared-libraries=1` 导致 Fortran 代码链接失败的问题
- 将 HIP/ROCm 的最低要求提高至 5.2.0
- 移除 `PETSC_HAVE_CUDA_VERSION_11PLUS` 配置宏；所有受支持的 CUDA 版本均为 11.4 或更高版本
- 将 Microsoft Windows 上供 Microsoft 和 Intel 编译器使用的预构建 `win32fe.exe` 替换为 Python 移植版；该版本需要 Cygwin `python3`，但 `win32fe_*` 包装器的名称和选项保持不变。有关相较于 C++ 版本的变更，请参见 `$PETSC_DIR/lib/petsc/bin/win32fe/python/README.md`
- 在 Cygwin 上使用 GNU 编译器时，若应用代码用 `PETSC_EXTERN` 声明自定义函数或变量，并要通过 `PetscDLSym()` 查找这些符号，必须改用 `PETSC_EXTERN_EXPORT`；若要直接从 C/C++ 代码引用这些符号，则应在 `EXTERN_C_BEGIN` 和 `EXTERN_C_END` 之间使用普通声明

```{rubric} Sys:
```

- 添加`PETSC_DRAW_SDL3`和`PetscDrawOpenSDL3()`。`PETSC_DRAW_SDL3`是使用SDL3和SDL3_ttf库实现的`PetscDraw`图形设备；如果Microsoft Windows图形和X Windows均不可用，`PetscDrawSetFromOptions()`会默认选用它。
- 添加`PETSC_TLS`。使用`--with-threadsafety=1`配置时，可用它将变量声明为线程局部变量。
- 更改`PetscObjectRegisterDestroy()`：如果直接销毁已注册的对象（例如，对`PETSC_VIEWER_STDOUT_SELF`调用`PetscViewerDestroy()`），现在会报错。
- 添加`PETSC_EXTERN_EXPORT`，用于声明由应用程序定义、具有C链接和导出可见性的符号，供`PetscDLSym()`查找。
- 使用`--with-debugging=1 --with-threadsafety=1`配置时，为每个线程维护独立的`PetscStack`。
- 添加基于`hwloc`的拓扑感知GPU绑定功能；要求`hwloc`版本不低于2.0。
- 更改`PetscPopSignalHandler()`：现在会恢复对应的`PetscPushSignalHandler()`所替换的信号处理程序，包括在`PetscInitialize()`之前安装的处理程序，而不再将信号处理程序重置为默认操作。
- 添加`PetscCommCreateNonempty()`和`PetscCommDestroyNonempty()`，供ParMETIS、PT-SCOTCH等要求通信器中每个进程都拥有数据的外部库使用。
- 将`PETSC_PI`、`PETSC_PHI`、`PETSC_SQRT2`、`PETSC_E`、`PETSC_MAX_REAL`、`PETSC_REAL_MIN`、`PETSC_MACHINE_EPSILON`、`PETSC_SQRT_MACHINE_EPSILON`和`PETSC_SMALL`由宏改为`static const PetscReal`对象；在C++中则为`constexpr`，因此可用于常量表达式和设备代码。`PETSC_MIN_REAL`、`PETSC_INFINITY`和`PETSC_NINFINITY`也作了相同更改，但使用Microsoft、Intel classic或NVHPC编译器编译C代码时仍为宏。
- 双精度下，`PETSC_REAL_MIN`由最大的次正规值改为`DBL_MIN`，即文档所述的最小正正规值。
- 双精度下，`PETSC_SQRT_MACHINE_EPSILON`现为可精确表示的`1.4901161193847656e-08`，比先前的值小一个ulp；有限差分步长也会相应改变。
- 减少多个公共头文件之间的包含依赖。
- 若干公共头文件现在只包含相应的`petsc*types.h`，不再包含完整的API头文件：`petscdmproduct.h`、`petscdmredundant.h`和`petscspace.h`不再提供`DM` API；`petsctaolinesearch.h`不再提供`Tao` API；`petscdmda.h`、`petscfeceed.h`和`petscfvceed.h`不再提供`PetscFE`/`PetscFV` API；`petsclayouthdf5.h`不再提供`IS` API。此前通过这些头文件之一获取上述API的代码，现在必须另外包含相应的API头文件。
- `petscsys.h`不再包含`petscpkg_version.h`；要使用`PETSC_PKG_*_VERSION_*()`宏，请直接包含`petscpkg_version.h`。
- `petscviewer.h`、`petscoptions.h`、`petsclog.h`、`petscstring.h`、`petsctime.h` 和 `petscdevicetypes.h` 不再包含 `petscsys.h`；如需使用 `petscsys.h` 提供的内容，请直接包含 `petscsys.h`，不要依赖这些单独的头文件间接包含它。`petscdstypes.h` 也不再提供 `DMLabel` API
- `PetscCitationsList` 不再在公共头文件中声明；请改用 `PetscCitationsRegister()` 注册引用
- PETSc 内存管理 API（`PetscMalloc()`、`PetscFree()` 及相关例程）已移至新头文件 `petscmem.h`；仍可通过 `petscsys.h` 使用这些 API
- `PetscPreLoad*` 功能已移至 `petscpreload.h`
- 移除配置选项 `--with-serialize-functions` 及相关的函数指针序列化功能（`PETSC_SERIALIZE_FUNCTIONS`）
- 移除 `PetscDefaultCudaStream` 和 `PetscDefaultHipStream`；现在应通过 `PetscDeviceContextGetStreamHandle()`，从具体的 `PetscDeviceContext` 获取原生流
- 移除 `WaitForCUDA()` 和 `WaitForHIP()`；要同步流，请使用带显式上下文的 `PetscDeviceContextSynchronize()`；要同步整个设备，则使用 `cudaDeviceSynchronize()`/`hipDeviceSynchronize()`
- 移除编译时选项 `PETSC_PREFER_DCOPY_FOR_MEMCPY`、`PETSC_PREFER_COPY_FOR_MEMCPY`、`PETSC_PREFER_FORTRAN_FORMEMCPY`、`PETSC_PREFER_ZERO_FOR_MEMZERO`、`PETSC_PREFER_FORTRAN_FOR_MEMZERO` 和 `PETSC_PREFER_BZERO`；`PetscMemcpy()` 现在始终调用 `memcpy()`，`PetscMemzero()` 始终调用 `memset()`
- 在设备上下文和设备内存 API 中，将隐式的 `NULL` 上下文改为 `PetscDeviceContextDefault`，以继续选择默认流；也可以传入显式上下文。新增 `PetscDeviceContextGetDefaultContext()` 和 petsc4py 的 `DeviceContext.getDefault()`，用于获取当前设备的默认上下文。缓存的默认上下文现命名为 `default context N`，选项前缀为 `default_context_N_`，不再使用 `null context N` 和 `null_context_N_`
- petsc4py 的 `DeviceContext.setCurrent()`、对 `DeviceContext.current` 的赋值以及 `DeviceContext.waitFor()` 现在均不接受 `None`；`DeviceContext.join()` 的列表中也不能包含 `None`。要使用默认流对应的上下文，请调用 `DeviceContext.getDefault()`；要恢复先前的当前上下文，请先用 `DeviceContext.getCurrent()` 保存该上下文，再将其传给 `DeviceContext.setCurrent()`
- 在 `PetscDeviceMalloc()` 和 `PetscDeviceCalloc()` 中，新增一个位于输出指针之前的对齐参数；传入 `PETSC_DECIDE` 可沿用推断出的对齐方式，传入正的 2 的幂则可指定更大的对齐值
- 新增 `PetscDeviceContextDelay()`，用于排入一个定时执行的主机回调，以测试 CUDA 和 HIP 流的执行顺序
- 新增 `PetscModuloInt()`

```{rubric} Event Logging:
```

- 更改 `-log_view` 中 `CpuToGpu Count` 和 `GpuToCpu Count` 列的统计方式：报告各进程中的最大值，而非平均值。此前，当传输总次数不足进程数的一半时，平均值会舍入为 0。大小列仍报告平均值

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

- 如果原生 CUDA/HIP `PetscSF` 后端可用，则优先使用该后端，使通信遵循当前设备上下文；Kokkos 后端仍作为回退方案，也可通过 `-sf_backend kokkos` 显式选择

```{rubric} PF:
```

```{rubric} Vec:
```

- 为 `VECKOKKOS` 添加 `VecSqrtAbs()` 的设备端实现；此前调用该函数会将向量复制到主机端
- 当两个输入向量均为 `VECKOKKOS` 时，为 `VecPointwiseMax()`、`VecPointwiseMin()` 和 `VecPointwiseMaxAbs()` 添加设备端实现；此前这些操作会将向量复制到主机端
- 更改 `VecGetState()`，使其返回 `VecState`；另添加 `VecStateCompare()`、`VecStateCompareUpdate()` 和 `VecStateInvalidate()`
- 使 `VecStrideMin()` 和 `VecStrideMax()` 在传播 NaN 时使用全局索引最小的 NaN；正确处理包含空进程的归约和 IEEE 无穷大；无论是否返回索引，结果值都保持一致
- 添加 `VecGetArrayAndMemTypeAsync()`、`VecGetArrayReadAndMemTypeAsync()` 和 `VecGetArrayWriteAndMemTypeAsync()`，分别用于以读写、只读和只写方式获取向量存储，且无需等待当前设备上下文上的 CUDA 和 HIP 传输完成
- 添加 `VecReplaceZeros()`，用于将向量中的所有零元素替换为给定值，并可选择返回全局替换元素的数量

```{rubric} PetscSection:
```

```{rubric} PetscPartitioner:
```

```{rubric} Mat:
```

- 为 `MATMPIDENSE` 的转置乘积添加 `backend` 算法，使分布式归约和收集操作支持设备缓冲区
- 对于 `MATPRODUCT_AB`、`MATPRODUCT_AtB` 和 `MATPRODUCT_ABt`，从相应操作数的布局继承行、列块大小；调用方提供结果矩阵时也适用
- 添加 `MATSOLVERCUDSS`：一种由 NVIDIA cuDSS 库支持的稀疏直接求解器，可在 CUDA 设备上对串行矩阵进行 LU 和 Cholesky 分解；已为 `MATSEQAIJ` 和 `MATSEQAIJCUSPARSE` 注册
- 添加 `MatDensePlaceArrayWithMemType()` 和 `MatDenseResetArrayWithMemType()`，用于借用并恢复主机或设备上的稠密矩阵存储
- 允许在 `MatDenseReplaceArrayWithMemType()` 中传入 `NULL`，以释放矩阵当前使用的存储
- 为 `MATAIJKOKKOS` 添加 `MatNorm()` 的设备实现，支持 `NORM_1`、`NORM_FROBENIUS` 和 `NORM_INFINITY`；此前所有范数计算都会先将矩阵值复制到主机
- 添加 `-mat_spd` 选项，使 `MatSetFromOptions()` 能够从选项数据库设置 `MAT_SPD`
- 修改 `MatSetOption()`：如果与对称性相关的选项与已知属性矛盾，则报错
- 支持对 `MATIS` 调用 `MatZeroRows()` 和 `MatZeroRowsColumns()` 并指定非零对角值，即使其本地矩阵未实现 `MatSetValues()`（例如 `MATSHELL`）也可以
- 修改 `MatSetValuesCOO()`：对于 `MATAIJ` 及其设备子类型，如果自调用 `MatSetPreallocationCOO()` 后非零模式发生变化（例如 `MatSetValues()` 插入了新的非零元），则报错；此前在这种情况下，值可能会被写入错误的位置
- 修改 `MATSEQAIJ` 和 `MATMPIAIJ` 的 `MatAXPY()`：当使用 `DIFFERENT_NONZERO_PATTERN` 且 `X` 的非零元是 `Y` 的非零元的子集时，改为原地相加。这样会保留 `Y` 的非零模式和非零状态，以及组装后仍有效的选项（例如 `MAT_SYMMETRY_ETERNAL`）
- 为 `MATHYPRE` 添加主机端和设备端的 `MatGetRowSumAbs()` 实现；同时为 `MATAIJCUSPARSE`、`MATAIJHIPSPARSE` 和 `MATAIJKOKKOS` 添加设备实现。此前，AIJ 设备类型会先将矩阵值复制到主机
- 修改 `MatSetRandom()`，使其不再在接口层执行组装；`MATOP_SETRANDOM` 的实现必须确保矩阵保持已组装状态，并使矩阵状态递增
- 修改 `MatCreateSubMatricesMPI()`，使其返回与输入矩阵具有相同 `MATAIJ` 子类型的并行子矩阵（例如 `MATAIJCUSPARSE`），而不再始终返回 `MATMPIAIJ`
- 添加 `MatCreateSubMatricesMPI()` 对 `MATMPIBAIJ` 和 `MATMPISBAIJ` 的支持
- 添加 `MatPermute()` 对 `MATMPISBAIJ` 的支持
- 添加设备端 `MATPRODUCT_AtB` 支持，可处理 `MATMPIAIJCUSPARSE`、`MATMPIAIJHIPSPARSE` 或 `MATMPIAIJKOKKOS` 矩阵与 `MATMPIDENSECUDA` 或 `MATMPIDENSEHIP` 矩阵的乘积，也支持 `-matproduct_batch_size`；此前，`MATMAIJ` 乘积会将稠密矩阵复制到主机
- 修改 `MATPRODUCT_AtB`：对于 `MATDIAGONAL` 矩阵与 `MATDENSECUDA` 或 `MATDENSEHIP` 矩阵的乘积，改为在设备上缩放各行；此前是对各列调用 `MatMultTranspose()`
- 将 `MatKAIJGetS()`、`MatKAIJGetT()`、`MatKAIJRestoreS()` 和 `MatKAIJRestoreT()` 改为逻辑集体操作，因此所有进程都必须调用这些函数
- 添加 `MatCreateKAIJAB()`、`MatKAIJSetB()` 和 `MatKAIJGetB()`，用于构造形式为 $(A \otimes T) + (B \otimes S)$ 的 `MATKAIJ` 矩阵
- 弃用 `MatKAIJGetAIJ()` 和 `MatKAIJSetAIJ()`，改用 `MatKAIJGetA()` 和 `MatKAIJSetA()`
- 添加 `MatFactorGetOrdering()` 和 petsc4py 方法 `Mat.getFactorOrdering()`，用于在符号阶段之后获取分解所用的排序；目前仅 `MATSOLVERMUMPS` 支持此功能
- 修改 `MatLUFactorSymbolic()` 和 `MatCholeskyFactorSymbolic()` 使用 `MATSOLVERMUMPS` 时的行为：在单个 MPI 进程上使用外部排序；若在并行情况下提供排序，则报错；使用该排序时关闭块压缩（`-mat_mumps_icntl_15`）；请求 Schur 补时忽略该排序

```{rubric} MatCoarsen:
```

```{rubric} PC:
```

- 添加 `PCHPDDMSetScaling()`，用于为通过 `PCHPDDMSetDeflationMat()` 设置的消去空间提供对角缩放 `Vec`。如果细层使用 `PCASM`，则默认将其 `PCASMType` 设为 `PC_ASM_WEIGHTED`，并相应地传递缩放
- 修改 `PCPatchSetDiscretisationInfo()` 接口，改用 `IS` 对象而非偏移量和块大小来指定子空间自由度
- 弃用 `-pc_turn_off_second_balancing`；`PCNN` 用户应改用 `-pc_nn_turn_off_second_balancing`
- 修改 `PCNN` 选项 `-pc_is_damp_fixed` 和 `-pc_is_set_damping_factor_floating`，使其接受正的移位量作为取值
- 添加 `PCGASMSetSubMatType()`、`PCGASMGetSubMatType()` 和 `-pc_gasm_sub_mat_type`，用于选择 `PCGASM` 子域求解所用的矩阵类型

```{rubric} KSP:
```

- 添加 `KSPGMRESSetVectorAllocationSize()`，用于指定 GMRES 实现每次扩充分配重启向量时额外分配的向量数量
- 添加 `KSPCGTRNormType`、`KSPCGSetTRNormType()` 和 `KSPCGGetTRNormType()`，用于在 `KSPCG`、`KSPSTCG`、`KSPNASH` 和 `KSPGLTR` 中选择信赖域范数
- 弃用 `KSPCGGetNormD()`，改用 `KSPCGGetTRSolutionNorm()`；弃用 `-ksp_cg_dtype`，改用 `-ksp_cg_tr_norm_type`
- 将 `KSPSTCG` 实现为 `KSPCG` 的特化版本，使其与 `KSPCG` 共用信赖域范数、可行的欧几里得初始猜测和目标函数目标值
- 为 `KSPCG` 添加 `-ksp_cg_radius radius` 选项和 `KSPCGGetTRSolutionNorm()` 接口
- 添加 `KSPBuildSolutionFlexibleDefault()`，供灵活型 `KSPType` 实现用作 `buildsolution` 操作


```{rubric} SNES:
```

- 在 `SNESSolve()` 中，如果 `DMRefine()` 未能细化 `DM`，则停止网格序列处理，而不再报错
- 修改 `SNESPatchSetDiscretisationInfo()` 的接口，改用 `IS`s 而非偏移量和块大小来指定子空间自由度
- 添加 `SNESNGMRESSetAdaptive()`、`SNESNGMRESGetAdaptive()`、`SNESNGMRESSetAdaptiveParameters()` 和 `SNESNGMRESGetAdaptiveParameters()`，以及选项 `-snes_ngmres_adaptive`、`-snes_ngmres_adaptive_m` 和 `-snes_ngmres_adaptive_tol`。当最小二乘问题预测残差会下降时，这些接口和选项可用于扩大 `SNESNGMRES` 的解存储窗口


```{rubric} SNESLineSearch:
```

```{rubric} TS:
```

- 添加 `TSSetMassMatrix()`、`TSGetMassMatrix()`、`TSSetMassMatrixContextDestroy()`、`TSComputeMassMatrix()`、`TSHasMassMatrix()`、`TSSetMassMatrixConstant()`、`TSGetMassMatrixConstant()`、`TSMassMatrixFn`、`DMTSSetMassMatrix()`、`DMTSGetMassMatrix()` 和 `DMTSSetMassMatrixContextDestroy()`，用于指定 DAE 的质量矩阵 $\partial F/\partial \dot U$
- 添加对带质量矩阵的 DAE 的 `TSIRK` 支持

```{rubric} TAO:
```

- 在 TAO 教程和测试中添加对 CUTEst 无约束问题的支持
- 使用公开函数 `TaoConvergedReasonFromSNES()` 映射 `TAOSNES` 的收敛和发散原因，并添加 `TaoSNESGetSNES()` 以访问底层求解器

```{rubric} TaoTerm:
```

```{rubric} PetscRegressor:
```

```{rubric} PetscDA:
```

```{rubric} DM:
```

- 修改 `DMComputeL2GradientDiff()`，使其在方向 `n` 为 `NULL` 时比较完整梯度，并像 `DMComputeL2Diff()` 一样插入本质边界值。当 `n` 为 `NULL` 时，`funcs` 中的每个函数都必须返回完整梯度，且 `DM` 不得带有基变换
- 为 `DMPolytopeMatchOrientation()`、`DMPolytopeMatchVertexOrientation()`、`DMPolytopeGetOrientation()` 和 `DMPolytopeGetVertexOrientation()` 增加一个参数。对于 `DM_POLYTOPE_NGON`，传入锥大小；对于其他单元类型，传入 `PETSC_DECIDE`
- 为参数化单元类型添加 `DMPolytopeTypeIsParameterized()`、`DMPolytopeTypeParameterizedGetArrangement()`、`DMPolytopeTypeParameterizedGetVertexArrangement()`、`DMPolytopeTypeParameterizedGetConeSize()`、`DMPolytopeTypeParameterizedGetNumVertices()`、`DMPolytopeTypeParameterizedGetNumArrangements()`、`DMPolytopeTypeParameterizedComposeOrientation()` 和 `DMPolytopeTypeParameterizedComposeOrientationInv()`
- 允许在局部截面创建后调用 `DMAddBoundary()` 添加自然边界条件，例如对 `DMCreateSubDM()` 创建的子 DM 添加边界条件
- 添加 `DMLabelGetValues()` 和 `DMLabelSetValues()`，用于获取和设置连续一段点的值
- 修改 `DMP4EST` 和 `DMP8EST`，使其不再创建内部标签 `_forest_base_subpoint_map`

```{rubric} DMSwarm:
```

```{rubric} DMPlex:
```

- 为多边形单元添加 `DM_POLYTOPE_NGON`
- 添加 `DMPlexGetPolytopeParameterizations()` 和 `DMPlexRestorePolytopeParameterizations()`
- 添加 `-dm_plex_cell_ngon_sides`，用于设置 `DM_POLYTOPE_NGON` 参考单元的边数
- 修改 `DMPlexComputeCellTypes()`，使其将顶点数或边数大于 4 的二维单元识别为 `DM_POLYTOPE_NGON`
- 为 `DMPlexComputeCellGeometryFVM()` 添加对 `DM_POLYTOPE_NGON` 的支持

```{rubric} FE/FV:
```

```{rubric} DMNetwork:
```

```{rubric} DMStag:
```

```{rubric} DT:
```

- 修改 `PetscDSUpdateBoundaryLabels()`，使其还将各边界的弱形式键迁移到新的 `DMLabel`
- 添加 `PetscQuadratureGetPermutations()`，以支持缓存置换

```{rubric} Fortran:
```

- `PETSC_PI`、`PETSC_MAX_REAL`、`PETSC_MIN_REAL`、`PETSC_MACHINE_EPSILON`、`PETSC_SQRT_MACHINE_EPSILON`、`PETSC_INFINITY` 和 `PETSC_NINFINITY` 现在是 `parameter` 常量，可用于常量表达式
- 添加 `PETSC_PHI`、`PETSC_SQRT2` 和 `PETSC_E`
- `PETSC_SMALL` 现在是 `protected`，用户代码无法修改

