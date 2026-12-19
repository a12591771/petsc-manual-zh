# 基本对象设计与实现

PETSc 采用严格的数据封装设计。因此，任何数据集合（例如稀疏矩阵）的具体存储方式都不会向应用程序代码公开。应用程序只能通过定义良好的接口操作这些数据，因为它*并不*“知道”数据在内部是如何存储的。

## 引言

PETSc 围绕若干类构建，包括 `Vec`（向量）和 `Mat`（矩阵，分为稠密和稀疏两类）。每个类都通过 C `struct` 实现，其中包含数据以及用于操作这些数据的函数指针（类似于 C++ 类中的虚函数）。每个类由三部分组成：

所有 PETSc 类共有的一个（较小的）部分（例如，`KSP` 和 `PC` 具有相同的公共头部）。

该类的所有 PETSc 实现共有的另一部分（例如，`KSPGMRES` 和 `KSPCG` 具有相同的公共子头部）。

仅供 PETSc 中某个特定实现使用的私有部分。

例如，所有矩阵（`Mat`）类都共享一个函数表，其中列出了可对矩阵执行的操作；所有 PETSc 矩阵实现还共享一些额外的数据字段，包括矩阵的并行布局。PETSc 中的某个特定矩阵实现（例如压缩稀疏行格式）则有自己的数据字段，用于存储矩阵的实际数值和稀疏结构。后续章节将对此作进一步说明。新的类实现*必须*使用 PETSc 的公共部分。

我们用 `<class>_<implementation>` 表示具有 `<class>` 接口的对象某种具体实现所使用的源代码和数据结构。

## 源代码的组织

每个类都具有以下组织结构。

该类专属的、向应用程序公开的头文件 `include/petsc<class>.h`。

它自己的目录，`src/<class>` 或 `src/<package>/<class>`。

在 `include/petsc/private/<class>impl.h` 文件中定义的数据结构。该结构由该类的所有 PETSc 实现共享。例如，矩阵类的该结构由稠密、稀疏、并行和顺序格式共同使用。

定义该类可由应用程序调用的函数的抽象接口。这些函数定义在 `src/<class>/interface` 目录中。通过实现对象操作抽象接口的代码，PETSc 支持多态。实质上，这些例程会检查参数是否有误、记录性能分析信息，然后调用适用于该对象具体实现的函数。抽象函数的名称为 `<class>Operation`，例如 `MatMult()` 或 `PCCreate()`；具体实现函数的名称为 `<class>Operation_<implementation>`，例如 `MatMult_SeqAIJ()` 或 `PCCreate_ILU()`。这些命名约定有助于简化代码维护（另见 {ref}`style`）。

该类的一个或多个具体实现（例如，采用 AIJ 存储格式的单处理器稀疏矩阵和并行矩阵）。各实现分别位于 `src/<class>/impls` 下的子目录中。除极少数情况外，不应在这些目录之外引用此处定义的数据结构。

每种 PETSc 对象（例如向量）都在各自的公共包含文件中通过 `typedef struct _p_<petscobjectname> *<petscobjectname>;` 定义（例如 `typedef struct _p_Vec *Vec;`）。这种组织方式既能让编译器检查所有子程序调用的类型，又能将 `_p_<petscobjectname>` 的实现细节完全隐藏在应用程序代码之外。这一点至关重要：库的内部实现可以因此更改，而无需修改或重新编译应用程序代码。

## 通用对象头结构

所有 PETSc 对象（均派生自基类 `PetscObject`）都包含以下通用头结构，定义于 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/petscimpl.h.html">include/petsc/private/petscimpl.h</a>。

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

这里的 `ObjectOps` 是一个函数表（类似于上面的 `PetscOps`），包含该类特有操作的函数指针。例如，PETSc 向量类的对象操作定义在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/vecimpl.h.html">include/petsc/private/vecimpl.h</a> 中，包括以下内容。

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

每个 PETSc 对象都包含一个 `PetscClassId`，用于错误检查。每个类都有唯一的 `classid`，用于区分不同的类。创建新类时，需要调用

```
PetscErrorCode PetscClassIdRegister(const char[], PetscClassId *);
```

例如，

```
PetscClassIdRegister("index set",&IS_CLASSID);
```

例如，可以使用 `PetscValidHeaderSpecific` 检查对象是否为指定类的有效对象：

```
PetscValidHeaderSpecific(x,VEC_CLASSID,1);
```

该宏的第三个参数表示对象在函数参数列表中的位置，以便生成更完整的错误消息。

要检查任意类型的对象，请使用

```
PetscValidHeader(x,1);
```

`obj->ops` 中的函数指针用于实现对象类的标准方法。同一类的不同类型可能使用不同的函数指针。子类型有时会替换父类型中的部分函数指针，因此这些函数指针相当于 C++ 中的虚方法。

PETSc 代码应通过以下宏调用这些函数指针：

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

如果尚未设置该方法，`Try` 变体会跳过函数调用；`Use` 版本则会在这种情况下报错。

另请参见 `PetscUseMethod()` 和 `PetscTryMethod()`。

## 通用对象函数

有几个例程用于操作存储在通用对象头中的数据。应用程序代码应调用这些例程，而不要直接访问对象头。

