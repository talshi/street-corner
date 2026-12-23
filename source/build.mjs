import {build} from 'esbuild';
import {readFile,writeFile} from 'node:fs/promises';
const r=await build({entryPoints:['scene.js'],bundle:true,write:false,minify:true,charset:'utf8',legalComments:'inline',format:'iife',target:['chrome109','safari16','firefox110'],define:{'process.env.NODE_ENV':'"production"'}});
const html=await readFile('index.template.html','utf8');
const license=await readFile('THREE-LICENSE.txt','utf8').catch(()=>readFile('node_modules/three/LICENSE','utf8'));
const out=html.replace('__BUILD__',()=>r.outputFiles[0].text.replace(/<\/script/ig,'<\\/script')).replace('</body>',`<!-- Three.js license\n${license}\n--></body>`);
await writeFile('../docs/index.html',out);console.log(`Playable HTML built (${Math.round((await readFile('../docs/index.html')).length/1024)} KiB).`);
