(ch_network)=

# 网络

`DMNETWORK` 类提供了用于表示一般非结构化网络的抽象，例如通信网络、电网、计算机网络、交通网络、电路、图等。

## 应用流程

使用 `DMNETWORK` 的应用程序代码的一般流程如下：

1. 创建一个网络对象。

   ```
   DMNetworkCreate(MPI_Comm comm, DM *dm);
   ```

2. 创建组件并将其注册到网络。一个“组件”
   是网络的顶点/边处所需的特定应用数据，
   用于其残差计算。例如，组件可以是
   电路应用中的电阻器/电感器数据、用于
   图问题的边权重，或电网的发电机/输电线路数据。
   通过调用以下函数注册组件：

   ```
   DMNetworkRegisterComponent(DM dm, const char *name, size_t size, PetscInt *compkey);
   ```

   其中，`name` 是组件名称，`size` 是
   组件数据的大小，而 `compkey` 是一个整数键，可用于
   在顶点或边处设置/获取该组件。

3. 一个 `DMNETWORK` 可以由一个或多个物理子网络组成。每个子网络都有自己的数学模型。当
   使用多个子网络时，可以（可选地）提供
   子网络之间的耦合信息。也就是说，在多个子网络之间*共享*的顶点；边只能属于单个子网络。子网络
   数量通过调用以下函数设置：

   ```
   DMNetworkSetNumSubNetworks(DM dm, PetscInt nsubnet, PetscInt Nsubnet);
   ```

   其中，`nsubnet` 和 `Nsubnet` 是子网络的局部和全局数量。

4. 通过调用以下函数将子网络添加到网络：

   ```
   DMNetworkAddSubnetwork(DM dm, const char* name, PetscInt ne, PetscInt edgelist[], PetscInt *netnum);
   ```

   其中 `name` 是子网络名称，`ne` 是该子网络上的局部边数，`edgelist` 是该子网络的连接关系。
   输出 `netnum` 是子网络在网络中的全局编号。
   `edgelist` 的每个元素都是一个大小为 `2*ne` 的整数数组，
   包含该子网络的边连接关系。

   例如，考虑一个由 2 个子网络组成的网络，这些子网络
   相互耦合。该网络的拓扑信息
   如下：

   子网络 0：v0 — v1 — v2 — v3

   子网络 1：v1 — v2 — v0

   这两个子网络通过将子网络 0 的顶点 0 与子网络 1 的顶点 2 合并而耦合。

   该网络的

   `edgelist`

    边列表为

   edgelist[0] = {0,1,1,2,2,3}

   edgelist[1] = {1,2,2,0}

   通过调用以下函数完成耦合：

   ```
   DMNetworkAddSharedVertices(DM dm, PetscInt anet, PetscInt bnet, PetscInt nsv, PetscInt asv[], PetscInt bsv[]);
   ```

   其中 `anet` 和 `bnet` 是由 `DMNetworkAddSubnetwork()` 返回的第一个和第二个子网络全局编号，
   `nsv` 是两个子网络共享的顶点数，`asv` 和 `bsv` 是子网络 `anet` 和 `bnet` 中的顶点索引。

5. 下一步是让 `DMNETWORK` 创建
   网络的裸布局（图），通过调用。

   ```
   DMNetworkLayoutSetUp(DM dm);
   ```

6. 完成上述步骤后，网络图已建立，但
   尚未关联任何物理内容。这通过添加组件
   并设置顶点和边上的变量数来完成。

   通过调用以下函数将组件和变量数添加到顶点/边：

   ```
   DMNetworkAddComponent(DM dm, PetscInt p, PetscInt compkey, void* compdata, PetscInt nvar)
   ```

   其中 `p` 是网络顶点/边点，其范围由
   `DMNetworkGetVertexRange()`/`DMNetworkGetEdgeRange()`、`DMNetworkGetSubnetwork()` 或 `DMNetworkGetSharedVertices()` 获得；
   `compkey` 是注册组件时返回的组件键
   （`DMNetworkRegisterComponent()`）；`compdata` 保存
   该组件的数据；而 `nvar` 是在此网络点处与所添加组件关联的变量数。`DMNETWORK` 支持设置多个组件
   于一个顶点/边处。在共享顶点处，`DMNETWORK` 目前要求该顶点的所有者进程添加所有组件和变量数。

   `DMNETWORK` 目前假定组件数据存储在
   连续的内存块中。因此，它不进行任何
   在组件数据分发之前/之后的打包/解包。
   任何此类序列化（打包/解包）都应由
   应用程序完成。

7. 设置网络内部数据结构。

   ```
   DMSetUp(DM dm);
   ```

8. 分发网络（还会移动附加到
   顶点/边上的组件）到多个处理器。

   ```
   DMNetworkDistribute(DM dm, const char partitioner[], PetscInt overlap, DM *distDM);
   ```

9. 将 `DM` 与 PETSc 求解器关联：

   ```
   KSPSetDM(KSP ksp, DM dm) or SNESSetDM(SNES snes, DM dm) or TSSetDM(TS ts, DM dm).
   ```

## 实用函数

`DMNETWORK` 提供了若干用于操作
网络的实用函数。最常用的函数包括：获取顶点/边的迭代器、

```
DMNetworkGetEdgeRange(DM dm, PetscInt *eStart, PetscInt *eEnd);
```

```
DMNetworkGetVertexRange(DM dm, PetscInt *vStart, PetscInt *vEnd);
```

```
DMNetworkGetSubnetwork(DM dm, PetscInt netnum, PetscInt *nv, PetscInt *ne, const PetscInt **vtx, const PetscInt **edge);
```

检查顶点的状态，

```
DMNetworkIsGhostVertex(DM dm, PetscInt p, PetscBool *isghost);
```

```
DMNetworkIsSharedVertex(DM dm, PetscInt p, PetscBool *isshared);
```

以及检索顶点/边组件变量的局部/全局索引，以便在向量/矩阵中插入元素，

```
DMNetworkGetLocalVecOffset(DM dm, PetscInt p, PetscInt compnum, PetscInt *offset);
```

```
DMNetworkGetGlobalVecOffset(DM dm, PetscInt p, PetscInt compnum, PetscInt *offsetg).
```

在网络应用中，经常需要查找与一个顶点相连的边或覆盖一条边的连接顶点。这些可以通过以下两个例程获得。

```
DMNetworkGetConnectedVertices(DM dm, PetscInt edge, const PetscInt *vertices[]);
```

```
DMNetworkGetSupportingEdges(DM dm, PetscInt vertex, PetscInt *nedges, const PetscInt *edges[]).
```

## 检索组件和变量数

在顶点/边处设置的组件及相应的变量数可以通过以下函数访问：

```
DMNetworkGetComponent(DM dm, PetscInt p, PetscInt compnum, PetscInt *compkey, void **component, PetscInt *nvar)
```

输入 `compnum` 是组件编号，输出 `compkey` 是由 `DMNetworkRegisterComponent()` 设置的键。访问并检索顶点处的组件和变量数的示例如下：

```
PetscInt Start,End,numcomps,key,v,compnum;
void *component;

DMNetworkGetVertexRange(dm, &Start, &End);
for (v = Start; v < End; v++) {
  DMNetworkGetNumComponents(dm, v, &numcomps);
  for (compnum=0; compnum < numcomps; compnum++) {
    DMNetworkGetComponent(dm, v, compnum, &key, &component, &nvar);
    compdata = (UserCompDataType)(component);
  }
}
```

上面的示例没有显式使用组件键。当不同顶点上设置了不同组件类型时会使用它。在这种情况下，`compkey` 用于区分组件类型。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
