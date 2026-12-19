(ch_device)=

# 设备、上下文与 GPU 流

应用程序可以通过 `Vec` 和 `Mat` 选择 CPU 或 GPU 实现，而无需修改数值计算代码。GPU 设计见 {cite}`mills2021,mills2024`。Faibussowitsch 等人 {cite}`faibussowitsch2023` 讨论了流模型，并提出进一步支持异步执行。

## 在 CPU 或 GPU 上执行相同的计算

以下计算的执行位置由向量类型决定：

```c
#include <petscvec.h>

int main(int argc, char **argv)
{
  Vec       x, y;
  PetscReal norm;

  PetscFunctionBeginUser;
  PetscCall(PetscInitialize(&argc, &argv, NULL, NULL));
  PetscCall(VecCreate(PETSC_COMM_WORLD, &x));
  PetscCall(VecSetSizes(x, PETSC_DECIDE, 100000));
  PetscCall(VecSetType(x, VECSTANDARD));
  PetscCall(VecSetFromOptions(x));
  PetscCall(VecDuplicate(x, &y));
  PetscCall(VecSet(x, 1.0));
  PetscCall(VecSet(y, 1.0));
  PetscCall(VecAXPY(y, 2.0, x));
  PetscCall(VecNorm(y, NORM_2, &norm));
  PetscCall(PetscPrintf(PETSC_COMM_WORLD, "Norm: %g\n", (double)norm));
  PetscCall(VecDestroy(&y));
  PetscCall(VecDestroy(&x));
  PetscCall(PetscFinalize());
  return 0;
}
```

该示例默认使用 CPU 向量。若 PETSc 是在启用 CUDA 的情况下构建的，可用 `-vec_type cuda` 运行示例，以使用 GPU。`VecSetFromOptions()` 会应用这一选项；`VecDuplicate()` 则会使 `y` 与 `x` 类型相同。计算代码无需更改；使用 `-vec_type standard` 可显式选择 CPU 实现。

使用 CUDA 向量时，`VecSet()` 会填充设备数组，`VecAXPY()` 会调用 cuBLAS 在 GPU 上计算 $y \leftarrow y + 2x$，`VecNorm()` 则会在 GPU 上计算局部范数。只有标量结果会传回 CPU，向量元素仍留在 GPU 上。如果有多个 MPI 进程，PETSc 还会汇总各进程的局部结果，得到全局范数。

## 主机与设备内存

`VECCUDA`向量可以同时拥有主机数组和设备数组，分别供CPU和GPU内核访问。PETSc会跟踪哪个副本包含最新值，并在操作需要另一侧的数据时传输数据。在一侧写入数据后，另一侧的副本就会过期。上例使用`-vec_type cuda`时，初始化和计算都在设备数组上进行，因此无需访问主机数组。

根据应用程序要执行的操作，选择相应的数组访问例程：

| CPU访问方式 | 例程 | 效果 |
|------------|---------|--------|
| 读取条目 | `VecGetArrayRead()` | 如有需要，从GPU复制数据；GPU上的副本仍保持有效。 |
| 读取并修改条目 | `VecGetArray()` | 如有需要，从GPU复制数据。调用`VecRestoreArray()`后，等到GPU操作需要这些修改时，PETSc再将修改后的数据复制到GPU。 |
| 写入，不保留旧值 | `VecGetArrayWrite()` | 不从GPU复制旧数据。未显式写入的条目值未定义；不能保证其为零，也不能保证保留原值。 |

每个获取例程都必须与对应的恢复例程配对；恢复后不得再使用该指针。例如，对于先前操作已完成的CUDA向量`x`，以下代码在CPU上填充其局部条目：

```c
PetscScalar *a;
PetscInt     n;

PetscCall(VecGetLocalSize(x, &n));
PetscCall(VecGetArrayWrite(x, &a));
for (PetscInt i = 0; i < n; ++i) a[i] = (PetscScalar)(i + 1);
PetscCall(VecRestoreArrayWrite(x, &a));
```

下一个读取`x`的GPU操作会将这些值从主机内存传输到设备内存。在GPU操作之间反复采用这种模式，数据传输的开销可能超过计算开销。使用`-log_view`查看传输的次数和数据量；参见{any}`sec_profgpu`。

在应用程序的GPU内核中，使用`VecCUDAGetArray()`系列例程获取设备指针。对于支持多种后端的代码，可使用`VecGetArrayAndMemType()`获取指针及其内存类型。在设备上访问数组时，同样要注意访问模式，并调用相应的恢复例程。

## 当前上下文与根流

流是按提交顺序执行操作的队列。`PetscDevice`用于标识后端和设备；`PetscDeviceContext`则将该设备与执行流及用于提交工作的库句柄关联起来。PETSc内置的CUDA和HIP向量、矩阵实现使用PETSc的*当前上下文*；H2OPUS等外部软件包可能使用自己的流。初始情况下，当前上下文是由PETSc管理的*根上下文*。调用`PetscDeviceContextSetCurrentContext()`可为后续操作选择另一个上下文。

