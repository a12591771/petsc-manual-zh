# 求解器如何处理用户提供的回调函数

PETSc 的求解器对象 `KSP`（可选）、`SNES` 和 `TS` 需要用户提供回调函数及其上下文，以定义待求解的问题。用户通过调用 `SNESSetFunction(SNES,...)`、`TSSetRHSFunction(TS,...)` 等函数提供这些回调。人们通常会以为，回调函数会关联到相应的求解器对象上：例如，SNES 回调关联到 `SNES` 对象，`TS` 回调关联到 `TS` 对象。但事实并非如此。也有人可能会以为，回调会关联到与求解器对象相连的 `DM` 对象上；事实同样并非如此。实际上，回调函数关联到一个内部的、非公开的 `DMXXX` 对象（其中 `XXX` 可以是 `KSP`、`SNES` 或 `TS`）。该对象关联到与 `XXX` 求解器对象相连的 `DM` 上。这种看似复杂的设计是为了支持多层和多域求解器：不同层级和不同域可以共用，也可以不共用同一个回调函数或回调上下文。你可以精确控制哪些 `XXX`/`DM` 对象共用同一个 `DMXXX` 对象。

:::{figure} /images/developers/callbacks1.svg
:name: fig_callbacks1

三个层级的 KSP/DM 共用同一个 DMKSP
:::

上图展示了三个层级的 `KSP` 对象共用同一个 `DMKSP` 对象。访问内部 `DMKSP` 对象的代码如下：

```
DM    dm_2;
DMKSP dmksp;
KSPGetDM(ksp_2,&dm_2);
DMGetDMKSP(dm_2,&dmksp);
```

若要获取一个新的 `DMKSP` 对象，以便在不影响原对象的情况下更改回调函数或其上下文，请调用：

```
DM    dm_2;
DMKSP dmksp;
KSPGetDM(ksp_2,&dm_2);
DMGetDMKSPWrite(dm_2,&dmksp);
```

这样，对象的组织方式就如下一图所示：

:::{figure} /images/developers/callbacks2.svg
:name: fig_callbacks2

两个层级的 KSP/DM 共用同一个 DMKSP，其中一个层级有自己的私有副本
:::

`DMKSP` 对象本质上是一个回调函数及其上下文的列表。例如：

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

下面进一步说明，用户设置的求解器回调如何传递给内部的 `DMKSP` 对象。对于用户级求解器中每个用于设置回调的例程，`DM` 层级都有对应的例程。因此，`XXXSetY(XXX,...)` 对应 `DMXXXSetY(DM,...)`。

```{literalinclude} /../src/ksp/ksp/interface/itfunc.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode KSPSetComputeOperators(
```

`DMXXXSetY(DM,...)` 的实现通过 `DMGetDMXXXWrite(DM,DMXXX*)` 获取 `DMXXX` 对象的可写版本，再将函数回调及其上下文设置到该对象中。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMKSPSetComputeOperators(
```

调用 `DMGetDMXXXWrite(DM,DMXXX*)` 时，除非与 `DMXXX` 对象关联的 `DM` 正是创建该 `DMXXX` 对象时使用的原始 `DM`，否则会复制该对象。以下代码展示了这一过程。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMGetDMKSPWrite(
```

`DMGetDMXXX(DM,DMXXX*)` 例程的形式如下。

```{literalinclude} /../src/ksp/ksp/interface/dmksp.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:language: c
:start-at: PetscErrorCode DMGetDMKSP(DM dm, DMKSP *kspdm)
```

该例程通过 `DMCoarsenHookAdd()` 和 `DMRefineHookAdd()` 为 `DM` 对象注册两个函数；对象被粗化或细化时，PETSc 会自动调用相应的函数。钩子 `DMCoarsenHook_DMXXX()` 和 `DMRefineHook_DMXXX()` 的形式相同：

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

确保新建的 `DM` 与其父级 `DM` 共用同一个 `DMXXX`，并继承相关钩子，以便在后续细化或粗化时调用。

如果在与求解器关联的 `DM` 已经细化或粗化*之后*才向求解器提供回调函数，那么这些子级 `DM` 将不会共用同一个 `DMXXX`。

`TS` 对象管理回调函数的方式与 `KSP` 和 `SNES` 类似。不过，目前没有多层级 `TS` 实现，因此理论上还不需要 `DMTS` 对象。

