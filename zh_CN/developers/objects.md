# 基本对象设计与实现

PETSc 采用强数据封装进行设计。因此，任何数据集合（例如稀疏矩阵）的存储方式对应用程序代码完全私有。应用程序代码只能通过定义良好的接口操作数据，因为它*不*“知道”数据在内部如何存储。

## 介绍

PETSc 围绕若干类设计，包括 `Vec`（向量）和 `Mat`（矩阵，包括稠密和稀疏）。每个类通过一个 C `struct` 实现，该结构包含数据和对数据进行操作的函数指针（很像 C++ 类中的虚函数）。每个类由三部分组成：

所有PETSc类共享的（小）公共部分（例如，`KSP`和`PC`都有相同的头部）。

该类的所有 PETSc 实现共享的另一个公共部分
（例如，`KSPGMRES` 和 `KSPCG` 都具有这个公共子头）。

仅供在 PETSc 中编写的某一特定实现使用的私有部分。

例如，所有矩阵（`Mat`）类共享一个函数表，其中包含可对矩阵执行的操作；所有 PETSc 矩阵实现共享一些额外的数据字段，包括矩阵并行布局，而 PETSc 中的某一特定矩阵实现（比如压缩稀疏行）则有自己的数据字段，用于存储实际的矩阵值和稀疏模式。这将在后续章节中更详细地解释。新的类实现*必须*使用 PETSc 公共部分。

我们将用 `<class>_<implementation>` 表示用于具有 `<class>` 接口的对象的某一特定实现的实际源代码和数据结构。

## 源代码的组织

每个类都具有以下组织结构。

它自己的、对应用程序公开的包含文件 `include/petsc<class>.h`。

它自己的目录，`src/<class>` 或 `src/<package>/<class>`。

在文件 `include/petsc/private/<class>impl.h` 中定义的数据结构。该数据结构由该类的所有不同 PETSc 实现共享。例如，对于矩阵，它由稠密、稀疏、并行和串行格式共享。

定义该类可由应用程序调用的函数的抽象接口。这些函数定义在目录 `src/<class>/interface` 中。通过实现对象操作的抽象接口的代码，正是以这种方式支持多态。这些例程本质上会对参数进行一些错误检查并记录性能分析信息，然后调用适合该对象特定实现的函数。抽象函数的名称为 `<class>Operation`，例如 `MatMult()` 或 `PCCreate()`，而特定实现的名称为 `<class>Operation_<implementation>`，例如 `MatMult_SeqAIJ()` 或 `PCCreate_ILU()`。这些命名约定用于简化代码维护（另见 {ref}`style`）。

该类的一个或多个实际实现（例如，使用 AIJ 存储格式实现的稀疏单处理器矩阵和并行矩阵）。它们各自位于 `src/<class>/impls` 的一个子目录中。除极少数情况外，不应从该目录之外引用此处定义的数据结构。

每种类型的 PETSc 对象（例如向量）都由 `typedef struct _p_<petscobjectname> *<petscobjectname>;` 在其各自的公共包含文件中定义（例如 `typedef struct _p_Vec *Vec;`）。这种组织方式使编译器能够对所有子例程调用进行类型检查，同时将 `_p_<petscobjectname>` 的实现细节完全从应用程序代码中移除。这一能力极为重要，因为它允许更改库的内部实现，而无需修改或重新编译应用程序代码。

## 通用对象头

所有 PETSc 对象（派生自基类 `PetscObject`）都具有以下通用头结构，这些结构定义在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/petscimpl.h.html">include/petsc/private/petscimpl.h</a> 中。

```{literalinclude} /../include/petsc/private/petscimpl.h
:end-at: } PetscOps;
:language: c
:start-at: typedef struct {
```

```{literalinclude} /../include/petsc/private/petscimpl.h
:end-at: ObjectOps      ops[1]
:language: c
:start-at: '#define PETSCHEADER(ObjectOps)'
```

