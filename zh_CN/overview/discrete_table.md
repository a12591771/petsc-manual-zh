(dm_table)=

# 离散化管理系统的概述

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - `DMType`
  - 构造函数
  - 外部包
  - 详情
* - Structured grids
  - `DMDA`
  - `DMDACreate3d()`
  -
  -
* - Staggered structured grids
  - `DMSTAG`
  - `DMStagCreate3d()`
  -
  -
* - Octrees
  - `DMFOREST`
  - `DMForestSetBaseDM()`
  - `p4est`
  -
* - Networks
  - `DMNETWORK`
  - `DMNetworkCreate()`
  -
  -
* - Particles
  - `DMSWARM`
  - `DMSwarmSetCellDM()`
  -
  -
* - Unstructured grids
  - `DMPLEX`
  - `DMPlexCreate()`
  -
  - 对有限元和体积的支持
```
