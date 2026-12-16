const fs=require('node:fs'), path=require('node:path');
const root=__dirname, files=fs.readdirSync(root,{withFileTypes:true}).filter(x=>x.isFile()).map(x=>x.name), names=new Set(files), issues=[]; let checked=0;
for(const name of files){
  const ext=path.extname(name).toLowerCase(); if(!['.html','.css'].includes(ext)) continue;
  const body=fs.readFileSync(path.join(root,name),'utf8');
  const refs=ext==='.html'?[...body.matchAll(/\b(?:href|src)=["']([^"']+)["']/g)].map(m=>m[1]):[...body.matchAll(/url\(\s*["']?([^)'"\n]+)["']?\s*\)/gi)].map(m=>m[1]);
  if(name==='instrumentos.html') refs.push(...[...body.matchAll(/img:"([^"\n]+)"/g)].map(m=>m[1]));
  for(let ref of refs){ if(/^(?:[a-z]+:|#|\/\/|\$\{)/i.test(ref)) continue; ref=decodeURIComponent(ref.split(/[?#]/)[0].replaceAll('&amp;','&')); if(!ref) continue; checked++; if(!names.has(ref)) issues.push(`${name} -> ${ref}`); }
}
console.log(`Referencias locales revisadas: ${checked}. Carpetas: ${fs.readdirSync(root,{withFileTypes:true}).filter(x=>x.isDirectory()).length}.`);
if(issues.length){console.log(issues.join('\n'));process.exitCode=1;}else console.log('Todas las rutas locales coinciden exactamente con archivos de la raíz.');