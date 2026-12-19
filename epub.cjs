// Keep XHTML chapters small and readable without JavaScript or inline SVG support.
const fs = require('fs'), Zip = require('jszip');
const {execFileSync} = require('child_process');
const {Resvg} = require('@resvg/resvg-js');
const {mathjax} = require('mathjax-full/js/mathjax.js');
const {TeX} = require('mathjax-full/js/input/tex.js');
const {SVG} = require('mathjax-full/js/output/svg.js');
const {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js');
const {AllPackages} = require('mathjax-full/js/input/tex/AllPackages.js');
const ad = liteAdaptor(); RegisterHTMLHandler(ad);
const doc = mathjax.document('',{InputJax:new TeX({packages:AllPackages}),OutputJax:new SVG({fontCache:'none'})});
const cjk = 'Noto Sans CJK SC';
const fontFile = execFileSync('fc-match', ['-f', '%{file}', cjk], {encoding:'utf8'});
const assets = new Map();

function equation(tex, display) {
  const key = JSON.stringify([tex, display]);
  if (assets.has(key)) return assets.get(key).tag;
  const src = tex.replaceAll('&lt;', '<').replaceAll('&gt;', '>').replaceAll('&amp;', '&');
  const node = ad.firstChild(doc.convert(src, {display}));
  const svg = ad.outerHTML(node);
  if (/merror|#ff0000|fill="red"/.test(svg)) throw new Error(`Invalid formula: ${src}`);
  const width = parseFloat(ad.getAttribute(node, 'width'));
  const align = ad.getAttribute(node, 'style').match(/vertical-align:\s*([-.\d]+)ex/);
  const font = {loadSystemFonts:false, serifFamily:cjk, fontFiles:svg.includes('<text') ? [fontFile] : []};
  const image = new Resvg(svg, {font, fitTo:{mode:'width', value:Math.ceil(width * 36)}}).render();
  if (!image.pixels.some((v,i) => i % 4 === 3 && v)) throw new Error(`Empty formula: ${src}`);
  const id = `eq${assets.size + 1}`, path = `math/${id}.png`;
  const baseline = align && !display ? `;vertical-align:${+align[1] / 2}em` : '';
  const alt = tex.replaceAll('"','&quot;').replace(/\s+/g,' ');
  const tag = `<img src="../${path}" alt="${alt}" style="width:${width / 2}em${baseline}" />`;
  assets.set(key, {id, path, tag, data:image.asPng()});
  return tag;
}

function chapter(text) {
  // Drop Sphinx's syntax-colouring wrappers, not the code, anchors or equation numbers.
  return text.replace(/<link [^>]*sphinx-design\.min\.css[^>]*>/g, '')
    .replaceAll('<hr>', '<hr/>').replaceAll(' role="doc-biblioentry"', '')
    .replaceAll('http: //www.siam.org/', 'http://www.siam.org/')
    .replace(/<pre>[\s\S]*?<\/pre>/g, block => block.replace(/<span(?: class="[^"]*")?>([^<]*)<\/span>/g, '$1'))
    .replace(/<span class="pre">([^<]*)<\/span>/g, '$1')
    .replaceAll('<code class="docutils literal notranslate">', '<code>')
    .replace(/(<a [^>]*?) title="[^"]*"/g, '$1')
    .replace(/(<(?:span|div) class="math) notranslate nohighlight("[^>]*>\s*(?:<span class="eqno">.*?<\/span>)?)\\([([])([\s\S]*?)\\[)\]](?=<\/(?:span|div)>)/g,
      (_, start, end, delim, tex) => start + end + equation(tex, delim === '['));
}

(async () => {
  const file = process.argv[2], source = await Zip.loadAsync(fs.readFileSync(file));
  const zip = new Zip(), options = {createFolders:false};
  zip.file('mimetype','application/epub+zip',{compression:'STORE'});
  const container = await source.file('META-INF/container.xml').async('string');
  zip.file('META-INF/container.xml', container.replace('full-path="content.opf"','full-path="OEBPS/content.opf"'), options);
  const put = (path, data) => zip.file('OEBPS/' + path, data, options);
  let opf = await source.file('content.opf').async('string');
  const uid = opf.match(/<dc:identifier id="book-id">([^<]+)</)[1];
  for (const path of ['nav.xhtml','toc.ncx']) {
    // Sphinx emits paths relative to manual/index, not to the navigation files.
    const toc = await source.file(path).async('string');
    put(path, toc.replace('name="dtb:uid" content="book-id"', `name="dtb:uid" content="${uid}"`)
      .replace(/((?:href|src)=")([^"/#]+\.xhtml)/g, (match, attr, target) => {
        if (source.file(target)) return match;
        if (!source.file('manual/'+target)) throw new Error(`Missing ${path} target: ${target}`);
        return attr + 'manual/' + target;
      }));
  }
  for (const item of source.file(/^manual\/.*\.xhtml$/)) {
    put(item.name, chapter(await item.async('string')));
  }
  for (const item of source.file(/^_(images|static)\//)) {
    let data = await item.async('nodebuffer');
    if (item.name.endsWith('.svg')) data = data.toString().replace(/<!DOCTYPE svg PUBLIC[^>]*>/, '');
    if (item.name === '_static/epub.css') data += '\ndiv.math{text-align:center} .math img{height:auto;max-width:100%} pre{white-space:pre-wrap;overflow-wrap:anywhere}\n';
    put(item.name, data);
  }
  const items = [];
  for (const {id, path, data} of assets.values()) {
    put(path, data);
    items.push(`<item id="${id}" href="${path}" media-type="image/png"/>`);
  }
  if (!items.length) throw new Error('No equations rendered');
  put('content.opf', opf.replace('</manifest>', items.join('\n') + '\n</manifest>'));
  fs.writeFileSync(file, await zip.generateAsync({type:'nodebuffer',compression:'DEFLATE'}));
  console.log(file, items.length, 'unique equation images');
})();
