(governance)=

# PETSc 治理

PETSc 由分布式的**贡献者**群体开发（在 PETSc 文档中常称为开发者）。他们包括为 PETSc 贡献代码、文档、设计、用户支持或其他工作的人员。任何人都可以成为贡献者。PETSc **社区**由贡献者、用户、支持者以及任何其他对 PETSc、其使用或未来发展感兴趣的人组成。[^source-footnote]

## 社区基于共识的决策

大多数项目决策由 PETSc 社区通过共识作出。这一做法的主要目标是确保受任何给定变更影响最大、参与最深的人能够贡献自己的知识，并确信自己的声音会被听到，因为我们所知创建高质量软件的最佳机制，就是由广泛社区进行深思熟虑的审查。PETSc 社区中的任何人都可以参与决策并表达意见，无需是贡献者。

对于不熟悉自由/开源软件开发文化规范的人来说，我们采用的决策机制可能比较陌生。这里先作简要介绍，并建议阅读 Karl Fogel 所著 [Producing Open Source Software](https://producingoss.com/en/index.html) 的[第 4 章：社会与政治基础设施](https://producingoss.com/en/social-infrastructure.html)，尤其是其中关于共识民主的部分，以了解更多详情。

在此语境下，共识并不要求：

- 不必在每项变更前征求所有人的意见；
- 不必就任何事项举行正式投票；
- 不必要求每个人都满意或赞同每项决定。

共识意味着每个人都有权请求 PETSc 理事会作出决定。即使只是存在请求理事会审查的可能，也足以促使社区成员从一开始就积极寻找各方都能接受的解决方案，从而实现我们的既定目标：确保所有相关观点都得到考虑。

如何判断是否已达成共识？原则上，这很难判断，因为共识的定义是无人请求 PETSc 理事会作出决定；要确认这一点，就得以某种方式证明一个否定命题。实际操作中，我们结合审慎判断和尽力而为的原则。例如，在 GitLab 上发布、经另一位开发者审查的简单且无争议的错误修复，通常就没有问题。所有实质性的 API 变更都必须发布到邮件列表，让更广泛的社区有机会发现问题并提出改进建议；我们假定，任何足够关心 PETSc 的人都会订阅邮件列表。如果几天后仍无人发表评论，通常就可以认为没有问题。即使某项变更引发的争议超出预期，或关键意见因有人休假而迟迟未能提出，也无妨：我们会为判断失误道歉，退回上一步，再把问题处理妥当。

## PETSc 理事会

当无法通过社区共识作出决定时，社区成员可以请求 **PETSc 理事会** 进行正式投票。理事会的职责如下。

- 对无法通过社区共识作出的决定进行投票；经理事会全体成员简单多数通过的决定即具有约束力。
- 对 NumFOCUS 签署方的变更进行投票；此类投票由理事会采用 Schulze 排序投票法进行。
- 对 PETSc 理事会成员的增补和罢免进行投票；须经全体理事会成员三分之二多数通过。PETSc 社区中的任何人都可以成为理事会成员，无需是贡献者。初始理事会由 15 位最活跃的代码贡献者和两位长期贡献者组成；后两位如今在社区中承担重要的非编码工作。初始理事会明显偏重贡献者，只是因为积极参与社区事务的非贡献者为数不多。
- 对 {any}`changes to the governance policy<governance_changes>`（本文件）进行投票；须经全体理事会成员三分之二多数通过。

投票公开进行，并在通常的讨论渠道中公布。投票期必须至少开放七天；如届时尚未达到所需多数，则继续开放，直至达到为止。PETSc 理事会现任成员为 Mark Adams、Satish Balay、Jed Brown、Martin Diehl、Jacob Faibussowitsch、Toby Isaac、Pierre Jolivet、Matt Knepley、Lois McInnes、Richard Tran Mills、Todd Munson、Jose Roman、Barry Smith、Stefano Zampini、Hong Zhang 先生和 Junchao Zhang。

(numfocus-signatories)=

## NumFOCUS 签署方

PETSc 作为 [NumFOCUS](http://numfocus.org) 会员接受财政赞助，赞助条件之一是指定五名 NumFOCUS 签署方，分别来自五个机构。签署方负责处理与 NumFOCUS 的往来，并管理通过 NumFOCUS 获得的项目资金。此类资金应按照符合 NumFOCUS 非营利使命的方式使用。签署方的变更由 PETSc 理事会投票决定。现任签署方为 Jed Brown、Matt Knepley、Barry Smith、Stefano Zampini 和 Pierre Jolivet。

(governance_changes)=

## 治理文档的变更

针对本文件（`doc/community/governance.rst`）向 <https://gitlab.com/petsc/petsc> 提交合并请求，即为提出治理文档变更。社区讨论拟议变更后，PETSc 理事会可经全体成员三分之二多数通过这些变更。

```{rubric} 脚注
```

[^source-footnote]: 本文件的部分内容（有时甚至包括原文措辞）参考了 <https://github.com/dask/governance/blob/main/governance.md> 和 <https://numpy.org/doc/stable/dev/governance/governance.html>。

