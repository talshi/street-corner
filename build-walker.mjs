// Build the Jerusalem walker bundle from osm-walker.mjs.
// Usage: node build-walker.mjs [version] [--out FILE]
// Writes docs/jerusalem-walker-<version>.js by default.
import {build} from 'esbuild';
import {readFile,writeFile} from 'node:fs/promises';

const args = process.argv.slice(2);
const version = (args.find(a => /^\d+$/.test(a)) || '25');
const outFlag = args.indexOf('--out');
const outFile = outFlag >= 0 ? args[outFlag + 1] : `docs/jerusalem-walker-${version}.js`;

const r = await build({
  entryPoints: ['osm-walker.mjs'],
  bundle: true,
  write: false,
  minify: false,
  charset: 'utf8',
  legalComments: 'inline',
  format: 'esm',
  target: ['chrome109', 'safari16', 'firefox110'],
  define: {'process.env.NODE_ENV': '"production"'},
});
const code = r.outputFiles[0].text.replace(/<\/script/ig, '<\\/script');
await writeFile(outFile, code);
console.log(`walker built: ${outFile} (${Math.round(code.length / 1024)} KiB)`);
