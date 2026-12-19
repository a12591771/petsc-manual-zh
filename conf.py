import os
from docutils import nodes
language=os.environ.get('LANGUAGE_DOC','en')
zh=language=='zh_CN'
edition=os.getenv('EDITION','zh') if zh else 'en'
editions={'zh':'中文·润色版','zh-original':'中文·原译版','en':'English'}
project='PETSc/TAO 用户手册 · 非官方译本' if zh else 'PETSc/TAO Users Manual · Unofficial edition'
author='PETSc Developers and Contributors'
copyright='1991–2025 UChicago Argonne, LLC and the PETSc Developers and Contributors'
book=os.getenv('BOOK')=='1'
root_doc='manual/index' if book else 'index'
if book: exclude_patterns=['index.md']+[x+'/**' for x in ('overview','developers','changes','community','faq','tutorials','miscellaneous','manualpages','petsc4py','install')]
extensions=['sphinx_design','myst_parser','sphinxcontrib.bibtex']
myst_enable_extensions=['fieldlist','dollarmath','amsmath','deflist','colon_fence']
bibtex_bibfiles=['upstream/doc/petsc.bib']
extensions.append('sphinx.ext.intersphinx')
intersphinx_mapping={'petsc':('https://petsc.org/main/',os.path.abspath('upstream/objects.inv'))}
numfig=True
html_theme='pydata_sphinx_theme'
html_show_sourcelink=False
html_context={'language':language,'edition':edition,'editions':editions}
html_theme_options={'navbar_persistent':['search-button-field','language'],
                    'navbar_end':['theme-switcher','navbar-icon-links'],
                    'logo':{'text':'PETSc/TAO'},'show_nav_level':2,'navigation_depth':4}
templates_path=['templates']
html_sidebars={'**':['manual-nav.html']}
epub_tocdepth=3
epub_tocdup=False
epub_use_index=False
epub_language='zh-CN' if zh else 'en'
epub_uid='book-id'
version='7b2bb423'
epub_basename='PETSc-'+edition
epub_identifier=f'urn:petsc:manual:{edition}:7b2bb423:r2'
epub_title=project+' · '+editions[edition]
epub_show_urls='no'
epub_exclude_files=['search.xhtml','genindex.xhtml','.buildinfo.bak','_static/sphinx-design.min.css']
epub_math_renderer='mathjax'
def external(app,env,node,content):
    target=node['reftarget']
    if node['reftype']=='doc' or target.startswith('/'):
        return nodes.reference('', '',content,refuri='https://petsc.org/main/'+target.strip('/').removesuffix('/index')+'/')
def adapt(app,docname,source):
    source[0]=source[0].replace('PETSC_DOC_OUT_ROOT_PLACEHOLDER','https://petsc.org/main')
    source[0]=source[0].replace('./manual/manual.pdf','https://petsc.org/main/manual/manual.pdf').replace('../../manualpages/Mat/MATSOLVERSUPERLU.html','https://petsc.org/main/manualpages/Mat/MATSOLVERSUPERLU/')
    import re
    if docname=='tutorials/guide_to_examples_by_physics':
        # MathJax does not provide the LaTeX bm package.
        source[0]=re.sub(r'\\bm\s*(\\(?:varepsilon|sigma)|[fu])\b',r'\\boldsymbol{\1}',source[0])
    if docname.startswith('manualpages/') or docname=='overview/index':
        def api(m):
            target=m[1].replace('../manualpages/','').removesuffix('.md')
            label=target.split('/')[0]
            return label+' <https://petsc.org/main/manualpages/'+target.removesuffix('/index')+'/>'
        source[0]=re.sub(r'^((?:\.\./manualpages/)?singleindex(?:\.md)?|[A-Za-z0-9_]+/index(?:\.md)?)$',api,source[0],flags=re.M)
    extra={'community/index':['meetings/2026/index','meetings/2025/index','meetings/2024/index','meetings/2023/index','bofs/2026_Feb_CASS'],'tutorials/index':['physics/guide_to_stokes']}
    if docname in extra:
        source[0]+='\n\n```{toctree}\n:maxdepth: 1\n\n'+'\n'.join(extra[docname])+'\n```\n'
    if docname=='index':
        import re
        title='PETSc 中文文档' if zh else 'PETSc Documentation'
        body=re.sub(r'(?m)^# .*$', '',source[0],count=1)
        body=re.sub(r'(?m)^## [^\n]*\n+```\{toctree\}[^`]+```','',body)
        info='非官方译本 · [用户手册](manual/index.md) · [安装指南](install/index.md) · [常见问题](faq/index.md)' if zh else 'Unofficial edition · [Manual](manual/index.md) · [Installation](install/index.md) · [FAQ](faq/index.md)'
        source[0]=f'# {title}\n\n{info}\n\n```{{toctree}}\n:maxdepth: 1\n\noverview/index\ninstall/index\ntutorials/index\nmanual/index\nmanualpages/index\npetsc4py/index\nfaq/index\ncommunity/index\ndevelopers/index\nchanges/index\nmiscellaneous/index\n```\n\n'+body
    if docname in ('overview/index','manualpages/index'):
        source[0]=re.sub(r'(?m)^\.\./(?:manual|manualpages|changes)/index(?:.rst)?\n','',source[0])
    if not book and docname=='developers/style':
        source[0]=source[0].replace(':filter: docname in docnames',':filter: docname in docnames and key != "mills2024"')
    if docname in ('changes/322','changes/326'):
        source[0]+='\n\n```{bibliography} /petsc.bib\n:filter: docname in docnames\n```\n'
    if docname=='manual/index':
        front,toc=source[0].split('```{toctree}',1)
        title = 'PETSc/TAO 用户手册' if zh else 'PETSc/TAO Users Manual'
        credits = '作者与致谢' if zh else 'Authors and acknowledgements'
        source[0] = f'# {title}\n\n```{{toctree}}'+(toc if app.builder.name=='epub' else toc.replace(':maxdepth: 3',':maxdepth: 2'))+f'\n\n## {credits}\n\n'+front.split('\n',1)[1]
        source[0]+='\n\n## '+('版权与许可' if zh else 'Copyright and license')+'\n\n'+open('upstream/LICENSE').read()+'\n'
    if docname=='manual/ksp' and not zh:
        for x in (' l_2 ',' B(b - A x) ',' b - Ax'):
            source[0]=source[0].replace(r'\$'+x+r'\$', '$'+x.strip()+'$')
    if docname=='manual/dmplex':
        import re
        source[0]=re.sub(r'\\begin\{tabular\}.*?\\end\{tabular\}',lambda m:m[0].replace('tabular','array').replace('$',''),source[0],flags=re.S)
def manual_tree(html):
    from bs4 import BeautifulSoup
    tree=BeautifulSoup(html,'html.parser')
    for ul in tree.find_all('ul',recursive=False):
        ul['class']=['nav','bd-sidenav']
    for li in tree.select('li'):
        ul=li.find('ul',recursive=False)
        if not ul: continue
        li['class'].append('has-children')
        details=tree.new_tag('details')
        if 'current' in li['class'] or (li.a and li.a.get('href','').endswith('manual/index.html')):
            details['open']='open'
        details.append(BeautifulSoup('<summary aria-label="'+('展开或收起' if zh else 'Toggle')+'"><span class="toctree-toggle"><i class="fa-solid fa-chevron-down"></i></span></summary>','html.parser'))
        ul.wrap(details)
    return str(tree)

def setup(app):
    app.connect('html-page-context',lambda app,name,template,context,tree: context.update(manual_tree=manual_tree))
    app.connect('source-read',adapt)
    app.connect('missing-reference',external)
