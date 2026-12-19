(ch_fe)=

# `PetscFE`：PETSc 中的有限元基础设施

本章介绍用于表示有限元离散化的 `PetscFE` 类及其相关子类 `PetscSpace` 和 `PetscDualSpace`，并说明这些类如何与 `DMPLEX` 协作，在计算网格上组装函数和算子，以及如何通过构造多层迭代（例如使用 `PCPATCH`）来生成高效求解器。这些类并不试图涵盖计算有限元的方方面面，而是提供接口和基础设施，使 PETSc 能够利用 Firedrake、FEniCS、LibMesh 和 Deal.II 等软件包的优秀成果。

## 使用逐点函数指定有限元问题

参见关于[统一残差求值](https://arxiv.org/abs/1309.1204)的论文，了解如何使用逐点评估函数描述弱形式。

## 向PETSc描述特定的有限元问题

向 PETSc 描述有限元问题时，需要按步骤进行。这种设计既便于自动化，也为用户代码和外部软件包提供了多种接入方式，因为已有大量有限元软件。首先，告知 `DM`（通常是 `DMPLEX` 或 `DMFOREST`），问题中包含一组待求解的有限元场：

```
DMAddField(dm, NULL, presDisc);
DMAddField(dm, channelLabel, velDisc);
```

第二个参数是一个 `DMLabel` 对象，用于指定场在网格上的支撑区域；`NULL` 表示整个区域。定义好场之后，调用

`PetscDS`（离散系统）用于编码离散空间上的方程组，以表示一组非线性连续体方程。方程组可以包含多个场，各场可以采用不同的离散化。此外，区域的不同部分可以具有不同的场组合和方程。

`PetscDS` 描述任意给定单元上的逼近空间，并提供用于表示方程的逐点函数。

每个场都关联一个 `DMLabel`，用于标记其支撑的单元。由于相邻单元的边界可能重叠，即使某个单元不在标签中，该场仍可能支撑在该单元的闭包上。随后，`DM` 会为每组逼近空间相同的单元创建一个 `PetscDS`。组装时，用户可以查询与给定单元关联的空间。`DMPLEX` 的默认积分循环会使用与各个 `PetscDS` 关联的标签。

```
DMCreateDS(dm);
```

此调用会将计算域划分为若干子域；在 PETSc 中，这些子域称为*区域*。每个区域都有一组唯一的支撑场，并由标签标识；同时，每个区域都有一个 `PetscDS` 对象，用于描述该区域上的离散系统。可以通过查询函数获取 `DM` 的 `PetscDS` 对象集合，但通常最简单的做法是获取给定单元对应的 `PetscDS`，调用

```
DMGetCellDS(dm, cell, &ds, NULL);
```

每个`PetscDS`对象都包含一组场，每个场采用`PetscFE`或`PetscFV`离散化。借助这些信息，`PetscDS`可以计算局部离散逼近的大小，并为相关计算分配临时空间。最后，还需要指定各区域上要施加的方程。`PetscDS`包含一个`PetscWeakForm`对象，其中保存了定义方程的回调函数指针。`PetscDS`还提供了简化的顶层接口，便于用户快速定义单个区域上的问题。例如，在
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex13.c.html">SNES 教程 ex13</a>中，我们用以下代码定义 Poisson 问题：

```
DMLabel  label;
PetscInt f = 0, id = 1;

PetscDSSetResidual(ds, f, f0_trig_inhomogeneous_u, f1_u);
PetscDSSetJacobian(ds, f, f, NULL, NULL, NULL, g3_uu);
PetscDSSetExactSolution(ds, f, trig_inhomogeneous_u, user);
DMGetLabel(dm, "marker", &label);
DMAddBoundary(dm, DM_BC_ESSENTIAL, "wall", label, 1, &id, f, 0, NULL, (PetscVoidFn *) ex, NULL, user, NULL);
```

其中逐点函数为

```
static PetscErrorCode trig_inhomogeneous_u(PetscInt dim, PetscReal time, const PetscReal x[], PetscInt Nc, PetscScalar *u, PetscCtx ctx)
{
  PetscInt d;
  *u = 0.0;
  for (d = 0; d < dim; ++d) *u += PetscSinReal(2.0*PETSC_PI*x[d]);
  return 0;
}

static void f0_trig_inhomogeneous_u(PetscInt dim, PetscInt Nf, PetscInt NfAux,
                      const PetscInt uOff[], const PetscInt uOff_x[], const PetscScalar u[], const PetscScalar u_t[], const PetscScalar u_x[],
                      const PetscInt aOff[], const PetscInt aOff_x[], const PetscScalar a[], const PetscScalar a_t[], const PetscScalar a_x[],
                      PetscReal t, const PetscReal x[], PetscInt numConstants, const PetscScalar constants[], PetscScalar f0[])
{
  PetscInt d;
  for (d = 0; d < dim; ++d) f0[0] += -4.0*PetscSqr(PETSC_PI)*PetscSinReal(2.0*PETSC_PI*x[d]);
}

static void f1_u(PetscInt dim, PetscInt Nf, PetscInt NfAux,
                 const PetscInt uOff[], const PetscInt uOff_x[], const PetscScalar u[], const PetscScalar u_t[], const PetscScalar u_x[],
                 const PetscInt aOff[], const PetscInt aOff_x[], const PetscScalar a[], const PetscScalar a_t[], const PetscScalar a_x[],
                 PetscReal t, const PetscReal x[], PetscInt numConstants, const PetscScalar constants[], PetscScalar f1[])
{
  PetscInt d;
  for (d = 0; d < dim; ++d) f1[d] = u_x[d];
}

static void g3_uu(PetscInt dim, PetscInt Nf, PetscInt NfAux,
                  const PetscInt uOff[], const PetscInt uOff_x[], const PetscScalar u[], const PetscScalar u_t[], const PetscScalar u_x[],
                  const PetscInt aOff[], const PetscInt aOff_x[], const PetscScalar a[], const PetscScalar a_t[], const PetscScalar a_x[],
                  PetscReal t, PetscReal u_tShift, const PetscReal x[], PetscInt numConstants, const PetscScalar constants[], PetscScalar g3[])
{
  PetscInt d;
  for (d = 0; d < dim; ++d) g3[d*dim+d] = 1.0;
}
```

注意，我们使用 `DMAddBoundary` 设置边界条件，本章稍后将介绍该函数。我们还为该场指定了精确解，以便使用本章稍后介绍的 `PetscConvEst` 对象自动计算网格收敛性。

对于包含多个区域的复杂问题，需要直接使用`PetscWeakForm`接口。弱形式对象允许为某个场设置任意数量的函数，并可通过标签及其取值，将函数关联到网格的特定子集。我们可以使用*SetIndex*系列函数重现上述问题：它们只在指定索引处设置一个函数，而不是设置函数列表。这里将标签设为`NULL`，标签值设为`val`（即 0），表示使用整个区域。

```
PetscInt f = 0, val = 0;

PetscDSGetWeakForm(ds, &wf);
PetscWeakFormSetIndexResidual(ds, NULL, val, f, 0, 0, f0_trig_inhomogeneous_u, 0, f1_u);
PetscWeakFormSetIndexJacobian(ds, NULL, val, f, f, 0, 0, NULL, 0, NULL, 0, NULL, 0, g3_uu);
```

在<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex23.c.html">SNES 教程 ex23</a>中，我们在整个区域上定义泊松问题，并在上半部分额外定义压力场。整个问题可按如下方式指定：

```
DMGetRegionNumDS(dm, 0, &label, NULL, &ds, NULL);
PetscDSGetWeakForm(ds, &wf);
PetscWeakFormSetIndexResidual(wf, label, 1, 0, 0, 0, f0_quad_u, 0, f1_u);
PetscWeakFormSetIndexJacobian(wf, label, 1, 0, 0, 0, 0, NULL, 0, NULL, 0, NULL, 0, g3_uu);
PetscDSSetExactSolution(ds, 0, quad_u, user);
DMGetRegionNumDS(dm, 1, &label, NULL, &ds, NULL);
PetscDSGetWeakForm(ds, &wf);
PetscWeakFormSetIndexResidual(wf, label, 1, 0, 0, 0, f0_quad_u, 0, f1_u);
PetscWeakFormSetIndexJacobian(wf, label, 1, 0, 0, 0, 0, NULL, 0, NULL, 0, NULL, 0, g3_uu);
PetscWeakFormSetIndexResidual(wf, label, 1, 1, 0, 0, f0_quad_p, 0, NULL);
PetscWeakFormSetIndexJacobian(wf, label, 1, 1, 1, 0, 0, g0_pp, 0, NULL, 0, NULL, 0, NULL);
PetscDSSetExactSolution(ds, 0, quad_u, user);
PetscDSSetExactSolution(ds, 1, quad_p, user);
DMGetLabel(dm, "marker", &label);
DMAddBoundary(dm, DM_BC_ESSENTIAL, "wall", label, 1, &id, 0, 0, NULL, (PetscVoidFn *) quad_u, NULL, user, NULL);
```

在 [PyLith 软件](https://geodynamics.org/cig/software/pylith/) 中，我们利用此功能将体弹性与断层本构模型耦合；断层本构模型在表示地震断层的嵌入流形上积分。

## 组装有限元残差与雅可比矩阵

在每个 `PetscDS` 中设置逐点函数后，系统便可根据键中指定的 `DMLabel` 和取值自动确定网格遍历方式。将 `DM` 和默认回调附加到求解器，即可启用此默认遍历策略：

```
SNESSetDM(snes, dm);
DMPlexSetSNESLocalFEM(dm, &user, &user, &user);

TSSetDM(ts, dm);
DMTSSetBoundaryLocal(dm, DMPlexTSComputeBoundary, &user);
DMTSSetIFunctionLocal(dm, DMPlexTSComputeIFunctionFEM, &user);
DMTSSetIJacobianLocal(dm, DMPlexTSComputeIJacobianFEM, &user);
```
