(ch_fe)=

# PetscFE：PETSc中的有限元基础设施

本章介绍`PetscFE`类以及相关子类`PetscSpace`和`PetscDualSpace`，它们用于表示有限元离散化。它详细说明了它们与`DMPLEX`类的交互，以便在计算网格上组装函数和算子，并通过构造多层迭代来产生最优求解器，例如使用`PCPATCH`。这些类背后的想法并不是涵盖所有计算有限元，而是建立一个接口和基础设施，使PETSc能够利用Firedrake、FEniCS、LibMesh和Deal.II等软件包中所做的出色工作。

## 使用逐点函数指定有限元问题

参见关于[统一残差评估](https://arxiv.org/abs/1309.1204)的论文，该文解释了使用逐点评估函数描述弱形式。

## 向PETSc描述特定的有限元问题

首先，我们告诉`DM`（通常是`DMPLEX`或`DMFOREST`），我们在问题中打算求解一组有限元场，使用

```
DMAddField(dm, NULL, presDisc);
DMAddField(dm, channelLabel, velDisc);
```

第二个参数是一个`DMLabel`对象，指示场在网格上的支撑，其中`NULL`表示整个域。一旦我们有一组场，我们调用

一个`PetscDS`（离散系统）编码一组在离散空间中提出的方程，该离散空间表示一组非线性连续体方程。这些方程可以有多个场，每个场具有不同的离散化。此外，域的不同部分可以具有不同的场组合和方程。

DS向用户提供任意给定单元上逼近空间的描述。它还给出表示方程的逐点函数。

每个场都与一个`DMLabel`相关联，标记其被支撑的单元。注意，由于相邻单元边界的重叠，场可以支撑在标签中不包含的单元的闭包上。然后`DM`为每组具有相同逼近空间的单元创建一个`PetscDS`。组装时，用户请求与给定单元相关联的空间。`DMPLEX`在默认积分循环中使用与每个`PetscDS`相关联的标签。

```
DMCreateDS(dm);
```

这将计算域划分为子域，在PETSc中称为*区域*，每个子域都有其支撑的唯一一组场。这些子域由标签标识，每个子域都有一个描述该子域上离散系统的`PetscDS`对象。有查询函数可获取`PetscDS`对象的集合以用于`DM`，但通常最简单的是为给定单元获取正确的`PetscDS`，使用

```
DMGetCellDS(dm, cell, &ds, NULL);
```

每个`PetscDS`对象都有一组场，每个场具有`PetscFE`或`PetscFV`离散化。这使其能够计算局部离散逼近的大小，并为所有相关计算分配临时空间。最后需要指定在每个区域上要施加的实际方程。`PetscDS`包含一个`PetscWeakForm`对象，该对象持有定义方程的回调函数指针。通过`PetscDS`的简化顶层接口允许用户快速为单个区域定义问题。例如，在
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex13.c.html">SNES Tutorial ex13</a>, we define the Poisson problem using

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

注意，我们使用`DMAddBoundary`设置边界条件，本章稍后将对此进行描述。我们还为该场设置精确解。这可用于使用本章稍后描述的`PetscConvEst`对象自动计算网格收敛性。

对于具有多个区域的更复杂情况，我们需要直接使用`PetscWeakForm`接口。弱形式对象允许您为给定场设置任意数量的函数，还允许使用标签和标签值将函数与网格的特定子集相关联。我们可以使用*SetIndex*变体重现上述问题，这些变体只在指定索引处设置单个函数，而不是函数列表。我们使用一个`NULL`标签和值，这意味着使用整个域。

```
PetscInt f = 0, val = 0;

PetscDSGetWeakForm(ds, &wf);
PetscWeakFormSetIndexResidual(ds, NULL, val, f, 0, 0, f0_trig_inhomogeneous_u, 0, f1_u);
PetscWeakFormSetIndexJacobian(ds, NULL, val, f, f, 0, 0, NULL, 0, NULL, 0, NULL, 0, g3_uu);
```

在<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/snes/tutorials/ex23.c.html">SNES 教程 ex23</a>中，我们在整个域上定义泊松问题，但在上半部分还定义压力。整个问题可按如下方式指定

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

在[PyLith 软件](https://geodynamics.org/cig/software/pylith/)中，我们使用此功能将体弹性与断层本构模型结合起来，该模型在对应于地震断层的嵌入流形上进行积分。

## 组装有限元残差和雅可比矩阵

一旦在每个 `PetscDS` 中设置了逐点函数，就可以根据键中的 `DMLabel` 和值规范自动确定网格遍历。可以通过将 `DM` 和默认回调附加到求解器来激活此默认遍历策略

```
SNESSetDM(snes, dm);
DMPlexSetSNESLocalFEM(dm, &user, &user, &user);

TSSetDM(ts, dm);
DMTSSetBoundaryLocal(dm, DMPlexTSComputeBoundary, &user);
DMTSSetIFunctionLocal(dm, DMPlexTSComputeIFunctionFEM, &user);
DMTSSetIJacobianLocal(dm, DMPlexTSComputeIJacobianFEM, &user);
```
