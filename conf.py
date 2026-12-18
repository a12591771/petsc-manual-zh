import os
from docutils import nodes
language=os.environ.get('LANGUAGE_DOC','en')
zh=language=='zh_CN'
project='PETSc/TAO 用户手册 · 非官方译本' if zh else 'PETSc/TAO Users Manual · Unofficial edition'
author='PETSc Developers and Contributors'
copyright='1991–2025 UChicago Argonne, LLC and the PETSc Developers and Contributors'
root_doc='manual/index'
extensions=['myst_parser','sphinxcontrib.bibtex']
myst_enable_extensions=['fieldlist','dollarmath','amsmath','deflist','colon_fence']
bibtex_bibfiles=['zh_CN/petsc.bib' if zh else 'upstream/doc/petsc.bib']
extensions.append('sphinx.ext.intersphinx')
intersphinx_mapping={'petsc':('https://petsc.org/main/',os.path.abspath('upstream/objects.inv'))}
numfig=True
html_theme='pydata_sphinx_theme'
html_show_sourcelink=False
html_context={'language':language}
html_theme_options={'navbar_end':['language','theme-switcher','navbar-icon-links'],'show_nav_level':2,'navigation_depth':4}
templates_path=['templates']
html_sidebars={'**':['manual-nav.html']}
epub_tocdepth=3
version='7b2bb423'
epub_basename='PETSc-zh'
epub_identifier='urn:petsc:manual:zh:7b2bb423'
epub_show_urls='no'
epub_exclude_files=['search.html','genindex.html']
epub_math_renderer='mathjax'
def external(app,env,node,content):
    target=node['reftarget']
    if node['reftype']=='doc' or target.startswith('/'):
        return nodes.reference('', '',content,refuri='https://petsc.org/main/'+target.strip('/').removesuffix('/index')+'/')
def adapt(app,docname,source):
    source[0]=source[0].replace('PETSC_DOC_OUT_ROOT_PLACEHOLDER','https://petsc.org/main')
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
        if 'current' in li['class'] or ('toctree-l1' in li['class'] and ul.select_one('a[href$=".html"]')):
            details['open']='open'
        details.append(BeautifulSoup('<summary aria-label="'+('展开或收起' if zh else 'Toggle')+'"><span class="toctree-toggle"><i class="fa-solid fa-chevron-down"></i></span></summary>','html.parser'))
        ul.wrap(details)
    return str(tree)

def setup(app):
    app.connect('html-page-context',lambda app,name,template,context,tree: context.update(manual_tree=manual_tree))
    app.connect('source-read',adapt)
    app.connect('missing-reference',external)
