(governance)=

# PETSc 治理

PETSc 由分布式的**贡献者**群体开发（在 PETSc 文档中常称为开发者）。他们包括为 PETSc 贡献代码、文档、设计、用户支持或其他工作的人员。任何人都可以成为贡献者。PETSc **社区**由贡献者、用户、支持者以及任何其他对 PETSc、其使用或未来发展感兴趣的人组成。[^source-footnote]

## 社区基于共识的决策

大多数项目决策由 PETSc 社区通过共识作出。这一做法的主要目标是确保受任何给定变更影响最大、参与最深的人能够贡献自己的知识，并确信自己的声音会被听到，因为我们所知创建高质量软件的最佳机制，就是由广泛社区进行深思熟虑的审查。PETSc 社区中的任何人都可以参与决策并表达意见，无需是贡献者。

我们用于实现这一目标的机制，对于不熟悉自由/开源软件开发文化规范的人来说可能并不熟悉。我们在此作简要总结，并建议阅读 [Chapter 4: Social and Political Infrastructure](https://producingoss.com/en/social-infrastructure.html)（出自 Karl Fogel 的 [Producing Open Source Software](https://producingoss.com/en/index.html)），尤其是其中关于基于共识的民主的一节，以了解更多细节。

在此语境下，共识并不要求：

- 就每一项变更等待征求所有人的意见；
- 就任何事项进行明确投票；
- 也不要求每个人都对每项决定感到满意或赞同。

共识意味着我们赋予每个人请求 PETSc 理事会作出决定的权利。仅仅可能存在理事会审查请求这一前景，就能促使社区成员从一开始就积极寻找所有人都能接受的解决方案，从而实现我们所述的目标：确保所有相关视角都得到考虑。

我们如何知道何时已达成共识？原则上这相当困难，因为共识的定义是不存在要求 PETSc 理事会作出决定的请求，这要求我们以某种方式证明一个否定命题。在实践中，我们综合运用最佳判断
（例如，在 GitLab 上发布并由另一位开发者审查的简单且无争议的错误修复，通常就没有问题）以及尽最大努力（例如，所有实质性 API 变更都必须发布到邮件列表，以便更广泛的社区有机会发现问题并提出改进建议；我们假定任何足够关心 PETSc 的人都应当加入邮件列表）。如果几天后没有人费心在邮件列表上发表评论，那通常就没问题。最坏情况下，如果某项变更比预期更具争议，或者因为某人休假而延误了关键批评，那也没什么大不了：我们为误判形势道歉，退回一步，并把事情梳理清楚。

## PETSc 理事会

当无法通过社区共识作出决定时，社区成员可以请求 **PETSc 理事会** 进行正式投票。理事会的职责如下。

- 对无法通过共识作出的决定进行投票；理事会全体成员的简单多数票即具有约束力。
- 对 NumFOCUS 签署方的变更进行投票，此类投票由理事会采用排序选择投票的 Schulze 方法进行。
- 对 PETSc 理事会成员的增补和罢免进行投票；须经所有理事会成员的三分之二多数票通过。PETSc 社区中的任何人都可以成为 PETSc 理事会成员，无需是贡献者。初始理事会由 15 位最活跃的代码贡献者以及两位长期贡献者组成，后者如今在社区中承担重要的非编码角色。理事会初期明显偏向贡献者，仅仅是因为积极参与社区事务的非贡献者人数很少。
- 就 {any}`changes to the governance policy<governance_changes>`（本文件）进行投票，须经全体理事会成员三分之二多数票通过。

投票公开进行，并在通常的讨论场所公布；投票期必须至少开放七天，或持续到达到所需多数为止。PETSc 理事会现任成员包括 Mark Adams、Satish Balay、Jed Brown、Martin Diehl、Jacob Faibussowitsch、Toby Isaac、Pierre Jolivet、Matt Knepley、Lois McInnes、Richard Tran Mills、Todd Munson、Jose Roman、Barry Smith、Stefano Zampini、Hong Zhang 先生和 Junchao Zhang。

(numfocus-signatories)=

## NumFOCUS 签署人

作为 PETSc 以会员身份加入 [NumFOCUS](http://numfocus.org) 并接受其财政赞助的一项要求，需有五名来自五个机构的 NumFOCUS 签署人。其职责是管理与 NumFOCUS 的互动以及通过 NumFOCUS 获得的任何项目资金。此类资金的使用方式应符合 NumFOCUS 的非营利使命。签署人的变更将由 PETSc 理事会投票决定。现任签署人为 Jed Brown、Matt Knepley、Barry Smith、Stefano Zampini 和 Pierre Jolivet。

(governance_changes)=

## 治理文档的变更

向 <https://gitlab.com/petsc/petsc> 提交针对本文件（`doc/community/governance.rst`）的合并请求，即构成对治理文档的拟议变更。经社区讨论拟议变更后，PETSc 理事会可经全体成员三分之二多数票通过该文档的变更。

```{rubric} Footnotes
```

[^source-footnote]: 本文件中的材料，包括偶尔出现的确切措辞，部分基于 <https://github.com/dask/governance/blob/main/governance.md> 和 <https://numpy.org/doc/stable/dev/governance/governance.html>。

