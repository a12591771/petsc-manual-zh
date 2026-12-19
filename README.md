# PETSc 中文文档 · 非官方翻译

**[中文润色版（默认）](https://a12591771.github.io/petsc-manual-zh/zh/index.html)** · [中文原译版](https://a12591771.github.io/petsc-manual-zh/zh-original/index.html) · [English](https://a12591771.github.io/petsc-manual-zh/en/index.html)

点击页首的语言与版本按钮，可在同一章节切换三个版本。原译版保留润色前的中文译文。切换时会保留网址中的小节锚点，目标版本有同名锚点时可直接定位。

**下载用户手册 EPUB：** [中文润色版](https://a12591771.github.io/petsc-manual-zh/PETSc-zh.epub) · [中文原译版](https://a12591771.github.io/petsc-manual-zh/PETSc-zh-original.epub)

[用户手册](https://a12591771.github.io/petsc-manual-zh/zh/manual/index.html) · [安装](https://a12591771.github.io/petsc-manual-zh/zh/install/index.html) · [教程](https://a12591771.github.io/petsc-manual-zh/zh/tutorials/index.html) · [常见问题](https://a12591771.github.io/petsc-manual-zh/zh/faq/index.html)

网站收录上游 `doc/` 下 177 个 Markdown 文件的中英文版本。EPUB 收录用户手册。由源码生成的逐函数 API 和独立 petsc4py 参考文档以官方站点为准。

[英文源文件](upstream/doc/) · [润色版源文件](zh_CN_polished/) · [原译版源文件](zh_CN/) · [原作许可](upstream/LICENSE)

底稿为 [PETSc main · 7b2bb423](https://github.com/petsc/petsc/tree/7b2bb4232209909f1f2d62ca7243bd2caae5351f/doc)，不是稳定版。插图来自 [PETSc images/main-2](https://gitlab.com/petsc/images/-/tree/main-2) 和官方站点，跨手册引用使用 petsc.org/main 的索引。原著署名见手册首页。本站非 PETSc 官方出版物。译文由 CPA 调用 `deepseek-v4.1-flash` 和 `gpt-6-luna` 辅助生成，经过结构检查和局部修订，未逐句人工审校。技术细节以相应版本原文为准。

## 本地构建（仅供维护者，在线阅读无需安装）

Linux、Python 3.12、Node.js 20、GNU Make、fontconfig 和 Noto Sans CJK SC 字体。保留仓库中的符号链接。无需模型、密钥或 PETSc 安装。

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
npm install --prefix _build mathjax-full@3.2.2 jszip@3 @resvg/resvg-js@2.6.2
make site book
python check_editions.py
python -m http.server 8000 -d _build/site
```

访问 http://localhost:8000/ 。网页使用 MathJax，EPUB 使用独立的高清 PNG 公式，离线阅读无需 JavaScript。GitHub 仓库 Settings → Pages 选择 GitHub Actions 后运行 Manual 工作流。发布只构建已有译稿。

## 校订

润色版由 `gpt-6-luna` 在原译版基础上全文润色。日常校订请对照同名英文文件修改 `zh_CN_polished/`，保留 `zh_CN/` 供对照。保留 MyST 标签、引用目标、公式、代码、命令行与文件路径。统一使用“线性方程组、预条件器、残差、矩阵组装、Krylov 子空间”。更新底稿时三版路径要一致，复查例程、图片和公式，再构建两种格式。
