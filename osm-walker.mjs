// Jerusalem street walker - readable source.
// Built output: docs/jerusalem-walker-25.js (esbuild bundle of this file + three r188).
// Mirror of the deployed v25 bundle: keep in sync when the bundle is hand-edited.
import {
  ACESFilmicToneMapping, BackSide, BoxGeometry, BufferAttribute, BufferGeometry, CanvasTexture, DirectionalLight, DoubleSide, ExtrudeGeometry, Float32BufferAttribute, Fog, FrontSide, Group, HemisphereLight, Mesh, MeshLambertMaterial, MeshPhongMaterial, PCFSoftShadowMap, PerspectiveCamera, RepeatWrapping, SRGBColorSpace, Scene, ShaderMaterial, Shape, ShapeGeometry, SphereGeometry, Vector2, Vector3, WebGLRenderer, warn
} from 'three';

var status = document.getElementById("status");
var ASSET_V = "?v=25";
var PACK = "./jerusalem-pack.scp" + ASSET_V;
var PANELS = ["./jerusalem-panels-1.scp" + ASSET_V, "./jerusalem-panels-2.scp" + ASSET_V, "./jerusalem-panels-e.scp" + ASSET_V, "./jerusalem-panels-f.scp" + ASSET_V];
async function range(url, start, len, tries) {
  const n = tries || 3;
  let last;
  for (let a = 0; a < n; a++) {
    const ctl = new AbortController();
    const to = setTimeout(() => ctl.abort(), 9000);
    try {
      const r = await fetch(url, { headers: { Range: `bytes=${start}-${start + len - 1}` }, signal: ctl.signal });
      if (!r.ok && r.status !== 206) throw new Error("range " + r.status);
      const b = new Uint8Array(await r.arrayBuffer());
      clearTimeout(to);
      return b;
    } catch (e) {
      clearTimeout(to);
      last = e;
      await new Promise((s2) => setTimeout(s2, 300 + a * 400));
    }
  }
  throw last;
}
var head = await range(PACK, 0, 8);
var headerLen = new DataView(head.buffer).getUint32(4, true);
var header = JSON.parse(new TextDecoder().decode(await range(PACK, 8, headerLen)));
var pHeader = { tiles: {} }; var pBase = [];
for (let pi = 0; pi < PANELS.length; pi++) {
  const ph8 = await range(PANELS[pi], 0, 8);
  const phl = new DataView(ph8.buffer).getUint32(4, true);
  const ph = JSON.parse(new TextDecoder().decode(await range(PANELS[pi], 8, phl)));
  pBase.push(8 + phl);
  for (const pk in ph.tiles) pHeader.tiles[pk] = [pi, ph.tiles[pk][0], ph.tiles[pk][1]];
}
var TER = null;
try {
  const tctl = new AbortController();
  const tto = setTimeout(() => tctl.abort(), 9000);
  const tr = await fetch("./jerusalem-terrain.scpt" + ASSET_V, { signal: tctl.signal });
  clearTimeout(tto);
  if (tr.ok) {
    const tb = new Uint8Array(await tr.arrayBuffer());
    const thl = new DataView(tb.buffer).getUint32(4, true);
    TER = { hd: JSON.parse(new TextDecoder().decode(tb.slice(8, 8 + thl))), q: new Int16Array(tb.buffer, 8 + thl) };
  }
} catch (e) {
  console.warn("terrain", e);
}
function heightAt(x, z) {
  if (!TER) return 0;
  const hd = TER.hd, cell = hd.cell, w = hd.w;
  const fx = (x + OX0 - hd.merc0[0]) / cell, fy = (hd.merc0[1] - (OY0 - z)) / cell;
  if (fx < 0 || fy < 0 || fx >= w - 1 || fy >= hd.h - 1) return 0;
  const i = Math.floor(fx), j = Math.floor(fy), ax = fx - i, ay = fy - j, q = TER.q;
  const h00 = q[j * w + i] / 10, h10 = q[j * w + i + 1] / 10, h01 = q[(j + 1) * w + i] / 10, h11 = q[(j + 1) * w + i + 1] / 10;
  const h = h00 * (1 - ax) * (1 - ay) + h10 * ax * (1 - ay) + h01 * (1 - ax) * ay + h11 * ax * ay;
  return (h - 799) * 1.2;
}
var OVR = {};
try {
  const r = await fetch("./jerusalem-overrides.json", { cache: "no-store" });
  if (r.ok) OVR = await r.json();
} catch (e) {
}
var scene = new Scene();
scene.fog = new Fog(12834532, 260, 1400);
var sky = new Mesh(new SphereGeometry(700, 24, 16), new ShaderMaterial({
  side: BackSide,
  depthWrite: false,
  vertexShader: "varying float vy;void main(){vy=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}",
  fragmentShader: "varying float vy;void main(){float t=clamp(vy*1.25+0.12,0.0,1.0);vec3 c=mix(vec3(0.80,0.85,0.90),vec3(0.36,0.58,0.82),pow(t,0.75));gl_FragColor=vec4(c,1.0);}"
}));
sky.position.y = -40;
scene.add(sky);
var renderer = new WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.35));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = PCFSoftShadowMap;
renderer.toneMapping = ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.32;
renderer.setSize(innerWidth, innerHeight);
document.body.appendChild(renderer.domElement);
var camera = new PerspectiveCamera(68, innerWidth / innerHeight, 0.1, 2e3);
var hemi = new HemisphereLight(11591160, 7892340, 1.15);
scene.add(hemi);
var sun = new DirectionalLight(16774352, 3.1);
sun.position.set(86, 168, 56);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -95;
sun.shadow.camera.right = 95;
sun.shadow.camera.top = 95;
sun.shadow.camera.bottom = -95;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 460;
sun.shadow.bias = -4e-4;
sun.shadow.normalBias = 0.035;
var SHADOW_TEXEL = 190 / 2048;
scene.add(sun);
scene.add(sun.target);
function facadeTex() {
  const c = document.createElement("canvas");
  c.width = c.height = 64;
  const g = c.getContext("2d");
  g.fillStyle = "#d9d2c2";
  g.fillRect(0, 0, 64, 64);
  g.fillStyle = "#8e9aa3";
  g.fillRect(14, 12, 36, 34);
  g.fillStyle = "#b9b1a0";
  g.fillRect(0, 0, 64, 4);
  g.fillRect(0, 60, 64, 4);
  g.fillRect(0, 0, 4, 64);
  g.fillRect(60, 0, 4, 64);
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 4;
  return t;
}
function stoneTex() {
  const S = 256;
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d");
  g.fillStyle = "#d9d2c2";
  g.fillRect(0, 0, S, S);
  const courses = 4, ch = S / courses, bw = ch * 2;
  for (let r = 0; r < courses; r++) {
    const y = r * ch, off = (r % 2) * 0.5;
    for (let k = -1; k < S / bw + 1; k++) {
      const x = k * bw + off * bw;
      const t = 0.93 + Math.random() * 0.13;
      const warm = 1 + (Math.random() - 0.5) * 0.06;
      g.fillStyle = "rgb(" + Math.round(233 * t * warm) + "," + Math.round(225 * t) + "," + Math.round(206 * t / warm) + ")";
      g.fillRect(x + 1, y + 1, bw - 2, ch - 2);
      const grd = g.createLinearGradient(0, y, 0, y + ch);
      grd.addColorStop(0, "rgba(255,255,255,0.12)");
      grd.addColorStop(1, "rgba(88,78,62,0.12)");
      g.fillStyle = grd;
      g.fillRect(x + 1, y + 1, bw - 2, ch - 2);
    }
    g.fillStyle = "rgba(148,140,124,0.6)";
    g.fillRect(0, y, S, 2);
    for (let k = -1; k < S / bw + 1; k++) {
      g.fillRect(k * bw + off * bw, y, 2, ch);
    }
  }
  for (let i = 0; i < 9000; i++) {
    const a = Math.random() * 0.05;
    g.fillStyle = Math.random() > 0.5 ? "rgba(255,255,255," + a + ")" : "rgba(96,88,74," + a + ")";
    g.fillRect(Math.random() * S, Math.random() * S, 1.5, 1.5);
  }
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 8;
  return t;
}
var facMat = new MeshLambertMaterial({ map: facadeTex(), color: 16777215, side: FrontSide, vertexColors: true });
facMat.onBeforeCompile = (sh) => {
  sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP;varying vec3 vWN;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvWP=(modelMatrix*vec4(transformed,1.0)).xyz;vWN=normalize(mat3(modelMatrix)*objectNormal);");
  sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vWP;varying vec3 vWN;\nfloat h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\nfloat n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(h21(i),h21(i+vec2(1.0,0.0)),f.x),mix(h21(i+vec2(0.0,1.0)),h21(i+vec2(1.0,1.0)),f.x),f.y);}").replace("#include <map_fragment>", `
  if(abs(vWN.y)>0.55){ diffuseColor.rgb=vec3(0.66,0.64,0.60); }
  else {
    float u = abs(vWN.x)>abs(vWN.z) ? vWP.z : vWP.x;
    vec2 cell = vec2(u/3.4, vWP.y/3.3);
    vec2 f = fract(cell);
    float grain = n2(vWP.xy*3.0+vWP.zz*2.0)*0.06 + n2(vec2(u*0.7, vWP.y*0.35))*0.05;
    vec3 wall = vec3(0.80,0.775,0.715) + grain;
    if(vWP.y < 1.1) wall *= 0.72;
    float band = smoothstep(0.985,1.0,f.y)+smoothstep(0.015,0.0,f.y);
    wall = mix(wall, wall*1.10, clamp(band,0.0,1.0));
    float wx0=0.24, wx1=0.76, wy0=0.26, wy1=0.80;
    float inWin = step(wx0,f.x)*step(f.x,wx1)*step(wy0,f.y)*step(f.y,wy1);
    float frame = step(wx0-0.035,f.x)*step(f.x,wx1+0.035)*step(wy0-0.03,f.y)*step(f.y,wy1+0.03) - inWin;
    vec3 frameCol = vec3(0.70,0.68,0.64);
    float gv = (f.y-wy0)/(wy1-wy0);
    vec3 glass = mix(vec3(0.16,0.20,0.235), vec3(0.42,0.52,0.60), pow(gv,1.3));
    glass += (h21(floor(cell))*0.06-0.03);
    float mull = smoothstep(0.02,0.0,abs(f.x-0.5))*step(wy0,f.y)*step(f.y,wy1);
    glass = mix(glass, frameCol*0.92, mull*0.85);
    float sill = smoothstep(0.012,0.0,abs(f.y-(wy0-0.035)))*step(wx0-0.05,f.x)*step(f.x,wx1+0.05);
    float lintel = smoothstep(0.020,0.0,abs(f.y-(wy1+0.035)))*step(wx0-0.05,f.x)*step(f.x,wx1+0.05);
    float egx = min(f.x-wx0, wx1-f.x)/(wx1-wx0);
    float egy = min(f.y-wy0, wy1-f.y)/(wy1-wy0);
    float edge = min(egx,egy);
    glass *= mix(0.42,1.0,smoothstep(0.0,0.30,edge));
    glass *= mix(0.62,1.0,smoothstep(0.0,0.55,(wy1-f.y)/(wy1-wy0)));
    glass *= mix(0.80,1.0,smoothstep(0.0,0.55,(f.y-wy0)/(wy1-wy0)));
    wall *= mix(0.80,1.0,smoothstep(wy0-0.22,wy0-0.02,f.y));
    vec3 col = wall;
    col = mix(col, wall*0.55, lintel*0.8);
    col = mix(col, frameCol, clamp(frame,0.0,1.0));
    col = mix(col, glass, inWin);
    col = mix(col, vec3(0.95,0.93,0.89), sill*0.80);
    col = mix(col, frameCol*0.86, clamp(lintel*0.9,0.0,1.0));
    diffuseColor.rgb = col;
  }`);
};
var ovMat = new MeshLambertMaterial({ color: 10467016 });
var ovCount = 0;
function groundTex(kind) {
  const N = 128, c = document.createElement("canvas");
  c.width = c.height = N;
  const x = c.getContext("2d");
  if (kind === "walk") {
    x.fillStyle = "#b4b1a8";
    x.fillRect(0, 0, N, N);
    for (let i = 0; i < 2600; i++) {
      const a = Math.random() * 0.1;
      x.fillStyle = `rgba(0,0,0,${a})`;
      x.fillRect(Math.random() * N, Math.random() * N, 2, 2);
    }
    x.strokeStyle = "rgba(60,58,54,0.55)";
    x.lineWidth = 2;
    for (let i = 0; i <= 2; i++) {
      const q = i * N / 2;
      x.beginPath();
      x.moveTo(q, 0);
      x.lineTo(q, N);
      x.stroke();
      x.beginPath();
      x.moveTo(0, q);
      x.lineTo(N, q);
      x.stroke();
    }
    x.strokeStyle = "rgba(255,255,255,0.18)";
    x.lineWidth = 1;
    for (let i = 0; i <= 2; i++) {
      const q = i * N / 2 + 2;
      x.beginPath();
      x.moveTo(q, 0);
      x.lineTo(q, N);
      x.stroke();
    }
  } else {
    x.fillStyle = "#3f4245";
    x.fillRect(0, 0, N, N);
    for (let i = 0; i < 9e3; i++) {
      const g = Math.random();
      x.fillStyle = g > 0.5 ? `rgba(255,255,255,${Math.random() * 0.035})` : `rgba(0,0,0,${Math.random() * 0.09})`;
      x.fillRect(Math.random() * N, Math.random() * N, 2, 2);
    }
    for (let i = 0; i < 40; i++) {
      x.strokeStyle = `rgba(0,0,0,${Math.random() * 0.12})`;
      x.lineWidth = 1 + Math.random() * 2;
      x.beginPath();
      const y0 = Math.random() * N;
      x.moveTo(0, y0);
      x.bezierCurveTo(N * 0.3, y0 + 6, N * 0.6, y0 - 6, N, y0);
      x.stroke();
    }
  }
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 4;
  t.colorSpace = SRGBColorSpace;
  return t;
}
var roadTex = groundTex("road");
var walkTex = groundTex("walk");
function treeTex() {
  const W = 64, H2 = 96, c = document.createElement("canvas");
  c.width = W; c.height = H2;
  const x = c.getContext("2d");
  x.clearRect(0, 0, W, H2);
  x.fillStyle = "#5d4a33";
  x.fillRect(W / 2 - 3, 58, 6, H2 - 58);
  x.fillStyle = "#4a3a28";
  x.fillRect(W / 2 + 1, 58, 2, H2 - 58);
  const blobs = [[32, 34, 25], [19, 44, 17], [45, 43, 18], [27, 22, 16], [41, 24, 15]];
  const cols = ["#3d6b31", "#477a38", "#315a27", "#527f3c"];
  for (let i = 0; i < blobs.length; i++) {
    const b = blobs[i];
    x.fillStyle = cols[i % cols.length];
    x.beginPath();
    x.arc(b[0], b[1], b[2], 0, Math.PI * 2);
    x.fill();
  }
  for (let i = 0; i < 220; i++) {
    const a = Math.random() * Math.PI * 2, r = Math.random() * 27;
    const px = 32 + Math.cos(a) * r, py = 33 + Math.sin(a) * r * 0.9;
    if (py > 58) continue;
    x.fillStyle = Math.random() > 0.5 ? "rgba(150,190,110,0.30)" : "rgba(20,50,15,0.28)";
    x.fillRect(px, py, 2, 2);
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
function leafTex() {
  const N2 = 96, c = document.createElement("canvas");
  c.width = N2; c.height = N2;
  const x = c.getContext("2d");
  x.fillStyle = "#ffffff";
  x.fillRect(0, 0, N2, N2);
  const shades = ["#ffffff", "#f4fbe8", "#dcebc4", "#b9d29b", "#8fb471", "#6a9153", "#4e723c"];
  for (let i = 0; i < 1400; i++) {
    const px = Math.random() * N2, py = Math.random() * N2;
    const r = 1.4 + Math.random() * 3.4;
    x.fillStyle = shades[Math.floor(Math.random() * shades.length)];
    x.globalAlpha = 0.55 + Math.random() * 0.45;
    x.beginPath();
    x.ellipse(px, py, r, r * (0.55 + Math.random() * 0.5), Math.random() * 3.14, 0, Math.PI * 2);
    x.fill();
  }
  x.globalAlpha = 1;
  for (let i = 0; i < 44; i++) {
    x.fillStyle = "rgba(26,48,20,0.42)";
    const px = Math.random() * N2, py = Math.random() * N2;
    x.beginPath();
    x.ellipse(px, py, 1.4 + Math.random() * 2.6, 0.9 + Math.random() * 1.8, Math.random() * 3.14, 0, Math.PI * 2);
    x.fill();
  }
  const t = new CanvasTexture(c);
  t.wrapS = t.wrapT = RepeatWrapping;
  t.anisotropy = 4;
  t.colorSpace = SRGBColorSpace;
  return t;
}
var leafMap = leafTex();
var treeMat = new MeshLambertMaterial({ map: treeTex(), transparent: true, alphaTest: 0.45, side: DoubleSide });
function furnTex(kind) {
  const W = 48, H2 = 128, c = document.createElement("canvas");
  c.width = W; c.height = H2;
  const x = c.getContext("2d");
  x.clearRect(0, 0, W, H2);
  if (kind === "lamp") {
    x.fillStyle = "#3c4247"; x.fillRect(W / 2 - 2, 12, 4, H2 - 12);
    x.fillStyle = "#2c3236"; x.fillRect(W / 2 - 1, 12, 2, H2 - 12);
    x.fillStyle = "#4a5257"; x.fillRect(W / 2 - 9, 5, 18, 8);
    x.fillStyle = "#ffe6b0"; x.fillRect(W / 2 - 6, 13, 12, 3);
  } else {
    x.fillStyle = "#7d5836"; x.fillRect(6, 56, 36, 5);
    x.fillStyle = "#6b4a2f"; x.fillRect(5, 72, 38, 6);
    x.fillStyle = "#4a3421"; x.fillRect(9, 78, 4, 42); x.fillRect(35, 78, 4, 42);
    x.fillStyle = "#5a4229"; x.fillRect(9, 100, 30, 3);
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}
var lampMat = new MeshLambertMaterial({ map: furnTex("lamp"), transparent: true, alphaTest: 0.4, side: DoubleSide });
var benchMat = new MeshLambertMaterial({ map: furnTex("bench"), transparent: true, alphaTest: 0.4, side: DoubleSide });
var roadMat = new MeshLambertMaterial({ map: roadTex, side: DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
var walkMat = new MeshLambertMaterial({ map: walkTex, side: DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
var kerbMat = new MeshLambertMaterial({ color: 13355199, side: DoubleSide, polygonOffset: true, polygonOffsetFactor: -1.5, polygonOffsetUnits: -1.5 });
var markMat = new MeshLambertMaterial({ color: 14211262, side: DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
var player = { x: 0, z: 0, yaw: 0, pitch: 0 };
var buildings = [];
var segs = [];
var cells = /* @__PURE__ */ new Map();
var CELL = 32;
var addCell = (cx, cz, item) => {
  const k = cx + "," + cz;
  if (!cells.has(k)) cells.set(k, []);
  cells.get(k).push(item);
};
var _keys = Object.keys(header.tiles);
var _sx = 0;
var _sy = 0;
for (const k of _keys) {
  const [a, b] = k.split(",").map(Number);
  _sx += a * 256 + 128;
  _sy += b * 256 + 128;
}
var OX0 = Math.round(_sx / _keys.length);
var OY0 = Math.round(_sy / _keys.length);
var TILE = 256;
var VIEW_TILES = 3;
var FACADE_TILES = 1;
var BALCONIES = false;
var tiles = /* @__PURE__ */ new Map();
var spawn = null;
var loadedBuildings = 0;
var wallMat = new MeshLambertMaterial({ map: stoneTex(), vertexColors: true, side: DoubleSide });
function windowTex() {
  const W = 96, H = 128;
  const c = document.createElement("canvas");
  c.width = W; c.height = H;
  const g = c.getContext("2d");
  const grd = g.createLinearGradient(0, 0, 0, H);
  grd.addColorStop(0, "#54697c");
  grd.addColorStop(0.55, "#3b4c5c");
  grd.addColorStop(1, "#2b3742");
  g.fillStyle = grd;
  g.fillRect(0, 0, W, H);
  const fw = 5;
  g.fillStyle = "#c2bbab";
  g.fillRect(0, 0, W, fw);
  g.fillRect(0, H - fw, W, fw);
  g.fillRect(0, 0, fw, H);
  g.fillRect(W - fw, 0, fw, H);
  g.fillRect(0, Math.round(H / 2) - 1, W, 3);
  g.fillRect(Math.round(W / 2) - 1, 0, 3, H);
  g.fillStyle = "rgba(0,0,0,0.25)";
  g.fillRect(fw, fw, W - 2 * fw, 3);
  g.fillRect(fw, fw, 3, H - 2 * fw);
  g.fillStyle = "rgba(255,255,255,0.10)";
  g.fillRect(fw, H - fw - 10, W - 2 * fw, 8);
  const t = new CanvasTexture(c);
  t.anisotropy = 4;
  return t;
}
var glassMat = new MeshPhongMaterial({ map: windowTex(), color: 16777215, shininess: 90, specular: 10466500, side: DoubleSide });
var sillMat = new MeshLambertMaterial({ color: 14736593, side: DoubleSide });
var roofMat = new MeshLambertMaterial({ color: 9275257, side: DoubleSide });
var greenMat = new MeshLambertMaterial({ color: 3494970 });
async function addPanels(key, group) {
  const ent = pHeader.tiles[key];
  if (!ent) return;
  const raw = await range(PANELS[ent[0]], pBase[ent[0]] + ent[1], ent[2]);
  const buf = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  let o = 0;
  const nW = dv.getUint32(o, true);
  o += 4;
  const nG = dv.getUint32(o, true);
  o += 4;
  const nS = dv.getUint32(o, true);
  o += 4;
  const nR = dv.getUint32(o, true);
  o += 4;
  const WP = new Float32Array(nW * 3), WN = new Float32Array(nW * 3), WC = new Float32Array(nW * 3), WU = new Float32Array(nW * 2);
  for (let i = 0; i < nW; i++) {
    WP[i * 3] = dv.getInt16(o, true) / 50;
    WP[i * 3 + 1] = dv.getInt16(o + 2, true) / 50;
    WP[i * 3 + 2] = -dv.getInt16(o + 4, true) / 50;
    o += 6;
    WN[i * 3] = dv.getInt8(o) / 127;
    WN[i * 3 + 1] = dv.getInt8(o + 1) / 127;
    WN[i * 3 + 2] = -dv.getInt8(o + 2) / 127;
    o += 3;
    WC[i * 3] = dv.getUint8(o) / 200;
    WC[i * 3 + 1] = dv.getUint8(o + 1) / 200;
    WC[i * 3 + 2] = dv.getUint8(o + 2) / 200;
    o += 3;
    WU[i * 2] = dv.getInt16(o, true) / 32;
    WU[i * 2 + 1] = dv.getInt16(o + 2, true) / 32;
    o += 4;
  }
  const mk = (n, mat, withCol, withUV) => {
    const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = withCol ? new Float32Array(n * 3) : null, U = withUV ? new Float32Array(n * 2) : null;
    for (let i = 0; i < n; i++) {
      P[i * 3] = dv.getInt16(o, true) / 50;
      P[i * 3 + 1] = dv.getInt16(o + 2, true) / 50;
      P[i * 3 + 2] = -dv.getInt16(o + 4, true) / 50;
      o += 6;
      N[i * 3] = dv.getInt8(o) / 127;
      N[i * 3 + 1] = dv.getInt8(o + 1) / 127;
      N[i * 3 + 2] = -dv.getInt8(o + 2) / 127;
      o += 3;
    }
    return { P, N };
  };
  const mkG = (n) => {
    const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) {
      P[i * 3] = dv.getInt16(o, true) / 50;
      P[i * 3 + 1] = dv.getInt16(o + 2, true) / 50;
      P[i * 3 + 2] = -dv.getInt16(o + 4, true) / 50;
      o += 6;
      N[i * 3] = dv.getInt8(o) / 127;
      N[i * 3 + 1] = dv.getInt8(o + 1) / 127;
      N[i * 3 + 2] = -dv.getInt8(o + 2) / 127;
      o += 3;
      U[i * 2] = dv.getUint16(o, true) / 256;
      U[i * 2 + 1] = dv.getUint16(o + 2, true) / 256;
      o += 4;
    }
    return { P, N, U };
  };
  const g1 = mkG(nG), g2 = mk(nS), g3 = mk(nR);
  const geo = (P, N, C, U) => {
    const g = new BufferGeometry();
    g.setAttribute("position", new BufferAttribute(P, 3));
    g.setAttribute("normal", new BufferAttribute(N, 3));
    if (C) g.setAttribute("color", new BufferAttribute(C, 3));
    if (U) g.setAttribute("uv", new BufferAttribute(U, 2));
    return g;
  };
  const m1 = new Mesh(geo(WP, WN, WC, WU), wallMat);
  m1.castShadow = true;
  m1.receiveShadow = true;
  group.add(m1);
  if (nG) {
    const m2 = new Mesh(geo(g1.P, g1.N, null, g1.U), glassMat);
    m2.castShadow = false;
    m2.receiveShadow = true;
    group.add(m2);
  }
  if (nS) {
    const m3 = new Mesh(geo(g2.P, g2.N), sillMat);
    m3.castShadow = true;
    m3.receiveShadow = true;
    group.add(m3);
  }
  if (nR) {
    const m4 = new Mesh(geo(g3.P, g3.N), roofMat);
    m4.castShadow = true;
    m4.receiveShadow = true;
    group.add(m4);
  }
  return nW;
}
function reindex() {
  segs.length = 0;
  buildings.length = 0;
  cells.clear();
  for (const t of tiles.values()) {
    for (const s of t.segs) segs.push(s);
    for (const p of t.polys) {
      buildings.push(p);
      const xs = p.map((q) => q[0]), zs = p.map((q) => q[1]);
      for (let cx = Math.floor(Math.min(...xs) / CELL); cx <= Math.floor(Math.max(...xs) / CELL); cx++)
        for (let cz = Math.floor(Math.min(...zs) / CELL); cz <= Math.floor(Math.max(...zs) / CELL); cz++) addCell(cx, cz, p);
    }
  }
  loadedBuildings = buildings.length;
  status.textContent = `\u05DE\u05E8\u05DB\u05D6 \u05D4\u05E2\u05D9\u05E8 \xB7 ${loadedBuildings} \u05DE\u05D1\u05E0\u05D9\u05DD \xB7 ${segs.length} \u05DE\u05E7\u05D8\u05E2\u05D9 \u05E8\u05D7\u05D5\u05D1` + (ovCount ? ` \xB7 ${ovCount} \u05D0\u05EA\u05E8\u05D9\u05DD \u05D9\u05D3\u05E0\u05D9\u05D9\u05DD` : "");
}
function buildBalconies(group, BALC) {
  if (!BALC.length) return;
  const BP = [], BN = [], BC = [];
  const tri = (a, b2, c3, nx, ny, nz, col) => {
    for (const q of [a, b2, c3]) {
      BP.push(q[0], q[1], q[2]);
      BN.push(nx, ny, nz);
      BC.push(col[0], col[1], col[2]);
    }
  };
  const quad = (a, b2, c3, d, nx, ny, nz, col) => {
    tri(a, b2, c3, nx, ny, nz, col);
    tri(a, c3, d, nx, ny, nz, col);
  };
  for (const bb of BALC) {
    const ca = Math.cos(bb.yaw), sa = Math.sin(bb.yaw);
    const wx = (lx, lz) => bb.x + lx * ca + lz * sa;
    const wz = (lx, lz) => bb.z - lx * sa + lz * ca;
    const V = (x, y, z) => [wx(x, z), bb.y + y, wz(x, z)];
    const NN = (nx, ny, nz) => [nx * ca + nz * sa, ny, -nx * sa + nz * ca];
    const box = (cx2, cy2, cz2, sx, sy, sz, col) => {
      const x0 = cx2 - sx / 2, x1 = cx2 + sx / 2, y0 = cy2 - sy / 2, y1 = cy2 + sy / 2, z0 = cz2 - sz / 2, z1 = cz2 + sz / 2;
      let n;
      n = NN(0, 0, 1); quad(V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1), n[0], n[1], n[2], col);
      n = NN(0, 0, -1); quad(V(x1, y0, z0), V(x0, y0, z0), V(x0, y1, z0), V(x1, y1, z0), n[0], n[1], n[2], col);
      n = NN(1, 0, 0); quad(V(x1, y0, z1), V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), n[0], n[1], n[2], col);
      n = NN(-1, 0, 0); quad(V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1), V(x0, y1, z0), n[0], n[1], n[2], col);
      n = NN(0, 1, 0); quad(V(x0, y1, z1), V(x1, y1, z1), V(x1, y1, z0), V(x0, y1, z0), n[0], n[1], n[2], col);
      n = NN(0, -1, 0); quad(V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1), n[0], n[1], n[2], col);
    };
    const w = bb.w, d = bb.d, ph = 0.95;
    const stone = bb.tone, rail = [bb.tone[0] * 1.02, bb.tone[1] * 1.02, bb.tone[2] * 1.02];
    box(0, -0.11, d / 2, w, 0.22, d, stone);
    box(0, 0.34, d - 0.05, w, ph, 0.09, rail);
    box(-w / 2 + 0.045, 0.34, d / 2, 0.09, ph, d, rail);
    box(w / 2 - 0.045, 0.34, d / 2, 0.09, ph, d, rail);
  }
  const bg = new BufferGeometry();
  bg.setAttribute("position", new Float32BufferAttribute(BP, 3));
  bg.setAttribute("normal", new Float32BufferAttribute(BN, 3));
  bg.setAttribute("color", new Float32BufferAttribute(BC, 3));
  const bm = new Mesh(bg, new MeshLambertMaterial({ vertexColors: true, side: DoubleSide }));
  bm.castShadow = true;
  bm.receiveShadow = true;
  group.add(bm);
  window.__balcN = (window.__balcN || 0) + BALC.length;
}

function buildHeaters(group, HEAT, roofMesh, ox, oy) {
  if (HEAT.length) {
    const HP = [], HN = [], HC2 = [];
    const tri = (a, b2, c3, nx, ny, nz, col) => {
      for (const q of [a, b2, c3]) {
        HP.push(q[0], q[1], q[2]);
        HN.push(nx, ny, nz);
        HC2.push(col[0], col[1], col[2]);
      }
    };
    const quad = (a, b2, c3, d, nx, ny, nz, col) => {
      tri(a, b2, c3, nx, ny, nz, col);
      tri(a, c3, d, nx, ny, nz, col);
    };
    const tankCol = [0.91, 0.9, 0.87], panelCol = [0.12, 0.15, 0.22], frameCol = [0.5, 0.51, 0.53], capCol = [0.74, 0.75, 0.77];
    const inPoly = (poly, px, pz) => {
      let c2 = false;
      for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
        const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
        if ((zi > pz) !== (zj > pz) && px < (xj - xi) * (pz - zi) / (zj - zi) + xi) c2 = !c2;
      }
      return c2;
    };
    let roofP = null, roofCount = 0;
    if (roofMesh) { roofP = roofMesh.geometry.attributes.position; roofCount = roofP.count; }
    for (const hh of HEAT) {
      let hY = hh.y;
      if (roofP) {
        let best = -Infinity;
        for (let i = 0; i < roofCount; i++) {
          const vx = roofP.getX(i) + ox, vz = roofP.getZ(i) - oy;
          if (vx < hh.x - 40 || vx > hh.x + 40 || vz < hh.z - 40 || vz > hh.z + 40) continue;
          if (!inPoly(hh.poly, vx, vz)) continue;
          const vy = roofP.getY(i);
          if (vy > best) best = vy;
        }
        if (best > -Infinity && best > hY - 30 && best < hY + 30) hY = best;
      }
      const ca = Math.cos(hh.yaw), sa = Math.sin(hh.yaw);
      const wx = (lx, lz) => hh.x + lx * ca + lz * sa;
      const wz = (lx, lz) => hh.z - lx * sa + lz * ca;
      const V = (x, y, z) => [wx(x, z), hY + y, wz(x, z)];
      const NN = (nx, ny, nz) => [nx * ca + nz * sa, ny, -nx * sa + nz * ca];
      const box = (cx2, cy2, cz2, sx, sy, sz, col) => {
        const x0 = cx2 - sx / 2, x1 = cx2 + sx / 2, y0 = cy2 - sy / 2, y1 = cy2 + sy / 2, z0 = cz2 - sz / 2, z1 = cz2 + sz / 2;
        let n;
        n = NN(0, 0, 1); quad(V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1), n[0], n[1], n[2], col);
        n = NN(0, 0, -1); quad(V(x1, y0, z0), V(x0, y0, z0), V(x0, y1, z0), V(x1, y1, z0), n[0], n[1], n[2], col);
        n = NN(1, 0, 0); quad(V(x1, y0, z1), V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), n[0], n[1], n[2], col);
        n = NN(-1, 0, 0); quad(V(x0, y0, z0), V(x0, y0, z1), V(x0, y1, z1), V(x0, y1, z0), n[0], n[1], n[2], col);
        n = NN(0, 1, 0); quad(V(x0, y1, z1), V(x1, y1, z1), V(x1, y1, z0), V(x0, y1, z0), n[0], n[1], n[2], col);
        n = NN(0, -1, 0); quad(V(x0, y0, z0), V(x1, y0, z0), V(x1, y0, z1), V(x0, y0, z1), n[0], n[1], n[2], col);
      };
      const tilt = 0.62, hl = 0.88, pw = 1.26, yLow = 0.10, yHigh = 0.10 + Math.sin(tilt) * pw;
      const nrm = NN(0, Math.cos(tilt), -Math.sin(tilt));
      quad(V(-hl, yLow, -pw / 2), V(hl, yLow, -pw / 2), V(hl, yHigh, pw / 2), V(-hl, yHigh, pw / 2), nrm[0], nrm[1], nrm[2], panelCol);
      box(0, 0.06, -pw / 2, hl * 2 + 0.08, 0.12, 0.07, frameCol);
      for (const sx2 of [-hl + 0.08, hl - 0.08]) {
        box(sx2, 0.3, -pw / 2 + 0.07, 0.07, 0.6, 0.07, frameCol);
        box(sx2, (yHigh + 0.05) / 2, pw / 2 - 0.07, 0.07, yHigh + 0.05, 0.07, frameCol);
      }
      box(-0.55, yHigh + 0.17, pw / 2 - 0.14, 0.06, 0.34, 0.06, frameCol);
      box(0.55, yHigh + 0.17, pw / 2 - 0.14, 0.06, 0.34, 0.06, frameCol);
      const R = 0.3, LEN = 1.5, SIDES = 10, ty = yHigh + 0.42, tz = pw / 2 - 0.14;
      for (let i = 0; i < SIDES; i++) {
        const a0 = i / SIDES * Math.PI * 2, a1 = (i + 1) / SIDES * Math.PI * 2;
        const y0 = Math.cos(a0) * R, z0 = Math.sin(a0) * R, y1 = Math.cos(a1) * R, z1 = Math.sin(a1) * R;
        const am = (a0 + a1) / 2;
        const nn = NN(0, Math.cos(am), Math.sin(am));
        quad(V(-LEN / 2, ty + y0, tz + z0), V(-LEN / 2, ty + y1, tz + z1), V(LEN / 2, ty + y1, tz + z1), V(LEN / 2, ty + y0, tz + z0), nn[0], nn[1], nn[2], tankCol);
        const c1 = NN(-1, 0, 0), c2 = NN(1, 0, 0);
        tri(V(-LEN / 2, ty, tz), V(-LEN / 2, ty + y0, tz + z0), V(-LEN / 2, ty + y1, tz + z1), c1[0], c1[1], c1[2], capCol);
        tri(V(LEN / 2, ty, tz), V(LEN / 2, ty + y1, tz + z1), V(LEN / 2, ty + y0, tz + z0), c2[0], c2[1], c2[2], capCol);
      }
    }
    const hg = new BufferGeometry();
    hg.setAttribute("position", new Float32BufferAttribute(HP, 3));
    hg.setAttribute("normal", new Float32BufferAttribute(HN, 3));
    hg.setAttribute("color", new Float32BufferAttribute(HC2, 3));
    const hm = new Mesh(hg, new MeshLambertMaterial({ vertexColors: true, side: DoubleSide }));
    hm.castShadow = true;
    hm.receiveShadow = true;
    group.add(hm);
    window.__heatN = (window.__heatN || 0) + HEAT.length;
  }
}

async function buildTile(key) {
  const ent = header.tiles[key];
  if (!ent) return;
  const blob = JSON.parse(new TextDecoder().decode(await range(PACK, 8 + headerLen + ent[0], ent[1])));
  const [tx, ty] = key.split(",").map(Number);
  const ox = tx * 256 + 128 - OX0, oy = ty * 256 + 128 - OY0;
  const group = new Group();
  scene.add(group);
  const _pt = tileKeyAt(player.x, player.z).split(",").map(Number);
  const usePanels = !!pHeader.tiles[key] && Math.abs(tx - _pt[0]) <= FACADE_TILES && Math.abs(ty - _pt[1]) <= FACADE_TILES;
  const tsegs = [], tpolys = [], facBld = [], HEAT = [], BALC = [];
  const TPPOS = [];
  const ROADQ = [], WALKQ = [], ROADUV = [], WALKUV = [], MARKQ = [];
  const inTile = (x, z) => Math.abs(x - ox) <= 128.5 && Math.abs(z + oy) <= 128.5;
  for (const a of blob.a) {
    const sh = new Shape(a.p.map(([x, y]) => new Vector2(x, y)));
    const m = new Mesh(new ShapeGeometry(sh), greenMat);
    m.rotation.x = -Math.PI / 2;
    const gpx = a.p.reduce((s2, q) => s2 + q[0], 0) / a.p.length, gpz = a.p.reduce((s2, q) => s2 + q[1], 0) / a.p.length;
    m.position.set(ox, heightAt(ox + gpx, -(oy + gpz)) + 0.02, -oy);
    group.add(m);
  }
  for (const b of blob.b) {
    const pts = b.p.map(([x, y]) => [ox + x, -(oy + y)]);
    let area2 = 0;
    for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) area2 += pts[j][0] * pts[i][1] - pts[i][0] * pts[j][1];
    area2 = Math.abs(area2) / 2;
    const bx = [Math.min(...pts.map((q) => q[0])), Math.max(...pts.map((q) => q[0]))], bz = [Math.min(...pts.map((q) => q[1])), Math.max(...pts.map((q) => q[1]))];
    if (area2 > 4e3 || Math.hypot(bx[1] - bx[0], bz[1] - bz[0]) > 160) continue;
    const bx0 = pts.reduce((a, q) => a + q[0], 0) / pts.length, bz0 = pts.reduce((a, q) => a + q[1], 0) / pts.length;
    if (!inTile(bx0, bz0)) continue;
    const ov = b.id != null ? OVR[String(b.id)] : null;
    if (ov) {
      const xs = b.p.map((q) => q[0]), zs = b.p.map((q) => q[1]);
      const w = Math.max(...xs) - Math.min(...xs), d = Math.max(...zs) - Math.min(...zs);
      const cx = (Math.max(...xs) + Math.min(...xs)) / 2, cz = (Math.max(...zs) + Math.min(...zs)) / 2;
      const hh = ov.h || b.h || 30;
      const m = new Mesh(new BoxGeometry(w, hh, d), ovMat);
      m.position.set(ox + cx, heightAt(ox + cx, -(oy + cz)) + hh / 2, -(oy + cz));
      m.castShadow = true;
      m.receiveShadow = true;
      group.add(m);
      tpolys.push(pts);
      ovCount++;
      continue;
    }
    const h = Math.min(b.h || (b.lv ? b.lv * 3.2 + 1.2 : 9), 90);
    const hue = (Math.random() - 0.5) * 0.1, warm = 1 + (Math.random() - 0.5) * 0.16;
    const tone = [0.95 + warm * 0.05 + hue * 0.3, 0.94 + warm * 0.04, 0.9 + warm * 0.02 - hue * 0.4];
    if (!usePanels) {
      const sh = new Shape(b.p.map(([x, y]) => new Vector2(x, y)));
      const g = new ExtrudeGeometry(sh, { depth: h, bevelEnabled: false });
      const pc = g.attributes.position.count;
      const col = new Float32Array(pc * 3);
      for (let i = 0; i < pc; i++) {
        col[i * 3] = tone[0];
        col[i * 3 + 1] = tone[1];
        col[i * 3 + 2] = tone[2];
      }
      g.setAttribute("color", new BufferAttribute(col, 3));
      const m = new Mesh(g, facMat);
      m.rotation.x = -Math.PI / 2;
      let bmin = Infinity;
      for (const q of b.p) bmin = Math.min(bmin, heightAt(ox + q[0], -(oy + q[1])));
      if (!isFinite(bmin)) bmin = heightAt(ox, -oy);
      m.position.set(ox, bmin, -oy);
      m.castShadow = true;
      m.receiveShadow = true;
      group.add(m);
      if (BALCONIES && h >= 9) {
        const inPts = (px, pz) => {
          let c2 = false;
          for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
            const xi = pts[i][0], zi = pts[i][1], xj = pts[j][0], zj = pts[j][1];
            if ((zi > pz) !== (zj > pz) && px < (xj - xi) * (pz - zi) / (zj - zi) + xi) c2 = !c2;
          }
          return c2;
        };
        const floors = Math.max(1, Math.floor(h / 3) - 1);
        const bseed = Math.abs(Math.sin(bx0 * 1.13 + bz0 * 0.57) * 24634.6345) % 1;
        let placed = 0;
        for (let ei = 0; ei < pts.length && placed < 9; ei++) {
          const a = pts[ei], b2 = pts[(ei + 1) % pts.length];
          const ex = b2[0] - a[0], ez = b2[1] - a[1], el = Math.hypot(ex, ez);
          if (el < 6.5 || el > 48) continue;
          if ((ei * 0.37 + bseed) % 1 > 0.8) continue;
          const mx2 = (a[0] + b2[0]) / 2, mz2 = (a[1] + b2[1]) / 2;
          let nx = -ez / el, nz = ex / el, yawE = Math.atan2(-ez, ex);
          if (inPts(mx2 + nx * 0.9, mz2 + nz * 0.9)) { nx = -nx; nz = -nz; yawE += Math.PI; }
          const per = Math.max(1, Math.min(3, Math.floor(el / 9)));
          const w2 = Math.min(3.4, el / per - 0.9);
          if (w2 < 1.8) continue;
          for (let fi = 1; fi <= floors && placed < 9; fi++) {
            if ((fi + ei + Math.round(bseed * 7)) % 3 === 2) continue;
            for (let k = 0; k < per && placed < 9; k++) {
              const t2 = (k + 0.5) / per;
              const ox2 = a[0] + ex * t2 + nx * 0.02, oz2 = a[1] + ez * t2 + nz * 0.02;
              BALC.push({ x: ox2, z: oz2, y: bmin + fi * 3 + 0.05, yaw: yawE, w: w2, d: 1.15, tone });
              placed++;
            }
          }
        }
      }
    }
    tpolys.push(pts);
    if (h > 7 && area2 > 170) {
      const inside2 = (px, pz) => {
        let c2 = false;
        for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
          const xi = pts[i][0], zi = pts[i][1], xj = pts[j][0], zj = pts[j][1];
          if ((zi > pz) !== (zj > pz) && px < (xj - xi) * (pz - zi) / (zj - zi) + xi) c2 = !c2;
        }
        return c2;
      };
      const edgeDist = (px, pz) => {
        let m = Infinity;
        for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
          const ax = pts[j][0], az = pts[j][1], bxx = pts[i][0], bzz = pts[i][1];
          const dx = bxx - ax, dz = bzz - az, L2 = dx * dx + dz * dz || 1;
          let t2 = ((px - ax) * dx + (pz - az) * dz) / L2;
          t2 = t2 < 0 ? 0 : t2 > 1 ? 1 : t2;
          const d = Math.hypot(px - (ax + dx * t2), pz - (az + dz * t2));
          if (d < m) m = d;
        }
        return m;
      };
      const rnd = Math.abs(Math.sin(bx0 * 0.37 + bz0 * 0.71) * 43758.5453) % 1;
      if (rnd < 0.72) {
        let px2 = null, pz2 = null;
        if (inside2(bx0, bz0) && edgeDist(bx0, bz0) > 2.4) { px2 = bx0; pz2 = bz0; }
        if (px2 === null) {
          const xs = pts.map((q) => q[0]), zs = pts.map((q) => q[1]);
          const mnx = Math.min(...xs), mxx = Math.max(...xs), mnz = Math.min(...zs), mxz = Math.max(...zs);
          let best = -1;
          for (let i = 1; i < 10; i++) for (let j = 1; j < 10; j++) {
            const cx2 = mnx + (mxx - mnx) * i / 10, cz2 = mnz + (mxz - mnz) * j / 10;
            if (!inside2(cx2, cz2)) continue;
            const d = edgeDist(cx2, cz2);
            if (d > 2.4 && d > best) { best = d; px2 = cx2; pz2 = cz2; }
          }
        }
        if (px2 !== null) {
          let bl = 0, byaw = 0;
          for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
            const dx = pts[i][0] - pts[j][0], dz = pts[i][1] - pts[j][1], l = dx * dx + dz * dz;
            if (l > bl) { bl = l; byaw = Math.atan2(-dz, dx); }
          }
          let rb = Infinity;
          for (const q of b.p) rb = Math.min(rb, heightAt(ox + q[0], -(oy + q[1])));
          if (!isFinite(rb)) rb = heightAt(ox, -oy);
          HEAT.push({ x: px2, z: pz2, y: rb + h, rb, h, yaw: byaw, poly: pts });
        }
      }
    }
  }
  buildBalconies(group, BALC);
  for (const r of blob.r) {
    const w = r.c <= 2 ? 14 : r.c <= 4 ? 10 : r.c <= 6 ? 8 : r.c <= 8 ? 3 : 5;
    for (let i = 1; i < r.p.length; i++) {
      const [x1, y1] = r.p[i - 1], [x2, y2] = r.p[i];
      const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy);
      if (L < 0.5) continue;
      tsegs.push({ x1: ox + x1, z1: -(oy + y1), x2: ox + x2, z2: -(oy + y2), w });
      const ux = dx / L, uz = -dy / L;
      const nx = -uz, nz = ux;
      const px1 = ox + x1, pz1 = -(oy + y1), px2 = ox + x2, pz2 = -(oy + y2);
      const add = (arr, ww, y0, tile, off) => {
        const UVQ = arr === WALKQ ? WALKUV : ROADUV;
        const hw = ww / 2;
        const o0 = off || 0;
        const q = (X, Z) => [X / tile, Z / tile];
        const nsub = Math.max(1, Math.ceil(L / 9));
        for (let k2 = 0; k2 < nsub; k2++) {
          const ta = k2 / nsub, tb = (k2 + 1) / nsub;
          const ax = px1 + (px2 - px1) * ta + nx * o0, az = pz1 + (pz2 - pz1) * ta + nz * o0;
          const bx = px1 + (px2 - px1) * tb + nx * o0, bz = pz1 + (pz2 - pz1) * tb + nz * o0;
          const x1r = ax + nx * hw, z1r = az + nz * hw, x2r = ax - nx * hw, z2r = az - nz * hw;
          const x3r = bx - nx * hw, z3r = bz - nz * hw, x4r = bx + nx * hw, z4r = bz + nz * hw;
          const a1 = [x1r, heightAt(x1r, z1r) + y0, z1r], a2 = [x2r, heightAt(x2r, z2r) + y0, z2r];
          const b2 = [x3r, heightAt(x3r, z3r) + y0, z3r], b1 = [x4r, heightAt(x4r, z4r) + y0, z4r];
          arr.push(...a1, ...a2, ...b2, ...a1, ...b2, ...b1);
          const u1 = q(a1[0], a1[2]), u2 = q(a2[0], a2[2]), v2 = q(b2[0], b2[2]), v1 = q(b1[0], b1[2]);
          UVQ.push(...u1, ...u2, ...v2, ...u1, ...v2, ...v1);
        }
      };
      add(WALKQ, 3.2, 0.06, 3, w / 2 + 1.6);
      add(WALKQ, 3.2, 0.06, 3, -(w / 2 + 1.6));
      add(ROADQ, w, 0.1, 4, 0);
      if (!spawn && r.c <= 6 && L > 12) spawn = { x: ox + x1, z: -(oy + y1) };
    }
  }
  {
    const segDist = (px, pz, o) => {
      const dx = o.x2 - o.x1, dz = o.z2 - o.z1, L2 = dx * dx + dz * dz;
      let t = L2 > 0 ? ((px - o.x1) * dx + (pz - o.z1) * dz) / L2 : 0;
      t = Math.max(0, Math.min(1, t));
      return Math.hypot(px - (o.x1 + dx * t), pz - (o.z1 + dz * t));
    };
    const mark = (cx, cz, ux, uz, halfLen, halfWid) => {
      const nx = -uz, nz = ux;
      const P = [
        [cx - ux * halfLen + nx * halfWid, cz - uz * halfLen + nz * halfWid],
        [cx - ux * halfLen - nx * halfWid, cz - uz * halfLen - nz * halfWid],
        [cx + ux * halfLen - nx * halfWid, cz + uz * halfLen - nz * halfWid],
        [cx + ux * halfLen + nx * halfWid, cz + uz * halfLen + nz * halfWid]
      ];
      const Y = (q) => heightAt(q[0], q[1]) + 0.13;
      const A = [P[0][0], Y(P[0]), P[0][1]], B = [P[1][0], Y(P[1]), P[1][1]], C = [P[2][0], Y(P[2]), P[2][1]], D = [P[3][0], Y(P[3]), P[3][1]];
      MARKQ.push(...A, ...B, ...C, ...A, ...C, ...D);
    };
    for (const s of tsegs) {
      const dx = s.x2 - s.x1, dz = s.z2 - s.z1, L = Math.hypot(dx, dz);
      if (L < 6) continue;
      const ux = dx / L, uz = dz / L;
      let t0 = 0, t1 = L, jStart = false, jEnd = false;
      for (const o of tsegs) {
        if (o === s) continue;
        for (const e of [[o.x1, o.z1], [o.x2, o.z2]]) {
          const t = (e[0] - s.x1) * ux + (e[1] - s.z1) * uz;
          const perp = Math.abs((e[0] - s.x1) * -uz + (e[1] - s.z1) * ux);
          if (perp <= s.w / 2 + 6 && t > -1.5 && t < L + 1.5) {
            if (t <= L / 2) { t0 = Math.max(t0, t + 5); jStart = true; } else { t1 = Math.min(t1, t - 5); jEnd = true; }
          }
        }
      }
      if (t1 - t0 < 3) continue;
      const crossing = s.w >= 6;
      if (s.w >= 8.5) {
        const lanes = [0];
        if (s.w >= 9.5) lanes.push(-s.w / 4, s.w / 4);
        for (const off of lanes) {
          const dashLen = off === 0 ? 3 : 2.4, gap = off === 0 ? 5 : 4.6, wid = off === 0 ? 0.15 : 0.13;
          const from = t0 + (jStart && crossing ? 5.5 : 1.2);
          for (let t = from; t + dashLen < t1; t += dashLen + gap) {
            const tc = t + dashLen / 2;
            const cx = s.x1 + ux * tc - uz * off, cz = s.z1 + uz * tc + ux * off;
            let covered = false;
            for (const o of tsegs) {
              if (o === s) continue;
              if (segDist(cx, cz, o) < o.w / 2 + 2.6) { covered = true; break; }
            }
            if (covered) continue;
            mark(cx, cz, ux, uz, dashLen / 2, wid);
          }
        }
      }
      if (crossing) {
        const bar = (tAt) => {
          for (let o = -s.w / 2 + 0.9; o <= s.w / 2 - 0.9; o += 1.0) {
            const cx = s.x1 + ux * tAt - uz * o, cz = s.z1 + uz * tAt + ux * o;
            let covered = false;
            for (const q2 of tsegs) {
              if (q2 === s) continue;
              if (segDist(cx, cz, q2) < q2.w / 2 + 0.3) { covered = true; break; }
            }
            if (covered) continue;
            mark(cx, cz, ux, uz, 1.6, 0.25);
          }
        };
        if (jStart && t0 + 3.6 < t1) bar(t0 + 2.0);
        if (jEnd && t1 - 3.6 > t0) bar(t1 - 2.0);
      }
    }
  }
  {
    const inPoly = (px, pz, poly) => {
      let inside = false;
      for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
        const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
        if (((zi > pz) !== (zj > pz)) && (px < (xj - xi) * (pz - zi) / (zj - zi) + xi)) inside = !inside;
      }
      return inside;
    };
    const segD = (px, pz, o) => {
      const dx = o.x2 - o.x1, dz = o.z2 - o.z1, L2 = dx * dx + dz * dz;
      let t = L2 > 0 ? ((px - o.x1) * dx + (pz - o.z1) * dz) / L2 : 0;
      t = Math.max(0, Math.min(1, t));
      return Math.hypot(px - (o.x1 + dx * t), pz - (o.z1 + dz * t));
    };
    const TP = TPPOS, TP3 = [], TN3 = [], TC3 = [], TI = [], TUV = [];
    for (const s2 of tsegs) {
      if (s2.w < 6) continue;
      const dx = s2.x2 - s2.x1, dz = s2.z2 - s2.z1, L = Math.hypot(dx, dz);
      if (L < 16) continue;
      const ux = dx / L, uz = dz / L, nx = -uz, nz = ux;
      let side = 1;
      for (let t = 9; t < L - 9; t += 13, side = -side) {
        const off = side * (s2.w / 2 + 2.6);
        const cx = s2.x1 + ux * t + nx * off, cz = s2.z1 + uz * t + nz * off;
        let bad = false;
        for (const o of tsegs) if (o !== s2 && segD(cx, cz, o) < o.w / 2 + 1.4) { bad = true; break; }
        if (!bad) for (const poly of tpolys) if (inPoly(cx, cz, poly)) { bad = true; break; }
        if (bad) continue;
        const y = heightAt(cx, cz);
        TP.push([cx, cz]);
        const h = 6 + Math.abs(Math.sin(cx * 0.37 + cz * 0.21)) * 3.2;
        const wd = h * 0.66;
        const trunkH = h * 0.44, tr = Math.max(0.09, h * 0.026);
        const seg = 5, b0 = TP3.length / 3;
        for (let k = 0; k <= seg; k++) {
          const a2 = k / seg * Math.PI * 2, ca = Math.cos(a2), sa = Math.sin(a2);
          for (const yy of [0, trunkH]) {
            TP3.push(cx + ca * tr, y + yy, cz + sa * tr);
            TN3.push(ca, 0, sa);
            TC3.push(0.30, 0.23, 0.16);
            TUV.push(k / seg, yy > 0 ? 1 : 0);
          }
        }
        for (let k = 0; k < seg; k++) {
          const p0 = b0 + k * 2, p1 = b0 + (k + 1) * 2;
          TI.push(p0, p0 + 1, p1, p1, p0 + 1, p1 + 1);
        }
        const blob = (bx, by, bz, rx, ry, rz, shade) => {
          const S = 6, R2 = 4, s0 = TP3.length / 3;
          for (let i = 0; i <= R2; i++) {
            const phi = i / R2 * Math.PI, sy = Math.cos(phi), sr = Math.sin(phi);
            for (let j = 0; j <= S; j++) {
              const th = j / S * Math.PI * 2;
              const mx = sr * Math.cos(th), my = sy, mz = sr * Math.sin(th);
              TP3.push(bx + mx * rx, by + my * ry, bz + mz * rz);
              TN3.push(mx, my, mz);
              const sh = shade * (0.6 + 0.4 * Math.max(0, my));
              TC3.push(0.18 * sh, 0.43 * sh, 0.15 * sh);
              TUV.push((j / S) * 3.0, i / R2 * 2.0);
            }
          }
          for (let i = 0; i < R2; i++) for (let j = 0; j < S; j++) {
            const a2 = s0 + i * (S + 1) + j, b2 = a2 + 1, c2 = a2 + S + 1, d2 = c2 + 1;
            TI.push(a2, c2, b2, b2, c2, d2);
          }
        };
        blob(cx, y + h * 0.62, cz, wd * 0.58, h * 0.30, wd * 0.58, 1);
        blob(cx + wd * 0.2, y + h * 0.82, cz - wd * 0.14, wd * 0.36, h * 0.19, wd * 0.36, 1.12);
      }
    }
    if (TI.length) {
      const tg2 = new BufferGeometry();
      tg2.setAttribute("position", new Float32BufferAttribute(TP3, 3));
      tg2.setAttribute("normal", new Float32BufferAttribute(TN3, 3));
      tg2.setAttribute("color", new Float32BufferAttribute(TC3, 3));
      tg2.setAttribute("uv", new Float32BufferAttribute(TUV, 2));
      tg2.setIndex(TI);
      const tm2 = new Mesh(tg2, new MeshLambertMaterial({ vertexColors: true, map: leafMap }));
      tm2.receiveShadow = false;
      tm2.castShadow = true;
      group.add(tm2);
      window.__treeN = (window.__treeN || 0) + TP.length;
    }
    {
      const LQ = [], LUV = [], BQ = [], BUV = [];
      const bb = (Q, UV, cx, cz, y, wd, ht, ux, uz) => {
        for (const ax of [[ux, uz], [-uz, ux]]) {
          const hw = wd / 2;
          const p0 = [cx - ax[0] * hw, y, cz - ax[1] * hw], p1 = [cx + ax[0] * hw, y, cz + ax[1] * hw];
          const p2 = [cx + ax[0] * hw, y + ht, cz + ax[1] * hw], p3 = [cx - ax[0] * hw, y + ht, cz - ax[1] * hw];
          Q.push(...p0, ...p1, ...p2, ...p0, ...p2, ...p3);
          UV.push(0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1);
        }
      };
      const ok = (cx, cz) => {
        for (const o of tsegs) if (segD(cx, cz, o) < o.w / 2 + 1.0) return false;
        for (const poly of tpolys) if (inPoly(cx, cz, poly)) return false;
        for (const t of TP) if (Math.hypot(cx - t[0], cz - t[1]) < 2.4) return false;
        return true;
      };
      for (const s2 of tsegs) {
        if (s2.w < 6) continue;
        const dx = s2.x2 - s2.x1, dz = s2.z2 - s2.z1, L = Math.hypot(dx, dz);
        if (L < 16) continue;
        const ux = dx / L, uz = dz / L, nx = -uz, nz = ux;
        let side = -1;
        for (let t = 13; t < L - 9; t += 26, side = -side) {
          const off = side * (s2.w / 2 + 1.05);
          const cx = s2.x1 + ux * t + nx * off, cz = s2.z1 + uz * t + nz * off;
          if (!ok(cx, cz)) continue;
          bb(LQ, LUV, cx, cz, heightAt(cx, cz), 0.78, 5.4, ux, uz);
        }
        side = 1;
        for (let t = 22; t < L - 9; t += 39, side = -side) {
          const off = side * (s2.w / 2 + 1.45);
          const cx = s2.x1 + ux * t + nx * off, cz = s2.z1 + uz * t + nz * off;
          if (!ok(cx, cz)) continue;
          bb(BQ, BUV, cx, cz, heightAt(cx, cz), 1.9, 0.95, ux, uz);
        }
      }
      if (LQ.length) {
        const lg = new BufferGeometry();
        lg.setAttribute("position", new Float32BufferAttribute(LQ, 3));
        lg.setAttribute("uv", new Float32BufferAttribute(LUV, 2));
        lg.computeVertexNormals();
        const lm = new Mesh(lg, lampMat);
        lm.castShadow = true;
        group.add(lm);
        window.__lampN = (window.__lampN || 0) + LQ.length / 18;
      }
      if (BQ.length) {
        const bg = new BufferGeometry();
        bg.setAttribute("position", new Float32BufferAttribute(BQ, 3));
        bg.setAttribute("uv", new Float32BufferAttribute(BUV, 2));
        bg.computeVertexNormals();
        const bm = new Mesh(bg, benchMat);
        bm.castShadow = true;
        group.add(bm);
        window.__benchN = (window.__benchN || 0) + BQ.length / 18;
      }
    }
  }
    {
      const segD = (px, pz, o) => {
        const dx = o.x2 - o.x1, dz = o.z2 - o.z1, L2 = dx * dx + dz * dz;
        let t = L2 > 0 ? ((px - o.x1) * dx + (pz - o.z1) * dz) / L2 : 0;
        t = Math.max(0, Math.min(1, t));
        return Math.hypot(px - (o.x1 + dx * t), pz - (o.z1 + dz * t));
      };
      const inPoly = (px, pz, poly) => {
        let inside = false;
        for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
          const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
          if (((zi > pz) !== (zj > pz)) && (px < (xj - xi) * (pz - zi) / (zj - zi) + xi)) inside = !inside;
        }
        return inside;
      };
      const CV = [], CC = [], CP = [];
      const carCols = [
        [0.62, 0.15, 0.13], [0.15, 0.22, 0.38], [0.74, 0.74, 0.76], [0.11, 0.11, 0.12],
        [0.36, 0.39, 0.42], [0.46, 0.42, 0.3], [0.22, 0.33, 0.3], [0.7, 0.68, 0.6]
      ];
      const addBox = (cx, cy, cz, sx, sy, sz, ca, sa, col) => {
        const hx = sx / 2, hy = sy / 2, hz = sz / 2;
        const faces = [
          [[-hx, -hy, hz], [hx, -hy, hz], [hx, hy, hz], [-hx, hy, hz]],
          [[hx, -hy, -hz], [-hx, -hy, -hz], [-hx, hy, -hz], [hx, hy, -hz]],
          [[hx, -hy, hz], [hx, -hy, -hz], [hx, hy, -hz], [hx, hy, hz]],
          [[-hx, -hy, -hz], [-hx, -hy, hz], [-hx, hy, hz], [-hx, hy, -hz]],
          [[-hx, hy, hz], [hx, hy, hz], [hx, hy, -hz], [-hx, hy, -hz]],
          [[-hx, -hy, -hz], [hx, -hy, -hz], [hx, -hy, hz], [-hx, -hy, hz]]
        ];
        for (const f of faces) {
          const tri = [f[0], f[1], f[2], f[0], f[2], f[3]];
          for (const pt of tri) {
            const x = pt[0], y = pt[1], z = pt[2];
            CV.push(cx + x * ca + z * sa, cy + y, cz - x * sa + z * ca);
            CC.push(col[0], col[1], col[2]);
          }
        }
      };
      const addLoft = (cx, cz, y0, ca, sa, secs, col, N) => {
        const n = N || 10;
        const ex = 0.62;
        const rings = secs.map((s) => {
          const pts = [];
          for (let i = 0; i < n; i++) {
            const t = (i / n) * Math.PI * 2;
            const cs = Math.cos(t), sn = Math.sin(t);
            pts.push([s.hw * Math.sign(cs) * Math.pow(Math.abs(cs), ex), s.cy + s.hh * Math.sign(sn) * Math.pow(Math.abs(sn), ex)]);
          }
          return pts;
        });
        const push = (lx, ly, lz) => {
          CV.push(cx + lx * ca + lz * sa, y0 + ly, cz - lx * sa + lz * ca);
          CC.push(col[0], col[1], col[2]);
        };
        for (let s2 = 0; s2 < secs.length - 1; s2++) {
          const a = rings[s2], b = rings[s2 + 1], z0 = secs[s2].z, z1 = secs[s2 + 1].z;
          for (let i = 0; i < n; i++) {
            const j = (i + 1) % n;
            push(a[i][0], a[i][1], z0); push(a[j][0], a[j][1], z0); push(b[j][0], b[j][1], z1);
            push(a[i][0], a[i][1], z0); push(b[j][0], b[j][1], z1); push(b[i][0], b[i][1], z1);
          }
        }
        const f = rings[0], l = rings[rings.length - 1];
        const zf = secs[0].z, zl = secs[secs.length - 1].z;
        for (let i = 1; i < n - 1; i++) {
          push(f[0][0], f[0][1], zf); push(f[i][0], f[i][1], zf); push(f[i + 1][0], f[i + 1][1], zf);
          push(l[0][0], l[0][1], zl); push(l[i + 1][0], l[i + 1][1], zl); push(l[i][0], l[i][1], zl);
        }
      };
      const addWheel = (cx, cz, y0, ca, sa, lx, lz, r, w, col) => {
        const n = 8, pts = [];
        for (let i = 0; i < n; i++) {
          const t = (i / n) * Math.PI * 2;
          pts.push([Math.cos(t) * r, Math.sin(t) * r]);
        }
        const push = (lx2, ly, lz2) => {
          CV.push(cx + lx2 * ca + lz2 * sa, y0 + ly, cz - lx2 * sa + lz2 * ca);
          CC.push(col[0], col[1], col[2]);
        };
        const x0 = lx - w / 2, x1 = lx + w / 2;
        for (let i = 0; i < n; i++) {
          const a1 = pts[i], a2 = pts[(i + 1) % n];
          push(x0, r + a1[0], lz + a1[1]); push(x0, r + a2[0], lz + a2[1]); push(x1, r + a2[0], lz + a2[1]);
          push(x0, r + a1[0], lz + a1[1]); push(x1, r + a2[0], lz + a2[1]); push(x1, r + a1[0], lz + a1[1]);
        }
        for (let i = 1; i < n - 1; i++) {
          push(x0, r + pts[0][0], lz + pts[0][1]); push(x0, r + pts[i][0], lz + pts[i][1]); push(x0, r + pts[i + 1][0], lz + pts[i + 1][1]);
          push(x1, r + pts[0][0], lz + pts[0][1]); push(x1, r + pts[i + 1][0], lz + pts[i + 1][1]); push(x1, r + pts[i][0], lz + pts[i][1]);
        }
      };
      const dark = [0.09, 0.09, 0.1];
      for (const s4 of tsegs) {
        if (s4.w < 8) continue;
        const dx = s4.x2 - s4.x1, dz = s4.z2 - s4.z1, L = Math.hypot(dx, dz);
        if (L < 26) continue;
        const ux = dx / L, uz = dz / L, nx = -uz, nz = ux;
        const ca = uz, sa = ux;
        let side = 1, k = 0;
        for (let t = 9; t < L - 9; t += 8.6, side = -side, k++) {
          if (Math.abs(Math.sin(t * 12.9898 + s4.x1 * 0.37 + s4.z1 * 0.11) * 43758.5453) % 1 > 0.55) continue;
          const off = side * (s4.w / 2 - 1.95);
          const cx = s4.x1 + ux * t + nx * off, cz = s4.z1 + uz * t + nz * off;
          let bad = false;
          for (const o of tsegs) if (o !== s4 && segD(cx, cz, o) < o.w / 2 + 2.6) { bad = true; break; }
          if (!bad) for (const poly of tpolys) if (inPoly(cx, cz, poly)) { bad = true; break; }
          if (!bad) for (const q of CP) if (Math.hypot(cx - q[0], cz - q[1]) < 5.6) { bad = true; break; }
          if (!bad) for (const q of TPPOS) if (Math.hypot(cx - q[0], cz - q[1]) < 2.4) { bad = true; break; }
          if (bad) continue;
          CP.push([cx, cz]);
          const y = heightAt(cx, cz);
          const col = carCols[Math.floor(Math.abs(Math.sin(cx * 3.7 + cz * 1.9) * 7919)) % carCols.length];
          const glass = [0.13, 0.15, 0.18];
          const hsh = Math.abs(Math.sin(cx * 3.1 + cz * 1.7));
          const van = hsh > 0.72;
          addBox(cx, y + 0.02, cz, 2.02, 0.012, 4.52, ca, sa, [0.055, 0.055, 0.06]);
          const b0 = 0.26;
          if (van) {
            addLoft(cx, cz, y, ca, sa, [
              { z: -2.12, hw: 0.70, hh: 0.14, cy: 0.86 },
              { z: -1.86, hw: 0.88, hh: 0.32, cy: 0.88 },
              { z: -0.40, hw: 0.92, hh: 0.40, cy: 0.90 },
              { z: 1.55, hw: 0.90, hh: 0.38, cy: 0.90 },
              { z: 2.10, hw: 0.66, hh: 0.16, cy: 0.86 }
            ], col);
            addLoft(cx, cz, y, ca, sa, [
              { z: -1.70, hw: 0.56, hh: 0.06, cy: 1.38 },
              { z: -1.30, hw: 0.70, hh: 0.16, cy: 1.40 },
              { z: 0.90, hw: 0.70, hh: 0.16, cy: 1.40 },
              { z: 1.30, hw: 0.54, hh: 0.05, cy: 1.38 }
            ], glass);
          } else {
            addLoft(cx, cz, y, ca, sa, [
              { z: -2.14, hw: 0.62, hh: 0.09, cy: 0.66 },
              { z: -1.86, hw: 0.84, hh: 0.20, cy: 0.66 },
              { z: -0.60, hw: 0.90, hh: 0.26, cy: 0.68 },
              { z: 1.20, hw: 0.90, hh: 0.26, cy: 0.68 },
              { z: 1.82, hw: 0.84, hh: 0.20, cy: 0.66 },
              { z: 2.14, hw: 0.60, hh: 0.08, cy: 0.66 }
            ], col);
            addLoft(cx, cz, y, ca, sa, [
              { z: -1.46, hw: 0.46, hh: 0.04, cy: 1.10 },
              { z: -1.05, hw: 0.63, hh: 0.19, cy: 1.14 },
              { z: 0.30, hw: 0.63, hh: 0.19, cy: 1.14 },
              { z: 0.74, hw: 0.44, hh: 0.03, cy: 1.10 }
            ], glass);
          }
          const noseY = van ? 0.86 : 0.64;
          for (const sx3 of [-0.40, 0.40]) {
            const lz3 = 2.10, lx3 = sx3;
            addBox(cx + lx3 * ca + lz3 * sa, y + noseY, cz - lx3 * sa + lz3 * ca, 0.34, 0.14, 0.10, ca, sa, [0.82, 0.82, 0.76]);
            addBox(cx + lx3 * ca - lz3 * sa, y + noseY, cz - lx3 * sa - lz3 * ca, 0.34, 0.13, 0.10, ca, sa, [0.50, 0.06, 0.06]);
          }
          for (const sx2 of [-0.76, 0.76]) for (const sz2 of [1.32, -1.32]) {
            addWheel(cx, cz, y, ca, sa, sx2, sz2, 0.34, 0.26, dark);
          }
        }
      }
      if (CV.length) {
        const cg = new BufferGeometry();
        cg.setAttribute("position", new Float32BufferAttribute(CV, 3));
        cg.setAttribute("color", new Float32BufferAttribute(CC, 3));
        cg.computeVertexNormals();
        const cm = new Mesh(cg, new MeshLambertMaterial({ vertexColors: true, side: DoubleSide }));
        cm.receiveShadow = false;
        cm.castShadow = true;
        group.add(cm);
        window.__carN = (window.__carN || 0) + CV.length / 108;
      }
        }
  window.__markN = (window.__markN || 0) + MARKQ.length / 3;
  if (MARKQ.length) {
    const mg = new BufferGeometry();
    mg.setAttribute("position", new Float32BufferAttribute(MARKQ, 3));
    mg.computeVertexNormals();
    const mm = new Mesh(mg, markMat);
    mm.renderOrder = 2;
    mm.receiveShadow = true;
    group.add(mm);
  }
  for (const [arr, mat, uv] of [[ROADQ, roadMat, ROADUV], [WALKQ, walkMat, WALKUV]]) {
    if (!arr.length) continue;
    const g = new BufferGeometry();
    g.setAttribute("position", new Float32BufferAttribute(arr, 3));
    g.setAttribute("uv", new Float32BufferAttribute(uv, 2));
    g.computeVertexNormals();
    const m = new Mesh(g, mat);
    m.renderOrder = 1;
    m.receiveShadow = true;
    group.add(m);
  }
  let roofMesh = null;
  if (usePanels) {
    const pg = new Group();
    pg.position.set(ox, 0, -oy);
    group.add(pg);
    await addPanels(key, pg);
    pg.traverse((o) => {
      if (o.isMesh && o.material === roofMat) roofMesh = o;
    });
  }
  buildHeaters(group, HEAT, roofMesh, ox, oy);
  tiles.set(key, { group, segs: tsegs, polys: tpolys });
  reindex();
}
function unloadTile(key) {
  const t = tiles.get(key);
  if (!t) return;
  scene.remove(t.group);
  t.group.traverse((o) => {
    if (o.isMesh && o.geometry) o.geometry.dispose();
  });
  tiles.delete(key);
  reindex();
}
var tileKeyAt = (x, z) => Math.round((x + OX0 - 128) / TILE) + "," + Math.round((-z + OY0 - 128) / TILE);
var loading = /* @__PURE__ */ new Set();
async function stream(px2, pz2, all) {
  const [ctx, cty] = tileKeyAt(px2, pz2).split(",").map(Number);
  const want = [];
  for (let i = -VIEW_TILES; i <= VIEW_TILES; i++) for (let j = -VIEW_TILES; j <= VIEW_TILES; j++) {
    const k = ctx + i + "," + (cty + j);
    if (header.tiles[k]) want.push([k, Math.hypot(i, j)]);
  }
  want.sort((a, b) => a[1] - b[1]);
  for (const [k, d] of want) {
    if (tiles.has(k) || loading.has(k)) continue;
    if (!all && d > VIEW_TILES - 0.5) continue;
    loading.add(k);
    try {
      await buildTile(k);
    } catch (e) {
      console.warn("tile", k, e);
    }
    loading.delete(k);
    if (!all) break;
  }
  for (const k of [...tiles.keys()]) {
    const [tx, ty] = k.split(",").map(Number);
    if (Math.abs(tx - ctx) > VIEW_TILES + 1 || Math.abs(ty - cty) > VIEW_TILES + 1) unloadTile(k);
  }
}
var ground = new Mesh(new BoxGeometry(6e3, 2, 6e3), new MeshLambertMaterial({ color: 6973793 }));
ground.position.y = -420;
ground.receiveShadow = true;
scene.add(ground);
setTimeout(() => {
  ground.position.x = player.x;
  ground.position.z = player.z;
}, 0);
if (TER) {
  const hd = TER.hd, w = hd.w, h = hd.h, cell = hd.cell;
  const pos = new Float32Array(w * h * 3);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const k = (j * w + i) * 3;
    const mx = hd.merc0[0] + i * cell, my = hd.merc0[1] - j * cell;
    const x = mx - OX0, z = OY0 - my;
    pos[k] = x; pos[k + 1] = heightAt(x, z); pos[k + 2] = z;
  }
  const idx = new Uint32Array((w - 1) * (h - 1) * 6);
  let n = 0;
  for (let j = 0; j < h - 1; j++) for (let i = 0; i < w - 1; i++) {
    const a = j * w + i, b = a + 1, c = a + w, d = c + 1;
    idx[n++] = a; idx[n++] = c; idx[n++] = b; idx[n++] = b; idx[n++] = c; idx[n++] = d;
  }
  const tg = new BufferGeometry();
  tg.setAttribute("position", new BufferAttribute(pos, 3));
  tg.setIndex(new BufferAttribute(idx, 1));
  tg.computeVertexNormals();
  const tm = new Mesh(tg, new MeshLambertMaterial({ color: 9078642 }));
  tm.receiveShadow = true;
  tm.position.y = -0.25;
  scene.add(tm);
}
var SPAWN = { x: -267, z: -1181.4, yaw: -3.111 };
if (SPAWN) {
  player.x = SPAWN.x;
  player.z = SPAWN.z;
  player.yaw = SPAWN.yaw;
}
function insidePoly(px2, pz2, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i], [xj, zj] = poly[j];
    if (zi > pz2 !== zj > pz2 && px2 < (xj - xi) * (pz2 - zi) / (zj - zi) + xi) c = !c;
  }
  return c;
}
function blocked(x, z) {
  const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
  for (let i = cx - 1; i <= cx + 1; i++) for (let j = cz - 1; j <= cz + 1; j++) {
    const list = cells.get(i + "," + j);
    if (!list) continue;
    for (const poly of list) if (insidePoly(x, z, poly)) return true;
  }
  return false;
}
function onRoad(x, z) {
  for (const s of segs) {
    const dx = s.x2 - s.x1, dz = s.z2 - s.z1;
    const L2 = dx * dx + dz * dz;
    if (!L2) continue;
    let t = ((x - s.x1) * dx + (z - s.z1) * dz) / L2;
    t = Math.max(0, Math.min(1, t));
    if (Math.hypot(x - (s.x1 + t * dx), z - (s.z1 + t * dz)) < s.w / 2) return true;
  }
  return false;
}
await stream(player.x, player.z, true);
var mode = "walk";
var bikeV = 0;
var lean = 0;
var bike = new Group();
var bikeWheels = [];
{
  const bodyMat = new MeshLambertMaterial({ color: 9380896 });
  const darkMat = new MeshLambertMaterial({ color: 1710618 });
  const trimMat = new MeshLambertMaterial({ color: 10133670 });
  const ell = (sx, sy, sz, mat, seg) => {
    const m = new Mesh(new SphereGeometry(1, seg || 18, 12), mat);
    m.scale.set(sx, sy, sz);
    return m;
  };
  const tank = ell(0.28, 0.21, 0.52, bodyMat);
  tank.position.set(0, 0.88, 0.06);
  tank.rotation.x = -0.08;
  const seat = ell(0.22, 0.075, 0.37, darkMat);
  seat.position.set(0, 1.02, -0.42);
  const frame2 = new Mesh(new BoxGeometry(0.3, 0.46, 1.5), darkMat);
  frame2.position.set(0, 0.62, 0);
  const bar = ell(0.34, 0.035, 0.035, trimMat, 12);
  bar.position.set(0, 1.16, 0.6);
  const gripL = ell(0.055, 0.045, 0.045, darkMat, 10);
  gripL.position.set(-0.3, 1.16, 0.6);
  const gripR = gripL.clone();
  gripR.position.x = 0.3;
  const stem = ell(0.035, 0.16, 0.035, trimMat, 10);
  stem.position.set(0, 1.02, 0.66);
  stem.rotation.x = -0.22;
  const fork = ell(0.045, 0.33, 0.045, trimMat, 10);
  fork.position.set(0, 0.66, 0.78);
  fork.rotation.x = -0.32;
  const wheelG = (function (r, w, n) {
    const pos = [], idx = [];
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      pos.push(-w / 2, r * ca, r * sa, w / 2, r * ca, r * sa);
    }
    for (let i = 0; i < n; i++) {
      const a0 = i * 2, a1 = ((i + 1) % n) * 2;
      idx.push(a0, a1, a0 + 1, a0 + 1, a1, a1 + 1);
    }
    for (let i = 1; i < n - 1; i++) idx.push(0, i * 2, (i + 1) * 2);
    for (let i = 1; i < n - 1; i++) idx.push(1, (i + 1) * 2 + 1, i * 2 + 1);
    const g = new BufferGeometry();
    g.setAttribute("position", new Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  })(0.31, 0.13, 16);
  const w1 = new Mesh(wheelG, darkMat);
  w1.position.set(0, 0.31, 0.78);
  const w2 = new Mesh(wheelG, darkMat);
  w2.position.set(0, 0.31, -0.72);
  const lamp = new Mesh(new BoxGeometry(0.17, 0.11, 0.06), new MeshLambertMaterial({ color: 15263736 }));
  lamp.position.set(0, 1.02, 0.72);
  const rear = new Mesh(new BoxGeometry(0.26, 0.64, 0.15), darkMat);
  rear.position.set(0, 0.33, -0.74);
  const tail = new Mesh(new BoxGeometry(0.16, 0.09, 0.06), new MeshLambertMaterial({ color: 12331008 }));
  tail.position.set(0, 0.86, -0.86);
  const fender = ell(0.2, 0.07, 0.28, bodyMat);
  fender.position.set(0, 0.74, -0.66);
  const frame3 = new Mesh(new BoxGeometry(0.22, 0.3, 1.1), darkMat);
  frame3.position.set(0, 0.58, -0.05);
  const riderMat = new MeshLambertMaterial({ color: 2240314 });
  const helmetMat = new MeshLambertMaterial({ color: 2894892 });
  const torso = ell(0.23, 0.31, 0.17, riderMat);
  torso.position.set(0, 1.36, -0.16);
  torso.rotation.x = -0.3;
  const hips = ell(0.19, 0.13, 0.16, riderMat);
  hips.position.set(0, 1.06, -0.26);
  const head = ell(0.145, 0.155, 0.155, helmetMat, 16);
  head.position.set(0, 1.78, -0.02);
  const limb = (from, to, r, mat) => {
    const dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
    const m = ell(r, r, Math.hypot(dx, dy, dz) / 2, mat, 12);
    m.position.set((from[0] + to[0]) / 2, (from[1] + to[1]) / 2, (from[2] + to[2]) / 2);
    const q = new Vector3(dx, dy, dz).normalize();
    m.quaternion.setFromUnitVectors(new Vector3(0, 0, 1), q);
    return m;
  };
  const armL = limb([-0.19, 1.5, -0.06], [-0.3, 1.17, 0.58], 0.062, riderMat);
  const armR = limb([0.19, 1.5, -0.06], [0.3, 1.17, 0.58], 0.062, riderMat);
  const thighL = ell(0.085, 0.1, 0.25, riderMat, 12);
  thighL.position.set(-0.18, 1.02, -0.16);
  const thighR = thighL.clone();
  thighR.position.x = 0.18;
  const shinL = ell(0.07, 0.24, 0.08, riderMat, 12);
  shinL.position.set(-0.2, 0.74, 0.02);
  shinL.rotation.x = 0.3;
  const shinR = shinL.clone();
  shinR.position.x = 0.2;
  for (const part of [tank, seat, frame2, bar, fork, w1, w2, lamp, rear, tail, fender]) part.castShadow = true;
  bike.add(tank, seat, frame2, frame3, bar, gripL, gripR, stem, fork, w1, w2, lamp, rear, tail, fender, torso, hips, head, armL, armR, thighL, thighR, shinL, shinR);
  bikeWheels.push(w1, w2);
  bike.visible = false;
  scene.add(bike);
}
var stick = { x: 0, y: 0 };
function initStick() {
  const el = document.getElementById("stick"), knob = document.getElementById("knob");
  if (!el || !knob) return;
  const coarse = (matchMedia && matchMedia("(pointer: coarse)").matches) || "ontouchstart" in window;
  if (coarse) {
    el.style.display = "block";
    const hint = document.getElementById("hint");
    if (hint) {
      hint.textContent = "\u05d2'\u05d5\u05d9\u05e1\u05d8\u05d9\u05e7 \u05dc\u05ea\u05e0\u05d5\u05e2\u05d4 \u00b7 \u05d2\u05e8\u05d9\u05e8\u05d4 \u05dc\u05e1\u05d9\u05d1\u05d5\u05d1 \u00b7 \u05db\u05e4\u05ea\u05d5\u05e8 \u05dc\u05d0\u05d5\u05e4\u05e0\u05d5\u05e2";
      hint.style.left = "10px";
      hint.style.right = "auto";
      hint.style.top = "84px";
      hint.style.maxWidth = "72%";
      hint.style.lineHeight = "1.45";
      hint.style.whiteSpace = "normal";
    }
  }
  const R = 42;
  let id = null, cx = 0, cy = 0;
  const set = (dx, dy) => {
    const d = Math.hypot(dx, dy);
    const k = d > R ? R / d : 1;
    stick.x = (dx * k) / R;
    stick.y = (dy * k) / R;
    knob.style.transform = "translate(" + dx * k + "px," + dy * k + "px)";
  };
  el.addEventListener("pointerdown", (e) => {
    id = e.pointerId;
    try { el.setPointerCapture(id); } catch (err) { }
    const r = el.getBoundingClientRect();
    cx = r.left + r.width / 2;
    cy = r.top + r.height / 2;
    set(e.clientX - cx, e.clientY - cy);
    e.preventDefault();
    e.stopPropagation();
  });
  el.addEventListener("pointermove", (e) => {
    if (e.pointerId !== id) return;
    set(e.clientX - cx, e.clientY - cy);
    e.preventDefault();
    e.stopPropagation();
  });
  const end = (e) => {
    if (e.pointerId !== id) return;
    id = null;
    stick.x = 0;
    stick.y = 0;
    knob.style.transform = "translate(0px,0px)";
  };
  el.addEventListener("pointerup", end);
  el.addEventListener("pointercancel", end);
}
initStick();
function setMode(m) {
  mode = m === "bike" ? "bike" : "walk";
  bikeV = 0;
  bike.visible = mode === "bike";
  const el = document.getElementById("modebtn");
  if (el) el.textContent = mode === "bike" ? "\u05d9\u05e8\u05d3 \u05de\u05d4\u05d0\u05d5\u05e4\u05e0\u05d5\u05e2 (M)" : "\u05e8כב \u05e2ל \u05d0ופנוע (M)";
}
var keys = /* @__PURE__ */ new Set();
addEventListener("keydown", (e) => {
  keys.add(e.code);
  if (e.code === "KeyM" && !e.repeat) setMode(mode === "bike" ? "walk" : "bike");
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Space"].includes(e.code)) e.preventDefault();
});
addEventListener("keyup", (e) => keys.delete(e.code));
var drag = null;
renderer.domElement.addEventListener("pointerdown", (e) => {
  drag = { x: e.clientX, y: e.clientY };
});
addEventListener("pointerup", () => {
  drag = null;
});
addEventListener("pointermove", (e) => {
  if (!drag) return;
  if (mode !== "bike") player.yaw -= (e.clientX - drag.x) * 4e-3;
  player.pitch = Math.max(-1.1, Math.min(1.1, player.pitch - (e.clientY - drag.y) * 3e-3));
  drag = { x: e.clientX, y: e.clientY };
});
var last = performance.now();
var lastStream = 0;
function stepMove(dt, f, s, run) {
  if (mode === "bike") {
    const top = onRoad(player.x, player.z) ? 16.5 : 7.5;
    if (f > 0) bikeV = Math.min(top, bikeV + 4.2 * dt * Math.min(1, f));
    else if (f < 0) bikeV = Math.max(-3.0, bikeV - 9.5 * dt * Math.min(1, -f));
    else bikeV = Math.abs(bikeV) < 0.25 ? 0 : bikeV - Math.sign(bikeV) * Math.min(Math.abs(bikeV), 2.2 * dt);
    const turn = s * (1.15 / (1 + Math.abs(bikeV) * 0.13)) * (bikeV >= 0 ? 1 : -1);
    player.yaw -= turn * dt;
    const step = bikeV * dt;
    const nx = player.x + Math.sin(player.yaw) * -step;
    const nz = player.z + Math.cos(player.yaw) * -step;
    let hit = false;
    if (!blocked(nx, player.z)) player.x = nx; else hit = true;
    if (!blocked(player.x, nz)) player.z = nz; else hit = true;
    if (hit) bikeV *= 0.25;
    for (const w of bikeWheels) w.rotation.x += step / 0.31;
    const by = heightAt(player.x, player.z);
    bike.position.set(player.x, by, player.z);
    lean += (Math.max(-0.32, Math.min(0.32, -turn * 0.34 * Math.min(1, Math.abs(bikeV) / 6))) - lean) * Math.min(1, dt * 6);
    bike.rotation.set(0, player.yaw, lean);
    const fx = Math.sin(player.yaw), fz = Math.cos(player.yaw);
    camera.position.set(player.x + fx * 4.4, by + 2.15, player.z + fz * 4.4);
    camera.rotation.order = "YXZ";
    camera.lookAt(player.x - fx * 3.0, by + 1.35, player.z - fz * 3.0);
  } else {
    const speed = (run ? 5.4 : 1.9) * (onRoad(player.x, player.z) ? 1 : 0.92);
    const nx = player.x + (Math.sin(player.yaw) * -f + Math.cos(player.yaw) * s) * speed * dt;
    const nz = player.z + (Math.cos(player.yaw) * -f - Math.sin(player.yaw) * s) * speed * dt;
    if (!blocked(nx, player.z)) player.x = nx;
    if (!blocked(player.x, nz)) player.z = nz;
    camera.position.set(player.x, (QAeye ? QAeye.y : 1.68) + heightAt(player.x, player.z), player.z);
    camera.rotation.order = "YXZ";
    camera.rotation.set(QAeye ? QAeye.pitch : player.pitch, player.yaw, 0, "YXZ");
  }
}
function frame(t) {
  const dt = Math.min(0.05, (t - last) / 1e3);
  last = t;
  let f = (keys.has("KeyW") || keys.has("ArrowUp") ? 1 : 0) - (keys.has("KeyS") || keys.has("ArrowDown") ? 1 : 0);
  let s = (keys.has("KeyD") || keys.has("ArrowRight") ? 1 : 0) - (keys.has("KeyA") || keys.has("ArrowLeft") ? 1 : 0);
  if (Math.abs(stick.y) > 0.12) f = Math.max(-1, Math.min(1, f - stick.y));
  if (Math.abs(stick.x) > 0.12) s = Math.max(-1, Math.min(1, s + stick.x));
  const run = keys.has("ShiftLeft") || keys.has("ShiftRight") || Math.abs(stick.y) > 0.88;
  stepMove(dt, f, s, run);
  sky.position.set(camera.position.x, camera.position.y - 40, camera.position.z);
  const sx2 = Math.round(player.x / SHADOW_TEXEL) * SHADOW_TEXEL;
  const sz2 = Math.round(player.z / SHADOW_TEXEL) * SHADOW_TEXEL;
  sun.position.set(sx2 + 86, 168, sz2 + 56);
  sun.target.position.set(sx2, 0, sz2);
  sun.target.updateMatrixWorld();
  if (t - lastStream > 350) {
    lastStream = t;
    stream(player.x, player.z).catch(() => {
    });
  }
  ground.position.x = player.x;
  ground.position.z = player.z;
  renderer.render(scene, camera);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
var QAeye = null;
window.walkerQA = {
  camY: () => +camera.position.y.toFixed(2),
  mode: (m) => { setMode(m); return mode; },
  ride: (v) => { bikeV = v || 0; return bikeV; },
  speed: () => bikeV,
  bikeUp: () => {
    const v = new Vector3(0, 1, 0).applyQuaternion(bike.quaternion);
    return { lean: +lean.toFixed(3), upX: +v.x.toFixed(3), upY: +v.y.toFixed(3), upZ: +v.z.toFixed(3), yaw: +player.yaw.toFixed(3) };
  },
  stick: (x, y) => { if (x !== void 0) { stick.x = x; stick.y = y || 0; } return { x: stick.x, y: stick.y }; },
  sim: (secs, k) => {
    const n = Math.round((secs || 1) / 0.016);
    for (let i = 0; i < n; i++) stepMove(0.016, (k && k.f) || 0, (k && k.s) || 0, !!(k && k.run));
    return { v: bikeV, x: player.x, z: player.z, yaw: player.yaw, mode };
  },
  pos2: () => ({ x: player.x, z: player.z, yaw: player.yaw, mode }),
  near: (R) => {
    const out = [];
    let n = 0;
    for (const c of scene.children) {
      if (!c.isMesh || !c.geometry || c.geometry.type !== "ExtrudeGeometry") continue;
      const bb = c.geometry.boundingBox.clone().applyMatrix4(c.matrixWorld);
      const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2, d = Math.hypot(cx - player.x, cz - player.z);
      if (d < R) n++;
      out.push({ d: Math.round(d), y: [Math.round(bb.min.y), Math.round(bb.max.y)], w: Math.round(bb.max.x - bb.min.x) });
    }
    out.sort((a, b) => a.d - b.d);
    return { n, nearest: out.slice(0, 5) };
  },
  shadowInfo: () => {
    let cast = 0, recv = 0;
    for (const c of scene.children) {
      if (c.isMesh) {
        if (c.castShadow) cast++;
        if (c.receiveShadow) recv++;
      }
    }
    return { enabled: renderer.shadowMap.enabled, mapExists: !!sun.shadow.map, cast, recv, sun: [Math.round(sun.position.x), Math.round(sun.position.y), Math.round(sun.position.z)], tgt: [Math.round(sun.target.position.x), Math.round(sun.target.position.z)] };
  },
  hstats: () => {
    const hs = [];
    let flat = 0;
    for (const c of scene.children) {
      if (!c.isMesh || !c.geometry || c.geometry.type !== "ExtrudeGeometry") continue;
      c.geometry.computeBoundingBox();
      const b = c.geometry.boundingBox;
      const h = b.max.y - b.min.y;
      hs.push(h);
      if (h < 1) flat++;
    }
    hs.sort((a, b) => a - b);
    return { n: hs.length, flat, p10: Math.round(hs[Math.floor(hs.length * 0.1)]), p50: Math.round(hs[Math.floor(hs.length * 0.5)]), p90: Math.round(hs[Math.floor(hs.length * 0.9)]), max: Math.round(hs[hs.length - 1]) };
  },
  bbox: () => {
    let mnx = 1e9, mxx = -1e9, mnz = 1e9, mxz = -1e9, near = 0;
    for (const c of scene.children) {
      if (!c.isMesh || !c.geometry || c.geometry.type !== "ExtrudeGeometry") continue;
      const g = c.geometry;
      g.computeBoundingBox();
      const bb = g.boundingBox.clone().applyMatrix4(c.matrixWorld);
      mnx = Math.min(mnx, bb.min.x);
      mxx = Math.max(mxx, bb.max.x);
      mnz = Math.min(mnz, bb.min.z);
      mxz = Math.max(mxz, bb.max.z);
      const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2;
      if (Math.hypot(cx - player.x, cz - player.z) < 120) near++;
    }
    return { mnx: Math.round(mnx), mxx: Math.round(mxx), mnz: Math.round(mnz), mxz: Math.round(mxz), near120: near };
  },
  stats: () => ({ children: scene.children.length, buildings: buildings.length, segs: segs.length }),
  eye: (y, pitch) => {
    QAeye = y == null ? null : { y, pitch: pitch || 0 };
  },
  ground: () => ({ x: ground.position.x, z: ground.position.z }),
  pos: () => ({ x: player.x, z: player.z, yaw: player.yaw }),
  set: (x, z, y) => {
    player.x = x;
    player.z = z;
    player.yaw = y || 0;
  },
  move: (f, s, sec) => {
    for (let t = 0; t < sec; t += 0.016) {
      const nx = player.x + Math.sin(player.yaw) * -f * 1.9 * 0.016, nz = player.z + Math.cos(player.yaw) * -f * 1.9 * 0.016;
      if (!blocked(nx, player.z)) player.x = nx;
      if (!blocked(player.x, nz)) player.z = nz;
    }
  },
  onRoad: () => onRoad(player.x, player.z),
  blocked: (x, z) => blocked(x, z)
};
/*! Bundled license information:

three/build/three.core.js:
three/build/three.module.js:
  (**
   * @license
   * Copyright 2010-2026 Three.js Authors
   * SPDX-License-Identifier: MIT
   *)
*/