这里的 `ObjectOps` 是一个函数表（类似于上面的 `PetscOps`），其中包含该类特有操作的函数指针。例如，位于 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/vecimpl.h.html">include/petsc/private/vecimpl.h</a> 中的 PETSc 向量类对象操作包括以下内容。

```{literalinclude} /../include/petsc/private/vecimpl.h
:end-at: PetscErrorCode (*maxpy)
:language: c
:start-at: typedef struct _VecOps *VecOps;
```

```{literalinclude} /../include/petsc/private/vecimpl.h
:end-at: };
:language: c
:start-at: struct _p_Vec {
```

每个 PETSc 对象都包含一个 `PetscClassId`，用于错误检查。每个类都有一个唯一的 `classid`；这些值用于区分不同的类。创建新类时，需要调用

```
PetscErrorCode PetscClassIdRegister(const char[], PetscClassId *);
```

例如，

```
PetscClassIdRegister("index set",&IS_CLASSID);
```

例如，可以用 `PetscValidHeaderSpecific` 验证对象是否为特定类的有效对象，

```
PetscValidHeaderSpecific(x,VEC_CLASSID,1);
```

该宏的第三个参数表示对象在函数调用序列中作为第几个参数传入的位置。这样做是为了生成更完整的错误消息。

要检查任意类型的对象，请使用

```
PetscValidHeader(x,1);
```

`obj->ops` 函数提供对象类标准方法的实现。该类的每种类型都可能在数组中具有不同的函数指针。子类型有时会替换父类的某些函数指针，因此它们扮演着 C++ 中虚方法的角色。

PETSc 代码在调用这些函数指针时应通过

```
PetscUseTypeMethod(obj,method,other arguments);
PetscTryTypeMethod(obj,method,other arguments);
```

例如，

```
PetscErrorCode XXXOp(XXX x,YYY y)
{
  PetscFunctionBegin;
  PetscUseTypeMethod(x,op,y);
  PetscFunctionReturn(PETSC_SUCCESS);
}
```

如果方法尚未设置，`Try` 变体会跳过该函数调用，而 `Use` 版本在这种情况下会生成错误。

另请参见 `PetscUseMethod()` 和 `PetscTryMethod()`。

## 通用对象函数

有几个例程用于操作存储在通用对象头中的数据。应用程序代码应调用这些例程，而不是直接访问该头结构。

`PetscObjectGetComm()` 返回存储在对象中的通信器。

`PetscObjectView()` 通过通用的 `view` 操作进行分派，以显示或存储对象的信息。如果 `PetscViewer` 为 `NULL`，PETSc 对 `stdout` 使用 ASCII 查看器。

`PetscObjectDestroy()` 通过通用的 `destroy` 操作进行分派。特定于类的实现负责管理引用计数，并在对象的引用计数变为零时释放该对象。

`PetscObjectCompose()` 将另一个 PETSc 对象与对象的组合对象列表中的某个名称关联。它会替换具有相同名称的现有关联，并在提供的对象为 `NULL` 时移除该关联。`PetscObjectQuery()` 从该列表中检索对象而不增加其引用计数，并在名称不存在时返回 `NULL`。

`PetscObjectComposeFunction()` 将函数指针与对象的组合函数列表中的某个名称关联。它会替换现有的关联，并在函数指针为 `NULL` 时移除该关联。`PetscObjectQueryFunction()` 从该列表中检索函数指针。

由于对象组合功能允许将一个 PETSc 对象与另一个 PETSc 对象组合，PETSc 提供了便捷对象 `PetscContainer`（由例程 `PetscContainerCreate(MPI_Comm,PetscContainer*)` 创建），用于将任意类型的数据包装成一个 PETSc 对象，然后再与另一个 PETSc 对象组合。也可以使用 `PetscObjectContainerCompose()` 和 `PetscObjectContainerQuery()` 将任意指针与一个 PETSc 对象组合。

## 对象函数实现

本节讨论 PETSc 如何为其对象实现 `compose()`、`query()`、`composefunction()` 和 `queryfunction()` 函数。其他兼容 PETSc 的类实现可以自由地以任何方式管理这些函数；但除非有特定理由，否则应使用 PETSc 的默认实现，这样库开发者就无需“重复造轮子”。

