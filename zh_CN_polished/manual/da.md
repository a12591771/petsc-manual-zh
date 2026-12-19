(ch_da)=

# PetscDA：数据同化

PETSc 的 `PetscDA` 对象协调数据同化（DA）工作流。

这是新代码，请独立核验使用它得到的所有结果。

`PetscDA` 的一些计划工作见 GitLab Issue #1882。

## 基于集合的数据同化

目前，`PetscDA` 支持一种基于集合的同化器：`PETSCDALETKF`。它实现局部集合变换卡尔曼滤波；在 `none` 局地化模式下，该方法等价于经典的全局 ETKF。该框架也可扩展至其他同化技术。

- {any}`sec_da_letkf`

`PetscDA` 对象负责管理集合 `Mat`、观测算子以及已注册的预报和分析回调。因此，无论集合如何分布在 MPI 进程间，也无论存储集合所用的 `Mat`/`Vec` 后端是什么，同化算法都可以通过同一套 API 操作。

(sec_da_ensemble_lifecycle)=

## 生命周期概览

典型的同化循环在预报传播和统计分析之间交替进行：

1. 初始化 `PetscDA` 上下文，并配置集合大小和数据结构。
2. 填充集合状态向量，并可选择设置观测误差描述。
3. 使用应用程序提供的模型算子推进各集合成员。
4. 调用 `PetscDAEnsembleAnalysis()`，将预报与观测结合，生成后验集合。
5. 重复上述过程，直至达到所需的模拟时限；也可在每个阶段后提取诊断信息。

在整个循环中，`PetscDA` 对象封装了计算集合均值、距平和平方根变换所需的全局向量，以及相应的散射和归约操作。

下面以 Lorenz-96 模型为例，演示如何使用 `PetscDA` 和 `PETSCDALETKF`。可参阅 {any}`sec_da_impls`，进一步了解可用的实现。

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

按照 PETSc 对象的标准生命周期管理方式，创建、配置并销毁 `PetscDA` 对象：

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

创建 `PetscDA` 实例时，调用 `PetscDACreate()`：

```c
PetscDACreate(MPI_Comm comm, PetscDA *da);
```

选择实现类型时，调用

```c
PetscDASetType(PetscDA da, PetscDAType type);
```

也可以使用命令行选项 `-petscda_type name` 指定类型。可用实现的详细信息见 {any}`sec_da_impls`。

`PetscDASetSizes()` 用于记录全局状态维数和观测数量：

```c
PetscDASetSizes(PetscDA da, PetscInt state_size, PetscInt obs_size)
```

在 MPI 并行运行中，如果状态向量或观测向量采用分布式存储，可通过以下方式显式设置局部分区大小：

```c
PetscDASetLocalSizes(PetscDA da, PetscInt local_state_size, PetscInt local_obs_size);
```

任一参数设为 `PETSC_DECIDE`，PETSc 都会自动确定相应的分区大小。

`PetscDAEnsembleSetSize()` 用于记录所需的集合成员数：

```c
PetscDAEnsembleSetSize(PetscDA da, PetscInt ensemble_size)
```

设置完上述参数后，调用 `PetscDASetFromOptions()` 应用命令行选项的覆盖值，再调用 `PetscDASetUp()` 分配内部存储：

```c
PetscDASetFromOptions(PetscDA da);
PetscDASetUp(PetscDA da);
```

DA 对象使用完毕后，调用以下函数销毁它：

```c
PetscDADestroy(PetscDA *da);
```

(sec_da_ndof)=

## 每个网格点的自由度

如果状态向量采用结构化网格布局，可通过以下函数记录每个网格点的物理自由度数：

```c
PetscDASetNDOF(PetscDA da, PetscInt ndof);
PetscDAGetNDOF(PetscDA da, PetscInt *ndof);
```

某些实现和可视化工具会使用此元数据；默认值为 `1`。

(sec_da_ensemble)=

## 管理集合

`PetscDA` 将集合成员存储为 PETSc `Vec` 对象，并提供便捷的辅助函数，便于安全访问。

可通过类似于 `MatDenseGetColumnVec` 的“获取/恢复”配对模式读取或覆盖单个集合成员：

