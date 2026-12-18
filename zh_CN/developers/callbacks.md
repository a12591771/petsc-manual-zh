# 求解器如何处理用户提供的回调

PETSc 中的求解器对象，`KSP`（可选），`SNES`以及`TS`需要用户提供回调函数（以及这些函数的上下文），以定义要解决的问题。用户通过调用诸如 `SNESSetFunction(SNES,...)` 和 `TSSetRHSFunction(TS,...)` 等函数来提供这些函数。人们自然会认为，所提供的函数会附加到相应的求解器对象上；也就是说，SNES 回调会附加到 `SNES` 对象，而 `TS` 回调会附加到 `TS` 对象上。事实并非如此。或者，人们也可能认为回调会附加到与求解器对象关联的 `DM` 对象上。这也不是事实。实际上，回调函数附加到一个内部的非公开 `DMXXX` 对象（`XXX` 是 `KSP`, `SNES`，或 `TS`），该对象附加到 `DM`，而后者又附加到 `XXX` 求解器对象上。这种复杂的设计是为了支持多层和多域求解器：不同层级和不同域可能共用（也可能不共用）同一个回调函数或回调上下文。你可以精确控制哪些 `XXX`/`DM` 对象共用一个 `DMXXX` 对象。

:::{figure} /images/developers/callbacks1.svg
:name: fig_callbacks1

三个层级的 KSP/DM 共享同一个 DMKSP
:::

在上图中，我们描绘了三个层级的 `KSP` 对象如何共享一个公共的 `DMKSP` 对象。访问内部 `DMKSP` 对象的代码为

```
DM    dm_2;
DMKSP dmksp;
KSPGetDM(ksp_2,&dm_2);
DMGetDMKSP(dm_2,&dmksp);
```

要获得一个新的 DMKSP 对象，使得您可以在不影响原始 DMKSP 的情况下更改回调函数（或其上下文），请调用

```
DM    dm_2;
DMKSP dmksp;
KSPGetDM(ksp_2,&dm_2);
DMGetDMKSPWrite(dm_2,&dmksp);
```

这导致对象组织如下一图所示

:::{figure} /images/developers/callbacks2.svg
:name: fig_callbacks2

两个层级的 KSP/DM 共享同一个 DMKSP；其中一个拥有自己的私有副本
:::

`DMKSP` 对象本质上是回调函数及其上下文的列表，例如，

```{literalinclude} /../include/petsc/private/kspimpl.h
:end-at: };
:language: c
:start-at: typedef struct _p_DMKSP
```

```{literalinclude} /../include/petsc/private/kspimpl.h
:end-at: };
:language: c
:start-at: struct _p_DMKSP {
```

我们现在更详细地探讨用户设置的求解器调用究竟如何向下传递到内部 `DMKSP` 对象。对于每个用于设置回调的用户级求解器例程，在 `DM` 级别都存在一个类似的例程。因此，`XXXSetY(XXX,...)` 有一个例程 `DMXXXSetY(DM,...)`。

```{literalinclude} /../src/ksp/ksp/interface/itfunc.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode KSPSetComputeOperators(
```

`DMXXXSetY(DM,...)`的实现获取`DMXXX`对象的“可写”版本（通过`DMGetDMXXXWrite(DM,DMXXX*)`），并将函数回调及其上下文设置到`DMXXX`对象中。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMKSPSetComputeOperators(
```

除非与 `DMXXX` 对象关联的 `DM` 正是创建 `DMXXX` 对象时所用的原始 `DM`，否则 `DMGetDMXXXWrite(DM,DMXXX*)` 的例程会复制该对象。以下代码展示了这一点。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMGetDMKSPWrite(
```

例程 `DMGetDMXXX(DM,DMXXX*)` 具有以下形式。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMGetDMKSP(DM dm, DMKSP *kspdm)
```

该例程使用 `DMCoarsenHookAdd()` 和 `DMRefineHookAdd()` 向 `DM` 对象附加两个函数，当对象被粗化或细化时，这两个函数会被自动调用。钩子 `DMCoarsenHook_DMXXX()` 和 `DMRefineHook_DMXXX()` 具有相同的形式：

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: static PetscErrorCode DMCoarsenHook_DMKSP(
```

其中

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMCopyDMKSP(
```

确保新的 `DM` 与父级 `DM` 共用同一个 `DMXXX`，并且在细化或粗化时继承相应的钩子。

如果您在与求解器关联的 `DM` 被细化或粗化*之后*才向求解器提供回调，那么那些子级 `DM` 将不会共享一个公共的 `DMXXX`。

`TS` 对象以类似于 `KSP` 和 `SNES` 的方式管理其回调函数，尽管没有多层级 `TS` 实现，因此理论上目前不需要 `DMTS` 对象。

