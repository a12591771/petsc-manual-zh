(ch_unstructured)=

# DMPlex：非结构化网格

本章介绍`DMPLEX`，即`DM`的子类，它允许用户使用用于层次和多物理的通用`DM`接口处理非结构化网格（或网格）。`DMPLEX`的创建是为了解决当前所有PDE模拟代码中的一个巨大问题，即离散化与数据布局和求解器联系得如此紧密，以至于无法在同一代码中切换离散化。这不仅阻碍了科学研究所需的那类比较，而且使得库（相对于单体应用）的开发成为不可能。

## 表示非结构化网格

`DMPLEX`在表示拓扑方面的主要优势在于，它以相同的方式处理网格的所有不同部分，例如单元、面、边和顶点。这使接口保持小巧简单，同时保持灵活和通用。这也允许“维度无关编程”，这意味着同一算法可以不加修改地用于不同形状和维度的网格。

网格的所有部分（顶点、边、面和单元）都被视为*点*（或网格实体），每个点由
`PetscInt`。网格通过将点与其他点关联来构建，具体而言
在点之间指定“覆盖”关系。例如，一条边由被两个顶点覆盖来定义，而一个三角形可以由被三条边（甚至三个顶点）覆盖来定义。这种结构称为[Hasse Diagram](http://en.wikipedia.org/wiki/Hasse_diagram)，它是一个有向无环图（DAG），使用覆盖关系表示胞腔复形。图的边表示该关系，该关系还编码了一个偏序集（poset）。

例如，我们可以如{numref}`fig_doubletMesh`那样编码双三角形网格，

:::{figure} /images/manual/dmplex_doublet_mesh.svg
:name: fig_doubletMesh

一个二维双三角形网格，两个三角形共享一条边。
:::

它也可以表示为{numref}`fig_doubletDAG`中的DAG。

:::{figure} /images/manual/dmplex_doublet_dag.svg
:name: fig_doubletDAG

我们的二维双三角形网格的Hasse图，表示为DAG。
:::

为了使用PETSc API，我们连续编号网格各部分。PETSc在三维中的约定是先编号单元，然后顶点，然后面，然后边。在二维中，约定是编号面、顶点，然后边。按照{numref}`fig_doubletMesh`中的标签，这些编号是

$$
f_0 \mapsto \mathtt{0}, f_1 \mapsto \mathtt{1}, \\ v_0 \mapsto \mathtt{2}, v_1 \mapsto \mathtt{3}, v_2 \mapsto \mathtt{4}, v_3 \mapsto \mathtt{5}, \\ e_0 \mapsto \mathtt{6}, e_1 \mapsto \mathtt{7}, e_2 \mapsto \mathtt{8}, e_3 \mapsto \mathtt{9}, e_4 \mapsto \mathtt{10}
$$

首先，我们声明网格中存在的点集，

```
DMPlexSetChart(dm, 0, 11);
```

注意，这里的*chart*对应于一个半闭区间（例如
$[0,11) = \{0,1,\ldots,10\}$），指定我们希望使用的索引范围
以便定义当前rank上的点。我们然后定义覆盖关系，我们称之为*cone*，它们也是DAG中的入边。为了正确预分配，我们首先提供大小，

```
/* DMPlexSetConeSize(dm, point, number of points that cover the point); */
DMPlexSetConeSize(dm, 0, 3);
DMPlexSetConeSize(dm, 1, 3);
DMPlexSetConeSize(dm, 6, 2);
DMPlexSetConeSize(dm, 7, 2);
DMPlexSetConeSize(dm, 8, 2);
DMPlexSetConeSize(dm, 9, 2);
DMPlexSetConeSize(dm, 10, 2);
DMSetUp(dm);
```

然后提供点值（回想每个点是一个整数，表示单个几何实体：单元、面、边或顶点），

```
/* DMPlexSetCone(dm, point, [points that cover the point]); */
DMPlexSetCone(dm, 0, [6, 7, 8]);
DMPlexSetCone(dm, 1, [7, 9, 10]);
DMPlexSetCone(dm, 6, [2, 3]);
DMPlexSetCone(dm, 7, [3, 4]);
DMPlexSetCone(dm, 8, [4, 2]);
DMPlexSetCone(dm, 9, [4, 5]);
DMPlexSetCone(dm, 10, [5, 3]);
```

还有一个API用于提供对偶关系，使用
`DMPlexSetSupportSize()`和`DMPlexSetSupport()`，但这可以
使用提供的`DMPlexSetConeSize()`和`DMPlexSetCone()`信息自动计算，然后调用

```
DMPlexSymmetrize(dm);
```

这里的“对称化”是在DAG意义下。每个点知道它的覆盖（cone），每个点知道它覆盖什么（support）。注意，当使用自动对称化时，cone将有序，但support不会。用户可以在对称化后使用`DMPlexSetSupport()`重写support来强制其排序。

为了支持高效查询，我们为不同类型的点构建快速搜索结构和索引，使用

```
DMPlexStratify(dm);
```

### 查询DMPlex网格

一旦创建了DMPlex网格，有几种查询网格以确定不同网格点之间关系的方法。到目前为止最明显的函数是`DMPlexGetCone()`和`DMPlexGetSupport()`，它们只是返回上面给出的用于最初创建DAG的信息。

还有更高级的函数。
`DMPlexGetTransitiveClosure()`将递归返回给定点的cone/support中的所有点。
例如，给定一个单元，传递cone将包含由该单元“拥有”的面、边和顶点的点。类似地，一个顶点的传递support将返回“接触”该顶点的边、面和单元。

DMPlex还提供用于进行逆向搜索的函数。给定DAG中的一组点，`DMPlexGetJoin()`返回输入集合中每个点的support的交集。例如，在完全插值的网格中，给定一对作为顶点的点，如果存在这样的边，它将返回由这些顶点形成的边点。
`DMPlexGetMeet()`是`DMPlexGetJoin()`[^meet-join-footnote]的对立面；它返回每个输入点的cone的交集。
因此，如果输入点是一对边，如果它们共享任何顶点，它将返回这些边共享的顶点。

`DMPlexGetMeet()` 和 `DMPlexGetJoin()` 对锥与支撑的使用可能会限制搜索的实用性。例如，对于完全插值的网格，如果输入点集是构成一个面的顶点，则 `DMPlexGetJoin()` 将找不到该面，因为这些顶点的边才位于锥中。`DMPlexGetFullJoin()` 提供了更完整的搜索，它返回输入集中每个点的*传递*支撑的交集。通过使用传递支撑，`DMPlexGetFullJoin()` 也可以等价地描述为寻找其锥为输入点集的点。使用传递支撑允许从顶点发现面或单元。
`DMPlexGetFullMeet()` 作用类似，但返回输入集中每个点的传递锥的交集（或等价地，寻找其支撑为输入点集的点）。
使用限制性更强的 `DMPlexGetJoin()`/`DMPlexGetMeet()` 而不是 `DMPlexGetFullJoin()`/`DMPlexGetFullMeet()` 的原因是后者的代价显著更高。

(subsec_pointorientations)=
## 网格点定向

TODO：补充关于定向的内容。

可能应引用 Hapla 并总结其中的内容。

## 处理周期性

Plex 允许你以两种方式表示周期域。使用默认方案，可以直接表示周期拓扑。这确保所有拓扑查询都能得到满足，但随后在表示网格上的函数（例如坐标）时必须小心。第二种方法是使用非周期拓扑，但使用该 DM 的局部到全局映射连接某些网格点。这允许实现更一般的映射集，例如部分扭转，但周期边界上的拓扑查询将不再起作用。

对于默认方案，调用 `DMLocalizeCoordinates()`（通常在创建网格时自动发生）会创建第二个不连续的坐标场。这些值可使用 `DMGetCellCoordinates()` 和 `DMGetCellCoordinatesLocal()` 访问。Plex 提供了一种便捷方法 `DMPlexGetCellCoordinates()`，它根据网格的周期性正确地提取单元坐标。其用法示例如下：

```
const PetscScalar *array;
PetscScalar       *coords = NULL;
PetscInt           numCoords;
PetscBool          isDG;

PetscCall(DMPlexGetCellCoordinates(dm, cell, &isDG, &numCoords, &array, &coords));
for (PetscInt cc = 0; cc < numCoords/dim; ++cc) {
  if (cc > 0) PetscCall(PetscPrintf(PETSC_COMM_SELF, " -- "));
  PetscCall(PetscPrintf(PETSC_COMM_SELF, "("));
  for (PetscInt d = 0; d < dim; ++d) {
    if (d > 0) PetscCall(PetscPrintf(PETSC_COMM_SELF, ", "));
    PetscCall(PetscPrintf(PETSC_COMM_SELF, "%g", (double)PetscRealPart(coords[cc * dim + d])));
  }
  PetscCall(PetscPrintf(PETSC_COMM_SELF, ")"));
}
PetscCall(PetscPrintf(PETSC_COMM_SELF, "\n"));
PetscCall(DMPlexRestoreCellCoordinates(dm, cell, &isDG, &numCoords, &array, &coords));
```

## 使用 PetscSection 将网格连接到数据：

`PetscSection` 用于描述网格与关联到该网格的数据之间的连接。具体而言，它为 DAG 上的每个网格实体分配若干自由度。更多细节参见 {any}`ch_petscsection`。使用来自 {numref}`fig_doubletMesh` 的网格，我们给出一个为单个场创建 `PetscSection` 的示例。我们可以为连续 Galerkin $P_3$ 有限元方法布局数据，

```
PetscInt pStart, pEnd, cStart, cEnd, c, vStart, vEnd, v, eStart, eEnd, e;

DMPlexGetChart(dm, &pStart, &pEnd);
DMPlexGetHeightStratum(dm, 0, &cStart, &cEnd);   // cells
DMPlexGetHeightStratum(dm, 1, &eStart, &eEnd);   // edges
DMPlexGetHeightStratum(dm, 2, &vStart, &vEnd);   // vertices, equivalent to DMPlexGetDepthStratum(dm, 0, &vStart, &vEnd);
PetscSectionSetChart(s, pStart, pEnd);
for(c = cStart; c < cEnd; ++c)
    PetscSectionSetDof(s, c, 1);
for(v = vStart; v < vEnd; ++v)
    PetscSectionSetDof(s, v, 1);
for(e = eStart; e < eEnd; ++e)
    PetscSectionSetDof(s, e, 2); // two dof on each edge
PetscSectionSetUp(s);
```

`DMPlexGetHeightStratum()` 返回请求高度的所有点
在 DAG 中。由于该问题是二维的，边位于高度 1，顶点位于高度 2（单元始终位于高度 0）。也可以使用 `DMPlexGetDepthStratum()` 按 DAG 中的深度选择点。`DMPlexGetDepth(dm,&depth)` 返回 DAG 的深度，因此 `DMPlexGetDepthStratum(dm,depth-1-h,)` 返回与 `DMPlexGetHeightStratum(dm,h,)` 相同的值。

对于 $P_3$ 单元，每个顶点有一个自由度，每条边上有 2 个（因此包括顶点在内，每条边总共有 4 个自由度，从而能够重现三次函数），单元内部有 1 个自由度（即沿所有边为零的泡函数）。

现在可以使用此布局手动创建 PETSc 局部向量，

```
PetscSectionGetStorageSize(s, &n);
VecSetSizes(localVec, n, PETSC_DETERMINE);
VecSetFromOptions(localVec);
```

在使用 `DMPLEX` 和 `PetscFE`（见下文）时，只需使用以下方式即可获取 section（及相关向量）

```
DMSetLocalSection(dm, s);
DMGetLocalVector(dm, &localVec);
DMGetGlobalVector(dm, &globalVec);
```

### DMPlex 专用的 PetscSection 特性：

以下特性内建于 `PetscSection`。然而，其用法和目的最好通过 `DMPLEX` 来理解。

#### 闭包：

`DMPlexGetTransitiveClosure()` 方法返回给定点的拓扑闭包中的所有点。这等价于 Hasse 图中的传递闭包，而 Hasse 图是一个 DAG。默认的传递闭包顺序是在 DAG 上的广度优先顺序。这意味着先是 $k$ 单元本身，然后是其锥中的 $(k-1)$ 面，再是这些面的锥中的 $(k-2)$ 面，直到到达顶点。

这为闭包中的点提供了一种排序。如果我们使用 section 将每个点映射到一组自由度，那么我们就得到了该点闭包中自由度的一种排序。如果应用闭包置换，则在生成整个自由度闭包之后对其进行置换。

`DMPlexVecGetClosure()` 可以使用局部 section 中的布局，按闭包顺序从局部向量中提取与给定点闭包关联的值。这意味着数据首先按 section 字段排序，然后按闭包点排序，最后按该点上的自由度排序。闭包顺序可使用 `PetscSectionSetClosurePermutation()` 直接更改，但 `DMPLEX` 提供了用于常见重排序的辅助函数，例如 `DMPlexSetClosurePermutationTensor()` 和 `DMPlexSetClosurePermutationLexicographic()`。

如果一个点关联多个自由度，我们必须以某种方式对它们排序。局部 section 为这些自由度提供了规范顺序，但如果该点在闭包中具有定向，我们必须重新排序这些自由度以遵循该定向。参见 {any}`subsec_symmetries` 中关于实现这些变换的 `PetscSectionSym` 的讨论。

闭包信息可以附加到`PetscSection`，以便更高效地查询闭包信息。该信息既可以直接使用`PetscSectionSetClosureIndex()`方法设置，也可以针对`DMPLEX`通过`DMPlexCreateClosureIndex()`自动生成。

(subsec_symmetries)=
#### 对称性：从不同方向访问数据

虽然网格点定向信息指定了一个网格点相对于另一个网格点的定向方式，但它并未描述与该网格点相关联的自由度应如何针对该定向进行置换。此信息通过一个`PetscSectionSym`对象提供，该对象附加到`PetscSection`。它是一个从定向编号到该点上自由度置换索引的映射。定向0表示规范定向，负定向表示反转。每个整数映射到该单元的二面体群的一个成员。关于定向的更多信息在{any}`subsec_pointorientations`中给出。通常，此信息的设置和使用由PETSc在使用`PetscFE`设置Plex时自动处理。

#### 闭包置换：

可以指定k-单元的自由度闭包的一个置换。这允许以可能比默认（广度优先搜索）排序更高效处理的顺序返回数据。例如，对于四边形等张量单元，闭包数据可以置换为字典序（即张量积排序）。这最常通过`DMPlexSetClosurePermutationTensor()`完成。自定义置换可以使用`PetscSectionSetClosurePermutation()`设置。

## 使用DMPLEX和PetscFE的数据布局

`DM`在给定离散化描述（例如使用`PetscFE`对象）时可以自动创建局部截面。我们通过创建一个可从命令行配置的`PetscFE`来演示这一点。它是一个单一的标量场，并被添加到`DM`，使用`DMSetField()`。当请求局部或全局向量时，`DM`会自动构建局部和全局截面。

```
DMPlexIsSimplex(dm, &simplex);
PetscFECreateDefault(PETSC_COMM_SELF, dim, 1, simplex, NULL, -1, &fe);
DMSetField(dm, 0, NULL, (PetscObject) fe);
DMCreateDS(dm);
```

此处对`DMSetField()`的调用声明该离散化将具有一个整型标签为0的场，该场在`DMPlex`上的每个点处有一个自由度。为了得到上面的$P_3$节，我们可以要么给出选项`-petscspace_degree 3`，要么调用`PetscFECreateLagrange()`并直接设置次数。

假设我们有一个$P_3$三角形，并调用`DMPlexVecGetClosure()`。首先它将检索闭包点和方向

$$
  \left\{c_0, o_{c0}, e_0, o_{e0}, e_1, o_{e1}, e_2, o_{e2}, v_0, 0, v_1, 0, v_2, 0\right\}
$$

因为顶点只有0方向。假设$o_{e0} = 0$、$o_{e1} = -1$和$o_{e2} = 0$。现在我们使用局部节按此顺序提取局部向量值。假设节映射为

$$
\begin{tabular}{rccc}
 point & & size & offset \\
\hline
  $c_0$ & $\to$ & 1 & 0\\
  $e_0$ & $\to$ & 2 & 6 \\
  $e_1$ & $\to$ & 2 & 8 \\
  $e_2$ & $\to$ & 2 & 10 \\
  $v_0$ & $\to$ & 1 & 2 \\
  $v_1$ & $\to$ & 1 & 3 \\
  $v_2$ & $\to$ & 1 & 4 \\
\end{tabular}
$$

其中偏移量是进入局部向量的偏移，而不是闭包上的数组的偏移。那么我们将得到数组值

$$
  \left\{ a_0, a_6, a_7, a_9, a_8, a_{10}, a_{11}, a_2, a_3, a_4 \right\}
$$

注意$e_1$的值被反转，因为它具有方向$-1$。


## 划分与排序

以与`MatPartitioning`相同的方式，或者
`MatGetOrdering()`，给出由稀疏矩阵定义的图的划分或排序结果，
`PetscPartitionerDMPlexPartition`或`DMPlexPermute`被编码在
一个`IS`中。然而，该图不是矩阵的邻接图，而是网格本身。一旦网格被划分和重排序，来自`PetscSection`的数据布局可用于自动推导问题划分/排序。

### 变量之间的相互影响

问题的雅可比矩阵表示某些变量对问题中其他变量的影响。通常，这种影响模式由计算网格和离散化共同决定。`DMCreateMatrix()`在自动创建正确预分配的雅可比矩阵时必须计算该模式。在
`DMDA`中，影响模式，或我们将称之为变量
*邻接*，仅取决于模板，因为拓扑是笛卡尔
并且离散化隐式地是有限差分。

在`DMPLEX`中，我们允许用户以拓扑方式指定邻接，同时保持良好的默认值。该模式由两个标志控制。第一个标志`useCone`指示变量是先与其边界[^boundary-footnote]耦合，然后再与相邻实体耦合，还是相反。例如，在有限元中，变量与包含该网格点的相邻单元集合耦合，我们将该标志设置为`useCone = PETSC_FALSE`。相反，在有限体积中，单元变量首先与单元边界耦合，然后与邻居耦合，因此我们将该标志设置为`useCone = PETSC_TRUE`。第二个标志`useClosure`指示我们考虑上述邻居关系的传递闭包，还是仅考虑单层。例如，在有限元中，任何单元的整个边界都与内部耦合，我们将该标志设置为
`useClosure = PETSC_TRUE`。相反，在大多数有限体积方法中，
单元仅跨面耦合，而不通过顶点耦合，因此我们将该标志设置为`useClosure = PETSC_FALSE`。然而，该方法的强大之处在于其灵活性。如果我们想要一种耦合顶点周围所有单元的有限体积方法，我们可以通过更改为
`useClosure = PETSC_TRUE`.

## 评估残差

对大多数离散化，残差或雅可比的评估具有以下一般形式：

- 遍历网格，挑选出片段（通常重叠），
- 从当前解向量中提取一些值，这些值与这个
  片段相关联，
- 计算该片段的一些值，并
- 将这些值插入残差向量

DMPlex通过将点集从网格遍历例程传递到数据提取例程再传回，分离了这些不同的关注点。这样，`PetscSection`（其在`Vec`内部组织数据）不需要知道`DMPLEX`内部的网格的任何信息。

最常见的网格遍历是一个点的传递闭包，这恰好是DAG中使用覆盖关系的点的传递闭包。换句话说，传递闭包由覆盖给定点（通常是一个单元）的所有点，加上覆盖那些点的所有点等组成。因此在二维中，一个单元的传递闭包由边和顶点组成，而在三维中它由面、边和顶点组成。注意，可以通过将箭头定向为任一方向来计算此闭包。例如，在有限元计算中，我们计算每个单元上的积分，然后对基函数系数的贡献求和。单元的闭包可以离散地表示为网格DAG中单元点的传递闭包，其中每个点还具有方向。然后我们可以使用`PetscSection`方法检索数据，

```
PetscScalar *a;
PetscInt     numPoints, *points = NULL, p;

VecGetArrayRead(u,&a);
DMPlexGetTransitiveClosure(dm,cell,PETSC_TRUE,&numPoints,&points);
for (p = 0; p <= numPoints*2; p += 2) {
  PetscInt dof, off, d;

  PetscSectionGetDof(section, points[p], &dof);
  PetscSectionGetOffset(section, points[p], &off);
  for (d = 0; d <= dof; ++d) {
    myfunc(a[off+d]);
  }
}
DMPlexRestoreTransitiveClosure(dm, cell, PETSC_TRUE, &numPoints, &points);
VecRestoreArrayRead(u, &a);
```

此操作如此常见，以至于我们围绕它构建了一个便捷方法，该方法在连续数组中返回值，并正确考虑各种网格点的方向：

```
const PetscScalar *values;
PetscInt           csize;

DMPlexVecGetClosure(dm, section, u, cell, &csize, &values);
// Do integral in quadrature loop putting the result into r[]
DMPlexVecRestoreClosure(dm, section, u, cell, &csize, &values);
DMPlexVecSetClosure(dm, section, residual, cell, &r, ADD_VALUES);
```

这种计算的一个简单示例位于
`DMComputeL2Diff_Plex()`（<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/plex/plexfem.c.html#DMComputeL2Diff_Plex">source</a>）。
请注意，上述代码对单元类型或网格维度没有限制，因此它将适用于多面体单元、混合网格以及任意维度的网格，而无需更改。我们还可以反转覆盖关系，使代码适用于有限体积方法，其中我们希望每个面获得相邻单元的数据：

```
PetscScalar *a;
PetscInt     points[2*2], numPoints, p, dofA, offA, dofB, offB;

VecGetArray(u,  &a);
DMPlexGetTransitiveClosure(dm, cell, PETSC_FALSE, &numPoints, &points);
assert(numPoints == 2);
PetscSectionGetDof(section, points[0*2], &dofA);
PetscSectionGetDof(section, points[1*2], &dofB);
assert(dofA == dofB);
PetscSectionGetOffset(section, points[0*2], &offA);
PetscSectionGetOffset(section, points[1*2], &offB);
myfunc(a[offA], a[offB]);
VecRestoreArray(u, &a);
```

这种计算用于
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html">TS Tutorial ex11</a>.

## 使用HDF5保存和加载DMPlex数据

PETSc允许用户保存/加载表示网格的`DMPLEX`s，
表示网格上数据布局的`PetscSection`s，以及
将定义在数据布局上的`Vec`s与HDF5文件进行保存/加载，在
并行中，其中保存和加载可以使用不同数量的进程。

### 保存

保存`DM`数据的最简单方法是使用配置选项。这只需要代码

```
DMViewFromOptions(dm, NULL, "-dm_view");
VecViewFromOptions(vec, NULL, "-vec_view")
```

以及命令行选项

```console
$ ./myprog -dm_view hdf5:myprog.h5 -vec_view hdf5:myprog.h5::append
```

选项前缀可用于分别控制各种字段的保存和加载。然而，用户可以通过显式创建所涉及的PETSc对象来获得更细粒度的控制。要将数据保存到“example.h5”文件，我们可以首先创建`PetscViewer`（其类型为`PETSCVIEWERHDF5`，处于`FILE_MODE_WRITE`模式），如下：

```
PetscViewer  viewer;

PetscViewerHDF5Open(PETSC_COMM_WORLD, "example.h5", FILE_MODE_WRITE, &viewer);
```

由于`dm`是表示网格的`DMPLEX`对象，我们首先给它一个*网格名称*“plexA”，并将其保存为：

```
PetscObjectSetName((PetscObject)dm, "plexA");
PetscViewerPushFormat(viewer, PETSC_VIEWER_HDF5_PETSC);
DMView(dm, viewer);
PetscViewerPopFormat(viewer);
```

`DMView()`调用是以下序列的简写

```
DMPlexTopologyView(dm, viewer);
DMPlexCoordinatesView(dm, viewer);
DMPlexLabelsView(dm, viewer);
```

如果未显式设置*网格名称*，则使用默认名称。在上文中，使用了`PETSC_VIEWER_HDF5_PETSC`格式来保存网格的整个表示。此格式还保存附加到网格点的全局点编号。在此示例中，所有全局点编号的集合是$X = [0, 11)$。

数据布局`s`需要包装在`DM`对象中才能保存。这里，我们创建包装`DM`、`sdm`（使用`DMClone()`），给它一个*dm名称*“dmA”，将`s`附加到`sdm`，并将其保存为：

```
DMClone(dm, &sdm);
PetscObjectSetName((PetscObject)sdm, "dmA");
DMSetLocalSection(sdm, s);
DMPlexSectionView(dm, viewer, sdm);
```

如果未显式设置*dm名称*，则使用默认名称。在上文中，除了使用`DMClone()`之外，还可以创建一个新的`DMSHELL`对象来附加`s`。`DMPlexSectionView()`的第一个参数是表示网格的`DMPLEX`对象，第三个参数是携带我们希望保存的数据布局的`DM`对象。它们通常是两个不同的对象，前者带有*网格名称*，而后者带有*dm名称*。这些名称用于在HDF5文件中构建组结构。请注意，数据布局点与网格点相关联，因此它们中的每一个也可以在$X$中用全局点编号标记；`DMPlexSectionView()`将这些标记与数据布局本身一起保存，以便稍后分别加载网格和数据布局时，可以通过比较它们的全局点编号将前者的点与后者的点关联起来。

我们现在创建一个与`sdm`关联的局部向量，例如：

```
Vec  vec;

DMGetLocalVector(sdm, &vec);
```

设置 `vec` 的值后，我们将其命名为 "vecA" 并保存为：

```
PetscObjectSetName((PetscObject)vec, "vecA");
DMPlexLocalVectorView(dm, viewer, sdm, vec);
```

全局向量可以用完全相同的方式保存，只需做微小改动。

保存后，我们用以下方式销毁 `PetscViewer`：

```
PetscViewerDestroy(&viewer);
```

输出文件 "example.h5" 现在如下所示：

```
$ h5dump --contents example.h5
HDF5 "example.h5" {
FILE_CONTENTS {
 group      /
 group      /topologies
 group      /topologies/plexA
 group      /topologies/plexA/dms
 group      /topologies/plexA/dms/dmA
 dataset    /topologies/plexA/dms/dmA/order
 group      /topologies/plexA/dms/dmA/section
 dataset    /topologies/plexA/dms/dmA/section/atlasDof
 dataset    /topologies/plexA/dms/dmA/section/atlasOff
 group      /topologies/plexA/dms/dmA/vecs
 group      /topologies/plexA/dms/dmA/vecs/vecA
 dataset    /topologies/plexA/dms/dmA/vecs/vecA/vecA
 group      /topologies/plexA/labels
 group      /topologies/plexA/topology
 dataset    /topologies/plexA/topology/cells
 dataset    /topologies/plexA/topology/cones
 dataset    /topologies/plexA/topology/order
 dataset    /topologies/plexA/topology/orientation
 }
}
```

### 以新的并行 HDF5 格式保存

从 PETSc 3.19 开始，我们提供了一种支持并行加载的新格式。要以这种格式写入，目前需要使用该选项显式指定：

```
-dm_plex_view_hdf5_storage_version 3.0.0
```

存储版本存储在文件中，并在加载时自动设置（如下所述）。你可以使用以下方式检查 HDF5 文件的存储版本：

```
$ h5dump -a /dmplex_storage_version example.h5
```

为了实现简单高效以及良好的负载均衡，3.0.0 格式改变了网格拓扑的存储方式。不同的层（具有相同维度的网格实体集合；或顶点、边、面和单元）现在分开存储。`/topologies/<mesh_name>/topology` 的新结构如下：

```
$ h5dump --contents example.h5
HDF5 "example.h5" {
FILE_CONTENTS {
 ...
 group      /topologies/plexA/topology
 dataset    /topologies/plexA/topology/permutation
 group      /topologies/plexA/topology/strata
 group      /topologies/plexA/topology/strata/0
 dataset    /topologies/plexA/topology/strata/0/cone_sizes
 dataset    /topologies/plexA/topology/strata/0/cones
 dataset    /topologies/plexA/topology/strata/0/orientations
 group      /topologies/plexA/topology/strata/1
 dataset    /topologies/plexA/topology/strata/1/cone_sizes
 dataset    /topologies/plexA/topology/strata/1/cones
 dataset    /topologies/plexA/topology/strata/1/orientations
 group      /topologies/plexA/topology/strata/2
 dataset    /topologies/plexA/topology/strata/2/cone_sizes
 dataset    /topologies/plexA/topology/strata/2/cones
 dataset    /topologies/plexA/topology/strata/2/orientations
 group      /topologies/plexA/topology/strata/3
 dataset    /topologies/plexA/topology/strata/3/cone_sizes
 dataset    /topologies/plexA/topology/strata/3/cones
 dataset    /topologies/plexA/topology/strata/3/orientations
 }
}
```

组 `/topologies/<mesh_name>/topology/strata` 为每个层深度（维度；顶点为 0，单元最高为 3）包含一个子组。DAG 点（网格实体）具有隐式全局编号，由在 `orientations`（或 `cone_sizes`）中的位置加上层偏移给出。层偏移由按照 `/topologies/<mesh_name>/topology/permutation` 中存储的顺序计算的所有先前层的长度之和给出。此全局编号与先前版本中数据集 `topology/order` 的显式编号兼容。

对于索引为 `i`、深度为 `s` 的 DAG 点，`cone_sizes[i]` 给出该点的锥（深度为 `s-1` 的相邻实体集合）的大小。令 `o = sum(cone_sizes[0:i]])`（Python 语法）。形成锥的点随后由 `cones[o:o+cone_sizes[i]]` 给出（相对于深度 `s-1` 的编号）。锥相对于点 `i` 的方向随后存储在 `orientations[i]` 中。

### 加载

要从 "example.h5" 文件加载数据，我们创建一个 `PetscViewer`，其类型为 `PETSCVIEWERHDF5`，模式为 `FILE_MODE_READ`，如下：

```
PetscViewerHDF5Open(PETSC_COMM_WORLD, "example.h5", FILE_MODE_READ, &viewer);
```

然后我们创建一个 `DMPLEX` 对象，给它一个*网格名称* "plexA"，并按如下方式加载网格：

```
DMCreate(PETSC_COMM_WORLD, &dm);
DMSetType(dm, DMPLEX);
PetscObjectSetName((PetscObject)dm, "plexA");
PetscViewerPushFormat(viewer, PETSC_VIEWER_HDF5_PETSC);
DMLoad(dm, viewer);
PetscViewerPopFormat(viewer);
```

其中再次使用了 `PETSC_VIEWER_HDF5_PETSC` 格式。用户可以通过将单个加载调用替换为以下内容来获得更多控制：

```
PetscSF  sfO;

DMCreate(PETSC_COMM_WORLD, &dm);
DMSetType(dm, DMPLEX);
PetscObjectSetName((PetscObject)dm, "plexA");
PetscViewerPushFormat(viewer, PETSC_VIEWER_HDF5_PETSC);
DMPlexTopologyLoad(dm, viewer, &sfO);
DMPlexCoordinatesLoad(dm, viewer, sfO);
PetscViewerPopFormat(viewer);
```

由 `DMPlexTopologyLoad()` 返回的对象 `sfO` 是一个
`PetscSF`，它将 $X$ 前推到加载的网格，
`dm`；这个 `PetscSF` 是用全局点
编号标签构造的，这些标签是我们随网格点一起保存的。

由于刚加载的 `DMPLEX` 网格可能不具有所需的分布，通常使用以下方式重新分布网格以获得更好的分布：
`DMPlexDistribute()`，例如：

```
DM        distributedDM;
PetscInt  overlap = 1;
PetscSF   sfDist, sf;

DMPlexDistribute(dm, overlap, &sfDist, &distributedDM);
if (distributedDM) {
  DMDestroy(&dm);
  dm = distributedDM;
  PetscObjectSetName((PetscObject)dm, "plexA");
}
PetscSFCompose(sfO, sfDist, &sf);
PetscSFDestroy(&sfO);
PetscSFDestroy(&sfDist);
```

注意，新的 `DMPLEX` 不会自动继承*网格名称*，因此我们需要再次将其命名为 "plexA"。`sfDist` 是一个 `PetscSF`，它将加载的网格前推到重新分布的网格，因此，与 `sfO` 复合后，它形成 `PetscSF`，将 $X$ 直接前推到重新分布的网格，我们称之为 `sf`。

然后我们创建一个新的 `DM`、`sdm`，采用 `DMClone()`，给它一个 *dm 名称* "dmA"，并按如下方式将磁盘数据布局加载到 `sdm` 中：

```
PetscSF  globalDataSF, localDataSF;

DMClone(dm, &sdm);
PetscObjectSetName((PetscObject)sdm, "dmA");
DMPlexSectionLoad(dm, viewer, sdm, sf, &globalDataSF, &localDataSF);
```

其中我们也可以创建一个新的
`DMSHELL` 对象，而不是使用 `DMClone()`。
磁盘数据布局中的每个点都在 $X$ 中标记有全局点编号，`DMPlexSectionLoad()` 在内部构造一个 `PetscSF`，将磁盘数据布局前推到 $X$。将其与 `sf` 复合后，`DMPlexSectionLoad()` 在内部构造另一个 `PetscSF`，将磁盘数据布局直接前推到重新分布的网格。然后它在重新分布的网格上重建数据布局 `s`，并将其附加到 `sdm`。此函数返回的对象，
`globalDataSF` 和 `localDataSF` 是 `PetscSF`，可以
用于将磁盘向量数据迁移到局部和全局
`Vec`，定义在 `sdm` 上。

我们现在创建一个与 `sdm` 关联的局部向量，例如：

```
Vec  vec;

DMGetLocalVector(sdm, &vec);
```

然后我们将 `vec` 命名为 "vecA"，并按如下方式将磁盘向量加载到 `vec` 中：

```
PetscObjectSetName((PetscObject)vec, "vecA");
DMPlexLocalVectorLoad(dm, viewer, sdm, localDataSF, localVec);
```

其中 `localDataSF` 知道如何将磁盘向量数据迁移到一个局部 `Vec`，其定义在 `sdm` 上。磁盘向量可以加载到与以下对象关联的全局向量中：
`sdm`，方式完全相同，只需做微小改动。

加载后，我们用以下方式销毁 `PetscViewer`：

```
PetscViewerDestroy(&viewer);
```

上述基础设施在分布式内存并行设置中无缝工作，在这种设置中，甚至可以保存和加载使用不同数量的进程；更全面的示例见
<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/plex/tutorials/ex12.c.html">DMPlex Tutorial ex12</a>.

(dm_adaptor_table)=

## 基于度量的网格自适应

`DMPLEX` 支持使用*黎曼度量框架*进行网格自适应。
其思想是在网格生成器内使用黎曼度量空间。度量空间决定网格分辨率应如何在区域内分布。利用此信息，重网格器对网格进行变换，使其在度量空间中观察时为*单位网格*。也就是说，其每个单元在从欧几里得空间到度量空间的映射下的像都具有单位长度的边。

基于度量的网格自适应的一个主要优点是它允许完全各向异性的重网格。也就是说，它提供了一种控制自适应网格中单元的形状和方向以及它们的大小的方法。这对于对流主导和方向依赖的问题特别有用。

有关基于度量的各向异性网格自适应的更多详细信息，请参见{cite}`alauzet2010`。

基于度量的网格自适应的两个主要要素是输入网格
（即`DMPLEX`）和黎曼度量。PETSc中的实现假设
度量是分段线性的，并且在单元边界上连续。这样的对象可以使用例程创建

```
DMPlexMetricCreate(DM dm, PetscInt field, Vec *metric);
```

度量必须是对称正定的，以便可以正确定义距离。这可以使用以下方法检查

```
DMPlexMetricEnforceSPD(DM dm, Vec metricIn, PetscBool restrictSizes, PetscBool restrictAnisotropy, Vec metricOut, Vec determinant);
```

该例程还可用于强制最小和最大容忍度量大小（即单元尺寸），以及最大各向异性。这些量可以使用以下方式指定

```
DMPlexMetricSetMinimumMagnitude(DM dm, PetscReal h_min);
DMPlexMetricSetMaximumMagnitude(DM dm, PetscReal h_max);
DMPlexMetricSetMaximumAnisotropy(DM dm, PetscReal a_max);
```

或命令行参数

```
-dm_plex_metric_h_min h_min
-dm_plex_metric_h_max h_max
-dm_plex_metric_a_max a_max
```

组合两个度量的一种简单方法是逐项平均它们。另一种是*相交*它们，这相当于在每个方向上选择最大细化级别。这些操作在PETSc中可通过以下例程使用

```
DMPlexMetricAverage(DM dm, PetscInt numMetrics, PetscReal weights[], Vec metrics[], Vec metricAvg);
DMPlexMetricIntersection(DM dm, PetscInt numMetrics, Vec metrics[], Vec metricInt);
```

然而，在组合度量之前，重要的是它们以相同的方式进行缩放。缩放还允许用户（近似地）控制自适应网格中的顶点数量。这通过使用$L^p$归一化框架以及例程来实现

```
DMPlexMetricNormalize(DM dm, Vec metricIn, PetscBool restrictSizes, PetscBool restrictAnisotropy, Vec metricOut, Vec determinant);
```

归一化有两个重要参数：归一化阶数
$p$和目标度量复杂度，后者类似于顶点数量。
它们使用以下方式控制

```
DMPlexMetricSetNormalizationOrder(DM dm, PetscReal p);
DMPlexMetricSetTargetComplexity(DM dm, PetscReal target);
```

或命令行参数

```console
-dm_plex_metric_p p
-dm_plex_metric_target_complexity target
```

PETSc中提供了两种不同的基于度量的网格自适应工具：

- [Pragmatic](https://meshadaptation.github.io/)；
- [Mmg/ParMmg](https://www.mmgtools.org/)。

Mmg是一个串行包，而ParMmg是MPI版本。请注意，目前不支持表面网格划分，并且ParMmg仅适用于三维。Mmg可用于二维和三维问题。Pragmatic、Mmg和ParMmg可以通过命令行参数指定

```
-dm_adaptor (pragmatic|mmg|parmmg)
```

一旦构建了度量，就可以使用例程来执行基于度量的网格自适应

```
DMAdaptMetric(DM dm, Vec metric, DMLabel bdLabel, DMLabel rgLabel, DM dmAdapt);
```

其中`bdLabel`和`rgLabel`分别是在自适应过程中要保留的边界标签和内部标签。

```{rubric} 脚注
```

[^boundary-footnote]: 在三维中，单元（有时称为元素）的边界是其面，面的边界是其边，边的边界是两个顶点。

[^meet-join-footnote]: 术语“meet”和“join”源自 [operations](https://en.wikipedia.org/wiki/Join_and_meet) on a [lattice](https://en.wikipedia.org/wiki/Lattice_(order))。网格的 Hasse 图可以看作一个偏序集（格），其中点按其深度偏序。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
