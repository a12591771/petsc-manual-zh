(ch_da)=

# PetscDA：数据同化

PETSc 的 `PetscDA` 对象协调数据同化（DA）工作流。

这是新代码，请独立验证使用它获得的所有结果。

`PetscDA` 的一些计划工作见 GitLab Issue #1882。

## 基于集合的数据同化

目前 `PetscDA` 支持一种基于集合的同化器：`PETSCDALETKF`。它实现了局部集合变换卡尔曼滤波，并带有一种 `none` 局地化模式，该模式可退化为经典的全局 ETKF。该框架可扩展到其他同化技术。

- {any}`sec_da_letkf`

`PetscDA` 对象拥有集合 `Mat`、观测算子以及已注册的预报/分析回调，因此无论集合如何在 MPI 进程间划分，也无论由哪个 `Mat`/`Vec` 后端存储它，同化算法都针对单一 API 工作。

(sec_da_ensemble_lifecycle)=

## 生命周期概览

典型的同化循环在预报传播和统计分析之间交替进行：

1. 初始化 `PetscDA` 上下文并配置集合大小和数据结构。
2. 填充集合状态向量和可选的观测误差描述。
3. 使用应用程序提供的模型算子推进每个集合成员。
4. 通过 `PetscDAEnsembleAnalysis()` 将预报与观测结合，生成后验集合。
5. 重复直到完成所需的模拟时段，可选择在每个阶段后提取诊断信息。

在整个循环中，`PetscDA` 对象抽象出计算集合均值、距平和平方根变换所需的全局向量、散射和归约。

这里我们介绍一个简单示例，演示 `PetscDA` 与 `PETSCDALETKF` 在 Lorenz-96 模型上的用法。请阅读 {any}`sec_da_impls` 以深入了解可用实现。

(da-ex1)=
:::{admonition} 代码清单：`src/ml/da/tutorials/ex1.c`
```{literalinclude} /../src/ml/da/tutorials/ex1.c
:start-at: int main
:end-at: PetscFinalize
:append: return 0;}
```
:::

(sec_da_creating)=

## 创建 PetscDA 上下文

使用标准 PETSc 对象生命周期创建、配置并销毁 `PetscDA` 对象：

```c
PetscDA da;
PetscCall(PetscDACreate(PETSC_COMM_WORLD, &da));
PetscCall(PetscDASetType(da, PETSCDALETKF));
PetscCall(PetscDASetSizes(da, state_size, obs_size));
PetscCall(PetscDAEnsembleSetSize(da, ensemble_size));
PetscCall(PetscDASetFromOptions(da));
PetscCall(PetscDASetUp(da));

/* ... data assimilation loop ... */

PetscCall(PetscDADestroy(&da));
```

要创建 `PetscDA` 实例，请调用 `PetscDACreate()`：

```c
PetscDACreate(MPI_Comm comm, PetscDA *da);
```

要选择实现类型，请调用

```c
PetscDASetType(PetscDA da, PetscDAType type);
```

或使用命令行选项 `-petscda_type name`；可用实现的详细信息见 {any}`sec_da_impls`。

`PetscDASetSizes()` 记录全局状态维度和观测数量：

```c
PetscDASetSizes(PetscDA da, PetscInt state_size, PetscInt obs_size)
```

对于状态向量或观测向量被分布的 MPI 并行运行，可通过以下方式显式设置局部分区大小：

```c
PetscDASetLocalSizes(PetscDA da, PetscInt local_state_size, PetscInt local_obs_size);
```

任一参数传入 `PETSC_DECIDE` 可让 PETSc 自动选择分区。

`PetscDAEnsembleSetSize()` 记录请求的集合成员数量：

```c
PetscDAEnsembleSetSize(PetscDA da, PetscInt ensemble_size)
```

设置这些选项后，调用 `PetscDASetFromOptions()` 应用任何命令行覆盖，然后调用 `PetscDASetUp()` 分配内部存储：

```c
PetscDASetFromOptions(PetscDA da);
PetscDASetUp(PetscDA da);
```

最后，用户使用完 DA 对象后，用以下方式销毁它：

```c
PetscDADestroy(PetscDA *da);
```

(sec_da_ndof)=

## 每个网格点的自由度

当状态向量布局在结构化网格上时，可用以下方式记录每个网格点的物理自由度数量：

```c
PetscDASetNDOF(PetscDA da, PetscInt ndof);
PetscDAGetNDOF(PetscDA da, PetscInt *ndof);
```

某些实现和查看器会使用此元数据；默认值为 `1`。

(sec_da_ensemble)=

## 管理集合

`PetscDA` 将集合成员存储为 PETSc `Vec` 对象，并提供便捷的
辅助函数以安全访问它们。

可使用类似于 `MatDenseGetColumnVec` 的获取/恢复所有权模式读取或覆盖单个集合成员：

