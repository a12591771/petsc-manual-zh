(ch_device)=

# 设备、上下文和GPU流

`Vec`和`Mat`让应用程序选择CPU或GPU实现而无需更改
其数值代码。GPU设计在{cite}`mills2021,mills2024`中描述。Faibussowitsch等人{cite}`faibussowitsch2023`讨论了流模型，并提出进一步支持异步执行。

## CPU或GPU上的相同计算

向量类型决定以下计算在哪里运行：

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

该示例默认使用CPU向量。在使用启用CUDA的PETSc构建时，用`-vec_type cuda`运行它以使用GPU。`VecSetFromOptions()`应用此选择，`VecDuplicate()`使`y`具有与`x`相同的类型。计算保持不变；`-vec_type standard`显式选择CPU实现。

使用CUDA向量时，`VecSet()`填充设备数组，`VecAXPY()`调用cuBLAS在GPU上计算$y \leftarrow y + 2x$，而`VecNorm()`在该处计算局部范数。只有标量结果返回CPU；向量元素保留在GPU上。对于多个MPI进程，PETSc还会合并局部结果以获得全局范数。

## 主机内存和设备内存

一个`VECCUDA`向量可以同时具有可供CPU访问的主机数组和可供GPU内核访问的设备数组。PETSc跟踪哪个副本具有最新值，并在某个操作需要在另一侧使用数据时传输数据。在一侧写入会使另一副本过期。在上面的示例中使用`-vec_type cuda`时，初始化和计算都使用设备数组，因此不需要访问主机数组。

使用与应用程序将要执行的操作相匹配的数组访问例程：

| CPU访问 | 例程 | 效果 |
|------------|---------|--------|
| 读取条目 | `VecGetArrayRead()` | 如有需要，从GPU复制值；保持它们在GPU上的有效性。 |
| 读取并修改条目 | `VecGetArray()` | 如有需要，从GPU复制值；在`VecRestoreArray()`之后，当GPU操作需要这些更改时，PETSc会将更改复制到GPU。 |
| 不保留旧值地写入 | `VecGetArrayWrite()` | 跳过从GPU复制旧值。未显式写入的条目具有未指定值；不能保证它们为零或保留其先前值。 |

将每个获取器与其对应的恢复例程配对，并且在恢复后不要使用该指针。例如，给定一个先前工作已完成的CUDA向量`x`，以下代码在CPU上填充其局部条目：

```c
PetscScalar *a;
PetscInt     n;

PetscCall(VecGetLocalSize(x, &n));
PetscCall(VecGetArrayWrite(x, &a));
for (PetscInt i = 0; i < n; ++i) a[i] = (PetscScalar)(i + 1);
PetscCall(VecRestoreArrayWrite(x, &a));
```

下一个读取`x`的GPU操作会将这些值从主机内存传输到设备内存。在GPU操作之间重复此模式可能使传输主导计算。使用`-log_view`检查其计数和大小；参见{any}`sec_profgpu`。

对于应用程序GPU内核，使用`VecCUDAGetArray()`系列获取设备指针。`VecGetArrayAndMemType()`为支持多种后端的代码提供指针及其内存类型。访问模式和匹配的恢复例程在设备上也很重要。

## 当前上下文和根流

流是按提交顺序执行的操作队列。
`PetscDevice`标识后端和设备。`PetscDeviceContext`将
该设备与执行流以及用于提交工作的库句柄关联起来。PETSc内置的CUDA和HIP向量与矩阵实现使用PETSc的
*当前上下文*；H2OPUS等外部包可能使用它们自己的流。
最初，这是由PETSc拥有的*根上下文*。
`PetscDeviceContextSetCurrentContext()`为后续
操作选择另一个上下文。

在第一个GPU示例中，`VecSet()`、`VecAXPY()`和`VecNorm()`使用同一个流，因此范数能看到已完成的更新。`VecAXPY()`可以在GPU仍在工作时返回。在这里，`VecNorm()`在返回前等待其标量结果，因此两次调用之间不需要显式同步。这遵循cuBLAS针对[返回主机内存的标量结果](https://docs.nvidia.com/cuda/cublas/index.html#scalar-parameters)的行为。

除非另行配置，否则根使用`PETSC_STREAM_DEFAULT`。对于CUDA，这会使用默认流，也称为空流或流0。其通常的旧有行为会与其他阻塞流中的工作建立顺序，但不会与非阻塞流中的工作建立顺序。CUDA还支持每线程默认流模式；参见其[流同步规则](https://docs.nvidia.com/cuda/cuda-runtime-api/stream-sync-behavior.html)。空流并不意味着每次调用都会在CPU上等待。

要使用非阻塞根流，请用
`-root_device_context_stream_type nonblocking`运行应用程序。可选项有
`-root_device_context_stream_type (default|nonblocking|default_with_barrier|nonblocking_with_barrier)`.
`WITH_BARRIER`类型请求在PETSc异步操作结束时进行流同步。

使用上述选项进行应用程序范围的设置。对于例程内的并发，如下所示创建子上下文，将根配置留给应用程序控制。公共`PetscDeviceContextSetStreamType()` API在显式配置上下文时可用；之后调用
`PetscDeviceContextSetUp()`。

接受上下文参数的公共API需要具体上下文，或在支持的情况下需要`PetscDeviceContextDefault`。

`PetscDeviceContextDefault`选择当前上下文的
设备上的默认流，即使当前上下文使用另一个流。此占位符在操作需要上下文时解析。使用
`PetscDeviceContextGetDefaultContext()` 以获得一个具体句柄，该句柄保持
绑定到该设备，即使当前上下文随后发生变化。

## 两个流上的独立更新

假设 `x1`、`y1`、`x2` 和 `y2` 是同一 GPU 上独立的 CUDA 向量，在当前上下文中创建并初始化。在一个流上，

```c
PetscCall(VecAXPY(y1, 2.0, x1));
PetscCall(VecAXPY(y2, 3.0, x2));
```

这两个更新按顺序执行，即使它们的数据是独立的。为了允许重叠，创建两个非阻塞子上下文，并向每个子上下文提交一个更新。以下内容替换上面的两个调用；`norm1` 和 `norm2` 是主机结果。包含 `<petscdevice.h>` 以用于上下文例程：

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

fork 将两个子上下文排序在 `parent` 上的先前工作之后，包括向量初始化。join 将 `parent` 上的后续工作排序在两个更新之后，并释放子上下文及其数组。我们在释放子上下文之前返回到 `parent`，因为当前上下文必须保持存活。fork 和 join 建立流依赖关系；它们不要求 CPU 等待更新。范数返回已完成的标量结果。实际重叠取决于硬件和工作负载；它不一定能提高性能。

如果名为 `producer` 的上下文上的工作写入的值将被另一个上下文 `consumer` 上的工作读取，则调用
`PetscDeviceContextWaitForContext(consumer, producer)` 在提交
写入之后且在提交读取之前。这会排序 GPU 工作而不要求 CPU 等待。`PetscDeviceContextSynchronize(dctx)` 在 CPU 上等待；在对该上下文仍在使用（包括未完成的数据传输）的内存进行 CPU 访问之前使用它。

应用程序内核可以使用 `PetscDeviceContextGetStreamHandle()` 获取原生流，并按照与 PETSc 操作相同的顺序提交工作。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
