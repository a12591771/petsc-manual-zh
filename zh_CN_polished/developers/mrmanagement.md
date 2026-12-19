(mr_management)=

# 合并请求管理

任何时候，至少有一位 {any}`sec_core_developers` 担任“MR Shepherd”（合并请求协调人），负责检查尚未关闭的合并请求，并采取适当措施，推动它们通过 {any}`review process <sec_mr_reviewing>`。

```{list-table} MR Shepherd 检查事项
:widths: 50 50
:align: left
:header-rows: 1

* - MR 状态
  - 处理方式
* - 缺少 {any}`workflow label <sec_workflow_labels>` 或其他标签
  - 添加适当的标签；或者添加 `workflow::Waiting-on-Submitter` 标签，并请提交者/指派人更新合并请求
* - 未指派处理人
  - 将提交者指派为处理人（如果 MR 来自 fork，还应列出一位合适的开发者）
* - 未指定审查者
  - 指定审查者
```

如果 MR 长时间没有进展，应提醒提交者/指派人、审查者或集成者采取相应行动。如果需要提交者/指派人采取行动，则将标签改为 `workflow::Waiting-on-Submitter`。

```{list-table} MR 不活跃时限
:widths: 50 50
:align: left
:header-rows: 1

* - MR 状态
  - 不活跃时限
* - `workflow::Pipeline-Testing`
  - 一周
* - `workflow::Review`
  - 一周
* - `workflow::Ready-for-Merge`
  - 三天
* - `workflow::Waiting-on-Submitter`
  - 一个月
* - `workflow::Request-for-Comment`
  - 一个月
* - `workflow::Requires-Discussion`
  - 一个月
* - 其他所有状态
  - 一年
```

如果提交者一年未作回应，则关闭 MR，添加 `workflow::Inactive-closed` 标签，并告知提交者：如有需要，可以重新打开 MR。

