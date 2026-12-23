import * as T from 'three';
import map from '../docs/osm-scene.json';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const canvas=document.querySelector('#world'), dialog=document.querySelector('#intro'), params=new URLSearchParams(location.search);
const touch=matchMedia('(pointer:coarse)').matches || navigator.maxTouchPoints>0;
const preview=params.has('preview'), test=params.has('qa');
if(touch)document.body.classList.add('touch'); if(preview)document.body.classList.add('preview');
let renderer;
try { renderer=new T.WebGLRenderer({canvas,antialias:!touch, powerPreference:'high-performance', preserveDrawingBuffer:test||preview}); }
catch(e){document.querySelector('#fail').style.display='block';throw e;}
renderer.outputColorSpace=T.SRGBColorSpace;
renderer.setClearColor(0xaac4d6,1);
renderer.toneMapping=T.ACESFilmicToneMapping; renderer.toneMappingExposure=1.22;
renderer.shadowMap.enabled=true; renderer.shadowMap.type=T.PCFShadowMap;
const scene=new T.Scene(); scene.fog=new T.FogExp2(0xb6c8d5,.005);
const camera=new T.PerspectiveCamera(57,innerWidth/innerHeight,.075,410);camera.rotation.order='YXZ';
const hemi=new T.HemisphereLight(0xe9f1ff,0xb2a79a,1.56);scene.add(hemi);
const sun=new T.DirectionalLight(0xffeccd,2.45);sun.position.set(41,68,65);sun.target.position.set(3,0,-8);scene.add(sun,sun.target);sun.castShadow=true;
Object.assign(sun.shadow.camera,{left:-85,right:85,top:80,bottom:-80,near:10,far:170});
sun.shadow.mapSize.set(touch?1024:2048,touch?1024:2048);sun.shadow.normalBias=.075;sun.shadow.bias=-.00013;sun.shadow.radius=2.0;
const sky=new T.Mesh(new T.SphereGeometry(335,28,16),new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{lightDir:{value:sun.position.clone().normalize()}},vertexShader:`varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 v;uniform vec3 lightDir;
float h(vec2 a){return fract(sin(dot(a,vec2(127.1,311.7)))*43758.5453);}float n(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.)),f.x),f.y);}void main(){vec3 d=normalize(v);float e=max(0.,d.y);vec3 c=mix(vec3(.79,.86,.9),vec3(.20,.49,.75),pow(e,.49));vec2 q=d.xz/(e+.35)*7.;float s=n(q)*.57+n(q*2.2)*.24+n(q*5.)*.13+n(q*9.2)*.06;c=mix(c,vec3(.97,.97,.93),smoothstep(.63,.84,s)*smoothstep(.03,.36,e)*.62);float sun=pow(max(0.,dot(d,lightDir)),8.);c=mix(c,vec3(1.,.9,.75),sun*.18);gl_FragColor=vec4(c,1.);}` }));sky.renderOrder=-100;scene.add(sky);

const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));const mix=(a,b,t)=>a+(b-a)*t;
const rng=(seed)=>{let n=seed>>>0||1;return()=>{n^=n<<13;n^=n>>>17;n^=n<<5;return(n>>>0)/4294967296;}};
function can(w,h){let c=document.createElement('canvas');c.width=w;c.height=h;return[c,c.getContext('2d')];}
function tex(c,repeat=false){let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;if(repeat)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return t;}
function textureGround(type){const [c,g]=can(512,512),r=rng(type==='street'?56:91),im=g.createImageData(512,512);for(let y=0;y<512;y++)for(let x=0;x<512;x++){
 let xx=x%64,yy=y%64,xx2=(x+(Math.floor(y/64)%2)*48)%96;
 let n=(r()-.5)*(type==='street'?35:18)+4*Math.sin(x/17)*Math.sin(y/28)+3*Math.cos((x-y)/44);
 let v;if(type==='street'){v=92+n+(r()<.12?13:0)-(r()<.09?15:0);}else if(type==='walk'){v=169+n+(Math.sin(Math.floor(y/64)*.7+Math.floor((x+(Math.floor(y/64)%2)*48)/96)*1.9)*5); if(yy<2||xx2<2)v-=26;else if(yy===2||xx2===2||yy===63||xx2===95)v+=7;}else{v=143+n+(yy<2||xx<2?-13:0);}
 let i=(y*512+x)*4;im.data.set([v+(type==='street'?1:7),v+(type==='street'?2:3),v-(type==='street'?0:6),255],i);
}g.putImageData(im,0,0);return tex(c,true);}
const mats={};const mat=(key,color,more={})=>mats[key]??=new T.MeshStandardMaterial({color,roughness:.87,...more});
const asphalt=mat('asphalt',0xa3a5a6,{map:textureGround('street')}), pavement=mat('pavement',0xd2cfc8,{map:textureGround('walk')}), yard=mat('yard',0xa8a298,{map:textureGround('yard')});
const meshMerge=new Map();
function mergeStatic(g,m,cast=false){let k=m.id+'-'+cast;if(!meshMerge.has(k))meshMerge.set(k,{m,cast,geos:[]});meshMerge.get(k).geos.push(g);}
function flushStatic(){for(const {m,cast,geos} of meshMerge.values()){let g=mergeGeometries(geos);let mesh=new T.Mesh(g,m);mesh.castShadow=cast;mesh.receiveShadow=true;scene.add(mesh);for(const old of geos)old.dispose();}meshMerge.clear();}
const curb=mat('curb',0xb9b5a9), curbWhite=mat('curbWhite',0xe5dfd1), curbRed=mat('curbRed',0xa84638), paint=mat('paint',0xf1eee1,{roughness:.94}), cyclePaint=mat('cyclePaint',0x87917e);
const metal=mat('metal',0x393f3e,{roughness:.5,metalness:.25}), zinc=mat('zinc',0x8c9190,{roughness:.54,metalness:.27}), roof=mat('roof',0x837d74), roofEdge=mat('roofEdge',0xc5b9a8), soil=mat('soil',0x514636), wood=mat('wood',0x6c5440), bark=mat('bark',0x625448);
const bounds={x:83,z:85};
const ground=(rings,y,m,scale=3.0)=>{const [outer,...holes]=rings;if(!outer||outer.length<3)return;const shape=new T.Shape(outer.map(p=>new T.Vector2(p[0],-p[1])));for(const ring of holes)shape.holes.push(new T.Path(ring.map(p=>new T.Vector2(p[0],-p[1]))));const geo=new T.ShapeGeometry(shape);let a=geo.attributes.position,u=geo.attributes.uv;for(let i=0;i<a.count;i++)u.setXY(i,a.getX(i)/scale,a.getY(i)/scale);geo.rotateX(-Math.PI/2);geo.translate(0,y,0);mergeStatic(geo,m);return geo;};
const rect=(a,b,c,d)=>[[a,b],[c,b],[c,d],[a,d]];
ground([rect(-250,-250,250,250)],-.037,yard,4); for(const p of map.road)ground(p,0,asphalt,3.5);for(const p of map.walk)ground(p,.145,pavement,2.9);
const cube=new T.BoxGeometry(1,1,1), batches=new Map(), dummy=new T.Object3D();
function cloneM(m){return m.clone();}
function inst(geo,m,x,y,z,sx,sy,sz,ry=0,rx=0,rz=0,cast=true,color){if(Math.max(Math.abs(x),Math.abs(z))>152)return;let key=[geo.id,m.id,cast].join('/');if(!batches.has(key))batches.set(key,{g:geo,m,items:[],cast});let b=batches.get(key);dummy.position.set(x,y,z);dummy.rotation.set(rx,ry,rz,'YXZ');dummy.scale.set(sx,sy,sz);dummy.updateMatrix();b.items.push([dummy.matrix.clone(),color]);}
const box=(m,x,y,z,sx,sy,sz,rot=0,cast=true,col)=>inst(cube,m,x,y,z,sx,sy,sz,rot,0,0,cast,col);
function edge(m,a,b,y,h,w,cast=false){const dx=b[0]-a[0],dz=b[1]-a[1],len=Math.hypot(dx,dz);if(len<.015)return;box(m,(a[0]+b[0])/2,y,(a[1]+b[1])/2,len,h,w,-Math.atan2(dz,dx),cast);}
function flush(){for(const {g,m,items,cast} of batches.values()){const mesh=new T.InstancedMesh(g,m,items.length);items.forEach(([m,c],i)=>{mesh.setMatrixAt(i,m);if(c!==undefined)mesh.setColorAt(i,new T.Color(c));}); mesh.castShadow=cast;mesh.receiveShadow=true;mesh.computeBoundingSphere();scene.add(mesh);}batches.clear();}
const distSeg=(x,z,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return Math.hypot(x-a[0]-dx*t,z-a[1]-dz*t);};
function inside(x,z,pp){for(let i=0,j=pp.length-1,d=false;i<pp.length;j=i++){let a=pp[i],b=pp[j];if((a[1]>z)!=(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])d=!d;if(i===pp.length-1)return d;}return false;}
const inMulti=(x,z,ps)=>ps.some(([o,...hs])=>inside(x,z,o)&&!hs.some(h=>inside(x,z,h)));
const onWalk=(x,z)=>inMulti(x,z,map.walk);
let runCurb=0;for(const [o,...h] of map.road)for(const ring of [o,...h])for(let j=0;j<ring.length;j++){
 const a=ring[j],b=ring[(j+1)%ring.length],l=Math.hypot(b[0]-a[0],b[1]-a[1]);if(((Math.abs(a[0])>=111&&Math.abs(b[0])>=111)||(Math.abs(a[1])>=107&&Math.abs(b[1])>=107)))continue;
 const n=Math.max(1,Math.ceil(l/1.25));for(let k=0;k<n;k++){const t=k/n,u=(k+1)/n,aa=[mix(a[0],b[0],t),mix(a[1],b[1],t)],bb=[mix(a[0],b[0],u),mix(a[1],b[1],u)];
  const x=(aa[0]+bb[0])/2,z=(aa[1]+bb[1])/2,near=Math.hypot(x,z)<31;const m=near?((Math.floor(runCurb/1.24)%2)===0?curbRed:curbWhite):curb; edge(m,aa,bb,.073,.153,.16);runCurb+=l/n;}
}
function dashPath(pts,{stride=8,dash=3,w=.11,off=0,matr=paint,clear=11,y=.013}={}){let dAll=0;for(let j=1;j<pts.length;j++){let a=pts[j-1],b=pts[j],vx=b[0]-a[0],vz=b[1]-a[1],l=Math.hypot(vx,vz);if(!l)continue;let x=vx/l,z=vz/l;for(let d=(stride-dAll%stride)%stride;d<l-.1;d+=stride){let aa=[a[0]+x*d-z*off,a[1]+z*d+x*off],t=Math.min(l,d+dash),bb=[a[0]+x*t-z*off,a[1]+z*t+x*off];if(Math.abs(aa[0])>111||Math.abs(aa[1])>108||Math.hypot(aa[0],aa[1])<clear||!inMulti(aa[0],aa[1],map.road)||!inMulti(bb[0],bb[1],map.road))continue;edge(matr,aa,bb,y,.008,w);}dAll+=l;}}
for(const r of map.roads){if(!r.main)continue;if([204396768,229938809].includes(r.id))dashPath(r.pts,{clear:13});if(r.id===229938812)for(const off of [-2.08,2.0])dashPath(r.pts,{off,clear:14.7});}
for(const p of map.cycle){dashPath(p.pts,{stride:1.85,dash:1.1,w:.075,off:.66,clear:14.7,matr:cyclePaint,y:.010});dashPath(p.pts,{stride:1.85,dash:1.1,w:.075,off:-.66,clear:14.7,matr:cyclePaint,y:.010});}
const crossingList=[{x:1.79,z:11.06,a:-.155,len:12.45},{x:-.47,z:-11.05,a:-.043,len:12.7},{x:12.1,z:.4,a:-Math.PI/2+.034,len:14.4},{x:-11.55,z:-2.03,a:Math.PI/2+.048,len:5.9}];
function zebra({x,z,a,len}){let tx=Math.cos(a),tz=Math.sin(a),nx=-tz,nz=tx;for(let u=-len/2+.27;u<=len/2-.18;u+=.69){let p=[x+tx*u,z+tz*u];edge(paint,[p[0]-nx*1.32,p[1]-nz*1.32],[p[0]+nx*1.32,p[1]+nz*1.32],.014,.009,.38);}
 for(const s of [-1,1]){let xx=x+tx*(len/2+.24)*s,zz=z+tz*(len/2+.24)*s; if(onWalk(xx,zz))box(mat('tactile',0xc3a66b),xx,.153,zz,.4,.017,2.46,-a,false);}}
