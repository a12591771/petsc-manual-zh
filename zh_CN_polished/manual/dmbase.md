(ch_dmbase)=

# DM 基础

前几章重点介绍了 PETSc 的核心数值求解器。然而，如果没有高效的方式（无论从人工操作还是计算时间的角度）将求解器与数学模型及其离散化联系起来，包括与用户希望用于仿真的网格相联系，那么这些求解器就难以得到广泛应用。因此，PETSc 提供了一组以 `DM` 对象为代表的抽象机制，用于将模型及其离散化的问题描述转换为求解器所使用的语言和 API，从而为二者之间的衔接提供强大而全面的支持。`DM` 是一个没有对应全称的缩写；这两个字母并无含义，也从来没有代表过什么。

`DM` 目前支持的一些模型类包括：采用有限差分方法在结构和交错网格上的 PDE（`DMDA` -- {any}`sec_struct` 和 `DMSTAG` -- {any}`ch_stag`），采用有限元和有限体积方法在非结构网格上的 PDE（`DMPLEX` -- {any}`ch_unstructured`），四叉树和八叉树网格上的 PDE（`DMFOREST`），网络（图）上的模型（如电网或河网）（`DMNETWORK` -- {any}`ch_network`），以及粒子网格模拟（`DMSWARM`）。

在前面的章节中，我们已经展示了 `DM` 的一些简单用法，用于为求解器提供输入。在本章及后续章节中，我们将深入探讨 `DM` 的功能。

可以按以下方式创建 `DM`：

```
DM dm;
DMCreate(MPI_Comm comm, DM *dm);
DMSetType(DM dm, DMType type);
```

不过，更常见的做法是使用特定类型的构造函数创建 `DM`。各类 `DM` 的构造过程将在相应的 `DMType` 章节中讨论。本章着重介绍各种 `DM` 的共性，因此假定 `DM` 已经创建，并以此为基础展开讨论。

如前所述，`DM` 可以构造适合模型和离散化的向量和矩阵，并提供全局向量表示与局部向量表示之间的映射。

```
DMCreateLocalVector(DM dm,Vec *l);
DMCreateGlobalVector(DM dm,Vec *g);
DMGlobalToLocal(dm,g,l,INSERT_VALUES);
DMLocalToGlobal(dm,l,g,ADD_VALUES);
DMCreateMatrix(dm,Mat *m);
```

生成的矩阵可能支持 `MatSetValuesLocal()`，从而允许在每个 MPI 进程上使用局部编号。对于 `DMDA`，还可以使用 `MatSetValuesStencil()`；对于 `DMSTAG`，可以使用 `DMStagMatSetValuesStencil()`。

给定的 `DM` 可以针对某些 `DMType` 使用 `DMRefine()` 进行细化，或使用 `DMCoarsen()` 进行粗化。`DM` 之间的映射可以通过诸如 `DMCreateInterpolation()`、`DMCreateRestriction()` 和 `DMCreateInjection()` 等例程获得。

可将 `DM` 附加到 PETSc 求解器对象 `KSP`、`SNES`、`TS` 或 `Tao` 上，调用：

```
KSPSetDM(KSP ksp,DM dm);
SNESSetDM(SNES snes,DM dm);
TSSetDM(TS ts,DM dm);
```

附加 `DM` 后，求解器便可利用它创建和处理求解所需的大部分数据。例如，对于 `PCMG`，只需提供一个 `DM`，它就能创建在问题上运行几何多重网格所需的全部数据结构。

<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html">SNES Tutorial ex19</a> 展示了如何通过 `DMDA` 实现这一点。

关于各种 `DM` 的共性，进阶讨论见 {any}`ch_dmcommonality`。请先阅读下文中关于各类 `DM` 的内容，再阅读该讨论。