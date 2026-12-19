(plex_transform_table)=

# 非结构化网格变换汇总

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - `DMPlexTransformType`
  - 支持活动标签
  - 描述
* - 网格筛选
  - transform_filter
  - 是
  - 保留由 `DMLabel` 标记的网格子集
* - 规则细化
  - refine_regular
  - 否
  - 将所有 $k$ 维单元拆分为 $2^k$ 个部分
* - Alfeld 细化
  - refine_alfeld
  - 否
  - 对单纯形进行重心细化
* - 基于骨架的细化（SBR）
  - refine_sbr
  - 是
  - Plaza 和 Carey 提出的单纯形细化方法
* - 一维细化
  - refine_1d
  - 否
  - 针对一维网格优化的细化方法，可保持规范排序
* - 单纯形到盒单元的变换
  - refine_tobox
  - 否
  - 将每个单纯形单元替换为 $2^d$ 个盒单元
* - 盒单元到单纯形的变换
  - refine_tosimplex
  - 否
  - 将每个盒单元替换为若干单纯形单元
* - 网格挤出
  - extrude
  - 是
  - 从一个表面挤出 n 层单元
* - 边界层挤出
  - refine_boundary_layer
  - 是
  - 沿标记边界创建 n 层张量单元
* - 黏聚单元挤出
  - cohesive_extrude
  - 是
  - 从内部表面向网格中挤出一层单元
```

