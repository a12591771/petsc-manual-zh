# PETSc 地下流网格划分

本教程指导用户为 TDyCore 地下流仿真框架创建网格。用户输入表面网格、细化方案和拉伸方案，以创建仿真网格。

读取 ASCII 输出

例如，一个非常简单的网格可以从一个划分为两个三角形的方形表面网格开始，然后将其拉伸形成两个三棱柱。这是 DMPlex 教程代码 ex10 中的第一个测试，

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_0"
```

其输出为

```{literalinclude} /../src/dm/impls/plex/tutorials/output/ex10_0.out
```

我们可以看到有两个 3-单元，即三维单元；从 `celltype` 标签可以看出，这些单元的 celltype 为 9，表示它们是三棱柱。原始表面网格有 5 条边，因此两个表面应有 10 条边，再加上连接这两个表面的 4 条边。这正是我们看到的情况：共有 14 个 1-单元，但括号中注明的 4 个是通过拉伸创建的张量单元。我们还可以从 celltype 标签以另一种方式看出这一点：有十个类型为 1 的网格点，即线段；以及四个类型为 2 的网格点，即顶点与线段的张量积。类似地，共有 9 个 2-单元，但其中 5 个横跨两个表面，这意味着它们是两个线段的张量积。

单纯形网格的规则细化

我们可以在拉伸前使用 `-dm_refine k` 对表面进行规则细化，其中 `k` 是细化次数，

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_1" EXTRA_OPTIONS="-srf_dm_refine 2 -srf_dm_view draw -draw_save $PETSC_DIR/surface.png -draw_save_single_file"
```

这将生成以下表面

:::{figure} /images/tutorials/meshing/surface.png
:align: center

**细化两次后的表面网格**
:::

并且可以使用 VTK 对拉伸网格进行可视化。这里我使用 Paraview 生成图像，并将拉伸设置为 3 层

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_1" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_extrude 3"
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusion.png
:align: center

**表面细化的拉伸网格**
:::

我们也可以类似地在并行环境下查看。测试 2 在五个进程上使用三次细化和三个拉伸层

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_2" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_partition_view -petscpartitioner_type parmetis"
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusionParallel.png
:align: center

**表面细化的并行拉伸网格**
:::

单纯形网格的自适应细化

当我们要求网格协调一致时（本例中正是如此），单纯形网格的自适应细化会有些棘手。我们希望不同网格单元具有不同的细化级别，例如流域中的源头单元细化两次，而河道单元细化四次。为了区分单元，我们首先使用 `DMLabel` 标记表面上的单元。我们可以通过编程方式完成这一操作，

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:start-at: static PetscErrorCode CreateDomainLabel(
```

也可以使用 GUI（例如 GMsh）为网格添加标签，PETSc 会从输入文件中读取标签值。

接下来，我们创建一个标签，用动作标记网格中的每个单元，例如 `DM_ADAPT_REFINE` 或 `DM_ADAPT_COARSEN`。我们基于体积约束来这样做，也就是说，具有某一标签值的单元应具有特定体积。当然，你可以选择更复杂的策略，但这里我们只想要一个清晰的准则。对于标签值 `v`，我们可以通过命令行参数 `-volume_constraint_%d vol` 给出体积约束，其中 `%d` 由 `v` 替换。然后对网格进行迭代细化，每次都检查体积约束，

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:append: '}'
:end-at: PetscCall(DMLabelDestroy(&adaptLabel));
:start-at: while (adapt) {
```

来自 `ex10` 的测试 3 将源头单元（标记为 1）约束为体积小于 0.01，并将河道单元（标记为 2）约束为小于 0.000625

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:lines: 1-3
:start-at: 'suffix: 3'
```

我们可以使用测试系统的额外选项来查看并行运行

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_3" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_partition_view -petscpartitioner_type parmetis" NP=5
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusionAdaptiveParallel.png
:align: center

**表面自适应细化的并行拉伸网格**
:::

开启 `PetscInfo` 后，我们可以看到细化器正在做出哪些决策

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_3" EXTRA_OPTIONS="-info :dm"
#       > [0] AdaptMesh(): Adapted mesh, marking 12 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 29 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 84 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 10 cells for refinement, and 0 cells for coarsening
```

