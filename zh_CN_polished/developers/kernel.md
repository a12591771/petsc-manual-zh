# PETSc 内核

PETSc 为编写可扩展的组件化库提供了多种基本服务，这些服务统称为 PETSc 内核 {cite}`bgms98`。内核源代码位于 `src/sys`，系统化地提供以下支持：

- PETSc 类型管理；
- 错误处理；
- 内存管理；
- 性能分析；
- 对象管理；
- Fortran 接口（参见 {cite}`balaybrownknepleymcinnessmith2015`）；
- 为 PETSc 中使用的算法和软件生成适当引用的机制（参见 {cite}`knepley2013accurately`）；
- 文件 I/O；
- 选项数据库；
- 用于查看、绘制和显示数据及求解器对象的对象与代码。

以下各节将分别讨论这些内容。

## PETSc 类型

为获得最大的灵活性，PETSc 源代码不直接使用 `int`、`double` 等基本数据类型，而是使用以下类型：

- `PetscScalar`,
- `PetscInt`,
- `PetscMPIInt`,
- `PetscBLASInt`,
- `PetscBool`，以及
- `PetscBT` - 用于存储逻辑真值和假值的位集合。

`PetscInt` 可通过 `configure` 设置为 `int`（32 位，默认值）或 `long long`（64 位，配合 `configure –with-64-bit-indices`），以便能够索引非常大的数组。`PetscMPIInt` 用于表示作为计数和大小传递给 MPI 的整数。这些始终是 `int`，因为 MPI 标准使用的就是这种类型。类似地，`PetscBLASInt` 用于传递给 BLAS 和 LAPACK 例程的计数等。这些几乎总是 `int`，除非使用的是特殊的“64 位整数”BLAS/LAPACK（例如，Intel 的 MKL 和 OpenBLAS 提供这种支持）。

此外，还有一些特殊类型：

- `PetscClassId`
- `PetscErrorCode`
- `PetscLogEvent`

这些目前始终是 `int`，但使用它们可以使代码更清晰。

## 错误处理的实现

PETSc 在运行过程中检测到问题时，会调用错误处理程序，并根据处理结果返回错误代码。错误处理的公共头文件是 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscerror.h.html">include/petscerror.h</a>，相关源代码位于 `src/sys/error/`。

### 简化接口

基于宏的简化接口包含以下两个调用：

- `SETERRQ(comm,error code,Error message);`
- `PetscCall(ierr);`

宏 `SETERRQ()` 定义如下：

```{literalinclude} /../include/petscerror.h
:end-at: '#define SETERRQ'
:language: c
:start-at: '#define SETERRQ'
```

该宏调用错误处理程序，并传入当前函数名、代码位置（文件名和行号）、错误码及错误消息。通常，`comm` 应为 `PETSC_COMM_SELF`。只有在确定通信器中的所有进程都会产生相同错误时，才应使用其他通信器。这样可以避免多个进程重复打印同一条错误消息。

宏 `PetscCall()` 定义如下：

```{literalinclude} /../include/petscerror.h
:end-at: '#define PetscCall'
:language: c
:start-at: '#define PetscCall'
```

传给 `SETERRQ()` 的消息按 `printf()` 格式字符串处理；字符串后面的所有参数都会作为格式参数传入。例如：

```
SETERRQ(comm,PETSC_ERR_NOT_CONVERGED,"Iteration overflow: its %" PetscInt_FMT " norm %g",its,(double)norm);
```

### 错误处理程序

错误处理函数 `PetscError()` 会将错误码传给当前错误处理程序：

```{literalinclude} /../src/sys/error/err.c
:start-at: PetscErrorCode PetscError(
:end-at: return ierr;
:append: '}'
:language: c
```

可以通过 `PetscPushErrorHandler()` 设置新的错误处理程序。该函数维护一个错误处理程序链表；调用 `PetscPopErrorHandler()` 会移除最近加入的处理程序。

PETSc 提供了几个默认的错误处理程序：

- `PetscTraceBackErrorHandler()`，默认错误处理程序；
- `PetscAbortErrorHandler()`，通过 `-onerrorabort` 选项启用，在调试器中运行时很有用；
- `PetscReturnErrorHandler()`，沿调用栈返回，但不打印错误消息；
- `PetscEmacsClientErrorHandler()`；
- `PetscMPIAbortErrorHandler()`，打印错误消息后调用 `MPIAbort()`；以及
- `PetscAttachDebuggerErrorHandler()`，通过 `-onerrorattachdebugger` 选项启用。

### 错误码

PETSc 错误处理程序接收一个错误码。通用错误码定义在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscsystypes.h.html">include/petscsystypes.h</a> 中。库中的许多位置会使用相同的错误码。例如，请求的内存分配失败时，会使用 `PETSC_ERR_MEM`。

### 详细错误消息

在现代的并行组件化应用程序中，将错误消息直接打印到终端并不总是合适的；而且应用程序可能根本没有“终端”，例如运行在 Microsoft Windows 或 Apple iPad 上的应用程序。PETSc 提供了一个可替换的函数指针：

```
(*PetscErrorPrintf)("Format",...);
```

默认情况下，该函数指针会将消息打印到 `stderr`。因此，打印错误消息时不应使用 `printf()` 或 `fprintf()`，而应使用 `(*PetscErrorPrintf)()`。可以通过命令行选项 `-error_output_stdout` 将错误消息输出到 `stdout`。