`PetscObjectGetComm()` 返回存储在对象中的通信子。

`PetscObjectView()` 通过通用的 `view` 操作分派，以显示或存储对象信息。如果 `PetscViewer` 为 `NULL`，PETSc 会使用面向 `stdout` 的 ASCII 查看器。

`PetscObjectDestroy()` 通过通用的 `destroy` 操作分派。特定类的实现负责管理引用计数，并在引用计数降为零时释放对象。

`PetscObjectCompose()` 将另一个 PETSc 对象以指定名称关联到该对象的组合对象列表中。如果列表中已有同名关联，则会将其替换；如果传入的对象为 `NULL`，则会移除该关联。`PetscObjectQuery()` 从列表中检索对象，不会增加其引用计数；如果列表中没有该名称，则返回 `NULL`。

`PetscObjectComposeFunction()` 将函数指针以指定名称关联到对象的组合函数列表中。如果列表中已有同名关联，则会将其替换；如果函数指针为 `NULL`，则会移除该关联。`PetscObjectQueryFunction()` 从列表中检索函数指针。

对象组合功能用于将 PETSc 对象与其他 PETSc 对象关联。为便于将任意类型的数据包装成 PETSc 对象，再与另一个 PETSc 对象关联，PETSc 提供了 `PetscContainer` 对象，可通过例程 `PetscContainerCreate(MPI_Comm,PetscContainer*)` 创建。也可以使用 `PetscObjectContainerCompose()` 和 `PetscObjectContainerQuery()` 将任意指针与 PETSc 对象关联。

## 对象函数实现

本节介绍 PETSc 对象如何实现 `compose()`、`query()`、`composefunction()` 和 `queryfunction()` 函数。其他兼容 PETSc 的类实现可以自行决定如何实现这些函数；但除非有特殊理由，否则建议使用 PETSc 的默认实现，避免库开发者重复造轮子。

### 组合与查询对象

PETSc 在 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/include/petsc/private/petscimpl.h.html">include/petsc/private/petscimpl.h</a> 中定义了组合对象列表：

```{literalinclude} /../include/petsc/private/petscimpl.h
:end-at: };
:language: c
:start-at: struct _n_PetscObjectList {
```

基于该结构，可以构造组合对象的链表。用于操作这些对象的例程如下：

```
PetscErrorCode PetscObjectListAdd(PetscObjectList *fl, const char name[], PetscObject obj);
PetscErrorCode PetscObjectListDestroy(PetscObjectList *ifl);
PetscErrorCode PetscObjectListFind(PetscObjectList fl, const char name[], PetscObject *obj);
PetscErrorCode PetscObjectListDuplicate(PetscObjectList fl, PetscObjectList *nl);
```

如果参数 `fl` 的值为 NULL，`PetscObjectListAdd()` 会创建一个初始的 PetscObjectList。

`PetscObjectCompose()` 和 `PetscObjectQuery()` 的实现如下（定义于 <a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/sys/objects/inherit.c.html">src/sys/objects/inherit.c</a>）：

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

### 关联与查询函数

PETSc 允许通过指定名称和函数指针，将函数关联到对象。每个 PETSc 对象都包含一个 `PetscFunctionList` 对象。`PetscObjectComposeFunction()` 和 `PetscObjectQueryFunction()` 的定义如下。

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

除了将函数关联到 PETSc 对象外，`PetscFunctionList` 机制还用于注册新的类实现，例如新的预条件器。

PETSc 代码应通过以下宏调用已关联的函数：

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

如果方法尚未与对象关联，`Try` 变体会跳过函数调用，而 `Use` 变体则会报错。另请参见 `PetscUseTypeMethod()` 和 `PetscTryTypeMethod()`。

### 由结构体定义的其他对象

其他由 `struct` 定义的对象不以 `PETSCHEADER` 开头，也不具备与之相关的功能。这些对象在内部采用 `_n_<objectname>` 格式命名，而不是 `_p_<petscobjectname>`；例如，`_n_PetscFunctionList` 和 `_p_Vec`。

## PETSc 包

PETSc 源代码划分为以下库级包：`Sys`、`Vec`、`Mat`、`DM`、`KSP`、`SNES`、`TS` 和 `Tao`。每个包在 PETSc 源码树的 `src` 目录下都有对应目录，也可以选择将其编译为独立库。每个包定义一个或多个类；例如，`KSP` 包定义了 `KSP` 和 `PC` 类，以及若干工具类。此外，每个库级包还可能包含若干与其中各个类相关的类级包。通常，PETSc 中大多数“重要”类都有自己的类级包。每个包都提供一个注册函数 `XXXInitializePackage()`，例如 `KSPInitializePackage()`，用于注册该包中的所有类和事件。每个包还会通过 `PetscRegisterFinalize()` 注册一个终结例程 `XXXFinalizePackage()`，以释放注册该包时占用的所有资源。包的注册按需进行：首次使用该包中的某个类时，才会执行注册。下面的代码展示了一种实现方式

```{literalinclude} /../src/vec/vec/interface/veccreate.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode VecCreate(MPI_Comm comm, Vec *vec)
```

