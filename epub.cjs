// Embed equations for EPUB readers without JavaScript.
const fs = require('fs'), Zip = require('jszip');
const {mathjax} = require('mathjax-full/js/mathjax.js');
const {TeX} = require('mathjax-full/js/input/tex.js');
const {SVG} = require('mathjax-full/js/output/svg.js');
const {liteAdaptor} = require('mathjax-full/js/adaptors/liteAdaptor.js');
const {RegisterHTMLHandler} = require('mathjax-full/js/handlers/html.js');
const {AllPackages} = require('mathjax-full/js/input/tex/AllPackages.js');
const ad = liteAdaptor(); RegisterHTMLHandler(ad);
const doc = mathjax.document('',{InputJax:new TeX({packages:AllPackages}),OutputJax:new SVG({fontCache:'none'})});
(async()=>{
 const file=process.argv[2], zip=await Zip.loadAsync(fs.readFileSync(file)); let n=0, errors=0;
 // Sphinx resolves these links relative to manual/index, but the TOCs live at the ZIP root.
 for(const path of ['nav.xhtml','toc.ncx']){
  const toc=await zip.file(path).async('string');
  zip.file(path,toc.replace(/((?:href|src)=")([^"/#]+\.xhtml)/g, (match,attr,target)=>{
   if(zip.file(target))return match;
   if(!zip.file('manual/'+target))throw new Error(`Missing ${path} target: ${target}`);
   return attr+'manual/'+target;
  }));
 }
 for(const path of Object.keys(zip.files).filter(p=>p.endsWith('.xhtml'))){
  const text=await zip.file(path).async('string');
  const result=text.replace(/(<(?:span|div) class="math [^>]*>\s*(?:<span class="eqno">.*?<\/span>)?)\\([([])([\s\S]*?)\\[)\]](?=<\/(?:span|div)>)/g,(_,start,delim,tex)=>{
   const src=tex.replaceAll('&lt;','<').replaceAll('&gt;','>').replaceAll('&amp;','&');
   const svg=ad.outerHTML(ad.firstChild(doc.convert(src,{display:delim==='['})));
   if(/merror|#ff0000|fill="red"/.test(svg)){console.error(path,src.slice(0,90));errors++}
   n++;return start+svg.replace('<svg ','<svg preserveAspectRatio="xMidYMid meet" ').replace('style="','style="max-width:100%;');
  });
  zip.file(path,result.replaceAll('<hr>', '<hr/>'));
 }
 zip.file('mimetype','application/epub+zip',{compression:'STORE'});
 const opf=await zip.file('content.opf').async('string');
 zip.file('content.opf',opf.replace(/<item (?=[^>]*href="manual\/[^" ]+\.xhtml")(?=[^>]*\/>)(?![^>]*properties=)/g,'<item properties="svg" '));
 if(errors || !n)throw new Error(`${errors} rendering errors in ${n} equations`);
 fs.writeFileSync(file,await zip.generateAsync({type:'nodebuffer',compression:'DEFLATE'}));console.log(n,'equations;',errors,'errors');
})();
