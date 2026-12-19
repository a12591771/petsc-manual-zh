# PETSc 中地下流流动的网格划分

本教程介绍如何为地下流仿真框架 TDyCore 创建网格。用户提供表面网格、细化方案和拉伸方案，程序据此生成仿真网格。

读取 ASCII 输出

例如，一个非常简单的网格可以从一个划分为两个三角形的正方形表面网格开始，再将其拉伸成两个三棱柱。这对应于 DMPlex 教程代码 ex10 中的第一个测试：

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_0"
```

测试输出如下：

```{literalinclude} /../src/dm/impls/plex/tutorials/output/ex10_0.out
```

可以看到，网格中有两个 3-单元，即三维单元。从 `celltype` 标签可知，这些单元的类型为 9，也就是三棱柱。原始表面网格有 5 条边，因此两个表面共有 10 条边，连接两个表面的边有 4 条。输出中共有 14 个 1-单元，与此相符；其中括号标出的 4 个是拉伸生成的张量积单元。还可以从 `celltype` 标签看出这一点：类型为 1 的网格点有 10 个，表示线段；类型为 2 的网格点有 4 个，表示顶点与线段的张量积。类似地，网格中有 9 个 2-单元，其中 5 个跨越两个表面，表示两个线段的张量积。

单纯形网格的规则细化

拉伸前，可以使用 `-dm_refine k` 对表面网格进行规则细化，其中 `k` 表示细化次数：

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_1" EXTRA_OPTIONS="-srf_dm_refine 2 -srf_dm_view draw -draw_save $PETSC_DIR/surface.png -draw_save_single_file"
```

生成的表面网格如下：

:::{figure} /images/tutorials/meshing/surface.png
:align: center

**细化两次后的表面网格**
:::

还可以使用 VTK 可视化拉伸后的网格。下图使用 Paraview 生成，网格沿拉伸方向分为 3 层。

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_1" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_extrude 3"
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusion.png
:align: center

**表面细化后的拉伸网格**
:::

并行情况下也可以进行类似的观察。测试 2 在 5 个进程上进行三次细化，并沿拉伸方向分为 3 层。

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_2" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_partition_view -petscpartitioner_type parmetis"
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusionParallel.png
:align: center

**表面细化后的并行拉伸网格**
:::

单纯形网格的自适应细化

如果要求网格满足共形性，自适应细化单纯形网格会比较棘手。本例正是如此。我们希望不同网格单元具有不同的细化级别，例如将流域中的源头单元细化两次，而将河道单元细化四次。为区分这些单元，我们首先使用 `DMLabel` 标记表面上的单元。可以通过编程实现这一操作：

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:append: '}'
:end-at: PetscFunctionReturn(PETSC_SUCCESS);
:start-at: static PetscErrorCode CreateDomainLabel(
```

也可以使用 GMsh 等图形界面工具为网格添加标签，PETSc 会从输入文件中读取标签值。

接下来，我们创建一个标签，为网格中的每个单元指定操作，例如 `DM_ADAPT_REFINE` 或 `DM_ADAPT_COARSEN`。这里根据体积约束来确定操作：具有特定标签值的单元应满足相应的体积要求。当然，也可以采用更复杂的策略；本例只采用一个明确的判据。对于标签值 `v`，可以通过命令行参数 `-volume_constraint_%d vol` 指定体积约束，其中 `%d` 会替换为 `v`。随后，程序迭代细化网格，并在每次迭代时检查体积约束：

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:append: '}'
:end-at: PetscCall(DMLabelDestroy(&adaptLabel));
:start-at: while (adapt) {
```

`ex10` 的测试 3 将源头单元（标记值为 1）的体积约束为小于 0.01，并将河道单元（标记值为 2）的体积约束为小于 0.000625。

```{literalinclude} /../src/dm/impls/plex/tutorials/ex10.c
:lines: 1-3
:start-at: 'suffix: 3'
```

可以通过测试系统的附加选项查看并行运行结果：

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_3" EXTRA_OPTIONS="-dm_view hdf5:$PETSC_DIR/mesh.h5 -dm_partition_view -petscpartitioner_type parmetis" NP=5
$ $PETSC_DIR/lib/petsc/bin/petsc_gen_xmdf.py mesh.h5
```

:::{figure} /images/tutorials/meshing/extrusionAdaptiveParallel.png
:align: center

**表面经过自适应细化的并行拉伸网格**
:::

启用 `PetscInfo` 后，可以查看网格细化器所做的决策：

```console
$ make -f ./gmakefile test search="dm_impls_plex_tutorials-ex10_3" EXTRA_OPTIONS="-info :dm"
#       > [0] AdaptMesh(): Adapted mesh, marking 12 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 29 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 84 cells for refinement, and 0 cells for coarsening
#       > [0] AdaptMesh(): Adapted mesh, marking 10 cells for refinement, and 0 cells for coarsening
```

