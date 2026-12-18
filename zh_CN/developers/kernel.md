# PETSc 内核

PETSc 为编写可扩展的、基于组件的库提供了多种基本服务；这些服务称为 PETSc 内核 {cite}`bgms98`。内核的源代码位于 `src/sys`。它提供以下方面的系统化支持

- 管理 PETSc 类型，
- 错误处理，
- 内存管理，
- 性能分析，
- 对象管理，
- Fortran 接口（参见 {cite}`balaybrownknepleymcinnessmith2015`）
- 用于为 PETSc 中使用的算法和软件生成适当引用的机制（参见 {cite}`knepley2013accurately`）
- 文件 I/O，
- 一个选项数据库，以及
- 用于查看、绘制和显示数据及求解器对象的对象和代码。

以下各节将分别讨论这些内容。

## PETSc 类型

为了获得最大灵活性，PETSc 源代码中不使用 `int`、`double` 等基本数据类型。相反，它包含

- `PetscScalar`,
- `PetscInt`,
- `PetscMPIInt`,
- `PetscBLASInt`,
- `PetscBool`，并且
- `PetscBT` - bit storage of logical true and false.

`PetscInt` 可通过 `configure` 设置为 `int`（32 位，默认值）或 `long long`（64 位，配合 `configure –with-64-bit-indices`），以便能够索引非常大的数组。`PetscMPIInt` 用于表示作为计数和大小传递给 MPI 的整数。这些始终是 `int`，因为 MPI 标准使用的就是这种类型。类似地，`PetscBLASInt` 用于传递给 BLAS 和 LAPACK 例程的计数等。这些几乎总是 `int`，除非使用的是特殊的“64 位整数”BLAS/LAPACK（例如，Intel 的 MKL 和 OpenBLAS 提供这种支持）。

此外，还有一些特殊类型：

- `PetscClassId`
- `PetscErrorCode`
- `PetscLogEvent`

这些目前始终是 `int`，但使用它们可以使代码更清晰。

## 错误处理的实现

PETSc 在运行代码中检测到问题时，采用“调用错误处理程序；然后（根据结果）返回错误代码”的模式。错误处理的公共包含文件是 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscerror.h.html">include/petscerror.h</a>，PETSc 错误处理的源代码位于 `src/sys/error/`。

### 简化接口

基于宏的简化接口由以下两个调用组成：

- `SETERRQ(comm,error code,Error message);`
- `PetscCall(ierr);`

宏 `SETERRQ()` 的定义如下

```{literalinclude} /../include/petscerror.h
:end-at: '#define SETERRQ'
:language: c
:start-at: '#define SETERRQ'
```

它使用当前函数名和位置（行号和文件），以及错误码和错误消息来调用错误处理程序。通常 `comm` 是 `PETSC_COMM_SELF`；只有当完全确定通信器中的所有进程都会产生相同错误时，它才可以是另一个通信器。此功能用于防止同一错误消息被多个进程打印。

宏 `PetscCall()` 定义为

```{literalinclude} /../include/petscerror.h
:end-at: '#define PetscCall'
:language: c
:start-at: '#define PetscCall'
```

传递给 `SETERRQ()` 的消息被视为 `printf()` 风格的格式字符串，字符串之后传递的所有附加参数都作为其参数。例如：

```
SETERRQ(comm,PETSC_ERR_NOT_CONVERGED,"Iteration overflow: its %" PetscInt_FMT " norm %g",its,(double)norm);
```

### 错误处理程序

错误处理函数 `PetscError()` 会以该代码调用“当前”错误处理程序

```{literalinclude} /../src/sys/error/err.c
:start-at: PetscErrorCode PetscError(
:end-at: return ierr;
:append: '}'
:language: c
```

可以使用命令 `PetscPushErrorHandler()` 设置新的错误处理程序，该命令维护一个错误处理程序链表。最近的错误处理程序通过 `PetscPopErrorHandler()` 移除。

PETSc 提供了几个默认错误处理程序：

- `PetscTraceBackErrorHandler()`，默认值；
- `PetscAbortErrorHandler()`，以 `-onerrorabort` 调用，在调试器中运行时很有用；
- `PetscReturnErrorHandler()`，它会沿调用栈向上返回而不打印错误消息；
- `PetscEmacsClientErrorHandler()`;
- `PetscMPIAbortErrorHandler()`，它在打印错误消息后调用 `MPIAbort()`；以及
- `PetscAttachDebuggerErrorHandler()`，以 `-onerrorattachdebugger` 调用。

### 错误码

PETSc 错误处理程序接收一个错误码。通用错误码定义在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petscsystypes.h.html">include/petscsystypes.h</a> 中。同一个错误码会在库中多次使用。例如，每当请求的内存分配不可用时，就会使用错误码 `PETSC_ERR_MEM`。

### 详细错误消息