```c
/* Read-only view of member i; must be paired with Restore */
PetscDAEnsembleGetMember(PetscDA da, PetscInt i, Vec *member);
PetscDAEnsembleRestoreMember(PetscDA da, PetscInt i, Vec *member);

/* Inject an externally created vector into slot i */
PetscDAEnsembleSetMember(PetscDA da, PetscInt i, Vec member);
```

`PetscDAEnsembleGetMember()` / `PetscDAEnsembleRestoreMember()` 将集合
索引映射到参与 PETSc 引用计数的 `Vec` 句柄。
`PetscDAEnsembleSetMember()` 允许应用程序注入外部创建的向量
到特定槽位中，这在从磁盘或另一个求解器组件导入状态快照时很有用。

集合统计量通过以下方式计算：

```c
/* Form the sample mean across all members */
PetscDAEnsembleComputeMean(PetscDA da, Vec mean);

/* Return a tall-and-skinny Mat whose columns are the mean-subtracted,
   normalized anomalies X = (E - mean) / sqrt(m-1) */
PetscDAEnsembleComputeAnomalies(PetscDA da, Vec mean, Mat *anomalies);
```

`PetscDAEnsembleComputeAnomalies()` 返回一个稠密 `Mat`，其列是
减去均值的集合距平。许多平方根滤波器使用该矩阵构造低秩协方差分解。传入 `NULL` 作为 `mean`，使函数在内部计算它。

(sec_da_obs_error)=

## 观测误差

观测误差方差（或更一般的描述）通过以下方式提供：
`PetscDASetObsErrorVariance()`。相关向量假定遵循
全局观测排序；`PetscDAGetObsErrorVariance()` 返回所存储的对象以便后续检查或重用。

```c
PetscDASetObsErrorVariance(PetscDA da, Vec obs_error_var);
PetscDAGetObsErrorVariance(PetscDA da, Vec *obs_error_var);
```

(sec_da_analysis)=

## 分析步骤

`PetscDAEnsembleAnalysis()` 在给定观测向量和线性观测算子矩阵的情况下执行同化步骤：

```c
/* observation - Vec of length P (number of observations) */
/* H           - Mat of size P x N (observation operator mapping state to observation space) */
PetscCall(PetscDAEnsembleAnalysis(da, observation, H));
```

`H` 是一个 `Mat`（通常为稀疏 AIJ），将 N 维状态向量映射到 P 维观测空间：`y ≈ H*x`。`PetscDAEnsembleAnalysis()` 处理所有集合归约、
增益计算和后验更新。

(sec_da_model)=

## 预报步骤

`PetscDAEnsembleForecast()` 封装预报步骤。用户提供一个函数，在一次调用中推进整个集合矩阵：

模型调用序列：

- `ensemble` - 集合矩阵，其列是要原地推进的状态
- `ctx` - 模型函数的上下文

能够一次性推进整个集合的模型（例如向量化 RHS、Kokkos 常驻传播器，或对堆叠状态的单个时间积分器）直接写入 `ensemble` 的各列。只能一次推进一个状态的模型（例如由 `TS` 驱动的步骤）自行遍历各列。对于模型将当前列作为初始条件读取并将推进后的状态写回的常见情况，使用 `MatDenseGetColumnVec()` / `MatDenseRestoreColumnVec()`（读写对）；仅当内核确实为只读或只写（例如只写重采样器）时，才使用 `MatDenseGetColumnVecRead()` / `MatDenseGetColumnVecWrite()`：

```c
/* Prototype for model forecast M(X) */
PetscErrorCode ModelForecast(Mat ensemble, PetscCtx ctx) {
  PetscInt n, j;

  PetscFunctionBeginUser;
  PetscCall(MatGetSize(ensemble, NULL, &n));
  for (j = 0; j < n; j++) {
    Vec col;

    PetscCall(MatDenseGetColumnVec(ensemble, j, &col));
    /* Advance col by dt (e.g., step a TS object) */
    PetscCall(MatDenseRestoreColumnVec(ensemble, j, &col));
  }
  PetscFunctionReturn(PETSC_SUCCESS);
}

PetscCall(PetscDAEnsembleForecast(da, ModelForecast, ctx));
```

`MatAssemblyBegin()`/`MatAssemblyEnd()`调用在`MatDenseRestoreColumnVec()`之后无需进行：稠密`Get`/`Restore`对本身就是组装后的写入路径，并且矩阵在其间保持组装状态。

`ModelForecast`可以调用PETSc时间积分器（{any}`ch_ts`）、非线性求解器（{any}`ch_snes`）或定制设备内核。

(sec_da_inflation)=

## 膨胀

协方差膨胀通过在分析步骤之前人为扩大先验离散度来抵消集合坍塌。膨胀因子$\rho \ge 1$缩放每个异常，使有效先验协方差变为$\rho^2 P^f$。可通过以下方式设置和获取该因子