在第一个 GPU 示例中，`VecSet()`、`VecAXPY()` 和 `VecNorm()` 使用同一个流，因此计算范数时，更新已经完成。`VecAXPY()` 返回时，GPU 上的工作可能仍在进行。此处，`VecNorm()` 会等到标量结果可用后才返回，因此这两次调用之间无需显式同步。这与 cuBLAS 将[标量结果返回主机内存](https://docs.nvidia.com/cuda/cublas/index.html#scalar-parameters)时的行为一致。

除非另行配置，否则根上下文使用 `PETSC_STREAM_DEFAULT`。对于 CUDA，这表示使用默认流，也称为空流或流 0。按照通常的旧式行为，默认流中的工作会与其他阻塞流中的工作按序执行，但不会与非阻塞流中的工作按序执行。CUDA 还支持每线程默认流模式；参见其[流同步规则](https://docs.nvidia.com/cuda/cuda-runtime-api/stream-sync-behavior.html)。使用空流并不意味着每次调用都会让 CPU 等待。

若要让根上下文使用非阻塞流，请在运行应用程序时指定
`-root_device_context_stream_type nonblocking`。该选项可取以下值：
`-root_device_context_stream_type (default|nonblocking|default_with_barrier|nonblocking_with_barrier)`。
`WITH_BARRIER` 类型会在 PETSc 异步操作结束时请求进行流同步。

使用上述选项设置整个应用程序的流类型。若要在例程内部实现并发，可按下例创建子上下文，并将根上下文的配置留给应用程序控制。显式配置上下文时，可使用公共 API `PetscDeviceContextSetStreamType()`；随后调用
`PetscDeviceContextSetUp()`。

接受上下文参数的公共 API 要求传入具体上下文；若该 API 支持，也可以传入 `PetscDeviceContextDefault`。

`PetscDeviceContextDefault`表示当前上下文所在设备的默认流，即使当前上下文使用的是其他流也是如此。操作需要上下文时，才会解析这个占位符。若要获取一个具体句柄，使其在当前上下文改变后仍绑定到原设备，请使用
`PetscDeviceContextGetDefaultContext()`。

## 在两个流上分别执行独立更新

假设 `x1`、`y1`、`x2` 和 `y2` 是同一 GPU 上的四个独立 CUDA 向量，均在当前上下文中创建并初始化。在同一个流上，

```c
PetscCall(VecAXPY(y1, 2.0, x1));
PetscCall(VecAXPY(y2, 3.0, x2));
```

这两个更新会在同一条流上依次执行，尽管它们处理的数据彼此独立。若要让它们并行执行，可以创建两个非阻塞子上下文，并分别向其提交一个更新。下面的代码替换上面的两个调用；`norm1` 和 `norm2` 用于接收主机端的结果。使用上下文相关例程时，需包含 `<petscdevice.h>`：

```c
PetscDeviceContext  parent;
PetscDeviceContext *work;
PetscReal           norm1, norm2;

PetscCall(PetscDeviceContextGetCurrentContext(&parent));
PetscCall(PetscDeviceContextForkWithStreamType(parent, PETSC_STREAM_NONBLOCKING, 2, &work));
PetscCall(PetscDeviceContextSetCurrentContext(work[0]));
PetscCall(VecAXPY(y1, 2.0, x1));
PetscCall(PetscDeviceContextSetCurrentContext(work[1]));
PetscCall(VecAXPY(y2, 3.0, x2));
PetscCall(PetscDeviceContextSetCurrentContext(parent));
PetscCall(PetscDeviceContextJoin(parent, 2, PETSC_DEVICE_CONTEXT_JOIN_DESTROY, &work));
PetscCall(VecNorm(y1, NORM_2, &norm1));
PetscCall(VecNorm(y2, NORM_2, &norm2));
```

分叉操作会确保两个子上下文中的工作都排在 `parent` 上先前提交的工作之后，包括向量初始化。汇合操作会确保 `parent` 上后续提交的工作排在两个更新之后，并释放子上下文及其数组。释放子上下文前，我们先切回 `parent`，因为当前上下文必须保持有效。分叉和汇合会建立流之间的依赖关系，但不会要求 CPU 等待更新完成。范数计算会返回已完成的标量结果。能否实际实现重叠取决于硬件和工作负载，而且重叠不一定能提升性能。

如果上下文 `producer` 上的工作会写入供上下文 `consumer` 上的工作读取的数据，请在提交写入后、提交读取前调用
`PetscDeviceContextWaitForContext(consumer, producer)`。该调用会建立 GPU 工作之间的顺序依赖，而无需 CPU 等待。`PetscDeviceContextSynchronize(dctx)` 则会阻塞 CPU，直到该上下文上的工作完成；如果 CPU 要访问仍由该上下文使用的内存（包括尚未完成的数据传输所涉及的内存），应先调用此函数。

应用程序内核可以通过 `PetscDeviceContextGetStreamHandle()` 获取底层原生流，并按与 PETSc 操作相同的顺序向该流提交工作。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
