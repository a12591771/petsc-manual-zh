(mr_management)=

# 合并请求管理

在任何给定时间，{any}`sec_core_developers` 中至少有一个是“MR Shepherd”，并确保打开的合并请求通过 {any}`review process <sec_mr_reviewing>` 推进，检查打开的合并请求并采取适当行动。

```{list-table} MR Shepherd Checks
:widths: 50 50
:align: left
:header-rows: 1

* - MR State
  - Action
* - Missing a {any}`workflow label <sec_workflow_labels>` and other labels
  - Add an appropriate label, or label `workflow::Waiting-on-Submitter` and ask the submitter/assignee to update
* - Without an assignee
  - Assign the submitter (if the MR is from a fork, also list an appropriate developer)
* - Without reviewers
  - Assign reviewers
```

如果 MR 不活跃时间过长，提醒提交者/指派人、审查者或集成者采取行动。如果提交者/指派人必须采取行动，将标签改为 `workflow::Waiting-on-Submitter`。

```{list-table} MR Inactivity Thresholds
:widths: 50 50
:align: left
:header-rows: 1

* - MR state
  - Inactivity threshold
* - `workflow::Pipeline-Testing`
  - One week
* - `workflow::Review`
  - One week
* - `workflow::Ready-for-Merge`
  - Three days
* - `workflow::Waiting-on-Submitter`
  - One month
* - `workflow::Request-for-Comment`
  - One month
* - `workflow::Requires-Discussion`
  - One month
* - All others
  - One year
```

如果提交者一年内未响应，关闭MR，标记`workflow::Inactive-closed`，并告知提交者如有需要可以重新打开。

