(ch_regressor)=

# PetscRegressor：回归求解器

`PetscRegressor` 组件为监督机器学习任务提供了一些基本基础设施和通用 API，其抽象层次高于纯代数的“求解器”视角。目前可用的方法用于

- {any}`sec_regressor_linear`

注意，这里的“回归器”是指用于拟合和应用回归模型的算法或实现，遵循机器学习界的标准说法。此处的回归器并不意味着独立（或预测）变量，而统计学界常如此。

(sec_regressor_usage)=

## 回归器基本用法

`PetscRegressor` 支持监督学习任务：
给定观测数据矩阵 $X$，其大小为 $n_{samples}$ 乘 $n_{features}$，预测一个“目标”值向量 $y$（大小为 $n_{samples}$），其中第 $i$ 个条目（属于 $y$）对应于观测（或“样本”），该观测存储在 $i$ 行中，而该行属于 $X$。传统上，当目标由连续值组成时，这称为“回归”；当目标由离散值（或“标签”）组成时，该任务称为“分类”；我们使用 `PetscRegressor` 来支持这两种情况。

在回归器可用于做出预测之前，必须使用一组初始训练数据来拟合模型。一旦获得拟合模型，即可用它为新观测预测目标值。每个 `PetscRegressor` 实现都提供 `Fit()` 和 `Predict()` 方法来支持此工作流程。拟合（或“训练”）模型是相对计算密集的任务，通常涉及求解优化问题（常使用 `Tao` 求解器）以确定模型参数，而做出预测
（或执行“推断”）通常简单得多。

这里，我们介绍一个简单示例来演示 `PetscRegressor` 的用法。请阅读 {any}`sec_regressor_solvers` 以进行更深入的讨论。在 {any}`below <regressor-ex3>` 中提供的代码求解一个普通线性回归问题，并带有各种正则化选项。

在回归器的最简单用法中，用户提供一个训练（或“设计”）矩阵
（`Mat`）和一个目标向量（`Vec`），用于拟合模型。
一旦回归器拟合完成，用户随后可以获得一组新观测的预测值向量。

PETSc 求解回归问题的默认方法是普通最小二乘，
`REGRESSOR_LINEAR_OLS`，它是线性回归器的一个子类型，
`PETSCREGRESSORLINEAR`.
所谓“线性”，我们是指模型 $f(x, \theta)$ 对其系数 $\theta$ 是线性的，但对其特征 $x$ 不一定是线性的。

注意，为清晰起见，此处省略了数据创建、选项解析和清理阶段。完整代码可在 {ref}`ex3.c <regressor-ex3>` 中获得。

(regressor-ex3)=
:::{admonition} 代码清单：`src/ml/regressor/tests/ex3.c`
```{literalinclude} /../src/ml/regressor/tests/ex3.c
:prepend: '#include <petscregressor.h>'
:start-at: int main
:end-at: PetscFinalize
:append: return 0;}
```
:::

要创建 `PetscRegressor` 实例，必须首先调用 `PetscRegressorCreate()`：

```
PetscRegressorCreate(MPI_Comm comm, PetscRegressor *regressor);
```

要选择回归器类型，用户可以调用

```
PetscRegressorSetType(PetscRegressor regressor, PetscRegressorType type);
```

或使用命令行选项 `-regressor_type method`；有关可用方法的详细信息在 {any}`sec_regressor_solvers` 中给出。应用程序代码可以通过调用以下函数来指定拟合模型时底层线性、非线性和优化求解器方法所使用的选项

```
PetscRegressorSetFromOptions(regressor);
```

该函数与 PETSc 选项数据库交互，并支持在运行时方便地选择回归算法类型以及设置各种各种求解器或问题参数。此例程还可以控制 `KSP` 和 `Tao` 模块中的所有内部求解器选项，如 {any}`ch_ksp`、{any}`ch_tao` 中所讨论。

设置好这些例程和选项后，用户可以通过调用以下函数来拟合（或“训练”）回归器

```
PetscRegressorFit(PetscRegressor regressor, Mat X, Vec y);
```

其中 `X` 是训练数据，`y` 是目标值。最后，在拟合回归器之后，用户可以使用拟合后的回归器对未标记观测的数据矩阵计算模型预测，即执行推断：

```
PetscRegressorPredict(PetscRegressor regressor, Mat X, Vec y_predicted);
```

最后，在用户使用完回归器后，应使用以下函数销毁其 `PetscRegressor` 上下文

```
PetscRegressorDestroy(PetscRegressor *regressor);
```

(sec_regressor_solvers)=

## 回归求解器

可以在表 {any}`tab-regressordefaults` 中看到回归器类型列表。目前，我们仅支持一种类型，
`PETSCREGRESSORLINEAR`，尽管我们计划在不久的将来添加其他几种类型。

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

如果所采用的特定方法支持正则化，用户可以通过以下方式设置正则化器的权重

```
PetscRegressorSetRegularizerWeight(PetscRegressor regressor, PetscReal weight);
```

或使用选项 `-regressor_regularizer_weight weight`。

(sec_regressor_linear)=

## 线性回归器

`PETSCREGRESSORLINEAR`（`-regressor_type linear`）实现构造一个线性模型，以减少数据集中实际目标值（“观测”）与拟合模型估计的目标值之间的平方差之和。默认情况下，使用带边界约束的正则化 Gauss-Newton `TAOBRGN` 来求解底层优化问题。

目前，线性回归器有三种类型，如表 {any}`tab-lineartypes` 所述。

```{list-table} 线性回归器类型
:name: tab-lineartypes
:header-rows: 1

* - 线性方法
  - `PetscRegressorLinearType`
  - 选项名称
* - 普通
  - `REGRESSOR_LINEAR_OLS`
  - `ols`
* - Lasso
  - `REGRESSOR_LINEAR_LASSO`
  - `lasso`
* - Ridge
  - `REGRESSOR_LINEAR_RIDGE`
  - `ridge`
```

如果愿意，用户可以在适当时使用 `KSP` 而不是 `Tao` 来求解问题，通过

```
PetscRegressorLinearSetUseKSP(PetscRegressor regressor, PetscBool flg);
```

或使用选项 `-regressor_linear_use_ksp (true|false)`。

截距（也称为“偏置”或“偏移”）的计算与模型拟合过程的其余部分分开进行，因为数据集通常已经均值中心化，而且通常不希望正则化截距项。默认情况下，省略此步骤；如果用户希望计算截距，可以通过调用

```
PetscRegressorLinearSetFitIntercept(PetscRegressor regressor, PetscBool flg);
```

或者通过指定选项 `-regressor_linear_fit_intercept (true|false)`。

对于拟合好的回归，可以从线性回归模型通过以下方式获得截距和模型系数向量：

```
PetscRegressorLinearGetCoefficients(PetscRegressor regressor, Vec *coefficients);
PetscRegressorLinearGetIntercept(PetscRegressor regressor, PetscScalar *intercept);
```
