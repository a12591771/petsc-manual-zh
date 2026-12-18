SHELL := /bin/bash
.PHONY: site book
site:
	LANGUAGE_DOC=en sphinx-build -q -b html -d _build/cache/en -c . upstream/doc _build/site/en
	LANGUAGE_DOC=zh_CN sphinx-build -q -b html -d _build/cache/zh -c . zh_CN _build/site/zh
	cp upstream/LICENSE _build/site/LICENSE.txt
	printf '%s' '<meta charset="utf-8"><meta http-equiv="refresh" content="0;url=zh/index.html"><a href="zh/index.html">PETSc 中文手册</a>' > _build/site/index.html
book:
	BOOK=1 LANGUAGE_DOC=zh_CN sphinx-build -q -b epub -d _build/cache/epub -c . zh_CN _build/epub
	NODE_PATH=$(CURDIR)/_build/node_modules node epub.cjs _build/epub/PETSc-zh.epub