for(const v of crossingList)zebra(v);
const serviceZebra={x:7.8,z:46.3,a:-.155,len:9.8}; if(inMulti(7.8,46.3,map.road))zebra(serviceZebra);
const yellow=mat('yellow',0xe5bd69), darkRubber=mat('rubber',0x25272a); const cyl=new T.CylinderGeometry(.5,.5,1,9);
const collision=[];
function roofPoly(p,y,m){ground([p],y,m,3.5);}
function signed(p){let n=0;for(let i=0,j=p.length-1;i<p.length;j=i++)n+=p[j][0]*p[i][1]-p[i][0]*p[j][1];return n/2;}
function quad(m,a,b,low,hi,uvx=1,uvy=1){const pos=new Float32Array([a[0],low,a[1],b[0],low,b[1],b[0],hi,b[1],a[0],hi,a[1]]),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute([0,0,uvx,0,uvx,uvy,0,uvy],2));g.setIndex([0,1,2,0,2,3]);g.computeVertexNormals();mergeStatic(g,m,true);return g;}
const stonePalette=['#c8beae','#ded5c3','#bdad99','#d0c0ab','#d5c9b9','#c3b7ab','#d9cfb8','#b7ab9c','#ddd6c9','#ad9a82','#c5bbab','#d2d1c6'];
const strips={};
function facadeCanvas(style,tint){let key=style+':'+tint;if(strips[key])return strips[key];let [c,g]=can(256,256),r=rng(style*287+tint*451+9);let stone=stonePalette[tint%stonePalette.length]; g.fillStyle=stone;g.fillRect(0,0,256,256);
 const im=g.getImageData(0,0,256,256);for(let y=0;y<256;y++)for(let x=0;x<256;x++){let v=((r()-.54)*12)+2.5*Math.sin(x*.053+y*.21)+2*Math.cos(x*.025);if(y<16||y>233)v-=7;let i=(y*256+x)*4;for(let k=0;k<3;k++)im.data[i+k]+=v;}g.putImageData(im,0,0);
 function win(x,y,w,h,mode){let f=g.createLinearGradient(x,y,x+w,y+h);f.addColorStop(0,'#3e4b4e');f.addColorStop(.40,mode===2?'#3e4a4d':'#708189');f.addColorStop(.64,'#3c5159');f.addColorStop(1,'#475358');g.fillStyle='#716b60';g.fillRect(x-7,y-6,w+14,h+13);g.fillStyle='#c6c3b7';g.fillRect(x-3,y-3,w+6,h+6);g.fillStyle=f;g.fillRect(x,y,w,h);
  if(mode===0){g.fillStyle='#b1a68b';g.globalAlpha=.71;g.fillRect(x+2,y+2,w*.41,h-3);g.globalAlpha=1;}if(mode===1){g.fillStyle='#7d7d71';g.fillRect(x+2,y+1,w-4,h*.51);g.fillStyle='#a6a393';for(let i=2;i<h*.51;i+=5)g.fillRect(x+2,y+i,w-4,1);}g.fillStyle='#d1cabb';g.fillRect(x+w*.5-1,y,3,h);g.fillStyle='#d1c9b8';g.fillRect(x-6,y+h+4,w+12,5);g.fillStyle='#726d61';g.fillRect(x-6,y+h+9,w+12,5);}
 if(style===7){g.fillStyle='#b1a491';g.fillRect(0,0,256,256);g.fillStyle='#827f72'; for(let y=7;y<256;y+=24){g.fillRect(0,y,256,1);g.fillRect(y%48===7?126:20,y,1,24);}win(91,62,71,92,2);}
 else if(style===6){g.fillStyle='#464b47';g.fillRect(0,20,256,236);g.fillStyle='#222c29';g.fillRect(9,40,239,205);
  const refl=g.createLinearGradient(0,42,180,212);refl.addColorStop(0,'#728383');refl.addColorStop(.5,'#354f55');refl.addColorStop(1,'#283538');g.fillStyle=refl;g.fillRect(13,44,231,193);
  for(let i=0;i<10;i++){g.fillStyle=['#a49b7a','#646d5a','#b6966b','#596867','#a0856e'][Math.floor(r()*5)];g.globalAlpha=.63;g.fillRect(20+i*22,145+r()*58,11+r()*6,10+r()*10);}g.globalAlpha=1;
  g.fillStyle='#9b9786';g.fillRect(7,42,3,191);g.fillRect(83,42,4,196);g.fillRect(164,42,4,196);g.fillRect(241,42,3,196);g.fillRect(9,101,235,3);g.fillRect(9,227,235,4);
  g.fillStyle='#272621';g.fillRect(0,20,256,23);g.fillStyle='#c6b89d';g.fillRect(0,14,256,5);g.fillStyle='#65574a';g.fillRect(0,238,256,14);
 }else if(style===5){g.fillStyle='#c0b8a4';g.fillRect(0,0,256,256); win(9,40,238,159,2);g.fillStyle='#c8c4b9'; for(let x=8;x<256;x+=51)g.fillRect(x,43,3,153);g.fillStyle='#b6b3a9';g.fillRect(60,42,41,152);g.fillRect(166,42,14,152);g.fillStyle='#a6a79f';g.fillRect(7,45,45,71);g.fillStyle='#b8bab0';for(let y=51;y<111;y+=7)g.fillRect(8,y,42,1);}
 else if(style===4){win(31,61,187,132,1);g.fillStyle='#b8b3a6';g.fillRect(0,23,256,8);g.fillRect(0,198,256,9);}
 else if(style===3){g.fillStyle='#8f9286';g.fillRect(0,10,256,5);g.fillRect(0,235,256,7); win(39,31,189,195,2);g.fillStyle='#a1a49b';g.fillRect(0,224,256,23);}
 else if(style===1){win(36,60,80,113,0);win(143,60,78,113,1);}
 else if(style===2){win(121,45,102,154,2);win(35,117,42,75,1);}
 else{win(44,51,159,127,Math.floor(r()*3));}
 let tx=tex(c,true);return strips[key]=new T.MeshStandardMaterial({map:tx,roughness:style===3?.51:.87,side:T.DoubleSide,color:0xe9e6e2});
}
function outward(a,b,sgn){const dx=b[0]-a[0],dz=b[1]-a[1],l=Math.hypot(dx,dz)||1;return {l,x:sgn*dz/l,z:sgn*-dx/l,tx:dx/l,tz:dz/l,rot:-Math.atan2(dz,dx)};}
function roundedCorner(pts,target,exit=3){const i=pts.reduce((j,p,i)=>Math.hypot(p[0]-target[0],p[1]-target[1])<Math.hypot(pts[j][0]-target[0],pts[j][1]-target[1])?i:j,0),b=pts[i],a=pts[(i+pts.length-1)%pts.length],c=pts[(i+1)%pts.length];const f=(p,q)=>{let d=Math.hypot(p[0]-q[0],p[1]-q[1]);return [mix(p[0],q[0],exit/d),mix(p[1],q[1],exit/d)];};let s=f(b,a),e=f(b,c),q=[];for(let j=0;j<=10;j++){let t=j/10,v=1-t;q.push([v*v*s[0]+2*v*t*b[0]+t*t*e[0],v*v*s[1]+2*v*t*b[1]+t*t*e[1]]);}return [...pts.slice(0,i),...q,...pts.slice(i+1)];}
function stucco(){let [c,g]=can(128,128),r=rng(377),a=g.createImageData(128,128);for(let y=0;y<128;y++)for(let x=0;x<128;x++){let v=237+(r()-.62)*16+4*Math.sin(x*.57)+4*Math.cos(y*.28)+2*Math.cos((x+y)*.24);let i=(y*128+x)*4;a.data.set([v+2,v+1,v,255],i);}g.putImageData(a,0,0);return tex(c,true);}
const cream=mat('cream',0xddd8cf,{map:stucco()}), dirtyCream=mat('dirtyCream',0x9a8e7d), creamDark=mat('creamDark',0xbead98), screen=mat('screen',0xd1d2cb,{roughness:.63,metalness:.16}), screenDark=mat('screenDark',0x77817f), theatreGlass=mat('theatreGlass',0x647a7c,{metalness:.27,roughness:.39}), grey=mat('grey',0x999990);
function offset(p,index,v){const n=p.length,a=p[(index+n-1)%n],b=p[index],c=p[(index+1)%n],s=Math.sign(signed(p)),u=outward(a,b,s),w=outward(b,c,s),d=Math.max(.42,1+u.x*w.x+u.z*w.z);return[b[0]+v*(u.x+w.x)/d,b[1]+v*(u.z+w.z)/d];}
function skinBand(pts,ed,y,h,w,m){let p=ed.map(i=>offset(pts,i,w)),q=ed.map(i=>offset(pts,i,-.025));roofPoly([...p,...q.reverse()],y+h,m);for(let j=1;j<p.length;j++)quad(m,p[j-1],p[j],y,y+h);}
function addBalcony(a,b,n,t,y,w,dep,m,kind=0){let x=mix(a[0],b[0],t),z=mix(a[1],b[1],t);box(m,x+n.x*dep*.46,y,z+n.z*dep*.46,w,.16,dep,n.rot);box(kind===2?screenDark:dirtyCream,x+n.x*(dep-.035),y+.45,z+n.z*(dep-.035),w,.80,.072,n.rot,true);
 box(kind===2?screen:cream,x+n.x*dep,y+.88,z+n.z*dep,w,.055,.079,n.rot,true);for(const side of [-1,1])box(m,x+n.x*dep*.54+n.tx*w*.49*side,y+.45,z+n.z*dep*.54+n.tz*w*.49*side,.056,.79,dep*.88,n.rot,true);}
