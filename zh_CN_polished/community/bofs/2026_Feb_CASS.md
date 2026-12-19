--- orphan: true ---

(2026-feb-cass-petsc-bof)=

*2026 年科学软件促进联盟（[CASS](https://cass.community/)）BoF 日——PETSc/TAO 专场（Zoom 线上会议）*


# PETSc/TAO：最新进展、用户体验与社区讨论

**时间：** 2026 年 2 月 11 日上午 10:00–11:30（美国和加拿大中部时间）

**注册：** <del>https://argonne.zoomgov.com/meeting/register/ay4bMcRgSZaZ-l7u9AzAzQ</del>（已过期）

**注意：** 所有参与者**必须注册**，才能获取各自的 Zoom 会议链接。注册过程很简短，只需填写姓名和电子邮件地址。会议不录制。

## 议程：

| 时间 | 演讲者 | 单位 | 标题 |
| :---- | :---- | :---- | :---- |
| 上午 10:00 | Barry Smith | 阿贡国家实验室 | 欢迎与介绍 |
| 上午 10:05 | Vincent Robert | CEA Paris-Saclay 与索邦大学 | [在高性能计算环境下使用 PETSc 求解接触力学中的鞍点系统](#talk-vincent-robert)（未提供幻灯片） |
| 上午 10:12 | Bahaâ Sidi | EDF R\&D、ENPC 与索邦大学 | [PETSc 中用于混合高阶方法的可扩展区域分解求解器](#talk-bahaa-sidi)（[幻灯片][s_01]）  |
| 上午 10:19 | Barry Smith, Richard Tran Mills, Hansol Suh, Junchao Zhang | 阿贡国家实验室 | [PETSc 新功能介绍](#talk-petsc-anl)（[幻灯片 1][s_02]、[幻灯片 2][s_03]、[幻灯片 3][s_04]）   |
| 上午 10:42 | Xiaodong Liu | Remcom Inc | [基于 PETSc 的矢量有限元代码：求解频域 Maxwell 方程](#talk-xiaodong-liu)（未提供幻灯片）|
| 上午 10:49 | Jeremy L Thompson | 科罗拉多大学博尔德分校 | [Ratel：使用 MI300A APU 与 libCEED 和 PETSc](#talk-jeremy-thompson)（[幻灯片][s_06]） |
| 上午 10:56 | Darsh Nathawani | 路易斯安那州立大学 | [Proteus 中的 PETSc](#talk-darsh-nathawani)（[幻灯片][s_07]） |
| 上午 11:03 | 所有参与者 |  | 用户反馈与功能需求征集 |
| 上午 11:08 | Barry Smith | 阿贡国家实验室 | 开始 PETSc/AI 讨论 |
| 上午 11:10 | Mark Adams | 劳伦斯伯克利国家实验室 | [在使用 PETSc 的大型项目中借助 AI 代码助手](#talk-mark-adams)（[幻灯片][s_08]）|
| 上午 11:17 | 所有参与者 |  | 开放讨论：AI 和大语言模型时代的 PETSc |
| 上午 11:30 | BoF 结束 |  |  |



## 摘要列表：

(talk-vincent-robert)=

:::{topic} **在高性能计算环境下使用 PETSc 求解接触力学中的鞍点系统**

**演讲者：** Vincent Robert

**单位：** CEA Paris-Saclay 与 Sorbonne Université

**摘要：** 法国原子能与替代能源委员会（CEA）是法国领先的公共研究机构之一。MANTA 是 CEA 新开发的一款工业级开源仿真代码，主要用于在高性能计算环境下求解可变形结构力学及其相互作用所涉及的偏微分方程。MANTA 使用 PETSc 求解所有线性系统。我们利用 PETSc 开发数值方法，以求解大规模三维接触问题产生的鞍点系统，并计划将这些方法纳入 MANTA。我们采用投影法，将不定鞍点系统转化为正定约化系统；提出了若干预条件矩阵，引入了改善预条件后系统条件数的缩放因子，并解决了若干与矩阵并行分布有关的问题。目前的数值测试采用共轭梯度法作为迭代线性求解器、代数多重网格法作为预条件器，结果表明该方法具有很大的可扩展潜力。
:::


(talk-bahaa-sidi)=

:::{topic} **PETSc 中混合高阶方法的可扩展区域分解求解器**

**演讲者：** Bahaâ Sidi

**单位：** EDF R\&D、ENPC 与 Sorbonne Université

**摘要：** 本报告介绍 EDF R&D 正在开展的一项工作：将混合高阶（HHO）离散与 PETSc 中可扩展的线性求解器相结合。目标是高效求解 HHO 方法产生的大规模线性弹性问题。这类问题自然形成由单元未知量和面未知量构成的块结构系统。我们重点研究基于 PCFIELDSPLIT 的 Schur 补策略：在局部消去单元块，再结合显式 Schur 补、Krylov 方法和区域分解预条件器求解由此得到的界面问题。
:::


(talk-petsc-anl)=

:::{topic} **PETSc 新功能介绍**

**演讲者：** Barry Smith、Richard Tran Mills、Hansol Suh、Junchao Zhang

**单位：** 阿贡国家实验室

**摘要：** 阿贡国家实验室的 PETSc 开发人员将介绍 PETSc 的新功能，包括新的 PETSc Fortran 绑定、PetscRegressor、TaoTerm、PETSc/GPU 后端、PETSc/MUMPS 中的混合精度和核外存储支持，以及通过 petsc4foam 与 OpenFOAM 集成等。
:::


(talk-xiaodong-liu)=

::: {topic} **基于 PETSc 的频域麦克斯韦方程矢量有限元求解代码**

**报告人：** Xiaodong Liu

**单位：** Remcom Inc

**摘要：** Remcom Inc 正在开发一套基于 PETSc 的矢量有限元方法（FEM）代码，用于求解频域麦克斯韦方程组。当前实现支持多项关键电磁分析功能，包括集总端口激励、完美匹配层（PML）边界条件、远场辐射方向图计算和输入阻抗评估。

该代码基于 PETSc 的 DMPlex 基础设施管理完全非结构化网格，从而支持可扩展的组装与求解流程。基于 MUMPS 的直接求解器已在包含多达 1300 万个复数自由度的问题上通过验证；目前，可扩展性受限于可用计算资源。

目前的工作分为两个方面。首先，我们正在研究迭代求解器，尤其是以 BDDC 为预条件器的 FGMRES；由于有限元离散具有矢量值特性，这类求解器还面临额外挑战。其次，后续开发将拓展电磁建模能力，并提升求解器的鲁棒性和可扩展性，重点关注工业应用需求以及与新兴百亿亿次级计算平台的适配。
:::


(talk-jeremy-thompson)=

::: {topic} **在 Ratel 中结合 libCEED 与 PETSc 使用 MI300A APU**

**报告人：** Jeremy L Thompson

**单位：** University of Colorado Boulder

**摘要：** AMD 的 MI300A APU 采用统一内存，处理器核心和加速器核心均可访问，因此无需在主机与设备的内存空间之间传输数据。本次报告将介绍我们如何在固体力学库 Ratel 中利用这一统一内存模型求解有限元（FEM）和物质点法（MPM）问题。Ratel 使用 PETSc 管理网格并执行求解，同时依托 libCEED 以无矩阵方式计算线性和非线性算子的局部作用。借助 MI300A，Ratel 已将模拟规模扩展至数百亿个物质点。
:::


(talk-darsh-nathawani)=

::: {topic} **Proteus 中的 PETSc**

**报告人：** Darsh Nathawani

**单位：** 科罗拉多大学博尔德分校

**摘要：** Proteus 是一个混合语言工具包，为偏微分方程（PDE）描述的连续介质力学过程提供模型。它支持连续 Galerkin（CG）和间断 Galerkin（DG）离散、经典的线性与非线性求解器，以及时间积分器。Proteus 主要通过集成 PETSc 来使用 Vec 和 Mat 对象，以及 KSP 和 PC 构建求解器。目前，我们正将 DMPlex 用于网格框架，以进一步扩展对 PETSc 的支持。
:::


(talk-mark-adams)=

::: {topic} **在大型 PETSc 项目中使用 AI 编程助手**

**报告人：** Mark Adams

**单位：** Lawrence Berkeley National Laboratory

**摘要：** 我将分享过去 4 个月使用 AI 编程助手（如 Claude、Gemini 和 GPT5）的经验。这些助手集成在 IDE 中（如 VS Code 配合 Roo），用于采用 PETSc 或基于 PETSc 开发的大型项目。此前几个月，我也一直在使用 ChatGPT 处理数据和完成一些很小的编程项目。在编写 PETSc 这类科学代码时，GPT 似乎不如 Claude 和 Gemini；不过，处理一些简单、耗时短的问题时，我仍觉得它很有用。


我将简要演示，并分享使用 PETSc 为浅水方程开发数据同化工具的经验。这两个主题对我来说都是全新的。我还会介绍使用这些工具的一些技巧，并谈谈它们目前对 PETSc C 代码开发的支持效果。
:::


[s_01]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/BahaaSidi.pdf
[s_02]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/RichardMills.pdf
[s_03]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/HansolSuh.pdf
[s_04]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/JunchaoZhang.pdf

[s_06]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/JeremyThompson.pdf
[s_07]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/DarshNathawani.pdf
[s_08]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/MarkAdams.pdf

