(plex_transform_table)=

# 非结构化网格变换汇总

```{list-table}
:widths: auto
:align: center
:header-rows: 1

* -
  - `DMPlexTransformType`
  - 接受活动标签
  - 描述
* - Mesh filtering
  - transform_filter
  - 是
  - 保留由 `DMLabel` 标记的网格子集
* - Regular Refinement
  - refine_regular
  - 不会
  - 将所有 k 单元拆分为 $2^k$ 个部分
* - Alfeld Refinement
  - refine_alfeld
  - 不会
  - 单纯形的重心细化
* - Skeleton-based Refinement (SBR)
  - refine_sbr
  - 是
  - Plaza 和 Carey 的单纯形细化
* - 1D Refinement
  - refine_1d
  - 不会
  - 保持规范排序的一维网格优化细化
* - Simplex-to-Box transform
  - refine_tobox
  - 不会
  - 将每个单纯形单元替换为 $2^d$ 个盒单元
* - Box-to-Simplex transform
  - refine_tosimplex
  - 不会
  - 将每个盒单元替换为单纯形单元
* - Mesh extrusion
  - 拉伸
  - 是
  - 从表面拉伸 n 层单元
* - Boundary Layer Extrusion
  - refine_boundary_layer
  - 是
  - 沿标记边界创建 n 层张量单元
* - Cohesive cell extrusion
  - cohesive_extrude
  - 是
  - 从内部表面向网格中拉伸一层单元
```