function building(b){let p=b.pts.slice();let is105=b.id===87529582,is101=b.id===87531974,tower=b.id===321121819;const r=rng(b.id),sg=Math.sign(signed(p));if(p.length<3||!sg)return;
 let mx=p.reduce((s,x)=>s+x[0],0)/p.length,mz=p.reduce((s,x)=>s+x[1],0)/p.length;
 if(Math.min(...p.map(v=>Math.hypot(v[0],v[1])))>142)return;
 let f=is105?3:is101?6:tower?27:Math.floor(b.lvl||3+r()*3.55),h=is105?10.75:is101?22.7:tower?83:(b.ht||f*(2.78+r()*.43)+.69),base=is105?3.85:is101?4.1:tower?3.15:3.2,top=h-.72;
 if(is105)p=roundedCorner(p,[-14.51,-11.92],4.3);
 if(b.id===87529584){f=4;h=14.4;top=h-.72;}
 if(b.id===87528460){f=4;h=13.5;top=h-.72;}
 let rough=Math.hypot(mx,mz),tint=Math.floor(r()*12),main=rough<89,skin=is105?cream:is101?screen:mat('solid'+tint,stonePalette[tint]); let roadRetail=rough<69&&(Math.abs(mx)<36||Math.abs(mz)<20);
 collision.push({p,box:[Math.min(...p.map(x=>x[0])), Math.min(...p.map(x=>x[1])),Math.max(...p.map(x=>x[0])),Math.max(...p.map(x=>x[1]))]});
 roofPoly(p,h,roof); if(main&&!is101&&!is105){box(roofEdge,mx,h+.035,mz,Math.min(5,r()*3+1),.07,Math.min(5,r()*3+1),r());}
 for(let i=0;i<p.length;i++){
  const a=p[i],bb=p[(i+1)%p.length],n=outward(a,bb,Math.sign(signed(p))),l=n.l;if(l<.1)continue;
  const px=(a[0]+bb[0])/2,pz=(a[1]+bb[1])/2;
  const front=map.roads.filter(r=>r.main).some(r=>r.pts.slice(1).some((b,j)=>distSeg(px+n.x*5,pz+n.z*5,r.pts[j],b)<((r.id===229938810)?17:18)));
  if(is101){theaterEdge(a,bb,n,h,front,i);continue;}
  const floors=f-1, floorH=(top-base)/Math.max(floors,1);
  quad(facadeCanvas(is105?6:((roadRetail&&front&&l>3.2)?6:7),tint),a,bb,.07,base,Math.max(1,Math.round(l/(is105?2.8:3.2))),1);
  if(is105){quad(facadeCanvas(5,8),a,bb,base,top,Math.max(.53,l/3.58),2);if(l>4.3){for(const k of [.2,.74])box(zinc,mix(a[0],bb[0],k)+n.x*.17,base+1.10,mix(a[1],bb[1],k)+n.z*.17,.61,.43,.36,n.rot,true);}}
  else if(!main&&l>2.8){quad(facadeCanvas(1,tint),a,bb,base,top,Math.max(1,Math.round(l/3.5)),floors);}
  else if(tower){quad(facadeCanvas(3,8),a,bb,base,top,Math.max(1,Math.round(l/3.6)),floors);if(l>8)for(let k=2;k<floors;k++){if(i===2||i===8)addBalcony(a,bb,n,.53,base+k*floorH,Math.max(2,l*.79),.77,screen,2);}}
  else {for(let k=0;k<floors;k++){
    const style=l<1.3?7: k%3===0?1:(r()<.48?0:2);quad(facadeCanvas(style,tint),a,bb,base+k*floorH,base+(k+1)*floorH,Math.max(1,Math.round(l/3.55)),1);
    if(front&&l>5.4&&(k+Math.floor(tint/2))%3!==0){const w=Math.min(l*.76,7.6);addBalcony(a,bb,n,.49,base+k*floorH+.14,w,.84,skin);if(l>14)addBalcony(a,bb,n,.83,base+k*floorH+.14,Math.min(l*.23,4.4),.78,skin);}
    if(main&&l>4.5&&r()<.48){let t=.19+r()*.59;box(zinc,mix(a[0],bb[0],t)+n.x*.13,base+k*floorH+.78,mix(a[1],bb[1],t)+n.z*.13,.55,.43,.31,n.rot,true);}
  }}
  quad(skin,a,bb,top,h); if(main&&l>1.6)edge(roofEdge,a,bb,h-.05,.20,.18,true);
  if(roadRetail&&front&&l>4.2&&!is105){if(l>7.0&&tint%4===1){const tx=mix(a[0],bb[0],.78)+n.x*.092,tz=mix(a[1],bb[1],.78)+n.z*.092;box(mat('shutter',0x888779),tx,1.35,tz,1.95,2.51,.077,n.rot);for(let j=0;j<28;j++)box(zinc,tx+n.x*.046,.16+j*.085,tz+n.z*.046,1.91,.017,.018,n.rot,false);}
  const aw=r()<.38;const color=[0x2e4441,0x74604b,0x353d40,0x592c25,0x635c48,0x556157][tint%6],frame=mat('awning'+color,color); const offset=.17;
   edge(frame,[a[0]+n.x*offset,a[1]+n.z*offset],[bb[0]+n.x*offset,bb[1]+n.z*offset],3.06,.48,.27,true);
   if(aw){const w=Math.min(5.8,l-1.4);box(frame,px+n.x*.81,2.80,pz+n.z*.81,w,.095,1.55,n.rot);box(frame,px+n.x*1.52,2.71,pz+n.z*1.52,w,.19,.07,n.rot);}
   if(rough<43&&r()<.78)addSign(px+n.x*.36,3.08,pz+n.z*.36,n.rot,n,[ 'קפה','מאפייה','ספרים','בר','אספרסו','פינת קפה'][tint%6],Math.min(4.2,l-.7),.54,color);
  }
 }
 if(is105){let face=[];for(let i=0;i<p.length;i++)if(p[i][0]>-18.95|| (p[i][1]>-12.5&&p[i][0]>-34))face.push(i);let order=face.slice();if(order.length&&order[0]===0&&order.at(-1)===p.length-1){let k=0;while(k<order.length-1&&order[k+1]===order[k]+1)k++;order=[...order.slice(k+1),...order.slice(0,k+1)];}
  for(let i=0;i<p.length;i++){const next=(i+1)%p.length;const n=outward(p[i],p[next],Math.sign(signed(p)));if(n.x>.4||n.z>.35){skinBand(p,[i,next],3.13,.53,.74,cream);for(const y of [4.47,7.55]){skinBand(p,[i,next],y,.73,.92,cream);skinBand(p,[i,next],y-.11,.11,1.02,dirtyCream);skinBand(p,[i,next],y+.73,.09,.95,creamDark);}skinBand(p,[i,next],10.44,.34,.37,cream);}}
  let a=[-35.9,-11.34],c=[-20.15,-11.76],n=outward(a,c,-1); addSign(-27.25,3.43,-10.80,0,{x:0,z:1},'מאפייה',6.2,.61,0xd3cab7,0x282d2c);
 }
 if(is101){roofPoly(p,h+.04,screen);box(screen,mx-8,h+2.9,mz+2,17,5.8,12);box(screen,mx+8,h+1.8,mz+1,12,3.6,13);}
 else if(main&&!is105&&r()<.75){box(mat('hvac',0xa6a395),mx+(r()-.5)*3,h+.48,mz+(r()-.5)*3,2.65,.94,2.1);box(zinc,mx+.7,h+.3,mz-2.0,1.8,.56,.65,r());}
}
const signCache=new Map();function textD(text,bg,fg){let k=[text,bg,fg].join(':');if(signCache.has(k))return signCache.get(k);let [c,g]=can(512,96);g.fillStyle='#'+bg.toString(16).padStart(6,'0');g.fillRect(0,0,512,96);g.fillStyle='#'+fg.toString(16).padStart(6,'0');g.font='bold 59px Arial,sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(text,256,52,435);let m=new T.MeshStandardMaterial({map:tex(c),roughness:.65,side:T.DoubleSide});signCache.set(k,m);return m;}
function addSign(x,y,z,rot,n,text,w,h,bg,fg=0xf0e7d9){const m=textD(text,bg,fg),g=new T.PlaneGeometry(w,h),mesh=new T.Mesh(g,m);mesh.position.set(x,y,z);mesh.rotation.y=Math.atan2(n.x,n.z);mesh.receiveShadow=true;scene.add(mesh);}
function theaterEdge(a,b,n,h,front,i){const l=n.l,x=(a[0]+b[0])/2,z=(a[1]+b[1])/2;let cloth=front&&(n.x>.5||n.z<-.4);
 quad(facadeCanvas(front?6:7,7),a,b,.12,4.55,Math.max(1,Math.round(l/4)),1);
 if(cloth){quad(facadeCanvas(5,7),a,b,4.55,18.8,Math.max(1,Math.round(l/2.9)),4);quad(screen,a,b,18.8,h);
  for(let y=5.0;y<=18.67;y+=.37)box(screen,x+n.x*.42,y,z+n.z*.42,l,.073,.46,n.rot,true);
  for(let u=.4;u<l;u+=1.19)box(screen,x+n.x*.51+n.tx*(u-l/2),11.86,z+n.z*.51+n.tz*(u-l/2),.058,13.92,.065,n.rot,true);
  for(const y of [4.76,5.07,5.37,5.67])box(screen,x+n.x*.63,y,z+n.z*.63,l,.14,.86,n.rot,true);
  box(screen,x+n.x*.73,3.65,z+n.z*.73,l,.21,1.55,n.rot,true);
  if(n.x>.5){const px=x+n.x*.65+n.tx*1.7,pz=z+n.z*.65+n.tz*1.7;
   box(theatreGlass,px+n.x*.48,1.94,pz+n.z*.48,6.5,3.9,.8,n.rot);quad(facadeCanvas(6,8),[px+n.x*.916-n.tx*3.25,pz+n.z*.916-n.tz*3.25],[px+n.x*.916+n.tx*3.25,pz+n.z*.916+n.tz*3.25],.12,3.65,2,1);for(let j=-2.87;j<=2.92;j+=.59)box(screen,px+n.x*.98+n.tx*j,1.91,pz+n.z*.98+n.tz*j,.037,3.81,.041,n.rot);
   box(screenDark,x+n.x*.67,11.9,z+n.z*.67,1.55,2.85,.14,n.rot,true);
   let g=new T.Mesh(new T.PlaneGeometry(1.15,2.06),textD('◈',0x77817f,0xe8e4d9));g.position.set(x+n.x*.79,11.92,z+n.z*.79);g.rotation.y=Math.atan2(n.x,n.z);scene.add(g);
  }
 }else{quad(facadeCanvas(7,8),a,b,4.55,17,Math.max(1,l/4.3),3);quad(screen,a,b,17,h);}
 edge(screen,a,b,h,.2,.24,true);
}
for(const b of map.buildings)building(b);
const foliageMat=mat('leaf',0xffffff,{roughness:1});
const leafGeo=new T.IcosahedronGeometry(1,1);{let v=leafGeo.attributes.position;for(let i=0;i<v.count;i++){let x=v.getX(i),y=v.getY(i),z=v.getZ(i),q=1+.053*Math.sin(x*20.9+y*15.5+z*28.4)+.052*Math.cos(x*25-z*17.5+y*31.3);v.setXYZ(i,x*q,y*q,z*q);}leafGeo.computeVertexNormals();}
const round=new T.SphereGeometry(.5,16,10),cone=new T.CylinderGeometry(.35,.5,1,8), branches=[];
function beam(g,m,a,b,r,cast=true){let dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],len=Math.hypot(dx,dy,dz);if(len<.02)return;const vec=new T.Vector3(dx/len,dy/len,dz/len),q=new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),vec);let e=new T.Euler().setFromQuaternion(q,'YXZ');inst(g,m,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,len,r,e.y,e.x,e.z,cast);}
function foliageTex(){let [c,g]=can(256,256),r=rng(385);for(let i=0;i<530;i++){let rot=r()*Math.PI*2,rad=Math.pow(r(),.59)*119,x=128+Math.cos(rot)*rad,y=128+Math.sin(rot)*rad,t=.42+.58*(1-rad/128);if(r()>t||x<9||x>247||y<9||y>247)continue;g.save();g.translate(x,y);g.rotate(r()*Math.PI);g.fillStyle=['#4f6536','#5d7140','#6b814b','#85925b','#52683c','#7b8550'][Math.floor(r()*6)];g.beginPath();g.ellipse(0,0,2+r()*5,1+r()*2.6,0,0,Math.PI*2);g.fill();g.restore();}return tex(c);}
const tuft=new T.PlaneGeometry(1,1),tuftM=new T.MeshStandardMaterial({map:foliageTex(),alphaTest:.46,side:T.DoubleSide,roughness:.96,depthWrite:true});
const grays=[0x687c4c,0x556b3f,0x64804c,0x6f8051,0x576941,0x778a50,0x506442];
function tree(x,z,scale,seed){let r=rng(seed);if(inBuilding(x,z,.45)||inMulti(x,z,map.road))return;const gh=onWalk(x,z)?.145:0,trunk=scale*(.42+r()*.25),h=5.1*scale;
 box(soil,x,gh+.008,z,1.43*scale,.022,1.35*scale,.025,false);const c=[x+(r()-.5)*.45,h*.59+gh,z+(r()-.5)*.39];beam(cone,bark,[x,gh,z],c,trunk,true);
 for(let k=0;k<8;k++){let a=k/8*6.283+r()*.56,rr=(.65+r()*.78)*scale,xx=Math.cos(a)*rr,zz=Math.sin(a)*rr;const c1=[x+xx*.57,gh+h*(.5+r()*.25),z+zz*.57],c2=[x+xx*1.28,gh+h*(.78+r()*.33),z+zz*1.28];beam(cone,bark,c,c1,trunk*.49,true);beam(cone,bark,c1,c2,trunk*.34,true);
  for(let j=0;j<6;j++){let uu=(r()-.5)*2.5*scale,vv=(r()-.5)*2.25*scale,yy=(r()-.55)*2.2*scale;let m= .46+r()*.47;inst(leafGeo,foliageMat,c2[0]+uu,c2[1]+yy,c2[2]+vv,m*1.18*scale,m*.68*scale,m*scale,r()*6.28,0,r()*.75,true,grays[Math.floor(r()*grays.length)]);if(j<3)inst(tuft,tuftM,c2[0]+uu,c2[1]+yy+.15,c2[2]+vv,2.45*scale,2.16*scale,1,a+j*1.18,r()*.72,r()*.5,false);}
 }
 branches.push([x,z,.29*scale]);
}
function inBuilding(x,z,rad=0){for(const q of collision){const [a,b,c,d]=q.box;if(x<a-rad||x>c+rad||z<b-rad||z>d+rad)continue;if(inside(x,z,q.p)||rad&&q.p.some((p,i)=>distSeg(x,z,p,q.p[(i+1)%q.p.length])<rad))return true;}return false;}
const trees=[[-11.8,-23,1.26],[-10.25,-38.5,1.08],[-12.1,-56,1.36],[-12.4,-72,1.03],[-12.8,-89,1.12],[7.9,-21.5,1.05],[7.1,-39.5,1.3],[6.35,-59.2,1.03],[5.7,-76.7,1.13],[-29,-7.7,1.2],[-50,-8.1,1.22],[-68,-10.8,1.10],[-86,-9.3,1.02],[-97,-10.7,1.07],[-29,2.65,1.09],[-45,3.8,1.07],[-57,3.2,.9],[-81,3.2,1.1],[22,-8.9,1.23],[46,-8.9,1.37],[67,-6.45,1.23],[88,-5.55,1.12],[23,10.4,1.09],[41,12.1,1.22],[63,11.55,1.25],[87,13.2,1.15],[12.5,27.4,.96],[13.9,39,1.07],[16.7,57,1.04],[21.5,77,1.33],[26.5,93,1.0],[-3.5,26,.93],[-.8,46.4,1.03],[.4,56,1.02],[4.7,77,1.35],[6.12,88,1.02],[-67,24,1.3],[-26,-38,1.18],[30,75,1.16],[97,49,1.28]];
for(let i=0;i<trees.length;i++)tree(...trees[i],99+i*1839);
function planter(x,z,rot,w=1.25){if(inBuilding(x,z,.3)||inMulti(x,z,map.road))return;const gh=.145,m=mat('planter',0x8d8c7c),r=rng(Math.round(x*37+z*91));box(m,x,.38+gh,z,w,.74,.75,rot);box(soil,x,.759+gh,z,w*.88,.021,.63,rot);for(let j=0;j<7;j++){let s=.18+r()*.14,xx=(r()-.5)*w*.79,zz=(r()-.5)*.51;inst(leafGeo,foliageMat,x+xx*Math.cos(rot)-zz*Math.sin(rot),gh+.78+s*.58,z+zz*Math.cos(rot)+xx*Math.sin(rot),s,s*.92,s,r(),0,0,true,grays[Math.floor(r()*7)]);}}
for(const [x,z,rot,w] of [[-18.8,-9.55,0,2.2],[-23.0,-9.4,0,1.4],[-13.25,-17.55,Math.PI/2,1.35],[-4.98,21,Math.PI/2,1.8],[12.8,-15,Math.PI/2,2.18],[-50,-8.8,0,1.75],[32,11.55,0,1.6],[-4.1,36.5,1.37,1.5],[19.32,18,0,1.4]])planter(x,z,rot,w);
function bench(x,z,rot){if(inBuilding(x,z,.4)||inMulti(x,z,map.road))return;const ax=Math.cos(rot),az=-Math.sin(rot);for(const s of [-1,1])box(zinc,x+ax*s*.66,.42,z+az*s*.66,.105,.55,.38,rot);for(const t of [-.17,-.055,.055,.17])box(wood,x-az*t,.625,z+ax*t,1.7,.056,.1,rot);for(const t of [.92,1.04])box(wood,x-az*.224,t,z+ax*.224,1.7,.09,.065,rot);}
bench(-24,-7.83,0);bench(22,-10.1,.02);bench(14.8,33,1.42);bench(7.45,-46,1.52);bench(-56,-9.7,0);
function bollard(x,z){if(inBuilding(x,z,.25))return;inst(cyl,metal,x,.52,z,.13,.77,.13);inst(cyl,zinc,x,.884,z,.153,.051,.153);branches.push([x,z,.086]);}
for(const [x,z,vx,vz,n] of [[-11.65,-8.36,-1.43,.035,7],[10.5,-9.23,1.43,.038,7],[-9.22,7.1,-1.25,-.045,5],[11.55,10.63,1.35,.015,5],[-8.12,-12.44,-.05,-1.25,6]])for(let j=0;j<n;j++)bollard(x+j*vx,z+j*vz);
function bin(x,z){if(inBuilding(x,z,.35)||inMulti(x,z,map.road))return;const green=mat('binGreen',0x3c4640);inst(cyl,green,x,.59,z,.52,.89,.52);inst(cyl,metal,x,1.046,z,.54,.08,.54);inst(cyl,darkRubber,x,1.091,z,.38,.029,.38);}
for(const p of [[-11,-17],[9.18,11.35],[11.33,-12],[-7.8,11.25],[-47,-8.4],[45,11.7],[9.37,-31.13]])bin(...p);
const lamplight=mat('lampwhite',0xf8efdc,{roughness:.43});
function lamp(x,z,tx,tz,h=7.22){if(inBuilding(x,z,.1)||inMulti(x,z,map.road))return;let m=mat('pole',0x858b86,{roughness:.53,metalness:.18});inst(cone,m,x,h/2+.13,z,.184,h,.184);inst(cyl,m,x,.28,z,.27,.29,.27);let a=[x,h,z],b=[x+tx*.73,h+.36,z+tz*.73],c=[x+tx*1.8,h+.39,z+tz*1.8];beam(cone,m,a,b,.114);beam(cone,m,b,c,.106);box(m,c[0],c[1],c[2],.77,.107,.315,-Math.atan2(tz,tx));box(lamplight,c[0],c[1]-.059,c[2],.55,.023,.25,-Math.atan2(tz,tx),false);}
for(const l of [[-8.75,-32.5,1,0],[7.78,-52,-1,0],[-10,-69,1,0],[5.3,-87,-1,0],[-6.6,22,1,0],[13.67,34,-1,0],[-.65,57,1,0],[21.55,69,-1,0],[6.33,91,1,0],[-20,-6.6,0,1],[-41,4.25,0,-1],[-66,-8.4,0,1],[-88,2.7,0,-1],[30,10.7,0,-1],[47,-6.15,0,1],[71,11,0,-1],[91,-5.76,0,1]])lamp(...l);
const red=mat('lightRed',0x932e2c,{emissive:0x5f0d0b,emissiveIntensity:.85,roughness:.35}),amber=mat('lightAmber',0x473625),green=mat('lightGreen',0x4b8764,{emissive:0x1d5e36,emissiveIntensity:.67,roughness:.35}),off=mat('lightOff',0x202a28);
function signal(x,z,rot,lit){const m=mat('poleSignal',0x5c6867,{metalness:.2,roughness:.62}),black=mat('signal',0x242b2e);const gh=.147;inst(cone,m,x,2.58,z,.152,4.88,.152);inst(cyl,m,x,.39,z,.21,.47,.21);let nx=Math.sin(rot),nz=Math.cos(rot);let px=x+nx*.09,pz=z+nz*.09;box(black,px,4.04,pz,.34,.92,.22,rot);
 for(let j=0;j<3;j++){let yy=4.34-j*.3;inst(cyl,j===0&&lit==='red'?red:j===2&&lit==='green'?green:j===1?amber:off,px+nx*.126,yy,pz+nz*.126,.197,.038,.197,rot,Math.PI/2,0,true);box(black,px+nx*.213,yy+.114,pz+nz*.213,.24,.074,.23,rot);}
 box(black,x-nx*.11,2.45,z-nz*.11,.25,.44,.21,rot);let pp=new T.Mesh(new T.PlaneGeometry(.199,.203),textD(lit==='red'?'●':'↑',0x25292c,lit==='red'?0xc54131:0x79bb87));pp.position.set(x-nx*.22,2.45,z-nz*.22);pp.rotation.y=rot+Math.PI;scene.add(pp);
 box(yellow,x-.10,1.21,z-.11,.126,.193,.113);branches.push([x,z,.105]);}