```c
/* Read-only view of member i; must be paired with Restore */
PetscDAEnsembleGetMember(PetscDA da, PetscInt i, Vec *member);
PetscDAEnsembleRestoreMember(PetscDA da, PetscInt i, Vec *member);

/* Inject an externally created vector into slot i */
PetscDAEnsembleSetMember(PetscDA da, PetscInt i, Vec member);
```

`PetscDAEnsembleGetMember()` 和 `PetscDAEnsembleRestoreMember()` 将集合成员索引映射为 `Vec` 句柄，并遵循 PETSc 的引用计数机制。`PetscDAEnsembleSetMember()` 允许应用程序将外部创建的向量设为指定槽位的成员，适用于从磁盘或其他求解器组件导入状态快照。

集合统计量通过以下方式计算：

```c
/* Form the sample mean across all members */
PetscDAEnsembleComputeMean(PetscDA da, Vec mean);

/* Return a tall-and-skinny Mat whose columns are the mean-subtracted,
   normalized anomalies X = (E - mean) / sqrt(m-1) */
PetscDAEnsembleComputeAnomalies(PetscDA da, Vec mean, Mat *anomalies);
```

`PetscDAEnsembleComputeAnomalies()` 返回一个稠密 `Mat`，其各列为减去集合均值后的距平。许多平方根滤波器利用该矩阵构造低秩协方差分解。若要由函数在内部计算均值，请将 `mean` 设为 `NULL`。

(sec_da_obs_error)=

## 观测误差

观测误差方差（或更一般的误差描述）通过 `PetscDASetObsErrorVariance()` 提供。该向量应遵循全局观测顺序；`PetscDAGetObsErrorVariance()` 可返回已存储的对象，供后续检查或复用。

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

`H` 是一个 `Mat`（通常为稀疏 AIJ 矩阵），用于将 N 维状态向量映射到 P 维观测空间：`y ≈ H*x`。`PetscDAEnsembleAnalysis()` 会处理所有集合归约、增益计算和后验更新。

(sec_da_model)=

## 预报步骤

`PetscDAEnsembleForecast()` 封装预报步骤。用户提供一个函数，在一次调用中推进整个集合矩阵：

模型函数的调用约定：

- `ensemble`：集合矩阵，其各列为待原地推进的状态
- `ctx`：模型函数的上下文

能够一次推进整个集合的模型（例如向量化 RHS、驻留在 Kokkos 上的传播器，或对堆叠状态进行计算的单个时间积分器）可直接写入 `ensemble` 的各列。只能逐个推进状态的模型（例如由 `TS` 驱动的模型）则需自行遍历各列。常见情况下，模型会读取当前列作为初始条件，并将推进后的状态写回；此时应使用 `MatDenseGetColumnVec()` / `MatDenseRestoreColumnVec()` 这一读写配对。只有当内核确实只读或只写（例如只写重采样器）时，才使用 `MatDenseGetColumnVecRead()` / `MatDenseGetColumnVecWrite()`：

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

`MatDenseRestoreColumnVec()`之后无需调用`MatAssemblyBegin()`/`MatAssemblyEnd()`：稠密矩阵的`Get`/`Restore`调用对本身就是已组装状态下的写入方式，调用期间矩阵始终保持已组装状态。

`ModelForecast`可以调用PETSc时间积分器（{any}`ch_ts`）、非线性求解器（{any}`ch_snes`），也可以调用自定义设备内核。

(sec_da_inflation)=

## 膨胀

协方差膨胀通过在分析步骤前人为增大先验集合的离散度，来抵消集合坍缩。膨胀因子$\rho \ge 1$用于缩放每个异常，使有效先验协方差变为$\rho^2 P^f$。可通过以下接口设置和获取膨胀因子：

```c
PetscDAEnsembleSetInflation(PetscDA da, PetscReal inflation);
PetscDAEnsembleGetInflation(PetscDA da, PetscReal *inflation);
```

也可在运行时使用`-petscda_ensemble_inflation value`设置（默认值为`1.0`，表示不膨胀）。

(sec_da_impls)=

## 实现方式

唯一内置的`PetscDA`实现是局部集合变换卡尔曼滤波（`PETSCDALETKF`），可通过`-petscda_type letkf`选择。自定义类型可使用`PetscDARegister()`注册，并在运行时通过`-petscda_type name`选择。

(sec_da_letkf)=

### LETKF