### 组合与查询对象

PETSc 在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/petscimpl.h.html">include/petsc/private/petscimpl.h</a> 中定义了组合对象列表

```{literalinclude} /../include/petsc/private/petscimpl.h
:end-at: };
:language: c
:start-at: struct _n_PetscObjectList {
```

由此可以构造组合对象的链表。用于操作这些基本对象的例程如下

```
PetscErrorCode PetscObjectListAdd(PetscObjectList *fl, const char name[], PetscObject obj);
PetscErrorCode PetscObjectListDestroy(PetscObjectList *ifl);
PetscErrorCode PetscObjectListFind(PetscObjectList fl, const char name[], PetscObject *obj);
PetscErrorCode PetscObjectListDuplicate(PetscObjectList fl, PetscObjectList *nl);
```

函数 `PetscObjectListAdd()` 将在参数 `fl` 指向 NULL 时创建初始的 PetscObjectList。

`PetscObjectCompose()` 和 `PetscObjectQuery()` 函数如下
（定义在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/objects/inherit.c.html">src/sys/objects/inherit.c</a> 中

```{literalinclude} /../src/sys/objects/inherit.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode PetscObjectCompose(
```

```{literalinclude} /../src/sys/objects/inherit.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode PetscObjectQuery(
```

### 组合与查询函数

PETSc 允许通过指定名称和函数指针来组合函数。每个 PETSc 对象都包含一个 `PetscFunctionList` 对象。`PetscObjectComposeFunction()` 和 `PetscObjectQueryFunction()` 如下所示。

```{literalinclude} /../src/sys/objects/inherit.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode PetscObjectComposeFunction_Private(
```

```{literalinclude} /../src/sys/objects/inherit.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PETSC_EXTERN PetscErrorCode PetscObjectQueryFunction_Private(
```

除了使用 `PetscFunctionList` 机制将函数组合到 PETSc 对象中之外，它还用于允许注册新的类实现；例如，新的预条件器。

调用组合函数的 PETSc 代码应通过以下方式完成

```
PetscUseMethod(obj,"method",(Argument types),(argument variables));
PetscTryMethod(obj,"method",(Argument types),(argument variables));
```

例如，

```{literalinclude} /../src/ksp/ksp/impls/gmres/gmres.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode KSPGMRESSetRestart(
```

`Try` 变体在方法尚未与该对象组合时跳过函数调用，而 `Use` 版本在这种情况下会生成错误。另请参见 `PetscUseTypeMethod()` 和 `PetscTryTypeMethod()`。

### 由结构体定义的其他对象

由 `struct`s 定义的其他对象不以 `PETSCHEADER` 开头，也不具有相关功能。这些对象在内部使用格式 `_n_<objectname>` 命名，而不是 `_p_<petscobjectname>`；例如，`_n_PetscFunctionList` 与 `_p_Vec`。

## PETSc 包

PETSc 源代码划分为以下库级包：`Sys`、`Vec`、`Mat`、`DM`、`KSP`、`SNES`、`TS`、`Tao`。其中每个包在 PETSc 树的 `src` 目录下都有一个目录，并且可选地可以编译为独立的库。每个包定义一个或多个类；例如，`KSP` 包定义了 `KSP` 和 `PC` 类，以及若干工具类。此外，每个库级包可能包含若干类级包，这些类级包与该库级包中的各个类相关联。一般而言，PETSc 中大多数“重要”类都有自己的类级包。每个包提供一个注册函数 `XXXInitializePackage()`，例如 `KSPInitializePackage()`，用于注册该包的所有类和事件。每个包还注册一个终结例程 `XXXFinalizePackage()`，它使用 `PetscRegisterFinalize()` 释放注册该包所用的所有资源。每个包的注册会在该包中的某个类首次被使用时“按需”执行。这通过类似以下代码的方式处理

```{literalinclude} /../src/vec/vec/interface/veccreate.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode VecCreate(MPI_Comm comm, Vec *vec)
```

