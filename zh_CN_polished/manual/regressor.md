(ch_regressor)=

# PetscRegressor：回归求解器

`PetscRegressor` 组件为监督式机器学习任务提供基础设施和通用 API，其抽象层次高于纯代数求解器。目前提供的方法包括：

- {any}`sec_regressor_linear`

注意，本文所说的“回归器”是指用于拟合和应用回归模型的算法或实现，采用的是机器学习领域的通常用法。这里的“回归器”并非统计学领域常说的自变量（或预测变量）。

(sec_regressor_usage)=

## 回归器的基本用法

`PetscRegressor` 支持监督式学习任务：给定一个观测数据矩阵 $X$，其大小为 $n_{samples} \times n_{features}$，预测一个大小为 $n_{samples}$ 的“目标”向量 $y$。$y$ 的第 $i$ 个元素对应于 $X$ 第 $i$ 行所存储的观测（或“样本”）。传统上，目标值为连续值时，这类任务称为“回归”；目标值为离散值（或“标签”）时，则称为“分类”。`PetscRegressor` 同时支持这两类任务。

要使用回归器进行预测，必须先用一组训练数据拟合模型。模型拟合完成后，即可用于预测新观测的目标值。每种 `PetscRegressor` 实现都提供 `Fit()` 和 `Predict()` 方法，以支持这一工作流程。拟合（或“训练”）模型的计算开销通常较大，一般需要求解优化问题（通常使用 `Tao` 求解器）来确定模型参数；而进行预测（或“推断”）通常简单得多。

下面通过一个简单示例介绍 `PetscRegressor` 的用法。更深入的讨论请参阅 {any}`sec_regressor_solvers`。{any}`下面的代码 <regressor-ex3>` 求解一个带有多种正则化选项的普通线性回归问题。

回归器最简单的用法是：用户提供一个训练（或“设计”）矩阵（`Mat`）和一个目标向量（`Vec`），用于拟合模型。模型拟合完成后，用户即可获得一组新观测对应的预测值向量。

PETSc 默认使用普通最小二乘法 `REGRESSOR_LINEAR_OLS` 求解回归问题。该方法属于线性回归器类型 `PETSCREGRESSORLINEAR`。这里所说的“线性”，是指模型 $f(x, \theta)$ 关于系数 $\theta$ 呈线性，但关于特征 $x$ 不一定呈线性。

为便于说明，此处省略了数据创建、选项解析和清理等步骤。完整代码见 {ref}`ex3.c <regressor-ex3>`。

(regressor-ex3)=
:::{admonition} 代码清单：`src/ml/regressor/tests/ex3.c`
```{literalinclude} /../src/ml/regressor/tests/ex3.c
:prepend: '#include <petscregressor.h>'
:start-at: int main
:end-at: PetscFinalize
:append: return 0;}
```
:::

创建 `PetscRegressor` 实例时，首先调用 `PetscRegressorCreate()`：

```
PetscRegressorCreate(MPI_Comm comm, PetscRegressor *regressor);
```

要选择回归器类型，可以调用

```
PetscRegressorSetType(PetscRegressor regressor, PetscRegressorType type);
```

也可以使用命令行选项 `-regressor_type method`。可用方法的详细信息见 {any}`sec_regressor_solvers`。应用程序还可以调用以下函数，指定拟合模型时底层线性、非线性和优化求解器所使用的选项：

```
PetscRegressorSetFromOptions(regressor);
```

该函数会读取 PETSc 选项数据库，便于在运行时选择回归算法，并设置各种求解器或问题参数。它还可以设置 `KSP` 和 `Tao` 模块中所有内部求解器的选项，详见 {any}`ch_ksp` 和 {any}`ch_tao`。

设置好回归器类型和选项后，可以调用以下函数拟合（或“训练”）回归器：

```
PetscRegressorFit(PetscRegressor regressor, Mat X, Vec y);
```

其中，`X` 是训练数据，`y` 是目标值。拟合完成后，可以使用该回归器对包含未标注观测数据的矩阵进行预测，即执行推断：

```
PetscRegressorPredict(PetscRegressor regressor, Mat X, Vec y_predicted);
```

使用完毕后，应调用以下函数销毁 `PetscRegressor` 上下文：

```
PetscRegressorDestroy(PetscRegressor *regressor);
```

(sec_regressor_solvers)=

## 回归求解器

回归器类型见表 {any}`tab-regressordefaults`。目前仅支持 `PETSCREGRESSORLINEAR` 类型，未来计划增加其他类型。

```{list-table} PETSc 回归器
:name: tab-regressordefaults
:header-rows: 1

* - 方法
  - PetscRegressorType
  - 选项名称
* - 线性
  - `PETSCREGRESSORLINEAR`
  - `linear`
```

如果所用方法支持正则化，用户可以通过以下接口设置正则化项的权重：

```
PetscRegressorSetRegularizerWeight(PetscRegressor regressor, PetscReal weight);
```

也可以使用选项 `-regressor_regularizer_weight weight` 设置。

(sec_regressor_linear)=

## 线性回归器

`PETSCREGRESSORLINEAR`（`-regressor_type linear`）通过构造线性模型，最小化数据集中实际目标值（“观测值”）与拟合模型预测值之间的平方误差之和。默认使用带边界约束的正则化 Gauss-Newton 求解器 `TAOBRGN` 求解相应的优化问题。

目前，线性回归器支持三种类型，见表 {any}`tab-lineartypes`。

```{list-table} 线性回归器类型
:name: tab-lineartypes
:header-rows: 1

* - 线性方法
  - `PetscRegressorLinearType`
  - 选项名称
* - 普通最小二乘
  - `REGRESSOR_LINEAR_OLS`
  - `ols`
* - Lasso
  - `REGRESSOR_LINEAR_LASSO`
  - `lasso`
* - Ridge
  - `REGRESSOR_LINEAR_RIDGE`
  - `ridge`
```

在适用的情况下，用户也可以选择使用 `KSP` 而非 `Tao` 求解问题，方法如下：

```
PetscRegressorLinearSetUseKSP(PetscRegressor regressor, PetscBool flg);
```

或使用选项 `-regressor_linear_use_ksp (true|false)`。

截距（也称为“偏置”或“偏移量”）的计算独立于模型其余部分的拟合过程。这是因为数据集通常已经过均值中心化，而且通常不宜对截距项进行正则化。默认情况下不计算截距；如需计算，可调用

```
PetscRegressorLinearSetFitIntercept(PetscRegressor regressor, PetscBool flg);
```

也可以指定选项 `-regressor_linear_fit_intercept (true|false)`。

拟合完成后，可通过以下函数获取线性回归模型的截距和系数向量：

```
PetscRegressorLinearGetCoefficients(PetscRegressor regressor, Vec *coefficients);
PetscRegressorLinearGetIntercept(PetscRegressor regressor, PetscScalar *intercept);
```
