--- orphan: true ---

(2026-feb-cass-petsc-bof)=

*2026 年科学软件促进联盟（[CASS](https://cass.community/)）BoF 日——PETSc/TAO 分会场（通过 Zoom 线上举行）*


# PETSc/TAO：最新进展、用户体验与社区讨论

**时间：** 2026年2月11日上午10:00 - 11:30（美国及加拿大中部时间）

**注册：** <del>https://argonne.zoomgov.com/meeting/register/ay4bMcRgSZaZ-l7u9AzAzQ</del>（已过期）

**注意：** 所有参与者**必须注册**以获取各自的 Zoom 链接。该步骤很简短，仅需姓名和电子邮件地址。会议不会录制。

## 议程：

| 时间 | 演讲者 | 单位 | 标题 |
| :---- | :---- | :---- | :---- |
| 上午10:00 | Barry Smith | 阿贡国家实验室 | 欢迎与介绍 |
| 上午10:05 | Vincent Robert | CEA Paris-Saclay 与索邦大学 | [在高性能计算环境下使用 PETSc 求解接触力学中的鞍点系统](#talk-vincent-robert)（未提供幻灯片） |
| 上午 10:12 | Bahaâ Sidi | EDF R\&D、ENPC 与索邦大学 | [PETSc 中用于混合高阶方法的可扩展区域分解求解器](#talk-bahaa-sidi)（[幻灯片][s_01]）  |
| 上午 10:19 | Barry Smith, Richard Tran Mills, Hansol Suh, Junchao Zhang | 阿贡国家实验室 | [PETSc 新功能更新](#talk-petsc-anl)（[幻灯片-1][s_02]，[幻灯片-2][s_03]，[幻灯片-3][s_04]）   |
| 上午 10:42 | Xiaodong Liu | Remcom Inc | [基于 PETSc 的矢量有限元法代码，用于求解频域 Maxwell 方程](#talk-xiaodong-liu)（未提供幻灯片）|
| 上午 10:49 | Jeremy L Thompson | 科罗拉多大学博尔德分校 | [Ratel \- 使用 MI300A APU 与 libCEED 和 PETSc](#talk-jeremy-thompson)（[幻灯片][s_06]） |
| 上午 10:56 | Darsh Nathawani | 路易斯安那州立大学 | [Proteus 中的 PETSc](#talk-darsh-nathawani)（[幻灯片][s_07]） |
| 上午 11:03 | 所有参与者 |  | 用户借此机会提供反馈并提出功能请求 |
| 11:08 AM | Barry Smith | 阿贡国家实验室 | 开始 PETSc/AI 讨论 |
| 11:10 AM | Mark Adams | 劳伦斯伯克利国家实验室 | [在大型项目中利用 AI 代码助手处理 PETSc](#talk-mark-adams)（[幻灯片][s_08]）|
| 11:17 AM | 所有参与者 |  | 关于 AI 和大语言模型时代下 PETSc 的开放讨论 |
| 11:30 AM | BoF 结束 |  |  |



## 摘要列表：

(talk-vincent-robert)=

::: {topic} **在高性能计算背景下使用 PETSc 求解接触力学中的鞍点系统**

**演讲者：** Vincent Robert

**单位：** CEA Paris-Saclay 与 Sorbonne Université

**摘要：** 法国原子能与替代能源委员会（CEA）是法国领先的公共研究组织之一。MANTA 是 CEA 新开发的工业级开源仿真代码，专用于在高性能计算环境下求解偏微分方程，主要涉及可变形结构力学及其相互作用。MANTA 依赖 PETSc 求解其所有线性系统。利用 PETSc，我们致力于开发数值方法，以求解大规模三维接触问题产生的鞍点系统，目标是将这些方法纳入 MANTA。我们的方法基于投影法，将不定鞍点系统转化为正定约化系统。我们提出了若干预条件矩阵，引入了一个改善预条件系统条件数的缩放因子，并解决了若干与矩阵并行分布相关的问题。使用共轭梯度法作为迭代线性求解器、代数多重网格法作为预条件，目前的数值测试表明该方法具有很大的可扩展潜力。
:::


(talk-bahaa-sidi)=

::: {topic} **PETSc 中混合高阶方法的可扩展区域分解求解器**

**演讲者：** Bahaâ Sidi

**单位：** EDF R\&D、ENPC 与 Sorbonne Université

**摘要：** 本报告介绍 EDF R&D 正在开展的关于混合高阶（HHO）离散与 PETSc 中可扩展线性求解器耦合的工作。目标是高效求解由 HHO 方法产生的大规模线性弹性问题，这些问题自然导致将单元未知量与面未知量分离的块结构系统。我们重点研究基于 PCFIELDSPLIT 的 Schur 补策略，其中单元块在局部消去，所得界面问题通过显式 Schur 补、Krylov 方法和区域分解预条件器的组合来求解。
:::


(talk-petsc-anl)=

::: {topic} **PETSc 新功能更新**

**演讲者：** Barry Smith、Richard Tran Mills、Hansol Suh、Junchao Zhang

**单位：** 阿贡国家实验室

**摘要：** 阿贡国家实验室的 PETSc 开发人员将介绍 PETSc 的新功能，包括新的 PETSc Fortran 绑定、PetscRegressor、TaoTerm、PETSc/GPU 后端、PETSc/MUMPS 中的混合精度和核外设施支持，以及通过 petsc4foam 与 OpenFOAM 集成等。
:::


(talk-xiaodong-liu)=

::: {topic} **基于 PETSc 的求解频域麦克斯韦方程的矢量有限元方法代码**

**报告人：** Xiaodong Liu

**单位：** Remcom Inc

**摘要：** Remcom Inc 正在积极开发一个基于 PETSc 的矢量有限元方法（FEM）代码，用于求解频域麦克斯韦方程组。当前实现支持关键的电磁分析功能，包括集总端口激励、完美匹配层（PML）边界条件、远场辐射方向图计算和输入阻抗评估。

该代码构建在 PETSc 的 DMPlex 基础设施之上，用于管理完全非结构化网格，从而实现可扩展的组装与求解工作流。基于 MUMPS 的直接求解器已在包含多达 1300 万个复值自由度的问题上得到验证，目前其可扩展性受可用计算资源限制。

正在进行的工作分为两个方面。首先，我们正在研究迭代求解器，特别是以 BDDC 为预条件器的 FGMRES；有限元离散的矢量值特性带来了额外挑战。其次，未来开发将着眼于扩展电磁建模能力，并提高求解器的鲁棒性和可扩展性，重点在于工业适用性以及与新兴百亿亿次计算平台的对接。
:::


(talk-jeremy-thompson)=

::: {topic} **Ratel——结合 libCEED 与 PETSc 使用 MI300A APU**

**报告人：** Jeremy L Thompson

**单位：** University of Colorado Boulder

**摘要：** AMD 的 MI300A APU 具有统一内存，加速器上的 CPU 核心和 APU 核心均可访问，因此无需在设备内存空间与主机内存空间之间进行通信。在本次报告中，我们讨论与固体力学库 Ratel 相关的工作，即利用这种统一内存模型求解有限元（FEM）和物质点法（MPM）问题。Ratel 使用 PETSc 的网格管理和求解器，同时依赖 libCEED 以无矩阵方式执行线性和非线性算子的局部作用。Ratel 已利用 MI300A 成功将模拟规模扩展至数百亿个物质点。
:::


(talk-darsh-nathawani)=

::: {topic} **Proteus 中的 PETSc**

**报告人：** Darsh Nathawani

**单位：** Louisiana State University

**摘要：** Proteus 是一个混合语言工具包，为偏微分方程描述的连续介质力学过程提供模型。它提供 CG 和 DG 离散、经典线性与非线性求解器以及时间积分器。PETSc 的集成主要是为了使用 Vec 和 Mat 对象以及 KSP 和 PC 来构建求解器。目前，我们正通过将 DMPlex 用于网格框架来扩展对 PETSc 的支持。
:::


(talk-mark-adams)=

::: {topic} **在大型 PETSc 项目中使用 AI 代码助手**

**报告人：** Mark Adams

**单位：** Lawrence Berkeley National Laboratory

**摘要：** 我将讨论过去 4 个月使用 AI 代码助手（例如 Claude、Gemini、GPT5）的经验，这些助手与 IDE（例如 VS Code with Roo）集成，用于使用 PETSc 或基于 PETSc 开发的大型项目。我已使用 chatGPT 数月，用于数据处理和非常小的编码项目。GPT 在 PETSc 这类科学代码方面似乎不如 Claude 和 Gemini，但我仍然发现它对于非常快速的问题很有用。


我将进行简短演示，并讨论我在 PETSc 中为浅水方程开发数据同化工具的经验——这两个主题对我来说都是全新的。我将提供使用这些工具的提示，并说明它们目前对开发 PETSc C 代码的支持程度。
:::


[s_01]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/BahaaSidi.pdf [s_02]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/RichardMills.pdf [s_03]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/HansolSuh.pdf [s_04]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/JunchaoZhang.pdf

[s_06]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/JeremyThompson.pdf [s_07]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/DarshNathawani.pdf [s_08]: https://petsc.gitlab.io/annual-meetings/BoFs/2026-02/MarkAdams.pdf