```c
PetscDAEnsembleSetInflation(PetscDA da, PetscReal inflation);
PetscDAEnsembleGetInflation(PetscDA da, PetscReal *inflation);
```

或在运行时通过`-petscda_ensemble_inflation value`（默认：`1.0`，即不进行膨胀）。

(sec_da_impls)=

## 实现

唯一内置的`PetscDA`实现是局部集合变换卡尔曼滤波（`PETSCDALETKF`，通过`-petscda_type letkf`选择）。自定义类型可通过`PetscDARegister()`注册，并在运行时通过`-petscda_type name`选择。

(sec_da_letkf)=

### LETKF

局部ETKF（`PETSCDALETKF`，`-petscda_type letkf`）是默认实现。它在每个网格点附近局部执行分析更新，通过避免全局集合协方差矩阵，使大区域上的可扩展同化成为可能。在`-petscda_letkf_localization_type none`下，它退化为经典的全局ETKF
（{cite}`da2016`中的算法6.4），一种确定性的平方根更新，避免
随机扰动。

降维空间T矩阵通过对称特征分解来分解
$T = V D V^T$，因此集合变换中使用的平方根是对称
$T^{-1/2} = V D^{-1/2} V^T$。对称形式最小化先验
集合的旋转（在分析周期之间保持成员连续性），并且是局部化下重叠局部域中唯一一致的平方根。

LETKF特定配置：

```c
/* Distance-based localization: pick a kernel, set the radius, supply
   per-dimension state coordinates and the observation operator H.
   The localization matrix Q is built lazily on the first analysis. */
PetscDALETKFSetLocalizationType(PetscDA da, PetscDALETKFLocalizationType type);
PetscDALETKFSetLocalizationRadius(PetscDA da, PetscReal radius);
PetscDALETKFSetLocalizationCoordinates(PetscDA da, const Vec xyz[3], const PetscReal bd[3], Mat H);
```

内置的`-petscda_letkf_localization_type`值`gaspari_cohn`、`gaussian`和`boxcar`在每个PETSc构建中均可用；`none`类型禁用局部化，并在数学上等价于全局ETKF。默认内核是`gaspari_cohn`。定位矩阵Q使用与内部观测误差协方差矩阵`R`相同的矩阵类型构建（由传递给
`PetscDASetObsErrorVariance()`）：当`R`的类型为`MATAIJKOKKOS`时使用Kokkos后端，否则使用CPU
分析路径被使用。可在运行时通过
`-petscda_letkf_localization_type (none|gaspari_cohn|gaussian|boxcar)`.

CPU和Kokkos分析路径均以多秩运行。未局部化的快速路径（`PETSCDA_LETKF_LOC_NONE`）将m × m T矩阵复制到
`PETSC_COMM_SELF`，在每个秩上：每个秩计算其gram
$S^T S$的切片和投影$S^T \delta$，使用本地BLAS，各贡献被
通过`MPIU_Allreduce()`合并，并且对称特征分解在每个秩上以相同方式运行。逐顶点的局部化路径使用后端无关的观测散布，将每个秩的Q行所引用的唯一观测收集到一个顺序工作向量中，然后再进行逐顶点更新。

(sec_da_options)=

## 命令行选项

`PetscDA`对象遵循标准PETSc选项解析。常用开关包括：

- `-petscda_type name`                – 选择已注册的`PetscDA`实现（`letkf`）。
- `-petscda_ensemble_inflation value` – 设置协方差膨胀因子（默认：`1.0`）。
- `-petscda_view`                     – 检查集合元数据和内部大小。

由于`PetscDA`参与PETSc对象注册表，使用`PetscDASetOptionsPrefix()`施加的任何前缀都会限定这些选项的作用域。

(sec_da_viewing)=

## 查看与监控

`PetscDAView()`和`PetscDAViewFromOptions()`公开集合规模、观测维度以及特定实现的诊断信息
. 视图可定向到ASCII、HDF5或自定义`PetscViewer`目标，从而支持对同化实验的轻量级插桩。对于高级性能分析，`PetscDA`包通过`PetscDAInitializePackage()`/`PetscDAFinalizePackage()`注册到PETSc的日志基础设施，因此标准`-log_view`输出将包含同化分解。

(sec_da_further_reading)=

## 延伸阅读

- {any}`ch_ts`讨论了可提供传递给`PetscDAEnsembleForecast()`的预报算子的PETSc时间积分器。
- {any}`ch_vectors`记录了状态空间和观测空间的向量组装与并行数据管理。
- {any}`ch_snes`概述了通常参与观测算子或模型算子的非线性求解器。
- {any}`ch_dmbase`提供了关于可与PetscDA管理的集合共存的分布式网格基础设施的背景信息。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
