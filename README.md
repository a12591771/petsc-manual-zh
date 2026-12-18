# PETSc/TAO 用户手册中文翻译（非官方）

状态：已固定英文试译底稿，尚未翻译或发布。原作者及许可见 [PETSc LICENSE](upstream/LICENSE)。

上游：[petsc/petsc · doc/manual](https://github.com/petsc/petsc/tree/7b2bb4232209909f1f2d62ca7243bd2caae5351f/doc/manual)，取自 main，非 release。`upstream/` 只存原样摘录及许可。当前为三个章节，不是完整手册。

## 工作流

1. 先试译 `about_this_manual.md`、`getting_started.md` 和 `ksp.md` 的代表性小节。按需从同一提交补取图片、引用库和示例，核对单独许可。记录术语决策。
2. 本地经 CPA 调用 `deepseek-v4.1-flash`，先校验精确模型名，失败暂停，不切换。按小节提供标题路径和术语表。译文置于 `zh_CN/manual/`，目录和文件名与英文一致。只译自然语言，不增删论述。保留 MyST 指令、标签、交叉引用目标、公式、代码、选项及路径。凭据、请求日志不提交。
3. 对照 Git 差异校审，尤其检查否定、条件、默认值和收敛判据。每章独立提交。升级上游时比较新旧英文，仅修订变更段落，保留人工修订。
4. 使用独立的精简 Sphinx + MyST + PyData 主题配置，先验证 PETSc 特有指令、引用及 API 外链，再扩展全书。分别构建 `zh/`、`en/`，通过主题链接切换对应页面并保留共有章节标签。未翻译页面明确指向英文。站点标注非官方、上游版本、翻译方式与许可。
5. 发布前在 GitHub Pages 项目子路径下验证公式实际渲染且无重复、代码一致、表格、图片、引用、搜索、语言切换；检查断链。Actions 仅构建和发布已提交的材料，不调用 CPA。HTML 为构建产物。由维护者决定何时公开。