signal(-8.16,-9.10,Math.PI,'green');signal(9.67,-10.11,Math.PI/2,'red');signal(10.53,9.77,0,'green');signal(-8.55,7.92,-Math.PI/2,'red');
const tire=mat('tire',0x222625,{roughness:.95}),hub=mat('hub',0x9c9d95,{roughness:.48,metalness:.35}),glass=mat('autoglass',0x3e525a,{roughness:.25,metalness:.35});let carColors=[0xd9d8d1,0x373c40,0x626c70,0xddd6c4,0x7d5145];
function car(x,z,yaw,id){const body=mat('car'+id,carColors[id],{metalness:.23,roughness:.35});const c=Math.cos(yaw),s=Math.sin(yaw),p=(u,v)=>[x+c*u+s*v,z-s*u+c*v];function bp(m,u,y,v,w,h,d){let [a,b]=p(u,v);box(m,a,y,b,w,h,d,yaw,true);}bp(body,0,.52,0,1.78,.58,4.25);bp(body,0,.84,-1.37,1.7,.035,1.28);bp(darkRubber,0,.31,-2.11,1.64,.17,.112);bp(darkRubber,0,.31,2.1,1.64,.17,.113);
 const vs=[[-.79,.79,-1.04],[.79,.79,-1.04],[.85,.79,1.44],[-.85,.79,1.44],[-.68,1.42,-.47],[.68,1.42,-.47],[.70,1.42,.94],[-.70,1.42,.94]].map(([u,y,v])=>{let[a,b]=p(u,v);return[a,y,b];});
 let pos=[],face=(a,b,c,d,m)=>{let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([...vs[a],...vs[b],...vs[c],...vs[d]],3));g.setIndex([0,1,2,0,2,3,2,1,0,3,2,0]);g.computeVertexNormals();let o=new T.Mesh(g,m);o.castShadow=true;o.receiveShadow=true;scene.add(o);};face(0,1,5,4,glass);face(1,2,6,5,glass);face(2,3,7,6,glass);face(3,0,4,7,glass);bp(body,0,1.45,.23,1.44,.09,1.48);bp(body,.77,1.06,.26,.05,.49,.09);bp(body,-.77,1.06,.26,.05,.49,.09);
 for(const u of [-.83,.83])for(const v of [-1.33,1.32]){let [a,b]=p(u,v);inst(cyl,tire,a,.327,b,.63,.225,.63,yaw,0,Math.PI/2,true);[a,b]=p(u*1.133,v);inst(cyl,hub,a,.327,b,.39,.075,.39,yaw,0,Math.PI/2,true);}for(const u of [-.61,.61]){bp(lamplight,u,.652,-2.13,.37,.164,.09);bp(red,u,.65,2.138,.35,.154,.089);bp(body,Math.sign(u)*.92,1.01,-.42,.28,.14,.19);}bp(yellow,0,.49,2.149,.47,.116,.024);bp(yellow,0,.49,-2.149,.47,.116,.024);
 collision.push({p:[p(-.95,-2.14),p(.95,-2.14),p(.95,2.14),p(-.95,2.14)],box:[x-2.48,z-2.48,x+2.48,z+2.48]});
}
car(-49,-7.37,1.52,0);car(-69,-8.35,1.52,1);car(83,8.42,-1.60,2);car(-6.2,-65,.042,3);car(9.93,68,.16,4);
const manhole=mat('manhole',0x525555,{roughness:.91,metalness:.32});for(const [x,z] of [[2.0,.17],[-2.6,-24.7],[1.7,32.4],[44.7,2.42],[-42,-.17]]){inst(cyl,manhole,x,.009,z,.68,.019,.68,0,0,0,false);for(let j=0;j<5;j++)box(metal,x+(j-2)*.084,.021,z,.027,.016,.37,.39,false);}
for(const [x,z] of [[-15,-9.8],[14,10.1],[25.5,-9.4],[-8.9,12.25]]){const m=mat('drain',0x63645e);box(m,x,.152,z,.38,.027,.59,.2,false);for(let j=-3;j<=3;j++)box(zinc,x+j*.041,.175,z,.02,.015,.44,.2,false);}
// Hand-placed eye-level street layers. No photographic texture or private data.
function wear(type,seed){const [c,g]=can(256,256),r=rng(seed);if(type==='patch'){
  for(let j=0;j<650;j++){const x=r()*256,y=r()*256,ax=(x-128)/127,az=(y-128)/126,fade=Math.pow(Math.max(0,1-Math.hypot(ax,az)),.73);if(r()>fade)continue;g.fillStyle=`rgba(${r()<.43?'62,59,56':'12,20,29'},${.06+r()*.39})`;g.fillRect(x,y,2+r()*30,1+r()*8);}
  for(let j=0;j<10;j++){let x=37+r()*170,y=37+r()*175;g.strokeStyle='rgba(21,22,21,.42)';g.lineWidth=.6+r()*1.3;g.beginPath();g.moveTo(x,y);for(let i=0;i<4;i++){x+=r()*21-11;y+=r()*13-4;g.lineTo(x,y);}g.stroke();}
 }else{const v=g.createRadialGradient(128,128,11,128,128,126);v.addColorStop(0,'rgba(32,25,18,.42)');v.addColorStop(.43,'rgba(33,26,20,.26)');v.addColorStop(1,'rgba(23,21,14,0)');g.fillStyle=v;g.fillRect(0,0,256,256);}
 return tex(c);}