在现代并行、面向组件的应用程序代码中，简单地将错误消息打印到终端并不总是合理（而且很可能根本没有“终端”，例如 Microsoft Windows 或 Apple iPad 应用程序）。PETSc 提供了可替换的函数指针

```
(*PetscErrorPrintf)("Format",...);
```

默认情况下，它会打印到 `stderr`。因此，不应使用 `printf()` 或 `fprintf()`打印错误消息，而应使用 `(*PetscErrorPrintf)()`。可以通过命令行选项 `-error_output_stdout` 将错误消息定向到 `stdout`。

### C++ 异常

在 PETSc 代码中，当调用不返回错误码、但可能抛出 C++ 异常的 C++ 函数时，可以使用 `CHKERRCXX(func)`，它会捕获 *func* 中的异常，然后调用 `SETERRQ()`。宏 `CHKERRCXX(func)` 的定义如下

```{literalinclude} /../include/petscerror.h
:end-at: '#define CHKERRCXX'
:language: c
:start-at: '#define CHKERRCXX'
```

## 内存管理

PETSc 为系统 `malloc(), calloc()` 和 `free()` 例程提供了简单的包装函数。它们的公共接口提供在 `petscsys.h` 中，而实现代码位于 `src/sys/memory` 中。最基本的接口是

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

这些接口允许为 `malloc(), calloc()` 和 `free()` 使用任意数量的性能分析和错误检查包装。`PetscMallocA()` 和 `PetscFreeA()` 都会调用函数指针值 `(*PetscTrMalloc)` 和 `(*PetscTrFree)`。`PetscMallocSet()` 用于设置这些函数指针。这些函数保证能够正确处理零字节内存请求。释放内存位置还会将指针值设置为零，防止后续代码意外使用已释放的内存。所有 PETSc 内存分配调用都至少按双精度边界进行内存对齐；由 configure 生成的宏 `PETSCMEMALIGN` 以字节为单位指出所有分配的对齐方式。这可以在配置时通过选项 `-with-memalign=<4,8,16,32,64>` 控制。

`PetscMallocA()` 支持一次请求最多 7 个可能具有不同类型的独立内存位置。这有两个目的：减少系统 `malloc()` 调用次数，从而可能提高性能；并在代码中明确指出应一起释放的相关内存分配。

以下宏是在 PETSc 源代码中获取和释放内存的首选方式。它们会自动管理使用适当位置信息调用 `PetscMallocA()` 和 `PetscFreeA()`。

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

类似的例程 `PetscCalloc1()` 至 `PetscCalloc7()` 提供初始化为零的内存。这些宏请求的大小以所需数据项的数量计，而不是以字节计。这减少了代码中的错误数量，因为编译器根据对象类型确定其大小，而不要求用户通过 `sizeof()` 提供正确的值。

例程 `PetscTrMallocDefault()` 和 `PetscTrFreeDefault()`（由 `PetscMallocSetDebug()` 安装）提供内存分配的简单日志记录和错误检查版本。调试构建默认启用这些例程。

## 性能分析的实现

本节详细介绍 PETSc 内核中事件日志记录和性能分析的实现。PETSc 中用于性能分析的接口包含在文件 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsclog.h.html">include/petsclog.h</a> 中。性能分析日志记录的源代码位于 `src/sys/logging/` 中。

### 对象创建与销毁的性能分析

对象的创建通过命令 `PetscLogObjectCreate()` 进行性能分析

```
PetscLogObjectCreate(PetscObject h);
```

该命令记录任何 PETSc 对象的创建。在对象销毁之前，应使用 `PetscLogObjectDestroy()` 对其进行记录。

```
PetscLogObjectDestroy(PetscObject h);
```

这些例程由 `PetscHeaderCreate()` 和 `PetscHeaderDestroy()` 自动调用，而后者用于创建所有继承自基本对象的对象。因此，这些日志记录例程永远不需要直接调用。

记录对象状态的信息也很有用，可以使用以下命令完成

```
PetscLogObjectState(PetscObject h,const char *format,...);
```

例如，对于稀疏矩阵，我们通常记录矩阵的维度和非零元数量。

### 性能分析事件

事件通过使用 `PetscLogEventBegin()` 和 `PetscLogEventEnd()` 这一对例程进行记录。

这种日志记录通常在操作的抽象接口文件中完成，例如 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/mat/interface/matrix.c.html">src/mat/interface/matrix.c</a>

### 控制性能分析

控制 PETSc 中可用的默认性能分析的例程包括以下内容

- `PetscLogDefaultBegin();`
- `PetscLogDump(const char *filename);`
- `PetscLogView(PetscViewer);`

这些例程通常由 `PetscInitialize()` 和 `PetscFinalize()` 例程调用，前提是给出了选项 `-log_view`。

## 参考文献

```{bibliography} /petsc.bib
:filter: docname in docnames
```

