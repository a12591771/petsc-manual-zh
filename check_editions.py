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
        container = ET.fromstring(z.read('META-INF/container.xml'))
        rootfile = container.find('.//{*}rootfile')
        assert rootfile is not None, book
        package = rootfile.attrib['full-path']
        opf = ET.fromstring(z.read(package))
        items = {e.attrib['id']: unquote(e.attrib['href']) for e in opf.findall('{*}manifest/{*}item')}
        assert all(target(package, path) in z.namelist() for path in items.values()), book
        chapters = {p.replace('.html', '.xhtml') for p in expected if p.startswith('manual/')}
        spine = [items[e.attrib['idref']] for e in opf.findall('{*}spine/{*}itemref')]
        assert len(spine) == len(chapters) and set(spine) == chapters, book
        assert spine[0] == 'manual/index.xhtml', book
        images = {e.attrib['href'] for e in opf.findall('{*}manifest/{*}item') if e.get('media-type') == 'image/png'}
        ids = {}
        equations = 0
        for chapter in chapters:
            raw = z.read(target(package, chapter))
            assert len(raw) < 256 * 1024, (book, chapter, len(raw))
            doc = ET.fromstring(raw)
            ids[chapter] = {e.get('id') for e in doc.iter() if 'id' in e.attrib}
            for e in doc.iter():
                if 'math' in e.get('class', '').split():
                    formulas = e.findall('{*}img')
                    assert len(formulas) == 1, (book, chapter)
                    image = target(chapter, formulas[0].attrib['src'])
                    assert image in images and z.read(target(package, image)).startswith(b'\x89PNG\r\n\x1a\n'), image
                    equations += 1
        assert equations, book
        ncx = ET.fromstring(z.read(target(package, 'toc.ncx')))
        uid = ncx.find('.//{*}meta[@name="dtb:uid"]')
        identifier = opf.find('.//{*}identifier')
        assert uid is not None and identifier is not None and identifier.text, book
        assert uid.get('content') == identifier.text, book
        for toc, attr in [('nav.xhtml', 'href'), ('toc.ncx', 'src')]:
            seen = set()
            for e in ET.fromstring(z.read(target(package, toc))).iter():
                if attr not in e.attrib:
                    continue
                url = urlsplit(e.get(attr))
                if url.scheme or url.netloc:
                    continue
                name = unquote(url.path)
                assert name in ids and (not url.fragment or unquote(url.fragment) in ids[name]), (book, toc, url)
                seen.add(name)
            assert seen == chapters, (book, toc, chapters - seen)
        print(book, len(chapters), 'chapters checked,', equations, 'equations')