const patchGeo=new T.PlaneGeometry(1,1);patchGeo.rotateX(-Math.PI/2);const paintWarm=mat('paintWarm',0xdedccf);const patchs=[377,941].map(seed=>new T.MeshStandardMaterial({map:wear('patch',seed),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,roughness:.99,color:0xe2dcd3}));const footAo=new T.MeshBasicMaterial({map:wear('ao',11),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,opacity:.7});
for(const [j,[x,z,wx,wz]] of [[0.6,-.75,6.4,4.7],[4.6,-3.3,4.1,5.6],[-10.7,.71,3.8,3],[16.2,3.3,8.7,3.9],[8.6,38.3,5.2,6.1],[-3.9,-32,4.2,4.5],[-45,-1.7,13.7,3.8],[36.4,-2.2,9.7,3.4],[49.1,5.7,14.4,3.2],[5.5,17.7,3.4,5.1],[-.8,-17.1,4.4,2.2],[-2.7,-59.3,5.4,11.4],[.9,59.6,5.4,10.1]].entries())inst(patchGeo,patchs[j%2],x,.025,z,wx,1,wz,.09*j,0,0,false);
for(const [x,z,r] of branches)if(r>.17)inst(patchGeo,footAo,x,onWalk(x,z)?.156:.029,z,2.3+r,1,1.83+r,0,0,0,false);
const maroon=mat('maroon',0x553d33), awningIvory=mat('awningIvory',0xdfd4bd), brightMetal=mat('brightMetal',0xa0a4a0), clothDark=mat('clothDark',0x3c443a), amberGlass=mat('amberGlass',0x8c7659,{emissive:0x48321d,emissiveIntensity:.48});
function umbrella(x,z,alt=false){const s=alt?1.03:1.12,m=alt?clothDark:awningIvory,gh=.145,top=2.47;
 inst(cyl,wood,x,1.32+gh,z,.076,2.54,.076); inst(cyl,metal,x,.115+gh,z,.36,.21,.36);
 const p=[];for(let i=0;i<8;i++){let a=.3927+i/8*6.283; p.push([x+s*Math.cos(a),z+s*Math.sin(a)]);}let g=new T.BufferGeometry(),v=[];for(let j=0;j<8;j++){let a=p[j],b=p[(j+1)%8];v.push(x,top+gh,z,a[0],top-.36+gh,a[1],b[0],top-.36+gh,b[1],x,top+gh,z,b[0],top-.36+gh,b[1],a[0],top-.36+gh,a[1]);edge(m,a,b,2.21,.115,.032,true);}
 g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.computeVertexNormals();const mesh=new T.Mesh(g,m);mesh.castShadow=true;mesh.receiveShadow=true;scene.add(mesh);
}
const teaTop=mat('teaTop',0x735c49), rattan=mat('rattan',0xa6845d);
function cafe(x,z,yaw,shade=true){if(inBuilding(x,z,.7)||inMulti(x,z,map.road))return;
 const c=Math.cos(yaw),s=Math.sin(yaw);if(shade)umbrella(x,z,!!(x%2<-.9));
 inst(cyl,teaTop,x,.935,z,.82,.073,.82);inst(cyl,metal,x,.54,z,.067,.73,.067);inst(cyl,metal,x,.208,z,.39,.049,.39);
 for(const t of [-1,1]){const cx=x+c*.77*t,cz=z-s*.77*t;box(rattan,cx,.643,cz,.44,.059,.42,yaw);box(rattan,cx+c*.19*t,.88,cz-s*.19*t,.039,.40,.43,yaw);for(const u of [-1,1])for(const v of [-1,1])box(metal,cx+c*.17*u+s*.15*v,.385,cz-s*.17*u+c*.15*v,.027,.49,.028,yaw);}
 inst(cyl,awningIvory,x+.14,.979,z+.1,.085,.037,.085);inst(cyl,cream,x+.145,1.031,z+.1,.063,.078,.063);
}
cafe(-29.4,-8.0,0,false);cafe(-32.2,-8.12,0,true);cafe(-35.1,-8.69,0,true);cafe(18.84,-8.75,Math.PI/2,false);
function displayShop(x,z,rot,theme){const a=Math.sin(rot),b=Math.cos(rot),c=Math.cos(rot),d=-Math.sin(rot),on=theme===0;let w=on?4.9:3.2;box(metal,x,1.62,z,w,2.91,.052,rot);
 for(let k=0;k<5;k++){let u=(k-2)*w*.19;box(on?teaTop:screenDark,x+c*u+a*.045,1.06,z+d*u+b*.045,w*.19,.49,.065,rot);
  for(let j=0;j<2;j++){let uu=u+(j-.5)*.27;box(on?amberGlass:cream,x+c*uu+a*.082,1.41+.25*j,z+d*uu+b*.082,.18,.30,.037,rot);}}
 box(clothDark,x+a*.086,1.992,z+b*.086,w*.92,.045,.055,rot);
 for(const t of [-1,-.5,0,.5,1])box(brightMetal,x+c*t*w*.5+a*.101,1.61,z+d*t*w*.5+b*.101,.035,2.9,.061,rot);
 box(awningIvory,x+a*.18,3.12,z+b*.18,w,.36,.29,rot);addSign(x+a*.34,3.128,z+b*.34,rot,{x:a,z:b},on?'מאפייה':'קפה',w*.66,.30,0xdfd4bd,0x403730);
 box(on?maroon:clothDark,x+a*.68,2.99,z+b*.68,w,.102,1.17,rot);box(on?maroon:clothDark,x+a*1.22,2.90,z+b*1.22,w,.17,.101,rot);
 if(on){for(let k=-2;k<=2;k++)box(awningIvory,x+c*k*.89+a*1.23,2.91,z+d*k*.89+b*1.23,.32,.181,.108,rot);}
}
displayShop(-28.75,-11.46,0,0); displayShop(12.27,-26.35,-Math.PI/2,1);
const tube=new T.TorusGeometry(.39,.023,5,26),rim=new T.TorusGeometry(.374,.008,4,24);
function bicycle(x,z,ang,color){if(inBuilding(x,z,.16)||inMulti(x,z,map.road))return;const r=mat('bike'+color,color,{metalness:.18,roughness:.47}),cos=Math.cos(ang),sin=Math.sin(ang),p=(u,y)=>[x+cos*u,y+.148,z-sin*u];
 for(const t of [-.59,.59]){let [a,y,c]=p(t,.397);inst(tube,tire,a,y,c,1,1,1,ang);inst(rim,zinc,a,y,c,1,1,1,ang);for(let j=0;j<8;j++){let th=j/8*6.283;beam(cyl,zinc,[a,y,c],p(t+.365*Math.cos(th),.397+.365*Math.sin(th)),.009,false);}}
 const parts=[[[-.59,.39],[-.3,.91]],[[-.3,.91],[.4,.89]],[[.4,.89],[.59,.39]],[[.4,.89],[-.18,.43]],[[-.18,.43],[-.59,.39]],[[-.18,.43],[-.3,.91]],[[.4,.89],[.41,1.11]],[[-.3,.91],[-.33,1.0]]];
 for(const [a,b] of parts)beam(cone,r,p(...a),p(...b),.037);let [a,y,c]=p(-.32,1.0);box(darkRubber,a,y,c,.18,.06,.112,ang);[a,y,c]=p(.41,1.12);box(metal,a,y,c,.054,.052,.41,ang);
}
bicycle(-10.86,-12.9,1.55,0x6b463a);bicycle(-12,-14.6,1.47,0x708486);bicycle(13.92,12.1,1.5,0x477284);bicycle(12.8,17.4,1.39,0x887858);bicycle(-22,-7.4,.045,0x7f8759);
function stencilArrow(x,z,rot){let m=paintWarm;box(m,x,.017,z,.15,.009,2.8,rot,false);for(const q of [-1,1]){let dx=Math.cos(rot),dz=-Math.sin(rot);let nx=Math.sin(rot),nz=Math.cos(rot);box(m,x+dx*q*.25-nx*.98,.018,z+dz*q*.25-nz*.98,.145,.009,.84,rot-q*.63,false);}}
stencilArrow(27.9,-2.03,-Math.PI/2+.034);stencilArrow(27.5,1.05,-Math.PI/2+.034);stencilArrow(-23.0,-.2,-Math.PI/2+.045);stencilArrow(2.65,26.3,Math.PI+.16);
for(const [x,z] of [[-12.3,-20.2],[13.1,24.4],[8.35,-18.7]]){if(inBuilding(x,z,.25))continue;const fordy=.147;inst(cyl,mat('hydrant',0xa35639),x,.5+fordy,z,.195,.74,.195);inst(cone,mat('hydrantTop',0xc18444),x,.91+fordy,z,.215,.125,.215);}