### C++ 异常

在 PETSc 代码中，调用不返回错误码、但可能抛出 C++ 异常的 C++ 函数时，可以使用 `CHKERRCXX(func)`。该宏会捕获 *func* 中的异常，并调用 `SETERRQ()`。宏 `CHKERRCXX(func)` 的定义如下：

```{literalinclude} /../include/petscerror.h
:end-at: '#define CHKERRCXX'
:language: c
:start-at: '#define CHKERRCXX'
```

## 内存管理

PETSc 为系统的 `malloc()`、`calloc()` 和 `free()` 函数提供了简单的包装接口。这些接口的公共声明位于 `petscsys.h`，实现代码位于 `src/sys/memory`。最基本的接口如下：

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscMalloc'
:language: c
:start-at: '#define PetscMalloc'
```

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscFree'
:language: c
:start-at: '#define PetscFree'
```

```{literalinclude} /../src/sys/memory/mal.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS)
:language: c
:start-at: PetscErrorCode PetscMallocA(
```

```{literalinclude} /../src/sys/memory/mal.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS)
:language: c
:start-at: PetscErrorCode PetscFreeA(
```

这些接口允许在 `malloc(), calloc()` 和 `free()` 外层使用任意数量的性能分析和错误检查包装。`PetscMallocA()` 和 `PetscFreeA()` 分别通过函数指针 `(*PetscTrMalloc)` 和 `(*PetscTrFree)` 执行内存分配和释放；可使用 `PetscMallocSet()` 设置这两个函数指针。它们保证能够正确处理零字节内存请求。释放内存时，也会将相应指针置零，避免后续代码误用已释放的内存。PETSc 的所有内存分配至少按双精度边界对齐。由 configure 生成的宏 `PETSCMEMALIGN` 以字节为单位指明所有分配的对齐量；可在配置时通过选项 `-with-memalign=<4,8,16,32,64>` 控制该值。

`PetscMallocA()` 一次最多可请求 7 块独立内存，各块的类型可以不同。这样做有两个好处：减少系统 `malloc()` 的调用次数，从而可能提高性能；并使代码中需要一起释放的相关内存分配更加清晰。

在 PETSc 源代码中，获取和释放内存时优先使用以下宏。它们会自动调用 `PetscMallocA()` 和 `PetscFreeA()`，并传入相应的调用位置信息。

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscMalloc1'
:language: c
:start-at: '#define PetscMalloc1'
```

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscMalloc2'
:language: c
:start-at: '#define PetscMalloc2'
```

...

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscMalloc7'
:language: c
:start-at: '#define PetscMalloc7'
```

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscFree'
:language: c
:start-at: '#define PetscFree'
```

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscFree2'
:language: c
:start-at: '#define PetscFree2'
```

...

```{literalinclude} /../include/petscmem.h
:end-at: '#define PetscFree7'
:language: c
:start-at: '#define PetscFree7'
```

类似地，`PetscCalloc1()` 至 `PetscCalloc7()` 会分配并清零内存。这些宏的大小参数表示所需数据项的数量，而非字节数。这样可以减少代码中的错误：数据项的大小由编译器根据对象类型确定，无需用户通过 `sizeof()` 提供。

`PetscMallocSetDebug()` 安装的 `PetscTrMallocDefault()` 和 `PetscTrFreeDefault()` 提供带有简单日志记录和错误检查的内存分配与释放实现。调试构建默认启用这两个例程。

## 性能分析的实现

本节介绍 PETSc 内核中事件日志记录和性能分析的实现细节。PETSc 的性能分析接口定义在文件 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsclog.h.html">include/petsclog.h</a> 中；相关源代码位于 `src/sys/logging/`。

### 对象创建与销毁的性能分析

对象创建时，通过调用 `PetscLogObjectCreate()` 记录相关信息：

```
PetscLogObjectCreate(PetscObject h);
```

该例程记录任何 PETSc 对象的创建。对象销毁前，应调用 `PetscLogObjectDestroy()` 记录其销毁。

```
PetscLogObjectDestroy(PetscObject h);
```

这两个例程由 `PetscHeaderCreate()` 和 `PetscHeaderDestroy()` 自动调用；这两个函数用于创建所有继承自基本对象的对象。因此，无需直接调用这些日志记录例程。

记录对象状态也很有用，例如可以使用以下命令：

```
PetscLogObjectState(PetscObject h,const char *format,...);
```

例如，对于稀疏矩阵，我们通常记录其维度和非零元数量。

### 性能分析事件

事件通过成对调用 `PetscLogEventBegin()` 和 `PetscLogEventEnd()` 进行记录。

这类日志记录通常在相应操作的抽象接口文件中完成，例如 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/mat/interface/matrix.c.html">src/mat/interface/matrix.c</a>。

### 控制性能分析

PETSc 中用于控制默认性能分析功能的例程包括：

- `PetscLogDefaultBegin();`
- `PetscLogDump(const char *filename);`
- `PetscLogView(PetscViewer);`

指定 `-log_view` 选项时，通常由 `PetscInitialize()` 和 `PetscFinalize()` 调用这些例程。

## 参考文献

```{bibliography} /petsc.bib
:filter: docname in docnames
```

