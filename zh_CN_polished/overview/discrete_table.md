(dm_table)=

# 离散化管理系统概览

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - `DMType`
  - 构造函数
  - 外部软件包
  - 详情
* - 结构化网格
  - `DMDA`
  - `DMDACreate3d()`
  -
  -
* - 交错结构化网格
  - `DMSTAG`
  - `DMStagCreate3d()`
  -
  -
* - 八叉树
  - `DMFOREST`
  - `DMForestSetBaseDM()`
  - `p4est`
  -
* - 网络
  - `DMNETWORK`
  - `DMNetworkCreate()`
  -
  -
* - 粒子
  - `DMSWARM`
  - `DMSwarmSetCellDM()`
  -
  -
* - 非结构化网格
  - `DMPLEX`
  - `DMPlexCreate()`
  -
  - 支持有限元和有限体积方法
```
