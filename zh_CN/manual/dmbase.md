(ch_dmbase)=

# DM 基础

前几章重点介绍了 PETSc 中的核心数值求解器。然而，如果没有高效的方式
（包括人工时间和机器时间）将求解器连接到数学模型和离散化（包括网格（或网格））
`DM` 是一个孤立的缩写或孤立的缩略词，这些字母没有含义，也从来没有过。
`DM` 是一个孤立的缩写词或孤立的缩略词，这些字母没有含义，也从未有过含义。

`DM` 目前支持的一些模型类包括：采用有限差分方法在结构和交错网格上的 PDE（`DMDA` -- {any}`sec_struct` 和 `DMSTAG` -- {any}`ch_stag`），采用有限元和有限体积方法在非结构网格上的 PDE（`DMPLEX` -- {any}`ch_unstructured`），四叉树和八叉树网格上的 PDE（`DMFOREST`），网络（图）上的模型（如电网或河网）（`DMNETWORK` -- {any}`ch_network`），以及粒子网格模拟（`DMSWARM`）。

在前面的章节中，我们已经展示了 `DM` 的一些简单用法，用于为求解器提供输入。在本章及后续章节中，我们将深入探讨 `DM` 的功能。

可以创建 `DM`，使用

```
DM dm;
DMCreate(MPI_Comm comm, DM *dm);
DMSetType(DM dm, DMType type);
```

但更常见的是，`DM` 是使用特定类型的构造函数创建的；每种 `DM` 类型的构造过程将在关于每个 `DMType` 的章节中讨论。本章关注所有 `DM` 之间的共性，因此我们假设 `DM` 已经存在，并且我们希望使用它。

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

可以将 `DM` 附加到 PETSc 求解器对象 `KSP`、`SNES`、`TS` 或 `Tao`，使用

```
KSPSetDM(KSP ksp,DM dm);
SNESSetDM(SNES snes,DM dm);
TSSetDM(TS ts,DM dm);
```

参见 `DM`，了解各种 `PCMG` 之间共性的高级讨论。该材料应在阅读下面关于每个 `DM` 的材料之后阅读。

<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex19.c.html">SNES Tutorial ex19</a> 展示了如何通过 `DMDA` 实现这一操作。

See {any}`ch_dmcommonality` for an advanced discussion of the commonalities between the various `DM`. That material should be read after having read the material below for each of the `DM`.
