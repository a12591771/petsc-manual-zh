(ch_unstructured)=

# DMPlex：非结构网格

本章介绍`DM`的子类`DMPLEX`。它使用户能够通过通用`DM`接口处理非结构网格，并利用该接口提供的层次结构和多物理场功能。`DMPLEX`旨在解决当前偏微分方程模拟代码中的一个重大问题：离散化与数据布局和求解器紧密耦合，导致无法在同一代码中切换离散化方法。这不仅妨碍了科学研究所必需的比较，也使得开发库（而非单体应用）成为不可能。

## 表示非结构网格

`DMPLEX`表示拓扑的主要优势在于，它对网格的各类组成部分一视同仁，例如单元、面、边和顶点。因此，接口既小巧简单，又灵活通用。这种设计也支持“维数无关编程”：同一算法可以不加修改地用于形状和维数各异的网格。

网格的所有组成部分（顶点、边、面和单元）都视为*点*（或网格实体），每个点由一个`PetscInt`标识。构建网格时，需要建立点与点之间的关联，尤其是指定点之间的“覆盖”关系。例如，一条边由其覆盖的两个顶点确定；一个三角形则可以由其覆盖的三条边（或三个顶点）确定。这种结构称为[Hasse图](http://en.wikipedia.org/wiki/Hasse_diagram)，它是一个有向无环图（DAG），通过覆盖关系表示胞腔复形。图中的边表示覆盖关系；该关系同时定义了一个偏序集（poset）。

例如，可以按{numref}`fig_doubletMesh`所示对双三角形网格进行编码：

:::{figure} /images/manual/dmplex_doublet_mesh.svg
:name: fig_doubletMesh

一个二维双三角形网格：两个三角形共享一条边。
:::

该网格也可以表示为{numref}`fig_doubletDAG`所示的DAG。

:::{figure} /images/manual/dmplex_doublet_dag.svg
:name: fig_doubletDAG

该二维双三角形网格的Hasse图，以DAG表示。
:::

使用PETSc API时，网格中的各个部分按顺序编号。在三维中，PETSc约定先编号单元，再编号顶点、面和边；在二维中，则先编号面，再编号顶点和边。按照{numref}`fig_doubletMesh`中的标记，对应的编号如下：

$$
f_0 \mapsto \mathtt{0}, f_1 \mapsto \mathtt{1}, \\ v_0 \mapsto \mathtt{2}, v_1 \mapsto \mathtt{3}, v_2 \mapsto \mathtt{4}, v_3 \mapsto \mathtt{5}, \\ e_0 \mapsto \mathtt{6}, e_1 \mapsto \mathtt{7}, e_2 \mapsto \mathtt{8}, e_3 \mapsto \mathtt{9}, e_4 \mapsto \mathtt{10}
$$

首先，声明网格中包含的点集：

```
DMPlexSetChart(dm, 0, 11);
```

这里的 *chart* 是一个半开区间（例如 $[0,11) = \{0,1,\ldots,10\}$），用于指定当前进程上定义网格点所用的索引范围。接下来定义覆盖关系，称为 *cone*；在 DAG 中，它对应入边。为正确预分配内存，先提供各点所需的空间大小：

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

然后设置各点的 cone（每个点都是一个整数，用来表示一个几何实体，如单元、面、边或顶点）：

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

也可以通过 `DMPlexSetSupportSize()` 和 `DMPlexSetSupport()` 设置对偶关系。不过，根据已提供的 `DMPlexSetConeSize()` 和 `DMPlexSetCone()` 信息，可以自动计算该关系，方法是调用：

```
DMPlexSymmetrize(dm);
```

这里的“对称化”是指对 DAG 进行对称化：每个点都记录其覆盖的点（cone），也记录覆盖它的点（support）。自动对称化会为 cone 中的点排序，但不会为 support 中的点排序。若要为 support 中的点指定顺序，可在对称化后调用 `DMPlexSetSupport()` 重设 support。

为提高查询效率，可以调用以下函数，为不同类型的点建立快速搜索结构和索引：

```
DMPlexStratify(dm);
```

### 查询DMPlex网格

创建 DMPlex 网格后，可以通过多种方式查询网格点之间的关系。最直接的是 `DMPlexGetCone()` 和 `DMPlexGetSupport()`：它们分别返回前面用于构造 DAG 的锥和支撑信息。

此外还有一些更高级的函数。`DMPlexGetTransitiveClosure()` 会递归返回给定点的传递锥或传递支撑中的所有点。
例如，对于一个单元，其传递锥包含该单元所“拥有”的面、边和顶点。类似地，顶点的传递支撑包含与该顶点“相接”的边、面和单元。

DMPlex 还提供逆向搜索函数。给定 DAG 中的一组点，`DMPlexGetJoin()` 返回这些点的支撑的交集。
例如，在完全插值的网格中，给定一对顶点，如果它们之间存在边，函数就会返回表示该边的点。
`DMPlexGetMeet()` 与 `DMPlexGetJoin()`[^meet-join-footnote] 相对：它返回这些输入点的锥的交集。
因此，若输入是一对边，且它们共享顶点，函数就会返回这些共享顶点。

`DMPlexGetMeet()` 和 `DMPlexGetJoin()` 使用锥与支撑进行搜索，因此搜索能力可能受限。例如，在完全插值的网格中，若输入点集由构成某个面的顶点组成，`DMPlexGetJoin()` 将无法找到该面，因为这些顶点的锥中只有边。`DMPlexGetFullJoin()` 提供更全面的搜索：它返回输入集中各点的*传递支撑*的交集。换言之，`DMPlexGetFullJoin()` 可用于寻找锥恰好包含输入点集的点，因此可以从顶点找到面或单元。
`DMPlexGetFullMeet()` 的作用类似，但返回输入集中各点的传递锥的交集；等价地说，它寻找支撑恰好包含输入点集的点。
相比 `DMPlexGetJoin()` 和 `DMPlexGetMeet()`，`DMPlexGetFullJoin()` 和 `DMPlexGetFullMeet()` 的计算开销显著更高，因此通常优先使用前者。

(subsec_pointorientations)=
## 网格点的定向

TODO：补充定向相关内容。

可能应该引用 Hapla，并概述其中的内容。

## 处理周期域

Plex 支持两种表示周期域的方式。默认方式是直接表示周期拓扑。这样可以保证所有拓扑查询都能正常进行，但在表示网格上的函数（例如坐标）时需要格外小心。另一种方式是使用非周期拓扑，同时通过该 DM 的局部到全局映射连接某些网格点。这种方式可以实现更一般的映射，例如部分扭转；但此时无法在周期边界上进行拓扑查询。

在默认方案下，调用 `DMLocalizeCoordinates()` 会创建第二个不连续坐标场；创建网格时通常会自动调用此函数。可通过 `DMGetCellCoordinates()` 和 `DMGetCellCoordinatesLocal()` 访问该坐标场中的值。Plex 还提供了便捷函数 `DMPlexGetCellCoordinates()`，可根据网格的周期性正确提取单元坐标。用法示例如下：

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

## 使用 PetscSection 关联网格与数据：

`PetscSection` 用于描述网格与其关联数据之间的对应关系。具体而言，它为 DAG 中的每个网格实体分配一定数量的自由度。更多细节请参见 {any}`ch_petscsection`。下面以 {numref}`fig_doubletMesh` 中的网格为例，演示如何为单个场创建 `PetscSection`。对于连续 Galerkin $P_3$ 有限元方法，可以按如下方式布局数据，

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

`DMPlexGetHeightStratum()` 返回 DAG 中高度为指定值的所有点。由于这里的问题是二维的，边的高度为 1，顶点的高度为 2（单元的高度始终为 0）。也可以使用 `DMPlexGetDepthStratum()`，按 DAG 中的深度选取点。`DMPlexGetDepth(dm,&depth)` 返回 DAG 的深度，因此 `DMPlexGetDepthStratum(dm,depth-1-h,)` 与 `DMPlexGetHeightStratum(dm,h,)` 返回相同的点集。

对于 $P_3$ 单元，每个顶点有 1 个自由度，每条边内部有 2 个自由度（连同边两端的顶点，每条边共对应 4 个自由度，因此能够表示三次函数）；每个单元内部还有 1 个自由度，对应一个沿单元边界为零的泡函数。

接下来，可以按照此布局手动创建 PETSc 局部向量：

```
PetscSectionGetStorageSize(s, &n);
VecSetSizes(localVec, n, PETSC_DETERMINE);
VecSetFromOptions(localVec);
```

使用 `DMPLEX` 和 `PetscFE`（见下文）时，可以直接通过以下方式获取各个 section 及相关向量：

```
DMSetLocalSection(dm, s);
DMGetLocalVector(dm, &localVec);
DMGetGlobalVector(dm, &globalVec);
```

### DMPlex 特有的 PetscSection 特性：

以下特性内建于 `PetscSection`，但结合 `DMPLEX` 最容易理解其用途和用法。

#### 闭包：

`DMPlexGetTransitiveClosure()` 方法返回给定点的拓扑闭包中的所有点。这相当于有向无环图（DAG）Hasse 图中的传递闭包。默认情况下，传递闭包按 DAG 的广度优先顺序排列：先是 $k$ 维单元本身，然后是其锥中的 $(k-1)$ 维面，接着是这些面的锥中的 $(k-2)$ 维面，依此类推，直到顶点。

这样就确定了闭包中各点的顺序。若用一个 section 将每个点映射到一组自由度，就能据此确定该点闭包中自由度的顺序。若应用闭包置换，则会在整个自由度闭包生成后再对其置换。

`DMPlexVecGetClosure()` 根据局部 section 中的布局，按闭包顺序从局部向量中提取与给定点的闭包相关联的值。提取的数据依次按 section 字段、闭包中的点以及各点上的自由度排列。可使用 `PetscSectionSetClosurePermutation()` 直接更改闭包顺序；对于常见的重排方式，`DMPLEX` 还提供了辅助函数，例如 `DMPlexSetClosurePermutationTensor()` 和 `DMPlexSetClosurePermutationLexicographic()`。

如果一个点关联了多个自由度，就必须为它们规定顺序。局部 section 为这些自由度规定了规范顺序；但如果该点在闭包中带有定向信息，就必须相应地调整自由度顺序。关于实现这类变换的 `PetscSectionSym`，参见 {any}`subsec_symmetries`。

闭包信息可以附加到 `PetscSection`，以提高闭包信息查询的效率。可以直接调用 `PetscSectionSetClosureIndex()` 设置这些信息，也可以通过 `DMPlexCreateClosureIndex()` 为 `DMPLEX` 自动生成。

(subsec_symmetries)=
#### 对称性：在不同定向下访问数据

网格点的定向信息描述了一个网格点相对于另一个网格点的定向方式，但并未说明该点关联的自由度应如何随定向置换。相关信息由附加到 `PetscSection` 的 `PetscSectionSym` 对象提供。它将定向编号映射为该点自由度的置换索引。定向 0 表示规范定向，负定向表示反向。每个整数对应于该单元二面体群的一个元素。关于定向的更多信息，参见 {any}`subsec_pointorientations`。通常，使用 `PetscFE` 设置 Plex 时，PETSc 会自动处理这些信息的设置和使用。

#### 闭包置换：

可以指定 *k* 维单元自由度闭包的置换，使返回的数据采用比默认的广度优先搜索顺序更便于处理的排列。例如，对于四边形等张量单元，可以将闭包数据排列为字典序（即张量积顺序）。通常使用`DMPlexSetClosurePermutationTensor()`设置此类置换；也可以使用`PetscSectionSetClosurePermutation()`设置自定义置换。

## 使用DMPLEX和PetscFE的数据布局

给定离散化描述后，`DM`可以自动创建局部截面；例如，可以用`PetscFE`对象描述离散化。下面通过创建一个可从命令行配置的`PetscFE`来演示这一过程。该对象表示单个标量场，并通过`DMSetField()`添加到`DM`中。请求局部向量或全局向量时，`DM`会自动构建相应的局部截面和全局截面。

```
DMPlexIsSimplex(dm, &simplex);
PetscFECreateDefault(PETSC_COMM_SELF, dim, 1, simplex, NULL, -1, &fe);
DMSetField(dm, 0, NULL, (PetscObject) fe);
DMCreateDS(dm);
```

调用`DMSetField()`可声明该离散化包含一个编号为0的场，该场在`DMPlex`的每个点上都有一个自由度。要得到上面的$P_3$节，可以设置选项`-petscspace_degree 3`，也可以调用`PetscFECreateLagrange()`直接设置次数。

假设有一个$P_3$三角形，并调用`DMPlexVecGetClosure()`。该函数首先会检索闭包点及其定向：

$$
  \left\{c_0, o_{c0}, e_0, o_{e0}, e_1, o_{e1}, e_2, o_{e2}, v_0, 0, v_1, 0, v_2, 0\right\}
$$

顶点的定向均为0。设$o_{e0} = 0$、$o_{e1} = -1$、$o_{e2} = 0$。接着，我们按照此顺序，根据局部节从局部向量中提取相应的值。设该节的映射如下：

$$
\begin{tabular}{rccc}
 point & & 大小 & 偏移量 \\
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

这里的偏移量指向局部向量中的位置，而不是闭包数组中的位置。因此，得到的数组值为

$$
  \left\{ a_0, a_6, a_7, a_9, a_8, a_{10}, a_{11}, a_2, a_3, a_4 \right\}
$$

注意，$e_1$的方向为$-1$，因此对应的值顺序反转。


## 划分与排序

与`MatPartitioning`和`MatGetOrdering()`类似，`PetscPartitionerDMPlexPartition`和`DMPlexPermute`分别给出由稀疏矩阵定义的图的划分和排序结果，并将结果编码在`IS`中。不过，这里的图不是矩阵的邻接图，而是网格本身。网格完成划分和重排后，可以利用`PetscSection`的数据布局自动推导问题的划分或排序。

### 变量之间的相互影响

问题的雅可比矩阵描述了问题中各变量之间的影响关系。这种影响模式通常由计算网格和离散化共同决定。`DMCreateMatrix()`自动创建雅可比矩阵并进行适当的预分配时，必须计算这种模式。在`DMDA`中，影响模式（下文称为变量*邻接*）仅由模板决定，因为网格拓扑是笛卡尔结构，离散化也默认为有限差分。

在`DMPLEX`中，用户可以通过拓扑关系指定邻接，同时也有合理的默认设置。邻接模式由两个标志控制。第一个标志`useCone`决定变量是先与边界[^boundary-footnote]耦合、再与相邻实体耦合，还是按相反的顺序耦合。例如，在有限元中，变量与包含该网格点的相邻单元集合耦合，因此将此标志设为`useCone = PETSC_FALSE`。而在有限体积中，单元变量先与单元边界耦合，再与相邻单元耦合，因此将此标志设为`useCone = PETSC_TRUE`。第二个标志`useClosure`决定是否将上述邻接关系扩展到其传递闭包，还是仅考虑一层邻接。例如，在有限元中，单元内部与单元的整个边界耦合，因此将此标志设为`useClosure = PETSC_TRUE`。而在大多数有限体积方法中，单元只通过面耦合，不通过顶点耦合，因此将此标志设为`useClosure = PETSC_FALSE`。这种方法的优势在于灵活性：如果希望有限体积方法将某个顶点周围的所有单元耦合起来，只需将此标志改为`useClosure = PETSC_TRUE`。

## 评估残差

对于大多数离散化，残差或雅可比矩阵的评估大致包含以下步骤：

- 遍历网格，选取若干片段（通常彼此重叠），
- 从当前解向量中提取与这些片段相关的值，
- 计算各片段上的值，
- 将计算结果写入残差向量。

DMPlex将网格遍历例程选出的点集传递给数据提取例程，再由后者传回结果，从而将这些工作彼此分离。因此，负责在`Vec`中组织数据的`PetscSection`无需了解`DMPLEX`内部的网格结构。

最常见的网格遍历操作是求一个点的传递闭包，也就是沿 DAG 的覆盖关系求该点的传递闭包。换言之，闭包包含覆盖给定点（通常是单元）的所有点，以及覆盖这些点的所有点，依此类推。因此，二维单元的传递闭包包含边和顶点；三维单元的传递闭包则包含面、边和顶点。计算闭包时，可以采用任一方向的箭头。例如，在有限元计算中，我们对每个单元求积分，再将各单元的贡献累加到基函数系数上。离散地说，单元的闭包就是网格 DAG 中该单元点的传递闭包，其中每个点还带有方向信息。随后，可以使用 `PetscSection` 方法提取数据：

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

这种操作十分常见，因此我们提供了一个便捷方法：它会将值放入连续数组，并正确处理各网格点的方向信息：

```
const PetscScalar *values;
PetscInt           csize;

DMPlexVecGetClosure(dm, section, u, cell, &csize, &values);
// Do integral in quadrature loop putting the result into r[]
DMPlexVecRestoreClosure(dm, section, u, cell, &csize, &values);
DMPlexVecSetClosure(dm, section, residual, cell, &r, ADD_VALUES);
```

这种计算的一个简单示例见 `DMComputeL2Diff_Plex()`（<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/plex/plexfem.c.html#DMComputeL2Diff_Plex">源代码</a>）。
请注意，上述代码不依赖单元类型或网格维数，因此无需修改，就能用于多面体单元、混合网格和任意维数的网格。我们还可以反转覆盖关系，使代码适用于有限体积方法；这类方法需要为每个面获取相邻单元的数据：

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

这种计算见<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/ts/tutorials/ex11.c.html">TS 教程 ex11</a>。

## 使用 HDF5 保存和加载 DMPlex 数据

PETSc支持将表示网格的`DMPLEX`、表示网格数据布局的`PetscSection`，以及按这些布局定义的`Vec`保存到HDF5文件，也支持从文件中加载这些对象。保存和加载时使用的进程数可以不同。

### 保存

保存`DM`数据最简单的方法是使用选项，只需在代码中加入：

```
DMViewFromOptions(dm, NULL, "-dm_view");
VecViewFromOptions(vec, NULL, "-vec_view")
```

然后在命令行中指定相应选项：

```console
$ ./myprog -dm_view hdf5:myprog.h5 -vec_view hdf5:myprog.h5::append
```

可以使用选项前缀分别控制各个字段的保存和加载。若要进行更精细的控制，也可以显式创建相关的PETSc对象。要将数据保存到`example.h5`，首先创建一个类型为`PETSCVIEWERHDF5`、以`FILE_MODE_WRITE`模式打开的`PetscViewer`：

```
PetscViewer  viewer;

PetscViewerHDF5Open(PETSC_COMM_WORLD, "example.h5", FILE_MODE_WRITE, &viewer);
```

由于`dm`是表示网格的`DMPLEX`对象，我们先将其命名为“plexA”，再保存：

```
PetscObjectSetName((PetscObject)dm, "plexA");
PetscViewerPushFormat(viewer, PETSC_VIEWER_HDF5_PETSC);
DMView(dm, viewer);
PetscViewerPopFormat(viewer);
```

调用`DMView()`等价于执行以下一系列操作：

```
DMPlexTopologyView(dm, viewer);
DMPlexCoordinatesView(dm, viewer);
DMPlexLabelsView(dm, viewer);
```

如果没有显式设置*网格名称*，则使用默认名称。上例使用`PETSC_VIEWER_HDF5_PETSC`格式保存网格的完整表示，其中也包括附加到网格点的全局点编号。本例中，所有全局点编号构成集合$X = [0, 11)$。

要保存数据布局`s`，必须将其封装在`DM`对象中。这里，我们调用`DMClone()`创建封装该布局的`DM`对象`sdm`，将其命名为“dmA”，把`s`附加到`sdm`，然后保存：

```
DMClone(dm, &sdm);
PetscObjectSetName((PetscObject)sdm, "dmA");
DMSetLocalSection(sdm, s);
DMPlexSectionView(dm, viewer, sdm);
```

如果没有显式设置*dm名称*，则使用默认名称。除了调用`DMClone()`，也可以新建一个`DMSHELL`对象来关联`s`。`DMPlexSectionView()`的第一个参数是表示网格的`DMPLEX`对象，第三个参数是承载待保存数据布局的`DM`对象。通常，这两个参数指向不同的对象：前者使用*网格名称*，后者使用*dm名称*。这些名称用于构建HDF5文件中的组结构。数据布局中的点与网格中的点相对应，因此也可以用集合$X$中的全局点编号标记。`DMPlexSectionView()`会将这些标记与数据布局一并保存。这样，分别加载网格和数据布局后，就能通过比较全局点编号，将数据布局中的点与网格中的点对应起来。

接下来，我们创建一个与`sdm`关联的局部向量，例如：

```
Vec  vec;

DMGetLocalVector(sdm, &vec);
```

设置`vec`的值后，将其命名为“vecA”，再保存：

```
PetscObjectSetName((PetscObject)vec, "vecA");
DMPlexLocalVectorView(dm, viewer, sdm, vec);
```

全局向量也可以用相同的方式保存，只需稍作修改。

保存完成后，使用以下调用销毁 `PetscViewer`：

```
PetscViewerDestroy(&viewer);
```

保存后，输出文件 "example.h5" 的内容如下：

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

### 使用新的并行 HDF5 格式保存

从 PETSc 3.19 开始，我们提供了一种新的并行 HDF5 格式。当前需要显式设置以下选项，才能使用该格式写入：

```
-dm_plex_view_hdf5_storage_version 3.0.0
```

存储版本会写入文件，并在加载时自动设置（如下文所述）。使用以下命令可以检查 HDF5 文件的存储版本：

```
$ h5dump -a /dmplex_storage_version example.h5
```

为便于实现、提高效率并实现良好的负载均衡，3.0.0 格式改变了网格拓扑的存储方式：现在将不同维度的网格实体分别存储，也就是将顶点、边、面和单元分开存储。`/topologies/<mesh_name>/topology` 的新结构如下：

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

组 `/topologies/<mesh_name>/topology/strata` 中，每个子组对应一个层深度（即维度）：顶点的深度为 0，单元的深度最高为 3。DAG 点（网格实体）的全局编号是隐式给出的：取该点在 `orientations`（或 `cone_sizes`）中的位置，再加上所在层的偏移量。层偏移量等于 `/topologies/<mesh_name>/topology/permutation` 所规定顺序中所有前置层的长度之和。此全局编号与旧版本数据集 `topology/order` 中的显式编号兼容。

对于深度为 `s`、索引为 `i` 的 DAG 点，`cone_sizes[i]` 给出该点的锥大小，即与之相邻且深度为 `s-1` 的实体数。令 `o = sum(cone_sizes[0:i]])`（Python 语法），则组成该锥的点由 `cones[o:o+cone_sizes[i]]` 给出，其编号相对于深度为 `s-1` 的层。`orientations[i]` 中存储的是该锥相对于点 `i` 的定向。

### 加载

要从文件 `example.h5` 加载数据，先创建一个类型为 `PETSCVIEWERHDF5`、以 `FILE_MODE_READ` 模式打开的 `PetscViewer`：

```
PetscViewerHDF5Open(PETSC_COMM_WORLD, "example.h5", FILE_MODE_READ, &viewer);
```

然后创建一个 `DMPLEX` 对象，将其*网格名称*设为 "plexA"，再按如下方式加载网格：

```
DMCreate(PETSC_COMM_WORLD, &dm);
DMSetType(dm, DMPLEX);
PetscObjectSetName((PetscObject)dm, "plexA");
PetscViewerPushFormat(viewer, PETSC_VIEWER_HDF5_PETSC);
DMLoad(dm, viewer);
PetscViewerPopFormat(viewer);
```

这里同样使用了 `PETSC_VIEWER_HDF5_PETSC` 格式。若要更精细地控制加载过程，可以将一次性加载调用替换为以下两步：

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

`DMPlexTopologyLoad()` 返回的 `sfO` 是一个
`PetscSF`，用于将 $X$ 中的数据传递到加载的网格 `dm` 上。
这个 `PetscSF` 根据网格点随附的全局点编号标签构造。

刚加载的 `DMPLEX` 网格可能分布不符合需求，因此通常会调用
`DMPlexDistribute()` 重新分布网格，例如：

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

注意，新的 `DMPLEX` 不会自动继承*网格名称*，因此需要再次将其命名为 "plexA"。`sfDist` 是一个 `PetscSF`，用于将加载的网格映射到重新分布后的网格。将 `sfDist` 与 `sfO` 复合后，得到的 `sf` 就能将 $X$ 直接映射到重新分布后的网格。

然后，我们使用 `DMClone()` 创建一个新的 `DM` `sdm`，将其命名为 "dmA"，并按如下方式将磁盘上的数据布局加载到 `sdm`：

```
PetscSF  globalDataSF, localDataSF;

DMClone(dm, &sdm);
PetscObjectSetName((PetscObject)sdm, "dmA");
DMPlexSectionLoad(dm, viewer, sdm, sf, &globalDataSF, &localDataSF);
```

也可以创建新的 `DMSHELL` 对象，而不使用 `DMClone()`。
磁盘上的数据布局为每个点都附有其在 $X$ 中的全局点编号。
`DMPlexSectionLoad()` 会据此在内部构造一个 `PetscSF`，将磁盘上的数据布局映射到 $X$。再将这个 `PetscSF` 与 `sf` 复合，`DMPlexSectionLoad()` 就能构造另一个 `PetscSF`，将磁盘上的数据布局直接映射到重新分布后的网格。随后，该函数会在重新分布后的网格上重建数据布局 `s`，并将其附加到 `sdm`。该函数返回的 `globalDataSF` 和 `localDataSF` 是两个 `PetscSF`，可用于将磁盘上的向量数据迁移到定义在 `sdm` 上的局部或全局 `Vec` 中。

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

其中，`localDataSF` 用于将磁盘上的向量数据迁移到定义在 `sdm` 上的局部 `Vec`。只需稍作改动，也可以用相同方式将磁盘向量加载到与 `sdm` 关联的全局向量中。

加载后，我们用以下方式销毁 `PetscViewer`：

```
PetscViewerDestroy(&viewer);
```

上述机制可在分布式内存并行环境中无缝运行；保存和加载数据时使用的进程数甚至可以不同。更完整的示例见<a href="PETSC_DOC_OUT_ROOT_PLACEHOLDER/src/dm/impls/plex/tutorials/ex12.c.html">DMPlex Tutorial ex12</a>。

(dm_adaptor_table)=

## 基于度量的网格自适应

`DMPLEX` 支持基于*黎曼度量框架*进行网格自适应。其基本思想是在网格生成过程中引入黎曼度量空间，由度量空间决定网格分辨率在计算区域内的分布。重网格器利用这一信息变换网格，使其在度量空间中成为*单位网格*：每个网格单元映射到度量空间后，其各条边的长度均为单位长度。

基于度量的网格自适应的一项主要优势是支持完全各向异性的重网格，即可以控制自适应网格单元的形状、方向和大小。这对于对流占优或具有方向相关性的数值问题尤其有用。

有关基于度量的各向异性网格自适应的更多详细信息，请参见{cite}`alauzet2010`。

基于度量的网格自适应需要两个主要要素：输入网格（即`DMPLEX`）和黎曼度量。PETSc假设度量是分片线性的，并在单元边界上连续。可以使用以下例程创建这样的度量：

```
DMPlexMetricCreate(DM dm, PetscInt field, Vec *metric);
```

度量必须是对称正定的，才能正确定义距离。可以使用以下例程检查并确保这一点：

```
DMPlexMetricEnforceSPD(DM dm, Vec metricIn, PetscBool restrictSizes, PetscBool restrictAnisotropy, Vec metricOut, Vec determinant);
```

该例程还可用于限制度量的大小（即单元尺寸），指定其允许的最小值和最大值，并限制最大各向异性。可通过以下方式设置这些限制：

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

组合两个度量的一种简单方法是逐项取平均。另一种方法是对它们求*交*，即在每个方向上都选取细化程度更高的度量。PETSc提供以下例程执行这些操作：

```
DMPlexMetricAverage(DM dm, PetscInt numMetrics, PetscReal weights[], Vec metrics[], Vec metricAvg);
DMPlexMetricIntersection(DM dm, PetscInt numMetrics, Vec metrics[], Vec metricInt);
```

组合度量前，必须确保它们采用相同的缩放方式。缩放还可用于近似控制自适应网格中的顶点数量。PETSc通过$L^p$归一化框架和以下例程实现这一点：

```
DMPlexMetricNormalize(DM dm, Vec metricIn, PetscBool restrictSizes, PetscBool restrictAnisotropy, Vec metricOut, Vec determinant);
```

归一化有两个重要参数：归一化阶数$p$和目标度量复杂度。目标度量复杂度类似于网格的顶点数量。可使用以下例程设置这两个参数：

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

Mmg是串行软件包，ParMmg则是其MPI版本。目前不支持表面网格生成；ParMmg仅适用于三维问题，而Mmg可用于二维和三维问题。Pragmatic、Mmg和ParMmg可通过以下命令行参数指定

```
-dm_adaptor (pragmatic|mmg|parmmg)
```

构建度量后，可调用以下例程执行基于度量的网格自适应：

```
DMAdaptMetric(DM dm, Vec metric, DMLabel bdLabel, DMLabel rgLabel, DM dmAdapt);
```

其中，`bdLabel`和`rgLabel`分别指定自适应过程中要保留的边界标签和内部标签。

```{rubric} 脚注
```

[^boundary-footnote]: 在三维中，单元（有时也称为元素）的边界由其面构成；面的边界由其边构成；边的边界则是两个顶点。

[^meet-join-footnote]: “meet”和“join”这两个术语源自[格](https://en.wikipedia.org/wiki/Lattice_(order))上的[交与并运算](https://en.wikipedia.org/wiki/Join_and_meet)。网格的Hasse图可视为一个偏序集（格），其中各点按深度构成偏序关系。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
