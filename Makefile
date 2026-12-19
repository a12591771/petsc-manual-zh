SHELL := /bin/bash
.PHONY: site book en zh zh-original book-zh book-zh-original
site: en zh zh-original
	cp upstream/LICENSE _build/site/LICENSE.txt
	printf '%s' '<meta charset="utf-8"><meta http-equiv="refresh" content="0;url=zh/index.html"><a href="zh/index.html">PETSc 中文文档（润色版）</a>' > _build/site/index.html
en:
	LANGUAGE_DOC=en sphinx-build -q -b html -d _build/cache/en -c . upstream/doc _build/site/en
zh book-zh: SRC = zh_CN_polished
zh-original book-zh-original: SRC = zh_CN
zh zh-original:
	EDITION=$@ LANGUAGE_DOC=zh_CN sphinx-build -W -q -b html -d _build/cache/$@ -c . $(SRC) _build/site/$@
book: book-zh book-zh-original
book-zh book-zh-original: book-%:
	BOOK=1 EDITION=$* LANGUAGE_DOC=zh_CN sphinx-build -W -q -b epub -d _build/cache/$@ -c . $(SRC) _build/$@
	NODE_PATH=$(CURDIR)/_build/node_modules node epub.cjs _build/$@/PETSc-$*.epub
	mkdir -p _build/site
	cp _build/$@/PETSc-$*.epub _build/site/