局部ETKF（`PETSCDALETKF`，`-petscda_type letkf`）是默认实现。它在每个网格点附近执行分析更新，避免构造全局集合协方差矩阵，因此适用于大区域的可扩展同化。将`-petscda_letkf_localization_type`设为`none`时，该实现退化为经典全局ETKF（{cite}`da2016`中的算法6.4）：这是一种确定性平方根更新，无需随机扰动。

降维空间中的T矩阵通过对称特征分解$T = V D V^T$进行分解，因此集合变换所用的平方根为对称矩阵$T^{-1/2} = V D^{-1/2} V^T$。这种对称形式能最大限度地减少先验集合的旋转，从而保持不同分析周期之间集合成员的连续性；在局部化情形下，它也是重叠局部区域之间唯一保持一致的平方根形式。

LETKF 专属配置：

```c
/* Distance-based localization: pick a kernel, set the radius, supply
   per-dimension state coordinates and the observation operator H.
   The localization matrix Q is built lazily on the first analysis. */
PetscDALETKFSetLocalizationType(PetscDA da, PetscDALETKFLocalizationType type);
PetscDALETKFSetLocalizationRadius(PetscDA da, PetscReal radius);
PetscDALETKFSetLocalizationCoordinates(PetscDA da, const Vec xyz[3], const PetscReal bd[3], Mat H);
```

内置的`-petscda_letkf_localization_type`选项在所有PETSc构建中均支持`gaspari_cohn`、`gaussian`和`boxcar`；设为`none`则禁用局部化，在数学上等价于全局ETKF。默认核函数为`gaspari_cohn`。局部化矩阵Q采用与内部观测误差协方差矩阵`R`相同的矩阵类型构造；`R`由传入`PetscDASetObsErrorVariance()`的方差向量组装而成。当`R`的类型为`MATAIJKOKKOS`时，分析使用Kokkos后端，否则使用CPU路径。可通过以下选项在运行时选择核函数：
`-petscda_letkf_localization_type (none|gaspari_cohn|gaussian|boxcar)`。

CPU和Kokkos分析路径均支持多进程运行。未局部化的快速路径（`PETSCDA_LETKF_LOC_NONE`）会在每个进程的`PETSC_COMM_SELF`上复制一个$m \times m$的T矩阵。每个进程使用本地BLAS计算其负责的$S^T S$切片和投影$S^T \delta$，再通过`MPIU_Allreduce()`合并各进程的计算结果；随后，每个进程以相同方式执行对称特征分解。逐顶点局部化路径采用与后端无关的观测散布机制：先将每个进程所负责的Q矩阵各行引用的唯一观测收集到一个顺序工作向量中，再逐顶点执行更新。

(sec_da_options)=

## 命令行选项

`PetscDA`对象遵循PETSc标准选项解析机制。常用选项包括：

- `-petscda_type name`                – 选择已注册的`PetscDA`实现（`letkf`）。
- `-petscda_ensemble_inflation value` – 设置协方差膨胀因子（默认值：`1.0`）。
- `-petscda_view`                     – 查看集合元数据和内部尺寸。

`PetscDA`作为PETSc对象注册后，通过`PetscDASetOptionsPrefix()`设置的前缀也会应用于这些选项。

(sec_da_viewing)=

## 查看与监控

`PetscDAView()`和`PetscDAViewFromOptions()`可显示集合规模、观测维度及具体实现的诊断信息。视图可输出到 ASCII、HDF5 或自定义 `PetscViewer`，便于以较低开销监测同化实验。对于更深入的性能分析，`PetscDA` 包通过 `PetscDAInitializePackage()`/`PetscDAFinalizePackage()` 接入 PETSc 的日志系统，因此标准 `-log_view` 输出也会包含同化过程的性能分项。

(sec_da_further_reading)=

## 延伸阅读

- {any}`ch_ts`介绍 PETSc 时间积分器；这类积分器可用作传递给 `PetscDAEnsembleForecast()` 的预报算子。
- {any}`ch_vectors`介绍状态空间和观测空间中的向量组装与并行数据管理。
- {any}`ch_snes`概述常用于观测算子或模型算子的非线性求解器。
- {any}`ch_dmbase`介绍分布式网格基础设施，以及它如何与由 `PetscDA` 管理的集合协同使用。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