flushStatic();flush();

const views=[ {x:11.7,z:16.3,look:[-16.5,-8.3],pitch:.113},{x:-9.82,z:-19.5,look:[-4.1,6.2],pitch:.116} ];
const pos={x:0,z:0,y:1.72};let heading=0,pitch=0,angle=0;const keys=new Set(); const joy={x:0,y:0,id:null};let lookDrag=null,toastTimer=null;
function note(s){const el=document.querySelector('#toast');el.firstElementChild.textContent=s;el.classList.add('on');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('on'),1800);}
function go(n){angle=n;const v=views[n];pos.x=v.x;pos.z=v.z;pos.y=1.66+(onWalk(pos.x,pos.z)?.145:0);heading=Math.atan2(-(v.look[0]-v.x),-(v.look[1]-v.z));pitch=v.pitch;document.querySelector('#angle').textContent='נקודת מבט '+(n===0?'2':'1');if(!preview)canvas.focus({preventScroll:true});}
function look(dx,dy){heading-=dx*.0036;pitch=clamp(pitch-dy*.00325,-1.1,1.15);}
function openHelp(){if(document.pointerLockElement===canvas)document.exitPointerLock();if(!dialog.open)dialog.showModal();keys.clear();}
function handlePointerLock(){if(!touch&&canvas.requestPointerLock&&document.pointerLockElement!==canvas){try{let pp=canvas.requestPointerLock();if(pp?.catch)pp.catch(()=>{});}catch{}}}
function start(){if(dialog.open)dialog.close();canvas.focus({preventScroll:true});}
document.querySelector('#start').addEventListener('click',start);document.querySelector('#help').addEventListener('click',openHelp);document.querySelector('#angle').addEventListener('click',()=>go(1-angle));dialog.addEventListener('close',()=>canvas.focus({preventScroll:true}));
const pad=document.querySelector('.pad'),knob=pad.querySelector('span');function setJoy(e){const q=pad.getBoundingClientRect(),x=(e.clientX-q.x-q.width*.5)/36,y=(e.clientY-q.y-q.height*.5)/36,w=Math.max(1,Math.hypot(x,y));joy.x=x/w;joy.y=y/w;knob.style.transform=`translate(${joy.x*33}px,${joy.y*33}px)`;}
pad.addEventListener('pointerdown',e=>{if(joy.id!==null)return; joy.id=e.pointerId;pad.setPointerCapture(e.pointerId);setJoy(e);});pad.addEventListener('pointermove',e=>{if(e.pointerId===joy.id)setJoy(e);});
for(const n of ['pointerup','pointercancel','lostpointercapture'])pad.addEventListener(n,e=>{if(e.pointerId!==joy.id)return;joy.id=null;joy.x=joy.y=0;knob.style.transform='';});
canvas.addEventListener('pointerdown',e=>{if(e.pointerType!=='touch'&&e.button!==0)return;canvas.focus();if(document.pointerLockElement===canvas)return;lookDrag={id:e.pointerId,x:e.clientX,y:e.clientY,d:0};canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{const p=lookDrag;if(!p||p.id!==e.pointerId||document.pointerLockElement===canvas)return;const dx=e.clientX-p.x,dy=e.clientY-p.y;p.d+=Math.hypot(dx,dy);p.x=e.clientX;p.y=e.clientY;look(dx,dy);});
canvas.addEventListener('pointerup',e=>{if(lookDrag?.id!==e.pointerId)return;let d=lookDrag.d;lookDrag=null;if(e.pointerType!=='touch'&&d<3)handlePointerLock();});
for(const ev of ['pointercancel','lostpointercapture'])canvas.addEventListener(ev,e=>{if(lookDrag?.id===e.pointerId)lookDrag=null;});
document.addEventListener('mousemove',e=>{if(document.pointerLockElement===canvas)look(e.movementX,e.movementY);});document.addEventListener('pointerlockchange',()=>document.body.classList.toggle('running',document.pointerLockElement===canvas));
const moveCodes=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowRight','ArrowLeft','KeyQ','KeyE']);
document.addEventListener('keydown',e=>{if(dialog.open||e.altKey||e.metaKey||e.ctrlKey)return;if(moveCodes.has(e.code)){e.preventDefault();keys.add(e.code);}if(e.code==='Digit1'||e.code==='Digit2')go(e.code==='Digit1'?0:1);});
document.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',()=>keys.clear());
let borderNotice=0;function blocked(x,z){return inBuilding(x,z,.25)||branches.some(([a,b,r])=>Math.hypot(x-a,z-b)<r+.235);}
function moveBy(x,z,notify=false){if(Math.hypot(x,z)>.19){const n=Math.ceil(Math.hypot(x,z)/.18);for(let i=0;i<n;i++)moveBy(x/n,z/n,notify);return;}const a=clamp(pos.x+x,-bounds.x,bounds.x),b=clamp(pos.z+z,-bounds.z,bounds.z);if(notify&& (a!==pos.x+x||b!==pos.z+z)&&performance.now()>borderNotice){borderNotice=performance.now()+4600;note('כאן נגמר קטע הניסוי.');}
 if(!blocked(a,b)){pos.x=a;pos.z=b;}else if(!blocked(a,pos.z))pos.x=a;else if(!blocked(pos.x,b))pos.z=b;
}
let last=performance.now(),fpsSum=0,fpsN=0,dirty=true,lastPose=[];
function frame(t){const raw=(t-last)/1000,dt=Math.min(.15,raw);last=t;let s=(keys.has('KeyD')||keys.has('ArrowRight')?1:0)-(keys.has('KeyA')||keys.has('ArrowLeft')?1:0)+joy.x,f=(keys.has('KeyW')||keys.has('ArrowUp')?1:0)-(keys.has('KeyS')||keys.has('ArrowDown')?1:0)-joy.y;
 if(!dialog.open){if(keys.has('KeyQ'))heading+=dt*1.5;if(keys.has('KeyE'))heading-=dt*1.5;const d=Math.max(1,Math.hypot(s,f));s/=d;f/=d;const speed=2.75;if(Math.abs(f)+Math.abs(s)>.045)moveBy((s*Math.cos(heading)-f*Math.sin(heading))*dt*speed,(-s*Math.sin(heading)-f*Math.cos(heading))*dt*speed,true);}
 const goalY=1.66+(onWalk(pos.x,pos.z)?.145:0);pos.y+=(goalY-pos.y)*(1-Math.exp(-11*dt));camera.position.set(pos.x,pos.y,pos.z);camera.rotation.set(pitch,heading,0,'YXZ');sky.position.copy(camera.position);
 const pose=[pos.x,pos.y,pos.z,heading,pitch];if(dirty||pose.some((v,i)=>Math.abs(v-lastPose[i])>.0001)||!lastPose.length){renderer.render(scene,camera);lastPose=pose;dirty=false;}if(raw>.001){fpsSum+=raw;fpsN++;}requestAnimationFrame(frame);
}
function resize(){dirty=true;camera.aspect=innerWidth/innerHeight;camera.fov=camera.aspect<.76?65:57;camera.updateProjectionMatrix();renderer.setPixelRatio(Math.min(devicePixelRatio,touch?1.35:1.75));renderer.setSize(innerWidth,innerHeight,false);}
resize();window.addEventListener('resize',resize);go(params.get('view')==='2'?1:0);if(!preview&&!test)openHelp();
if(test)window.streetQA={ready:true,inspect:()=>({x:pos.x,z:pos.z,y:pos.y,heading,pitch,onWalk:onWalk(pos.x,pos.z),inside:blocked(pos.x,pos.z),angle,frames:fpsN,frameSeconds:fpsSum,draw:renderer.info.render.calls,triangles:renderer.info.render.triangles,webgl2:renderer.capabilities.isWebGL2}),go,blocked,set(x,z,h=0){pos.x=x;pos.z=z;heading=h;pitch=.12;},step(dx,dz){moveBy(dx,dz);}};
renderer.shadowMap.autoUpdate=false; renderer.shadowMap.needsUpdate=true;requestAnimationFrame(frame);
