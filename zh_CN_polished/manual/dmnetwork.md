(ch_network)=

# 网络

`DMNETWORK` 类提供了一套抽象机制，用于表示各种非结构化网络，例如通信网络、电网、计算机网络、交通网络、电路和图等。

## 应用流程

使用 `DMNETWORK` 编写应用程序时，一般遵循以下流程：

1. 创建一个网络对象。

   ```
   DMNetworkCreate(MPI_Comm comm, DM *dm);
   ```

2. 创建组件并将其注册到网络。组件是与网络顶点或边关联的应用特定数据，用于计算残差。例如，组件可以是电路应用中的电阻器或电感器数据、图问题中的边权重，或电网中的发电机或输电线路数据。调用以下函数注册组件：

   ```
   DMNetworkRegisterComponent(DM dm, const char *name, size_t size, PetscInt *compkey);
   ```

   其中，`name` 是组件名称，`size` 是组件数据的大小，`compkey` 是整数键，可用于设置或获取顶点或边上的组件。

3. 一个 `DMNETWORK` 可以包含一个或多个物理子网络，每个子网络都有自己的数学模型。使用多个子网络时，可以选择提供子网络间的耦合信息，即指出哪些顶点由多个子网络共享。边只能属于一个子网络。子网络的数量通过调用以下函数设置：

   ```
   DMNetworkSetNumSubNetworks(DM dm, PetscInt nsubnet, PetscInt Nsubnet);
   ```

   其中，`nsubnet` 和 `Nsubnet` 是子网络的局部和全局数量。

4. 调用以下函数将子网络添加到网络中：

   ```
   DMNetworkAddSubnetwork(DM dm, const char* name, PetscInt ne, PetscInt edgelist[], PetscInt *netnum);
   ```

   其中，`name` 是子网络名称，`ne` 是该子网络的局部边数，`edgelist` 给出该子网络的边连接关系。
   输出参数 `netnum` 是子网络在网络中的全局编号。
   `edgelist` 中的每个元素都是一个大小为 `2*ne` 的整数数组，
   存储该子网络的边连接关系。

   例如，考虑由两个相互耦合的子网络组成的网络，其拓扑结构如下：

   子网络 0：v0 — v1 — v2 — v3

   子网络 1：v1 — v2 — v0

   两个子网络通过合并子网络 0 的顶点 0 和子网络 1 的顶点 2 实现耦合。

   该网络的

   `edgelist`

   为

   edgelist[0] = {0,1,1,2,2,3}

   edgelist[1] = {1,2,2,0}

   通过调用以下函数完成耦合：

   ```
   DMNetworkAddSharedVertices(DM dm, PetscInt anet, PetscInt bnet, PetscInt nsv, PetscInt asv[], PetscInt bsv[]);
   ```

   其中，`anet` 和 `bnet` 分别是 `DMNetworkAddSubnetwork()` 返回的两个子网络的全局编号，
   `nsv` 是这两个子网络共享的顶点数，`asv` 和 `bsv` 分别给出子网络 `anet` 和 `bnet` 中对应共享顶点的索引。

5. 调用以下函数，让 `DMNETWORK` 创建网络的基本布局（图）：

   ```
   DMNetworkLayoutSetUp(DM dm);
   ```

6. 完成上述步骤后，网络图已建立，但尚未关联物理模型。接下来添加组件，并设置顶点和边上的变量数。

   调用以下函数，可将组件及其变量数添加到顶点或边：

   ```
   DMNetworkAddComponent(DM dm, PetscInt p, PetscInt compkey, void* compdata, PetscInt nvar)
   ```

   其中，`p` 是网络中的顶点或边对应的点，其取值范围可通过 `DMNetworkGetVertexRange()`/`DMNetworkGetEdgeRange()`、`DMNetworkGetSubnetwork()` 或 `DMNetworkGetSharedVertices()` 获取；`compkey` 是注册组件时由 `DMNetworkRegisterComponent()` 返回的组件键；`compdata` 指向组件数据；`nvar` 是该网络点上与此组件关联的变量数。`DMNETWORK` 支持在同一顶点或边上设置多个组件。对于共享顶点，`DMNETWORK` 目前要求由该顶点的所有者进程添加所有组件并设置变量数。

   `DMNETWORK` 目前假定组件数据存储在连续的内存块中，因此在分发组件数据前后都不会对其进行打包或解包。任何此类序列化操作（打包/解包）都应由应用程序完成。

7. 设置网络内部数据结构。

   ```
   DMSetUp(DM dm);
   ```

8. 将网络分发到多个处理器；分发时也会移动附加在顶点或边上的组件。

   ```
   DMNetworkDistribute(DM dm, const char partitioner[], PetscInt overlap, DM *distDM);
   ```

9. 将 `DM` 与 PETSc 求解器关联：

   ```
   KSPSetDM(KSP ksp, DM dm) or SNESSetDM(SNES snes, DM dm) or TSSetDM(TS ts, DM dm).
   ```

## 辅助函数

`DMNETWORK` 提供了多个用于网络操作的实用函数。常用函数包括：获取边和顶点的范围，以及子网络的信息：

```
DMNetworkGetEdgeRange(DM dm, PetscInt *eStart, PetscInt *eEnd);
```

```
DMNetworkGetVertexRange(DM dm, PetscInt *vStart, PetscInt *vEnd);
```

```
DMNetworkGetSubnetwork(DM dm, PetscInt netnum, PetscInt *nv, PetscInt *ne, const PetscInt **vtx, const PetscInt **edge);
```

检查顶点状态：

```
DMNetworkIsGhostVertex(DM dm, PetscInt p, PetscBool *isghost);
```

```
DMNetworkIsSharedVertex(DM dm, PetscInt p, PetscBool *isshared);
```

以及获取顶点或边上组件变量的局部或全局向量偏移量，以便向向量或矩阵中插入元素：

```
DMNetworkGetLocalVecOffset(DM dm, PetscInt p, PetscInt compnum, PetscInt *offset);
```

```
DMNetworkGetGlobalVecOffset(DM dm, PetscInt p, PetscInt compnum, PetscInt *offsetg).
```

在网络应用中，常常需要查找与某个顶点相连的边，或确定一条边连接的顶点。可使用以下两个例程：

```
DMNetworkGetConnectedVertices(DM dm, PetscInt edge, const PetscInt *vertices[]);
```

```
DMNetworkGetSupportingEdges(DM dm, PetscInt vertex, PetscInt *nedges, const PetscInt *edges[]).
```

## 检索组件及其变量数

顶点或边上设置的组件及其对应的变量数可通过以下函数获取：

```
DMNetworkGetComponent(DM dm, PetscInt p, PetscInt compnum, PetscInt *compkey, void **component, PetscInt *nvar)
```

参数 `compnum` 是组件编号；输出参数 `compkey` 返回由 `DMNetworkRegisterComponent()` 设置的键。下面的示例演示如何获取顶点上的组件及其变量数：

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

上面的示例没有显式使用组件键。如果不同顶点上设置了不同类型的组件，可使用 `compkey` 区分组件类型。

```{bibliography} /petsc.bib
:filter: docname in docnames
```
