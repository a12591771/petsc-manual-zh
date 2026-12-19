"""Check the deployed layout before uploading the Pages artifact."""
from pathlib import Path
from posixpath import dirname, join, normpath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import re

site = Path('_build/site')
editions = {'zh': 'zh_CN_polished', 'zh-original': 'zh_CN', 'en': 'upstream/doc'}
books = {f'PETSc-{key}.epub' for key in editions if key != 'en'}


def pages(src):
    return {p.relative_to(src).with_suffix('.html').as_posix() for p in Path(src).rglob('*.md')}


def target(page, href):
    return normpath(join(dirname(page), href))


expected = pages(editions['en'])
assert expected and 'url=zh/index.html' in (site / 'index.html').read_text()
for key, src in editions.items():
    assert pages(src) == expected, f'{key}: source paths differ from upstream'
    for name in sorted(expected):
        page = f'{key}/{name}'
        text = (site / page).read_text()
        menus = re.findall(r'<div class="dropdown edition-switch">(.*?)</div>', text, re.S)
        assert len(menus) == 2, page  # Desktop and mobile navbar
        for menu in menus:
            links = re.findall(r'<a [^>]*?data-edition="([^"]+)"([^>]*?)href="([^"]+)"', menu)
            assert [k for k, attrs, href in links if 'aria-current="page"' in attrs] == [key], page
            assert {k: target(page, href) for k, _, href in links} == {k: f'{k}/{name}' for k in editions}, page
            assert {target(page, h) for h in re.findall(r'href="([^"]+\.epub)"', menu)} == books, page
        source = Path(name).with_suffix('.md')
        assert (site / key / '_sources' / (str(source) + '.txt')).read_bytes() == (Path(src) / source).read_bytes(), page
    print(key, len(expected), 'pages checked')

for book in sorted(books):
    with ZipFile(site / book) as z:
        assert z.testzip() is None and z.read('mimetype') == b'application/epub+zip'
        chapters = {p.replace('.html', '.xhtml') for p in expected if p.startswith('manual/')}
        ids = {}
        for chapter in chapters:
            doc = ET.fromstring(z.read(chapter))
            ids[chapter] = {e.get('id') for e in doc.iter() if 'id' in e.attrib}
            for e in doc.iter():
                if 'math' in e.get('class', '').split():
                    assert len(e.findall('{*}svg')) == 1, (book, chapter)
        for toc, attr in [('nav.xhtml', 'href'), ('toc.ncx', 'src')]:
            seen = set()
            for e in ET.fromstring(z.read(toc)).iter():
                if attr not in e.attrib:
                    continue
                url = urlsplit(e.get(attr))
                if url.scheme or url.netloc:
                    continue
                name = unquote(url.path)
                assert name in ids and (not url.fragment or unquote(url.fragment) in ids[name]), (book, toc, url)
                seen.add(name)
            assert seen == chapters, (book, toc, chapters - seen)
        print(book, len(chapters), 'chapters checked')
