#!/usr/bin/env python3
"""Rebuild the v0.2.8 rollout from the tagged-by-commit v0.2.7 deployed root.

Keep a copy of docs/index.html and docs/street-pedestrians-v1.bin from
b2c7cd289082e0bc7e8fef52adeddc253ab9460d in a separate folder. Run:
    python source/build-transport.py v027/index.html out/index.html

The inherited map/credits are unchanged. For future areas the shared
StreetTransport.mountArea(...) entry point always installs the complete fleet.
Provide DOM/Three bindings, ground height, walkable and road predicates,
preferably a terrain-grade check, an anchor or three validated spawn poses,
and safe aircraft bounds, clearance and launch. An area adapter also owns
its renderer loop, camera hooks and markers. Delft uses the existing terrain
height grid and a separate car mask rasterized from the original asphalt
triangles, never from rendered imagery or the full walkable mask.
"""
from pathlib import Path
import re,gzip,base64
from shutil import copyfile
import hashlib, sys
if len(sys.argv)!=3: raise SystemExit('Usage: python source/build-transport.py V027_DOCS/index.html OUTPUT/index.html')
base=Path(sys.argv[1]);target=Path(sys.argv[2]);src=base.parent;out=target.parent;out.mkdir(parents=True,exist_ok=True)
if hashlib.sha256(base.read_bytes()).hexdigest()!='b911a6fef34d09daed1a0ce752ff3d61ee8be7297894430dd0a533b9eaf020e5': raise SystemExit('Use the exact v0.2.7 docs/index.html from commit b2c7cd289082e0bc7e8fef52adeddc253ab9460d')
s=base.read_text();embedded=re.search(r'<script type="application/octet-stream" id="delft-data">(.*?)</script>',s,re.S);d=gzip.decompress(base64.b64decode(embedded[1])).decode()
inputs={}
inputs['street-transport.js']=r'''// Shared Street Corner transport. Area adapters supply spawn coordinates, surfaces, camera state and UI.
(function(global){'use strict';
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const catalog=Object.freeze(['bicycle','motorcycle','car','airplane']);
function createGroundFleet(options){
 const {host,scene,cameraBlocked,spawns,groundY,road,groundClear,level=()=>true,player,headingState,notice,keys,modal,canvas,markDirty,resetWalk,releaseTouch=()=>{},disabled=()=>false,debug=false,touch=false,uiNodes,catalogArt}=options;
 const doc=host.document;
 const {Group,Mesh,SphereGeometry,TorusGeometry,Vector3,PlaneGeometry,StandardMaterial,boxGeometry,cylinderGeometry,reflector,material,makeCanvas,canvasTexture}=catalogArt;
 if(['bicycle','motorcycle','car'].some(id=>!spawns[id]||spawns[id].length!==3||spawns[id].some(n=>!Number.isFinite(n))))throw Error('Transport area requires three valid ground spawn poses');
const rideFootprints=new Map();
const createRide=(moto)=>{
 const root=new Group(), frame=new Group();root.add(frame);scene.add(root);
 const turquoise=material('ride-frame',0x286968,{metalness:.28,roughness:.43}),dark=material('ride-stem',0x263333,{metalness:.31,roughness:.48}),steel=material('ride-steel',0x929c99,{metalness:.53,roughness:.36}), tire=material('ride-tires',0x242a2b,{roughness:.88}),grip=material('ride-grips',0x423a32,{roughness:.87}),chain=material('ride-chain',0x696052,{metalness:.37,roughness:.67}),red=material('ride-tail',0xe05844,{emissive:0xe9422f,emissiveIntensity:.49}), white=material('ride-lamp',0xe9dfc4,{emissive:0xffe1a7,emissiveIntensity:.48});
 const roundDetails=new SphereGeometry(.5,12,8), tyre=new TorusGeometry(moto?.302:.327,moto?.054:.029,10,42), rim=new TorusGeometry(.303,.009,6,34),baseWheel=s=>{
  const wheel=new Group();s.add(wheel); const main=new Group();wheel.add(main); main.rotation.y=Math.PI/2;
  function round(g,m){const mesh=new Mesh(g,m);mesh.receiveShadow=true;main.add(mesh);}
  round(tyre,tire);round(rim,steel);part(main,cylinderGeometry,steel,[0,0,0],[.087,.10,.087]).rotation.x=Math.PI/2;
  for(let i=0;i<16;i+=(moto?3:1)){
   const a=i*Math.PI/8,b=a+.09*(i%2?1:-1);
   beam(main,steel,[.032*Math.cos(b),.032*Math.sin(b),i%2?.039:-.039],[.306*Math.cos(a),.306*Math.sin(a),0],.0058);
  }
  const mark=part(main,boxGeometry,reflector,[.249,0,.012],[.063,.016,.012]);mark.rotation.z=0;
  return wheel;
 };
 function part(parent,g,m,p,s){const o=new Mesh(g,m);o.position.set(...p);o.scale.set(...s);o.receiveShadow=true;parent.add(o);return o;}
 function beam(parent,m,a,b,d){const v=new Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]),mid=a.map((p,i)=>(p+b[i])*.5);const o=part(parent,cylinderGeometry,m,mid,[d,v.length(),d]);o.quaternion.setFromUnitVectors(new Vector3(0,1,0),v.normalize());return o;}
 const saddle=[0,1.00,.29],crank=[0,.385,.065],head=[0,.843,-.455], rear=[0,.356,.629], front=[0,.356,-.690];
 const rearWheel=baseWheel(frame);rearWheel.position.set(...rear);
 const fork=new Group(),pivot=[0,.865,-.455];fork.position.set(...pivot);frame.add(fork);
 const rel=p=>p.map((v,i)=>v-pivot[i]);
 const frontWheel=baseWheel(fork);frontWheel.position.set(...rel(front));
 beam(frame,turquoise,[0,.889,.265],head,.049); beam(frame,turquoise,crank,head,.061);beam(frame,turquoise,crank,[0,.919,.28],.052);
 beam(frame,steel,[0,.893,.28],saddle,.026);
 for(const x of [-.05,.05]){beam(frame,turquoise,[x,.884,.275],[x,...rear.slice(1)],.025);beam(frame,turquoise,[x,...crank.slice(1)],[x,...rear.slice(1)],.026);beam(fork,turquoise,[x,...rel(head).slice(1)],[x,...rel(front).slice(1)],.031);}
 if(!moto){part(frame,roundDetails,dark,[0,1.019,.259],[.152,.051,.269]);part(frame,roundDetails,dark,[0,1.018,.150],[.101,.044,.150]);}
 const crankPedals=new Group();crankPedals.position.set(...crank);frame.add(crankPedals);
 const chainring=part(crankPedals,cylinderGeometry,chain,[.091,0,0],[.188,.018,.188]);chainring.rotation.z=Math.PI/2;
 for(const side of [-1,1]){beam(crankPedals,steel,[side*.084,0,0],[side*.126,.127*side,0],.018);part(crankPedals,boxGeometry,dark,[side*.166,.127*side,0],[.118,.020,.070]);}
 for(const up of [-.042,.067])beam(frame,chain,[.100,.36+up,.62],[.097,.38+up,.073],.011);
 const stem=rel([0,1.194,-.492]);beam(fork,steel,[0,.015,.002],stem,.042);
 beam(fork,dark,[-.218,stem[1]+.015,stem[2]-.036],[.218,stem[1]+.015,stem[2]-.036],.031);
 for(const d of [-1,1]){
  const start=[d*.178,stem[1]+.015,stem[2]-.036], bend=[d*.245,stem[1]+.046,stem[2]+.008], end=[d*.324,stem[1]+.048,stem[2]+.087];
  beam(fork,dark,start,bend,.034);beam(fork,grip,bend,end,.049);
  beam(fork,steel,[d*.224,stem[1]+.039,stem[2]-.005],[d*.281,stem[1]+.018,stem[2]-.047],.011);
  part(fork,roundDetails,dark,end,[.045,.045,.045]);
 }
 part(fork,boxGeometry,dark,[0,stem[1]+.028,stem[2]-.057],[.086,.049,.076]);part(fork,boxGeometry,white,[0,stem[1]+.026,stem[2]-.097],[.068,.028,.012]);
 part(frame,boxGeometry,red,[0,.820,.391],[.070,.043,.038]);
 if(moto){
 // Generic street motorcycle body, without a brand or external assets.
 const painted=material('moto-coral',0xa8502c,{metalness:.36,roughness:.31}), casing=material('moto-engine',0x373e42,{metalness:.57,roughness:.45}), silver=material('moto-brushed',0x8a9697,{metalness:.57,roughness:.31}), saddleBlack=material('moto-saddle',0x282b29,{roughness:.77});
 part(frame,roundDetails,painted,[0,.814,-.199],[.423,.374,.587]).rotation.x=-.17;
 part(frame,roundDetails,saddleBlack,[0,.948,.285],[.308,.101,.509]).rotation.x=.045;
 part(frame,roundDetails,painted,[0,.847,.477],[.319,.154,.355]);
 part(frame,roundDetails,casing,[0,.46,-.073],[.423,.366,.435]);
 for(let l=0;l<5;l++)part(frame,boxGeometry,silver,[0,.455+l*.039,-.110],[.339,.012,.302]);
 for(const d of [-1,1]){
  part(frame,boxGeometry,casing,[d*.19,.61,.04],[.046,.17,.225]).rotation.x=.16;
  part(frame,boxGeometry,silver,[d*.224,.45,.145],[.088,.035,.048]);
  beam(frame,silver,[d*.235,.308,.19],[d*.242,.502,.635],.063);
  const mirrorBase=[d*.272,stem[1]+.010,stem[2]+.016], mirrorEnd=[d*.415,stem[1]+.249,stem[2]-.019];
  beam(fork,silver,mirrorBase,mirrorEnd,.013);part(fork,roundDetails,casing,mirrorEnd,[.135,.084,.045]);
  part(fork,roundDetails,silver,[mirrorEnd[0],mirrorEnd[1],mirrorEnd[2]+.024],[.096,.055,.014]);
 }
 part(frame,roundDetails,casing,[.239,.466,.582],[.101,.112,.315]).rotation.x=-.38;
 part(fork,roundDetails,casing,[0,stem[1]-.134,stem[2]-.091],[.273,.180,.189]);
 part(fork,roundDetails,white,[0,stem[1]-.137,stem[2]-.174],[.206,.125,.051]);
 part(fork,roundDetails,painted,[0,...rel(front).slice(1).map((v,i)=>v+(i===0?.331:0))],[.189,.078,.386]);
 part(frame,boxGeometry,red,[0,.851,.634],[.150,.048,.046]);

 crankPedals.visible=false;
 }
 const contact=new Mesh(new SphereGeometry(.5,13,7),new StandardMaterial({color:0x222b28,opacity:.21,transparent:true,depthWrite:false}));contact.scale.set(.62,.013,1.68);contact.position.y=.010;root.add(contact);
 const {button,hint,speedText}=uiNodes;
 const [startX,startZ,startYaw]=spawns[moto?"motorcycle":"bicycle"];
 let mounted=false,bikeX=startX,bikeZ=startZ,bearing=startYaw,lookYaw=0,speed=0,steer=0,roll=0,rotWheel=0,crankAngle=0,gaitTime=0,uiTime=0,fastNotice=0;
 const hands=new Group();fork.add(hands);hands.visible=false;
 const lowMotion=host.matchMedia('(prefers-reduced-motion: reduce)').matches;let chase=false,cameraJitter=0;
 const glove=material(moto?'saddle-moto-glove':'saddle-bike-glove',moto?0x49312d:0x303a3b,{roughness:.68}), panelMat=material(moto?'saddle-moto-knuckles':'saddle-bike-knuckles',moto?0x8b6444:0x697577,{roughness:.57}), threaded=material(moto?'saddle-moto-thread':'saddle-bike-thread',moto?0xb58254:0x859390,{roughness:.76}), cuff=material(moto?'saddle-moto-cuff':'saddle-bike-cuff',moto?0x343338:0x315858,{roughness:.88});
 const insert=material('saddle-anodized',0x4c6161,{roughness:.42,metalness:.56}), cableMat=material('saddle-cable',0x273032,{roughness:.83});
 const gaugeBody=material('saddle-gauge-bezel',0x233334,{roughness:.47,metalness:.42}), gaugeRing=material('saddle-gauge-ring',0x879d95,{roughness:.35,metalness:.50});
 const gripParts=new Group();fork.add(gripParts);
 for(const d of [-1,1]){
  const palm=[d*.294,stem[1]+.050,stem[2]+.051],wrist=[d*.325,stem[1]-.012,stem[2]+.159];
  part(hands,roundDetails,glove,palm,[.108,.083,.137]).rotation.y=d*.48;
  part(hands,roundDetails,panelMat,[palm[0],palm[1]+.035,palm[2]-.014],[.083,.022,.065]).rotation.y=d*.42;
  for(let k=0;k<4;k++){
   const x=palm[0]+d*(k-1.5)*.021,g=palm[2]-.049+(k===3?.008:0);
   part(hands,roundDetails,glove,[x,palm[1]-.012,g],[.026,.067,.064]).rotation.x=.53;
   part(hands,roundDetails,panelMat,[x,palm[1]+.030,g+.016],[.020,.011,.015]);
  }
  part(hands,roundDetails,glove,[d*.253,palm[1]-.017,palm[2]+.023],[.039,.044,.069]).rotation.y=d*-.61;
  beam(hands,glove,palm,wrist,.075);beam(hands,cuff,wrist,[d*.397,stem[1]-.129,stem[2]+.335],.095);
  beam(hands,threaded,[d*.323,stem[1]+.024,stem[2]+.139],[d*.339,stem[1]+.011,stem[2]+.169],.009);
  beam(gripParts,insert,[d*.248,stem[1]+.015,stem[2]+.010],[d*.262,stem[1]+.018,stem[2]+.023],.053);
  part(gripParts,boxGeometry,gaugeBody,[d*.211,stem[1]+.024,stem[2]-.017],[.049,.061,.071]).rotation.y=d*.26;
  for(let j=0;j<3;j++)part(gripParts,boxGeometry,j===2?threaded:insert,[d*.202,stem[1]+.058,stem[2]-.038+j*.018],[.022,.008,.012]);
  const cable=[[d*.21,stem[1]-.013,stem[2]-.064],[d*.173,stem[1]-.053,stem[2]-.125],[d*.107,stem[1]-.140,stem[2]-.179],[d*.050,stem[1]-.255,stem[2]-.134],[d*.041,stem[1]-.328,stem[2]-.020]];
  for(let a=1;a<cable.length;a++)beam(gripParts,cableMat,cable[a-1],cable[a],.009);
 }
 const gauge=new Group();fork.add(gauge);gauge.position.set(0,stem[1]+.061,stem[2]-.156);gauge.rotation.x=-1.04;
 const [dial,gctx]=makeCanvas(256,128), gaugeTex=canvasTexture(dial), screen=new Mesh(new PlaneGeometry(moto?.273:.191,moto?.137:.112),new StandardMaterial({color:0xf4efe0,map:gaugeTex,emissive:0xefffff,emissiveMap:gaugeTex,emissiveIntensity:.36,roughness:.51,toneMapped:false}));
 part(gauge,roundDetails,gaugeRing,[0,0,-.017],[moto?.310:.216,moto?.163:.129,.036]);part(gauge,roundDetails,gaugeBody,[0,0,-.008],[moto?.313:.219,moto?.160:.131,.038]);gauge.add(screen);screen.position.z=.014; gauge.scale.setScalar(moto?.86:.89);
 let gaugePrevious=-1;
 function writeGauge(){const v=Math.round(speed*3.6);if(v===gaugePrevious)return;gaugePrevious=v;
  const gc=gctx;gc.fillStyle=moto?'#1e2324':'#263937';gc.fillRect(0,0,256,128);gc.strokeStyle=moto?'#b98154':'#71a79a';gc.lineWidth=4;gc.strokeRect(4,4,248,120);
  gc.fillStyle=moto?'#ffdfad':'#d2e9cc';gc.textAlign='center';gc.textBaseline='middle';gc.font='800 67px system-ui';gc.fillText(String(v).padStart(2,'0'),127,62);
  gc.font='700 17px system-ui';gc.fillText('KM/H',128,105);if(moto){gc.strokeStyle='#b98154';for(let i=0;i<8;i++){gc.lineWidth=2;gc.beginPath();gc.moveTo(19+i*31,17);gc.lineTo(26+i*31,17);gc.stroke();}}
  gaugeTex.needsUpdate=true;
 }
 const rider=new Group();frame.add(rider);rider.visible=false;
 const jacket=material(moto?'saddle-moto-jacket':'saddle-bike-jacket',moto?0x473942:0x386568,{roughness:.77}), pants=material(moto?'saddle-moto-pants':'saddle-bike-pants',moto?0x323738:0x40454c,{roughness:.85}), helmet=material(moto?'saddle-moto-helmet':'saddle-bike-helmet',moto?0x747b7b:0xbeb49b,{roughness:.42,metalness:.23}), visor=material('saddle-visor',0x2a3e46,{roughness:.34,metalness:.37});
 const torso=part(rider,roundDetails,jacket,[0,1.273,.171],[.415,.598,.274]);torso.rotation.x=-.42;
 part(rider,roundDetails,pants,[0,1.006,.259],[.344,.233,.322]);
 part(rider,roundDetails,helmet,[0,1.632,-.016],[.27,.295,.314]);part(rider,roundDetails,visor,[0,1.596,-.122],[.251,.116,.155]);
 for(let i=-1;i<=1;i++)part(rider,boxGeometry,insert,[i*.063,1.758,-.023],[.032,.017,.092]);
 const limbs=[];
 function limb(m,parent){return part(parent,cylinderGeometry,m,[0,0,0],[.1,1,.1]);}
 function fitLimb(o,a,b,w){const delta=new Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]);o.position.set(...a.map((p,i)=>(b[i]+p)*.5));o.scale.set(w,delta.length(),w);o.quaternion.setFromUnitVectors(new Vector3(0,1,0),delta.normalize());}
 for(const side of [-1,1])limbs.push({s:side,upper:limb(jacket,rider),fore:limb(cuff,rider),thigh:limb(pants,rider),shin:limb(pants,rider),shoe:part(rider,roundDetails,glove,[0,.25,0],[.105,.088,.191])});
 function poseRider(chase){rider.visible=mounted&&chase;if(!rider.visible)return;
  for(const {s,upper,fore,thigh,shin,shoe} of limbs){
   const ph=s<0?crankAngle:crankAngle+Math.PI;
   const shoulder=[s*.169,1.465,.066],elbow=[s*.260,1.285,.012],gripPoint=[s*.296+Math.sin(steer)*.29,1.241,-.425];
   const hip=[s*.126,1.06,.228],foot=moto?[s*.226,.465,.165]:[s*.167,.382+Math.cos(ph)*.12,.063+Math.sin(ph)*.12];
   const knee=[s*.179,(hip[1]+foot[1])*.5+.122,(hip[2]+foot[2])*.5-.225];
   fitLimb(upper,shoulder,elbow,.126);fitLimb(fore,elbow,gripPoint,.091);fitLimb(thigh,hip,knee,.154);fitLimb(shin,knee,foot,.125);shoe.position.set(...foot);
  }
 }
 function update(){
  rideFootprints.set(moto,{x:bikeX,z:bikeZ,bearing});
  root.position.set(bikeX,groundY(bikeX,bikeZ)+.008,bikeZ);root.rotation.y=bearing;
  frame.rotation.z=mounted?roll:(moto?-.049:-.075);fork.rotation.y=mounted?steer:0;
  rearWheel.rotation.x=rotWheel;frontWheel.rotation.x=rotWheel;crankPedals.rotation.x=crankAngle;
  hands.visible=mounted&&!chase;gauge.visible=mounted;writeGauge();poseRider(chase);
 }
 function distance(){return Math.hypot(player.x-bikeX,player.z-bikeZ);} function near(){return distance()<2.05;} const name=moto?"האופנוע":"האופניים";
 const good=groundClear;
 function safeBike(x,z,dir){
  const dx=-Math.sin(dir),dz=-Math.cos(dir),sx=Math.cos(dir),sz=-Math.sin(dir), other=rideFootprints.get(!moto);
  if(other){const ex=-Math.sin(other.bearing),ez=-Math.cos(other.bearing);
   for(const a of [-.63,0,.63])for(const b of [-.63,0,.63])if(Math.hypot(x+a*dx-other.x-b*ex,z+a*dz-other.z-b*ez)<.65)return false;
  }
  const body=rideFootprints.get('car');if(body){const a=-Math.sin(body.bearing),b=-Math.cos(body.bearing);for(const u of [-.63,0,.63])for(const v of body.axles)if(Math.hypot(x+u*dx-body.x-v*a,z+u*dz-body.z-v*b)<1.06)return false;}
  return [[0,0],[.66,0],[-.57,0],[.04,.21],[.04,-.21]].every(([u,v])=>{const tx=x+u*dx+v*sx,tz=z+u*dz+v*sz;return good(tx,tz)&&level(x,z,tx,tz);});
 }
 function ui(){
  const close=near();button.hidden=!(mounted||close);button.disabled=button.hidden;
  button.textContent=mounted?`F: לרדת ${moto?"מהאופנוע":"מהאופניים"}`:`F: לעלות ${moto?"לאופנוע":"לאופניים"}`;
  if(touch)button.textContent=button.textContent.replace(/^F: /,"");
  button.setAttribute('aria-pressed',String(mounted));
  hint.hidden=!(mounted||close);
  hint.firstElementChild.textContent=mounted?`W ${moto?'גז':'דיווש'} · A/D היגוי · S/רווח בלימה · F ירידה`:`${name} לידכם · F לעלות`;
  if(touch)hint.firstElementChild.textContent=mounted?"הג׳ויסטיק מאיץ ומנווט":name+" לידכם";
  speedText.hidden=!mounted;speedText.textContent=mounted?`${Math.round(speed*3.6)} קמ״ש`:'';
 }
 function getOff(force=false){
  if(!mounted)return true;
  if(!force&&speed>.47){if(performance.now()>fastNotice){fastNotice=performance.now()+1200;notice('עצרו לפני הירידה.');}return false;}
  const exits=[.77,-.77,1.03,-1.03,0].map(w=>[bikeX+w*Math.cos(bearing),bikeZ-w*Math.sin(bearing)]);
  const exit=exits.find(([a,b])=>good(a,b)&&level(bikeX,bikeZ,a,b));
  if(!exit&&!force){notice('אין כאן מקום לרדת.');return false;}
  if(exit){player.x=exit[0];player.z=exit[1];}
  mounted=false;speed=0;roll=0;steer=0;resetWalk();keys.clear();update();ui();markDirty();return true;
 }
 function toggle(){
  if(mounted){getOff();return;}
  if(!near())return;
  if(!safeBike(bikeX,bikeZ,bearing)){notice('כרגע אין מקום לעלות כאן.');return;}
  mounted=true;chase=false;player.x=bikeX;player.z=bikeZ;headingState.yaw=bearing;lookYaw=0;headingState.pitch=moto?-.29:-.32;gaitTime=0;cameraJitter=0;resetWalk();keys.clear();update();ui();markDirty();
 }
 function move(dt,side,forward,brakeKey){
  if(!mounted)return false;
  dt=Math.min(.063,Math.max(0,dt));
  const braking=brakeKey||forward<-.2, pedaling=forward>.2&&!braking, delta=braking?(moto?-8.2:-7.35):pedaling?(moto?3.65:2.12):(moto?-1.38:-.93),old=speed;
  speed=clamp(speed+delta*dt,0,moto?9.5:6.12);
  const turnSpeed=(moto?1.45:1.64)/(1+(moto?.056:.09)*speed*speed)*(speed<.2?.58:1),target=clamp(side,-1,1)*turnSpeed, dir=bearing-target*dt;
  if(safeBike(bikeX,bikeZ,dir))bearing=dir;
  steer+=(-Math.sign(target)*Math.min(.36,Math.abs(target)*.26)-steer)*(1-Math.exp(-dt*13));
  roll+=(-clamp(side,-1,1)*Math.min(moto?.21:.10,speed*(moto?.045:.031))-roll)*(1-Math.exp(-dt*8));
  const dx=-Math.sin(bearing)*speed*dt,dz=-Math.cos(bearing)*speed*dt,n=Math.max(1,Math.ceil(Math.hypot(dx,dz)/.10));
  let ran=0;
  for(let i=0;i<n;i++){
   const x=bikeX+dx/n,z=bikeZ+dz/n;
   if(!safeBike(x,z,bearing)){speed=0;break;}bikeX=x;bikeZ=z;ran+=Math.hypot(dx,dz)/n;
  }
  player.x=bikeX;player.z=bikeZ;headingState.yaw=bearing+lookYaw;rotWheel-=ran/.348;
  if(!moto&&pedaling&&speed>.03){crankAngle-=ran*1.51;gaitTime+=ran*3.7;}if(moto){gaitTime+=dt*(14+speed*.95);}cameraJitter+=((pedaling?Math.min(.014,speed*.004):0)-cameraJitter)*(1-Math.exp(-dt*5));update();
  uiTime+=dt;if(uiTime>.105){uiTime=0;ui();}
  return speed>.001||old>.001||Math.abs(target)>.0001||Math.abs(roll)>.001;
 }
 function readout(){return {type:moto?"motorcycle":"bicycle",mounted,x:bikeX,z:bikeZ,bearing,speed,steer,roll,near:near(),wheel:rotWheel,chase,safe:safeBike(bikeX,bikeZ,bearing)};}
 function toggleView(){if(!mounted)return false;chase=!chase;update();markDirty();return true;}
 function view(){if(!mounted)return {y:0,roll:0,dx:0,dz:0,fov:57};
  if(chase){
   const h=bearing+lookYaw*.62,s=Math.sin(h),c=Math.cos(h);
   let dist=4.25;while(dist>1.30&&(cameraBlocked(bikeX+s*dist,bikeZ+c*dist,.25)||cameraBlocked(bikeX+s*dist*.55,bikeZ+c*dist*.55,.20)))dist-=.33;
   return {y:1.04,roll:-roll*.19,dx:s*dist,dz:c*dist,yaw:h,pitch:-.235+Math.min(.08,(4.25-dist)*.026),fov:62};
  }
  const float=lowMotion?0:Math.sin(gaitTime)*(moto?.004:cameraJitter), fore=.155;
  return {y:(moto?-.076:-.037)+float,roll:-roll*.58,dx:Math.sin(bearing)*fore,dz:Math.cos(bearing)*fore,fov:61.5+(lowMotion?0:Math.min(3.8,speed*.29))};
 }
 update();return {distance,near,toggle,readout,safeBike,toggleView,get active(){return mounted;},escape(){getOff(true);},move,ui,brake(){speed=0;},view,glance(dx){lookYaw=clamp(lookYaw-dx*.0036,-1.06,1.06);headingState.yaw=bearing+lookYaw;}};
};
const createStreetCar=()=>{
 const root=new Group(), cabin=new Group(),glassRoot=new Group(), interior=new Group(); scene.add(root);root.add(cabin,glassRoot,interior);
 const paint=material('drive-paint',0x927246,{metalness:.50,roughness:.36}), dark=material('drive-trim',0x252829,{roughness:.55}), rubber=material('drive-rubber',0x23282b,{roughness:.88}), cream=material('drive-headlight',0xffefcd,{emissive:0xffdfb9,emissiveIntensity:.49}), tail=material('drive-tail',0xbd3d2c,{emissive:0xb02922,emissiveIntensity:.44}), chrome=material('drive-chrome',0xa3a4a0,{metalness:.57,roughness:.36}), tint=new StandardMaterial({color:0x375669,transparent:true,opacity:.68,depthWrite:false});
 const round=new SphereGeometry(.5,20,12); const wheelMesh=new TorusGeometry(.242,.072,8,32), rimMesh=new TorusGeometry(.183,.018,6,30);
 function part(g,m,x,y,z,l,h,d,p=root){const v=new Mesh(g,m);v.position.set(x,y,z);v.scale.set(l,h,d);v.receiveShadow=true;p.add(v);return v;}
 const box=(m,x,y,z,l,h,d,p=root)=>part(boxGeometry,m,x,y,z,l,h,d,p);
 const skin=box(paint,0,.56,0,1.70,.53,3.82); box(dark,0,.245,0,1.52,.065,2.33,interior);part(round,paint,0,.62,-1.43,1.69,.46,1.20);part(round,paint,0,.66,1.38,1.70,.43,1.30);
 box(paint,0,1.405,.10,1.39,.072,1.46,cabin);box(paint,0,1.345,-.72,1.3,.085,.39,cabin);box(paint,0,1.327,.865,1.36,.083,.278,cabin);
 for(const x of [-.691,.691]){
  box(paint,x,1.11,-.779,.074,.53,.108,cabin).rotation.x=-.42;box(paint,x,1.111,.886,.079,.512,.128,cabin).rotation.x=.33;
  box(paint,x,1.091,.124,.062,.56,.086,cabin);box(tint,x,1.063,.098,.031,.495,1.62,glassRoot);
  box(paint,x*.99,1.031,-.879,.262,.110,.197,cabin);box(chrome,x*1.085,1.047,-.79,.158,.069,.023,cabin);
  box(cream,x*.86,.682,-1.967,.333,.144,.05);box(tail,x*.92,.691,1.984,.241,.126,.05);
 }
 box(tint,0,1.064,-.94,1.30,.47,.026,glassRoot).rotation.x=-.43;box(tint,0,1.055,.991,1.30,.425,.027,glassRoot).rotation.x=.34;
 box(dark,0,.52,-1.996,.75,.238,.038);box(chrome,0,.488,2.011,.61,.115,.028);box(dark,0,.357,1.96,1.56,.151,.11);
 const shadow=new StandardMaterial({color:0x182122,opacity:.24,transparent:true,depthWrite:false});part(round,shadow,0,.010,0,2.07,.012,4.06);
 const steering=new Group();interior.add(steering);steering.position.set(-.357,.930,-.645);steering.rotation.x=-.32;steering.scale.setScalar(.84);
 const hoop=new Mesh(new TorusGeometry(.133,.019,8,32),dark);steering.add(hoop);box(chrome,0,0,-.004,.205,.026,.022,steering);box(dark,0,-.06,0,.042,.13,.03,steering);
 box(dark,0,.866,-.96,1.36,.171,.42,interior);box(dark,-.345,.928,-.94,.41,.162,.18,interior);box(chrome,0,.879,-.78,.273,.070,.016,interior);
 for(const x of [-.36,.36]){box(dark,x,.704,.12,.45,.177,.61,interior);box(dark,x,.973,.405,.46,.61,.128,interior).rotation.x=-.13;}
 const wheels=[];
 for(const x of [-.776,.776])for(const z of [-1.27,1.29]){
  const pivot=new Group(),spin=new Group();root.add(pivot);pivot.add(spin);pivot.position.set(x,.314,z);spin.rotation.y=Math.PI/2;
  part(wheelMesh,rubber,0,0,0,1,1,1,spin);part(rimMesh,chrome,0,0,0,.91,.91,1,spin);part(round,chrome,0,0,0,.182,.182,.147,spin);box(chrome,0,0,.035,.299,.046,.03,spin);box(chrome,0,0,.036,.037,.31,.03,spin);
  wheels.push({pivot,spin,z});
 }
 const {button,hint,speedText}=uiNodes;
 let [x,z,bearing]=spawns.car;let speed=0,gear=1,mounted=false,look=0,steer=0,roll=0,spinAngle=0,notice=0;
 function update(){rideFootprints.set('car',{x,z,bearing,axles:[-1.53,-.78,0,.78,1.53],width:.97});root.position.set(x,groundY(x,z)+.006,z);root.rotation.y=bearing;root.rotation.z=roll;glassRoot.visible=!mounted;skin.visible=!mounted;steering.rotation.z=steer*.91;
 for(const {pivot,spin,z} of wheels){pivot.rotation.y=z<0?steer:0;spin.rotateZ(spinAngle-(spin.userData.last??0));spin.userData.last=spinAngle;}}
 function footprint(a,b,h){
  const dx=-Math.sin(h),dz=-Math.cos(h),sx=Math.cos(h),sz=-Math.sin(h);
  for(const f of [-1.86,-1.30,-.45,.45,1.30,1.86])for(const w of [-.82,0,.82]){const u=a+f*dx+w*sx,v=b+f*dz+w*sz;if(!road(u,v)||!groundClear(u,v)||!level(a,b,u,v))return false;}
  for(const [kind,p] of rideFootprints){if(kind==='car')continue;const ux=-Math.sin(p.bearing),uz=-Math.cos(p.bearing);for(const f of [-1.54,-.77,0,.77,1.54])for(const g of [-.63,0,.63])if(Math.hypot(a+f*dx-p.x-g*ux,b+f*dz-p.z-g*uz)<1.03)return false;}
  return true;
 }
 function distance(){return Math.hypot(player.x-x,player.z-z)*.83;}
 function near(){return distance()<=2.17;}
 function ui(){button.hidden=!mounted&&!near();button.disabled=button.hidden;button.textContent=button.disabled?'התקרבו לכלי רכיבה':mounted?(touch?'לצאת מהרכב':'F: לצאת מהרכב'):(touch?'להיכנס לרכב':'F: להיכנס לרכב');button.setAttribute('aria-pressed',String(mounted));hint.hidden=button.disabled;hint.firstElementChild.textContent=mounted?(touch?'הג׳ויסטיק מאיץ ומנווט':'W גז · A/D היגוי · S/רווח בלימה · R כיוון · F יציאה'):(touch?'רכב לידכם':'רכב לידכם · F להיכנס');speedText.hidden=!mounted;speedText.textContent=mounted?`${gear===1?'D':'R'} · ${Math.round(speed*3.6)} קמ״ש`:'';}
 function inform(text){if(performance.now()>notice){notice=performance.now()+1100;notice(text);}}
 function escape(force=true){if(!mounted)return;if(!force&&speed>.35){inform('עצרו לפני היציאה מהרכב.');return;} const dx=Math.cos(bearing),dz=-Math.sin(bearing);const e=[1.42,-1.42,1.68,-1.68,2.0,-2.0].map(a=>[x+a*dx,z+a*dz]).find(([u,v])=>groundClear(u,v)&&level(x,z,u,v));if(!e&&!force){inform('אין מקום בטוח לצאת כאן.');return;}if(e){player.x=e[0];player.z=e[1];}mounted=false;speed=0;gear=1;roll=0;resetWalk();keys.clear();update();ui();markDirty();}
 function toggle(){if(mounted){escape(false);return;}if(distance()>2.17){inform('התקרבו לרכב כדי להיכנס.');return;}if(!footprint(x,z,bearing)){inform('כרגע אין מספיק מקום לרכב.');return;}mounted=true;player.x=x;player.z=z;headingState.pitch=-.11;headingState.yaw=bearing;look=0;resetWalk();keys.clear();update();ui();markDirty();}
 function reverse(){if(!mounted)return;if(speed>.12){inform('עצרו לפני החלפת כיוון.');return;}gear=-gear;ui();markDirty();}
 function move(dt,side,forward,brake){
  if(!mounted)return false;dt=Math.min(.063,Math.max(dt,0));const was=speed,pedal=forward>.2,stop=brake||forward<-.2;
  speed=clamp(speed+(stop?-7.0:pedal?2.8:-.78)*dt,0,gear===1?7.2:2.3);
  steer+=(-clamp(side,-1,1)*.49/(1+speed*.12)-steer)*(1-Math.exp(-dt*9));
  const turn=steer*.56*speed*dt*gear;const n=Math.max(1,Math.ceil(speed*dt/.13));
  for(let i=0;i<n;i++){const a=bearing+turn/n,dx=-Math.sin(a)*speed*dt*gear/n,dz=-Math.cos(a)*speed*dt*gear/n;if(!footprint(x+dx,z+dz,a)){speed=0;break;}x+=dx;z+=dz;bearing=a;spinAngle-=(speed*dt*gear/n)/.315;}
  roll+=(-steer*Math.min(.033,speed*.006)-roll)*(1-Math.exp(-dt*6));player.x=x;player.z=z;headingState.yaw=bearing+look;
  update();ui();return was>0||speed>0||!!side||Math.abs(steer)>.005;
 }
 function readout(){return {type:'car',mounted,x,z,bearing,speed,gear,steer,safe:footprint(x,z,bearing),near:distance()<2.17};}
 doc.addEventListener('keydown',e=>{if(!modal.open&&!e.repeat&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&e.code==='KeyR'){e.preventDefault();reverse();}});
 update();return {distance,near,toggle,readout,reverse,get active(){return mounted;},escape,move,ui,brake(){speed=0;},view(){if(!mounted)return {y:0,roll:0,dx:0,dz:0};return {y:groundY(x,z)+1.21-player.y,roll:-roll*.65,dx:-.35*Math.cos(bearing),dz:.35*Math.sin(bearing)};},glance(dx){look=clamp(look-dx*.0036,-1.24,1.24);headingState.yaw=bearing+look;}};
};

 const bike=createRide(false),motorcycle=createRide(true),car=createStreetCar(),rides=[bike,motorcycle,car];
 const mounted=()=>rides.find(r=>r.active), closest=()=>rides.reduce((a,b)=>a.distance()<b.distance()?a:b), pick=()=>mounted()??closest();
 const {button,brakeButton,viewButton,reverseButton}=uiNodes;reverseButton.addEventListener('click',()=>{if(car.active)car.reverse();});
 const ui=()=>{if(disabled()){for(const el of Object.values(uiNodes))el.hidden=true;return;}pick().ui();const r=mounted(),active=!!r;doc.body.classList.toggle('riding',active);brakeButton.hidden=!active;viewButton.hidden=!active||r===car;viewButton.textContent=r?.readout().chase?'מבט מהכידון':'מבט מאחור';reverseButton.hidden=!car.active;};
 const toggle=()=>{const r=pick();if(modal.open||disabled()||(!r.active&&!r.near()))return false;r.toggle();ui();return true;};
 brakeButton.addEventListener('click',()=>{if(mounted()){mounted().brake();releaseTouch();keys.clear();markDirty();}});
 button.addEventListener('click',()=>{toggle();canvas.focus({preventScroll:true});});
 const toggleView=()=>{const r=mounted();if(!modal.open&&r?.toggleView?.()){ui();canvas.focus({preventScroll:true});return true;}return false;};
 viewButton.addEventListener('click',toggleView);
 doc.addEventListener('keydown',e=>{if(!modal.open&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&e.code==='KeyV'&&!e.repeat&&toggleView())e.preventDefault();});
 doc.addEventListener('keydown',e=>{if(!modal.open&&!e.altKey&&!e.ctrlKey&&!e.metaKey&&(e.code==='KeyF'||(!e.code&&/^[fFכ]$/.test(e.key)))&&!e.repeat&&toggle()){e.preventDefault();}});
 const brake=()=>rides.forEach(r=>r.brake());
 host.addEventListener('blur',brake);doc.addEventListener('visibilitychange',()=>{if(doc.hidden)brake();});
 if(debug)host.streetRideQA={inspect:()=>pick().readout(),list:()=>rides.map(r=>r.readout()),simulate(s,f,time,brake=false){const r=pick();for(let i=0;i<Math.ceil(time/.016);i++)r.move(.016,s,f,brake);markDirty();return r.readout();}};
 return {get active(){return !!mounted();},get near(){return pick().near();},markers(){return Array.from(rideFootprints,([kind,p])=>({kind:kind===true?"motorcycle":kind===false?"bicycle":kind,x:p.x,z:p.z}));},escape(){mounted()?.escape();},move(...a){return mounted()?.move(...a)??false;},ui,brake,view(){return pick().view();},glance(dx){mounted()?.glance(dx);}};

}
function canvasArt(doc,StandardMaterial,Texture){return {
 material:(name,color,props={})=>new StandardMaterial({name,color,...props}),
 makeCanvas(w,h){const c=doc.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];},
 canvasTexture(c){const t=new Texture(c);t.colorSpace='srgb';t.needsUpdate=true;return t;}
};}
function generatedTorus(Geometry,Attribute,FloatArray){return function Torus(radius,tube,radial,tubular){
 const geo=new Geometry(),pts=[],norm=[],index=[];
 for(let j=0;j<=radial;j++)for(let i=0;i<=tubular;i++){
  const v=j/radial*2*Math.PI,u=i/tubular*2*Math.PI,c=Math.cos(u),s=Math.sin(u),cv=Math.cos(v),sv=Math.sin(v);
  pts.push((radius+tube*cv)*c,(radius+tube*cv)*s,tube*sv);norm.push(c*cv,s*cv,sv);
  if(i&&j){const a=(tubular+1)*j+i-1,b=(tubular+1)*(j-1)+i-1;index.push(a,b,a+1,b,b+1,a+1);}
 }
 geo.setAttribute('position',new Attribute(FloatArray.from(pts),3));geo.setAttribute('normal',new Attribute(FloatArray.from(norm),3));geo.setIndex(index);return geo;
};}
function placeGroundFleet({anchor,heading=0,groundClear,road,level=()=>true,carSearch=52}){
 const valid=(x,z,yaw,car)=>{
  const dir=[-Math.sin(yaw),-Math.cos(yaw)],side=[Math.cos(yaw),-Math.sin(yaw)];
  const footprint=car?[-1.86,-1.3,-.45,.45,1.3,1.86].flatMap(u=>[-.82,0,.82].map(v=>[u,v])):[[0,0],[.66,0],[-.57,0],[.04,.21],[.04,-.21]];
  return footprint.every(([u,v])=>{const a=x+dir[0]*u+side[0]*v,b=z+dir[1]*u+side[1]*v;return groundClear(a,b)&&(!car||road(a,b))&&level(x,z,a,b);});
 };
 const poses={};
 function available(x,z,car){return Object.entries(poses).every(([k,[a,b]])=>Math.hypot(a-x,b-z)>(car||k==='car'?4:3));}
 for(const [id,offset,max] of [['car',0,carSearch],['bicycle',1.85,17],['motorcycle',5.1,22]]){
  const car=id==='car';const cx=anchor[0]-Math.sin(heading)*offset,cz=anchor[1]-Math.cos(heading)*offset;let result;
  for(let r=car?3:0;!result&&r<max;r+=.85){
   const count=Math.max(1,Math.ceil(r*4.2));
   for(let i=0;i<count&&!result;i++){
    const around=heading+2*Math.PI*i/count,x=cx-Math.sin(around)*r,z=cz-Math.cos(around)*r;
    if(!available(x,z,car)||!groundClear(x,z)||car&&!road(x,z))continue;
    for(let j=0;j<(car?24:12);j++){
     const yaw=heading+Math.PI*(j%2?-1:1)*Math.ceil(j/2)/12;
     if(!valid(x,z,yaw,car))continue;
     const stride=car?4.5:1.7,ax=x-Math.sin(yaw)*stride,az=z-Math.cos(yaw)*stride;
     if(!valid(ax,az,yaw,car))continue;result=[x,z,yaw];break;
    }
   }
  }
  if(!result)throw Error('No safe starting position for '+id);poses[id]=result;
 }
 return poses;
}
function makeAircraft({Group,Mesh,SphereGeometry,BoxGeometry,Geometry,Attribute,FloatArray,StandardMaterial,BasicMaterial}){
 const plane=new Group(),prop=new Group();plane.visible=false;
 const enamel=new StandardMaterial({color:0xecede4,roughness:.36,metalness:.16}),accent=new StandardMaterial({color:0x14636b,roughness:.36,metalness:.18}),canopy=new StandardMaterial({color:0x1a3445,metalness:.36,roughness:.27}),rubber=new StandardMaterial({color:0x242f31,roughness:.72});
 const ellipsoid=new SphereGeometry(.5,22,12),block=new BoxGeometry(1,1,1);
 function piece(g,m,p,s,parent=plane){const o=new Mesh(g,m);o.position.set(...p);o.scale.set(...s);parent.add(o);return o;}
 function polygon(poly,lo,hi){
  const geometry=new Geometry(),a=[],idx=[];
  for(const y of [lo,hi])for(const [x,z] of poly)a.push(x,y,z);
  const n=poly.length,ccw=poly.reduce((a,[x,z],i)=>{const [u,v]=poly[(i+1)%n];return a+x*v-z*u;},0)>0;
  for(let i=1;i<n-1;i++)idx.push(...(ccw?[0,i,i+1,n,n+i+1,n+i]:[0,i+1,i,n,n+i,n+i+1]));
  for(let i=0;i<n;i++){const j=(i+1)%n;idx.push(...(ccw?[i,n+i,j,j,n+i,n+j]:[i,j,n+i,j,n+j,n+i]));}
  geometry.setAttribute('position',new Attribute(FloatArray.from(a),3));geometry.setIndex(idx);const m=geometry.toNonIndexed();m.computeVertexNormals();return m;
 }
 piece(ellipsoid,enamel,[0,0,.12],[1.37,1.46,7.32]);piece(ellipsoid,accent,[0,-.14,.35],[1.38,.59,6.42]);
 piece(ellipsoid,canopy,[0,.604,-.66],[1.08,.78,2.28]);piece(ellipsoid,accent,[0,.177,-3.46],[.73,.70,.85]);
 for(const side of [-1,1]){
  const plan=[[0,-.67],[4.95,-.16],[5.15,-.04],[5.22,.16],[5.20,.57],[4.82,.73],[0,1.24]].map(([x,z])=>[side*x,z]);
  piece(polygon(plan,-.287,-.172),enamel,[0,0,0],[1,1,1]);
  piece(ellipsoid,accent,[side*4.99,-.228,.34],[.55,.155,.90]);
  piece(ellipsoid,new StandardMaterial({color:side>0?0x2ea872:0xc94a3c,emissive:side>0?0x126944:0x891a12,emissiveIntensity:.68}),[side*5.19,-.20,.30],[.17,.14,.26]);
  piece(block,rubber,[side*.59,-.62,.10],[.058,.78,.064]).rotation.z=side*.38;
  piece(ellipsoid,rubber,[side*.75,-.99,.14],[.23,.57,.57]);
 }
 piece(ellipsoid,enamel,[0,.188,2.83],[3.29,.145,1.17]);piece(ellipsoid,accent,[0,.67,2.92],[.18,1.49,.99]).rotation.x=.37;
 prop.position.set(0,.181,-3.94);plane.add(prop);piece(ellipsoid,rubber,[0,0,0],[.173,1.93,.064],prop);
 piece(ellipsoid,new BasicMaterial({color:0xdce6e4,transparent:true,opacity:.11,depthWrite:false}),[0,0,.004],[1.96,1.96,.018],prop);
 return {plane,prop};
}
function createFlight({host,scene,camera,canvas,modal,keys,player,headingState=player,reset,markDirty,toggleArea=()=>{},blocked=()=>false,legacyF=()=>false,art,area}){
 const {doc=host.document,bounds,launch,minimum,maximum,turnRange=76,cruise=18,power=14,label}=area;
 const start={x:launch[0],z:launch[1],y:launch[2],yaw:launch[3],pitch:0,bank:0,speed:cruise+power*.36,throttle:.45,turn:0,auto:false,clock:0};
 const state={active:false,...start},button=doc.querySelector('#flight'),hud=doc.querySelector('#flight-hud'),gauges=doc.querySelector('#flight-gauges'),cue=doc.querySelector('#flight-edge');
 const {plane,prop}=makeAircraft(art);scene.add(plane);
 let hold=0,pulse=0,pulseUntil=0,pointer=null;
 const up=code=>code==='KeyW'||code==='ArrowUp',down=code=>code==='KeyS'||code==='ArrowDown';
 const throttle=new Map([['Equal',1],['NumpadAdd',1],['Minus',-1],['NumpadSubtract',-1]]);
 const pulseFor=(dir,duration)=>{pulse=dir;pulseUntil=state.clock+duration;};
 function clear(){hold=pulse=pulseUntil=0;pointer=null;}
 function toggle(){
  if(modal.open||!state.active&&blocked())return false;
  if(doc.pointerLockElement)doc.exitPointerLock();reset();keys.clear();clear();state.active=!state.active;
  if(state.active)Object.assign(state,start);
  plane.visible=state.active;hud.hidden=!state.active;button.setAttribute('aria-pressed',String(state.active));button.textContent=state.active?'G · חזרה להליכה':`G · טיסה מעל ${label}`;
  toggleArea(state.active);camera.fov=state.active?65:59;camera.updateProjectionMatrix();markDirty();updateHud();canvas.focus({preventScroll:true});return true;
 }
 function updateHud(){
  if(!state.active)return;
  const heading=((Math.round(-state.yaw*180/Math.PI)%360)+360)%360;
  gauges.textContent=`${Math.round(state.speed*3.6)} קמ״ש · ${Math.round(state.y)} מ׳ · ${String(heading).padStart(3,'0')}° · מנוע ${Math.round(state.throttle*100)}%`;
  cue.textContent=state.auto?'קצה אזור המפה: סיוע בפנייה חזרה':state.y<minimum+3?'גובה מזערי מעל הגגות':state.y>maximum-2?'גובה מרבי באזור':'טיסה חופשית · ללא המראה ונחיתה';
 }
 function move(dt,held){
  const has=(a,b)=>Number(held.has(a)||held.has(b)),turn=has('KeyD','ArrowRight')-has('KeyA','ArrowLeft');
  const climb=(has('KeyW','ArrowUp')-has('KeyS','ArrowDown'))||hold||(state.clock<pulseUntil?pulse:0);
  const powerKey=has('Equal','NumpadAdd')-has('Minus','NumpadSubtract');
  state.throttle=clamp(state.throttle+powerKey*dt*.44,0,1);
  state.speed+=(cruise+state.throttle*power-state.speed)*(1-Math.exp(-dt*.85));
  const [x0,x1,z0,z1]=bounds,dx=-Math.sin(state.yaw),dz=-Math.cos(state.yaw),ax=state.x+dx*turnRange,az=state.z+dz*turnRange;
  const edge=ax<x0+28||ax>x1-28||az<z0+30||az>z1-32;
  const inward=Math.atan2(state.x-(x0+x1)/2,state.z-(z0+z1)/2),delta=((inward-state.yaw+9*Math.PI)%(2*Math.PI))-Math.PI;
  const wanted=edge?clamp(-delta*2.4,-1,1):turn;
  state.auto=edge;state.turn+=(wanted-state.turn)*(1-Math.exp(-dt*3.4));
  state.bank+=(-state.turn*.42-state.bank)*(1-Math.exp(-dt*3.7));
  state.yaw=(state.yaw-state.turn*dt*(edge?.84:.47)+9*Math.PI)%(2*Math.PI)-Math.PI;
  state.pitch+=(climb*.40-state.pitch)*(1-Math.exp(-dt*4.5));
  state.y=clamp(state.y+Math.sin(state.pitch)*state.speed*dt,minimum,maximum);
  state.x=clamp(state.x-Math.sin(state.yaw)*state.speed*dt,x0+13,x1-13);
  state.z=clamp(state.z-Math.cos(state.yaw)*state.speed*dt,z0+13,z1-13);
  state.clock+=dt;markDirty();
 }
 function advance(elapsed,held=keys){
  const dt=clamp(elapsed,0,.24),steps=Math.max(1,Math.ceil(dt/.030));for(let i=0;i<steps;i++)move(dt/steps,held);
 }
 function render(){
  plane.position.set(state.x,state.y,state.z);plane.rotation.set(state.pitch,state.yaw,state.bank,'YXZ');prop.rotation.z=state.clock*(25+state.throttle*38);
  camera.position.set(state.x+Math.sin(state.yaw)*13.8,state.y+4.4,state.z+Math.cos(state.yaw)*13.8);
  camera.lookAt(state.x-Math.sin(state.yaw)*17,state.y-6.6+state.pitch*21,state.z-Math.cos(state.yaw)*17);camera.rotateZ(state.bank*.25);updateHud();
 }
 button.addEventListener('click',toggle);
 host.addEventListener('keydown',e=>{
  if(modal.open||e.ctrlKey||e.metaKey||e.altKey)return;
  if(!e.repeat&&!e.defaultPrevented&&(e.code==='KeyG'||e.code==='KeyF'&&(state.active||legacyF()))){if(toggle())e.preventDefault();return;}
  if(!state.active)return;
  const dir=up(e.code)?1:down(e.code)?-1:0;if(dir&&!e.repeat)pulseFor(dir,.32);
  if(throttle.has(e.code)){e.preventDefault();keys.add(e.code);if(!e.repeat)state.throttle=clamp(state.throttle+throttle.get(e.code)*.035,0,1);}
 });
 host.addEventListener('blur',clear);doc.addEventListener('visibilitychange',()=>{if(doc.hidden)clear();});
 for(const b of hud.querySelectorAll('[data-alt]')){
  const direction=b.dataset.alt==='up'?1:-1;
  b.addEventListener('pointerdown',e=>{if(e.button!==0||pointer!==null||!state.active)return;e.preventDefault();canvas.focus({preventScroll:true});b.setPointerCapture(e.pointerId);pointer=e.pointerId;hold=direction;pulseFor(direction,.58);});
  for(const type of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(type,e=>{if(e.pointerId!==pointer)return;pointer=null;hold=0;if(type==='pointercancel')pulse=0;});
  b.addEventListener('click',e=>{if(e.detail===0&&state.active){pulseFor(direction,.58);canvas.focus({preventScroll:true});}});
 }
 function inspect(){return {...state,ground:{x:player.x,z:player.z,yaw:headingState.yaw,pitch:headingState.pitch}};}
 return {state,plane,toggle,advance,clear,render,inspect,qaAdvance(codes,seconds){const held=new Set(codes);for(let t=0;t<seconds;t+=.014)move(.014,held);return inspect();}};
}
/** One call per area. Every area receives the complete fleet, using its own ground and flight adapters. */
function mountArea({catalogArt,ground,flight,...local}){
 const {groundClear,road,level,anchor,heading,spawns=placeGroundFleet({anchor,heading,groundClear,road,level})}=ground;
 let air;
 const fleet=createGroundFleet({...local,...ground,spawns,catalogArt,disabled:()=>air?.state.active});
 air=createFlight({...local,...flight,art:catalogArt,reset:local.resetWalk,blocked:()=>fleet.active,legacyF:()=>Boolean(flight.legacyF)&&!fleet.active&&!fleet.near,toggleArea(active){flight.toggleArea?.(active);fleet.ui();}});
 return Object.freeze({ground:fleet,flight:air,catalog});
}
global.StreetTransport=Object.freeze({catalog,mountArea,canvasArt,generatedTorus});
})(window);
'''
inputs['dizengoff-transport-adapter.js']=r'''const Transport=window.StreetTransport;
const dizArt={Group:Oe,Mesh:ve,SphereGeometry:vs,BoxGeometry:mi,Geometry:be,Attribute:Ve,FloatArray:Float32Array,StandardMaterial:ei,BasicMaterial:ps,Vector3:N,PlaneGeometry:wn,TorusGeometry:Ms,boxGeometry:Y_,cylinderGeometry:de,reflector:eh,material:bt,makeCanvas:Ls,canvasTexture:Ds};
const dizUI=Object.fromEntries(Object.entries({button:'ride-button',hint:'ride-prompt',speedText:'ride-speed',brakeButton:'ride-brake',viewButton:'saddle-view',reverseButton:'ride-reverse'}).map(([k,id])=>[k,document.getElementById(id)]));
const dizHeading={get yaw(){return pn;},set yaw(x){pn=x;},get pitch(){return Hi;},set pitch(x){Hi=x;}};
const dizTransport=Transport.mountArea({host:window,scene:gn,camera:si,canvas:Ee,player:Jt,headingState:dizHeading,notice:Rx,keys:Ze,modal:Vi,markDirty:()=>lh=true,resetWalk,debug:hh,touch:Is,catalogArt:dizArt,releaseTouch(){sn.id=null;sn.x=sn.y=0;mf.style.transform='';},
 ground:{spawns:{bicycle:[12.38,17.78,.155],motorcycle:[11.29,21.05,.155],car:[8.86,24.8,.155]},groundY:(x,z)=>Yn(x,z)?.145:.004,road:(x,z)=>mn(x,z,ee.road),groundClear:(x,z)=>oh(x,z)&&!ah(x,z)&&!SCActivity.collide(x,z),cameraBlocked:Ln,uiNodes:dizUI},
 flight:{area:{bounds:[-102,115,-87,246],launch:[-32,64,95,-.56],minimum:89,maximum:142,cruise:14,power:11,turnRange:53,label:'דיזנגוף'},toggleArea(active){document.body.classList.toggle('flying',active);gn.fog.density=active?.0034:.005;}}
});
const SCBike=dizTransport.ground;
var dizFlight=dizTransport.flight;
if(hh)window.streetFlightQA={inspect:dizFlight.inspect,advance:dizFlight.qaAdvance};
'''
inputs['delft-transport-adapter.js']=r'''const Transport=parent.StreetTransport,roadGrid=Uint8Array.from(atob('__ROAD_MASK__'),c=>c.charCodeAt(0));
const delftRoad=(x,z)=>{const i=Math.round((x-Bi)/Qo),j=Math.round((z-zi)/Qo);if(i<1||i>=Ko-1||j<1||j>=vd-1)return false;const p=j*Ko+i;return Boolean(roadGrid[p>>3]&(1<<(p&7)));};
const delftHeight=(x,z)=>hn(x,z)?.h??0;
const delftGrade=(x,z,a,b)=>Math.abs(delftHeight(a,b)-delftHeight(x,z))<.54;
const delftArt={Group:Pn,Mesh:xt,SphereGeometry:Pi,BoxGeometry:Kn,Geometry:Xt,Attribute:Gt,FloatArray:window.Float32Array,StandardMaterial:Jt,BasicMaterial:ls,Vector3:N,PlaneGeometry:Ii,TorusGeometry:Transport.generatedTorus(Xt,Gt,window.Float32Array),boxGeometry:new Kn(1,1,1),cylinderGeometry:new cs(.5,.5,1,9),reflector:new Jt({color:0xe5c0c9}),...Transport.canvasArt(document,Jt,Yt)};
const delftUI=Object.fromEntries(Object.entries({button:'ride-button',hint:'ride-prompt',speedText:'ride-speed',brakeButton:'ride-brake',viewButton:'saddle-view',reverseButton:'ride-reverse'}).map(([k,id])=>[k,document.getElementById(id)]));
let savedDelftMode='';
const replacementWater=qt?new xt(qt.geometry,new Jt({color:5399388,roughness:.92,side:Bt})):null;
if(replacementWater){replacementWater.position.copy(qt.position);replacementWater.rotation.copy(qt.rotation);replacementWater.visible=false;jt.add(replacementWater);}
const delftTransport=Transport.mountArea({host:window,scene:jt,camera:wn,canvas:mn,player:Le,headingState:Le,notice:TdelftNotice,keys:ti,modal:_i,markDirty:()=>kn=true,resetWalk:As,debug:kc,catalogArt:delftArt,
 ground:{anchor:Fr[0],heading:Cd(Fr[0],wx[0]),groundY:delftHeight,road:delftRoad,groundClear:Hc,level:delftGrade,cameraBlocked:(x,z)=>!Hc(x,z),uiNodes:delftUI},
 flight:{legacyF:true,area:{bounds:[Bi,Lr,zi,Dr],launch:[-40,123,71,-.50],minimum:51,maximum:155,label:'דלפט'},toggleArea(active){
  if(replacementWater){qt.visible=!active;replacementWater.visible=active;}
  if(active){savedDelftMode=Zo.textContent;Zo.textContent='טיסה מעל דלפט';}else Zo.textContent=savedDelftMode;
  jt.fog.density=active?.0035:.0026;document.body.classList.toggle('flying',active);
 }}
});
const delftGround=delftTransport.ground,delftFlight=delftTransport.flight;
const re=delftFlight.state;
function drawDelftRide(){const p=delftGround.view();wn.position.set(Le.x+p.dx,Le.y+p.y,Le.z+p.dz);wn.rotation.set(p.pitch??Le.pitch,p.yaw??Le.yaw,p.roll,'YXZ');const fov=delftGround.active?(p.fov??59):59;if(Math.abs(wn.fov-fov)>.02){wn.fov=fov;wn.updateProjectionMatrix();}}
function showVehicleMarkers(){
 if(re.active)return;
 const colors={bicycle:'#70d7bb',motorcycle:'#f9ad7e',car:'#ffdf89'};
 for(const {kind,x,z} of delftGround.markers()){cn.beginPath();cn.arc(el(x),tl(z),3.2,0,Math.PI*2);cn.fillStyle=colors[kind];cn.fill();cn.lineWidth=1;cn.strokeStyle='#182a29';cn.stroke();}
}
if(kc)window.streetFlightQA={inspect:delftFlight.inspect,advance:delftFlight.qaAdvance};
'''
inputs['delft-road-mask.b64']=(
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAYAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAcAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAMAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwAMAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4AMAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAwwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAACAcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAfgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AACAfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADwPwAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADwPwAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4HwAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4BwAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACEDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgDwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAj+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAz/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAb/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIc/'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgIcPAQAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwIPhAQAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4AP4AQAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8AH/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+MH/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/OF/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/uB/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//APAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAACA//ADAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAADAf3A4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAADgfxgeAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw'
    'P8AfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4P/AfAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8P/wPAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+H/wPAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/H/4DAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAID/H/4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMD/Dx4EAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOD/D4cDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPD/B/ADAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAPD/B/wDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAPj/h/8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAPj/g/8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'APz/w/8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPz/wf8A'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP7/wf8AAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP//4H8AAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP//4H8AAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgP9/8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwP9/8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwP8/8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4P8/+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAA8P8f+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAA8P8P/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAA+P8H/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA/P8H/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v8D'
    '/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v8B/gcAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//8A/wMAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA//8A/wMAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA73+A/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg5z+A/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg8x+A/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8Q/A/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4+QfA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAD8+APgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAB++AHgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAA//ADgPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAf'
    'fADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMAPPgDwPwAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMAHHwD4HwAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOCDDwD4HwAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODBBwD8DwAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDgAwD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHDwAQD8BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADD4AAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABg+AAD+AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAgfAAD/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAIAPAAD/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAMAHAID/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'EOAfAID/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACPAPAMD/'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADPwHAMD/AAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADv4DAMB/AAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB/8AAOB/AAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAB38AAOA/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgAz8AAPA/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADwgQ8AAPA/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4gAcAAPgfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAB8wAMAAPgfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAA+wQAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAACPAQAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AIDHAAAAAPwHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODzAAAA'
    'AP4HAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPB5AAAAAP4DAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh8AAAAAP8DAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx+AAAAAP8DAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJ4/AAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgM8/AAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwOMfAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4PkPAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAA8PwHAAAAwH8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAPP4BAAAA4H8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAHv8AAAAA4D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAz38AAAAA8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA5x8A'
    'AAAA8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg8Q8AAAAA+B8A'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw+AcAAAAA+B8AAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB4/gMAAAAA/A8AAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+/wAAAAAA/A8AAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACPfwAAAAAA/AcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIDnPwAAAAAA/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDzHwAAAAAA/gMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAPD4BwAAAAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAHj8AwAAAAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAADz/AQAAAACA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAJ9/AAAAAACA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgMc/'
    'AAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwOMfAAAAAADA'
    '/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4PkPAAAAAADgfwAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+PwDAAAAAADgfwAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPP4BAAAAAADgPwAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAnv8AAAAAAADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAzz8AAAAAAADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA4x8AAAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA8Q8AAAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAADg/AcAAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAABw/gEAAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAY/wAAAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADM'
    'fwAAAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADmPwAAAAAA'
    'AAD+AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADxDwAAAAAAAAD/AwAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAID4BwAAAAAAAAD/AQAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAED+AwAAAAAAAIA/AAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACD/AAAAAAAAAIAPAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIB/AAAAAAAAAMABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMAfAAAAAAAAAEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPAPAAAAAAAAAABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAPgHAAAAAAAAAAB4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAPwBAAAAAAAAAAA+AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAP8AAAAAAAAAAIA/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'gD8AAAAAAAAAAPAfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwB8AAAAA'
    'AAAAAPgfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4A8AAAAAAAAAAPgP'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+AMAAAAAAAAAAPwPAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/AEAAAAAAAAAAPwPAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfgAAAAAAAAAAAP4HAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPwAAAAAAAAAAAP4HAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAHwAAAAAAAAAAAP8DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADABwAAAAAAAAAAAP8DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAADgAwAAAAAAAAAAAP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAADwAAAAAAAAAAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAB4AAAAAAAAAAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAA8AAAAAAAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeAAAA'
    'AAAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHAAAAAAAAAAAA'
    '4H8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIADAAAAAAAAAAAA4H8AAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMABAAAAAAAAAAAA8D8AAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGAAAAAAAAAAAAAA8D8AAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAAAAAAAAAAAAAA8B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABgAAAAAAAAAAAAA+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwAAAAAAAAAAAAA+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAAAAAAAAAAAAA/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAA/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAgAAAAAAAAAAAAAAA/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAQAAAAAAAAAAAAAAA/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/wEA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/wEAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/wEAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8'
    'DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8DwAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+AwAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+AQAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACPAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAIDxAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAEAAAAAAAAAAAAAAAD+AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAAID/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'ADAAAAAAQAAAAAAAAAAAAAAAAMD/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4AAAAA'
    'IAAAAAAAAAAAAAAAAMD/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4B8AAAAAEAAAAAAA'
    'AAAAAAAAAOA/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/B8AAAAAGAAAAAAAAAAAAAAA'
    'AOAHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/w8AAAAADAAAAAAAAAAAAAAAAPAgAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw/w8AAAAAAAAAAAAAAAAAAAAAABA8AAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+/wcAAAAAAAAAAAAAAAAAAAAAAIAfAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOD//wMAAAAAAAAAAAAAAAAAAAAAAOAfAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOD//wMAAAAAAAAAAAAAAAAAAAAAAPgfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAPD//wEAAAAAAAAAAAAAAAAAAAAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAPD//wEAAAAAAAAAAAAAAAAAAAAAAPwHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAPj//wAAAAAAAAAAAAAAAAAAAAAAAP4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'APz//wAAAAADAAAAAAAAAAAAAAAAAD4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPz/fwAA'
    'APABAAAAAAAAAAAAAAAAAAcDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP7/PwAACP4AAAAA'
    'AAAAAAAAAAAAAMADAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP//PwCAx38PAAAAAAAAAAAA'
    'AAAAAPgBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgP//HwDw/78PAAAAAAAAAAAAAAAAAP8B'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgP//D8D+/58HAAAAAAAAAAAAAAAAgP8BAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwP//D/j//88HAAAAAAAAAAAAAAAAwP8AAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwP//h////8cDAAAAAAAAAAAAAAAAwH8AAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA4///9////+MDAAAAAAAAAAAAAAAA4B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAADw8f///////+EBAAAAAAAAAAAAAAAA4HMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAD/8f////////ABAAAAAAAAAAAAAAAAcD4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAOD/+P//////H/AAAAAAAAAAAAAAAAAAwD8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AP5//P//////QfgAAAAAAAAAAAAAAAAA+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwP9//P//'
    '//8fIHgAAAAAAAAAAAAAAAAA+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/P8//v////8BMHwA'
    'AAAAAAAAAAAAAAAA/B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA/////////x8AGDwAAAAAAAAA'
    'AAAAAAAA/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADHD4/////////wEAHD4AAAAAAAAAAAAAAAAA'
    '/A8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACABz7/////////HwAADh4AAAAAAAAAAAAAAAAA/gcAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw5///////////AQAADx8AAAAAAAAAAAAAAAAA/gcAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+//////////8fAACABw8AAAAAAAAAAAAAAAAA/wMAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAMD///////////8DAADAhw8AAAAAAAAAAAAAAAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAPj//////////z8AAADAgwcAAAAAAAAAAAAAAACA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAP///////////wMAAADgwwcAAAAAAAAAAAAAAACA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA8P//////////PwAAAADgwQMAAAAAAAAAAAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/P//'
    '////////BwAAAADw4QMAAAAAAAAAAAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v////////9/'
    'AAAAAADw4AEAAAAAAAAAAAAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v////////8/AAAAAAD4'
    '8AEAAAAAAAAAAAAAAADgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA//////////8/AAAAAAB48AAAAAAA'
    'AAAAAAAAAADgfwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg//////////8fAAAAAAB8+AAAAAAAAAAAAAAA'
    'AADwPwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg//////////8PAAAAAAA8eAAAAAAAAAAAAAAAAADwPwAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8//////////8PAAAAAAA+fAAAAAAAAAAAAAAAAAD4HwAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMD///////////8HAAAAAAAefAAAAAAAAAAAAAAAAAD4HwAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAPj///////////8DAAAAAAAfPAAAAAAAAAAAAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAP////////////8DAAAAAAAPPgAAAAAAAAAAAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAA4P////////////8BAAAAAIAPHgAAAAAAAAAAAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA4P////////////8AAAAAAIAHHwAAAAAAAAAAAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8P//'
    '//////////8AAAAAAMAHDwAAAAAAAAAAAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8P//////////'
    '/x8AAAAAAMCDDwAAAAAAAAAAAAAAAAD/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+P//////P/7//wEAAAAA'
    'AOCDBwAAAAAAAAAAAAAAAAD/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/P//////h///PwAAAAAAAODBBwAA'
    'AAAAAAAAAAAAAID/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/P//////wf//AwAAAAAAAPDBAwAAAAAAAAAA'
    'AAAAAID/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v////9/4P8/AAAAAAAAAPDgAwAAAAAAAAAAAAAAAMD/'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/v////8f4P8DAAAAAAAAAPjgAwAAAAAAAAAAAAAAAMD/AAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//////8H4D8AAAAAAAAAAPjwAwAAAAAAAAAAAAAAAMB/AAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//////8B8AcAAAAAAAAAAHjwAwAAAAAAAAAAAAAAAOAPAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAACA/////z8AeAAAAAAAAAAAAHz4AwAAAAAAAAAAAAAAAOADAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAADA/////wcAAAAAAAAAAAAAADz4AwAAAAAAAAAAAAAAAHAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAADA////fwAAAAAAAAAAAAAAAD78BwAAAAAAAAAAAAAAAAA+AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg'
    '////DwAAAAAAAAAAAAAAAB78BwAAAAAAAAAAAAAAAMAfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg////AQAA'
    'AAAAAAAAAAAAAB/+BwAAAAAAAAAAAAAAAPAfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw//8/ACAAAAAAAAAA'
    'AAAAAA/+BwAAAAAAAAAAAAAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4//8DAA4AAAAAAAAAAAAAgA//'
    'BwAAAAAAAAAAAAAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD4/38AwAcAAAAAAAAAAAAAgAf/BwAAAAAA'
    'AAAAAAAAAPwHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8/w8A+AEAAAAAAAAAAAAAwIf/BwAAAAAAAAAAAAAA'
    'AP4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD8/wGA/wAAAAAAAAAAAAAAwIP/BwAAAAAAAAAAAAAAAB4EAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+fwDgHwAAAAAAAAAAAAAA4IP/AwAAAAAAAAAAAAAAAAMDAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADiPwDgAQAAAAAAAAAAAAAA4MH/AwAAAAAAAAAAAAAAAOADAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAADgBwAwAAAAAAAAAAAAAAAA8MH/AQAAAAAAAAAAAAAAAPwBAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAABgAAAAAAAAAAAAAAAAAAAA8OD/AQAAAAAAAAAAAAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+OD/AAAAAAAAAAAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAePD/AAAAAAAAAAAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAfPB/AAAAAAAAAAAAAAAAwH8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAPPh/AAAAAAAAAAAAAAAA4D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'Pvg/AAAAAAAAAAAAAAAA4GcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHvw/AAAA'
    'AAAAAAAAAAAA8DkAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAH/wfAAAAAAAAAAAA'
    'AAAAMD8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/4fAAAAAAAAAAAAAAAA4B8A'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAD/4PAAAAAAAAAAAAAAAA+B8AAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAD78PAAAAAAAAAAAAAAAA/A8AAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAB88HAAAAAAAAAAAAAAAA/A8AAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAh88HAAAAAAAAAAAAAAAA/g8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAg+cHAAAAAAAAAAAAAAAA/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAADgw/cDAAAAAAAAAAAAAAAA/gcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAADgwfMDAAAAAAAAAAAAAAAA/wcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAADw4fsBAAAAAAAAAAAAAAAA/wcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AADw4PkBAAAAAAAAAAAAAACA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD48PkA'
    'AAAAAAAAAAAAAACA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB48P0AAAAAAAAA'
    'AAAAAADA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB8+PwAAAAAAAAAAAAAAADA'
    '/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8+H4AAAAAAAAAAAAAAADg/wMAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+eH4AAAAAAAAAAAAAAADg/wEAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAefD8AAAAAAAAAAAAAAADw/wEAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfPD8AAAAAAAAAAAAAAADw/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPvh8AAAAAAAAAAAAAAADw/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAIAPnh8AAAAAAAAAAAAAAAD4/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAIAH3w8AAAAAAAAAAAAAAAD4/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAMAHzw8AAAAAAAAAAAAAAAD8/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAMCD7wcAAAAAAAAAAAAAAAD8/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAOCD'
    '5wcAAAAAAAAAAAAAAAD+/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODB9wMAAAAA'
    'AAAAAAAAAAD+/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDB8wMAAAAAAAAAAAAA'
    'AAD//wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDh+wEAAAAAAAAAAAAAAAD/fwAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDg+QEAAAAAAAAAAAAAAID/fwAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPjw/QAAAAAAAAAAAAAAAID/fwAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHjw/AAAAAAAAAAAAAAAAMD/fwAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHz4fgAAAAAAAAAAAAAAAMD/fwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx4fgAAAAAAAAAAAAAAAMD/PwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAD58PgAAAAAAAAAAAAAAAOD/PwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAB48PwAAAAAAAAAAAAAAAOD/PwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAB8+HwAAAAAAAAAAAAAAAPD/PwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AA+eHwAAAAAAAAAAAAAAAPDfHwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgA+fDwAA'
    'AAAAAAAAAAAAAPjfHwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAffDwAAAAAAAAAA'
    'AAAAAPjPHwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwIfPDwAAAAAAAAAAAAAAAPzP'
    'DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAwIPvBwAAAAAAAAAAAAAAAPzHDwAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4IPnBwAAAAAAAAAAAAAAAP7HDwAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA4MH3AwAAAAAAAAAAAAAAAP7DBwAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8MHzAwAAAAAAAAAAAAAAAP/jBwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8OD7AQAAAAAAAAAAAAAAAP/hAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAA+OD5AQAAAAAAAAAAAAAAgP/hAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAePD9AAAAAAAAAAAAAAAAgP/wAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAfPD8AAAAAAAAAAAAAAAAwP/wAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAPPgeAAAAAAAAAAAAAAAAwP/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPngC'
    'AAAAAAAAAAAAAAAA4H/4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPnwAAAAAAAAA'
    'AAAAAAAA4H94AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHjwAAAAAAAAAAAAAAAAA'
    '8D98AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHz4AAAAAAAAAAAAAAAAA8D98AAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx4AAAAAAAAAAAAAAAAA+B8+AAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACADx8AAAAAAAAAAAAAAAAA+B8+AAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACABw8AAAAAAAAAAAAAAAAA/A8eAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAhw8AAAAAAAAAAAAAAAAA/A8fAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAgwcAAAAAAAAAAAAAAAAA/AcPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAADgwwcAAAAAAAAAAAAAAAAA/ocPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAADgwQMAAAAAAAAAAAAAAAAA/oMHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAADw4QMAAAAAAAAAAAAAAAAA/8MHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw'
    '4AEAAAAAAAAAAAAAAAAA/8EDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD48AEAAAAA'
    'AAAAAAAAAACA/+EDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB48AAAAAAAAAAAAAAA'
    'AACA/+ABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB8+AAAAAAAAAAAAAAAAADA//AB'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8fAAAAAAAAAAAAAAAAADAf/AAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+fAAAAAAAAAAAAAAAAADgf/gAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAePgAAAAAAAAAAAAAAAADgP/gAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfPwAAAAAAAAAAAAAAAADwP3gAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPHwAAAAAAAAAAAAAAAADwH3wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAICPDwAAAAAAAAAAAAAAAAD4HzwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAICHDwAAAAAAAAAAAAAAAAD4Dz4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAMDHBwAAAAAAAAAAAAAAAAD8Dx4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AMDjAwAAAAAAAAAAAAAAAAD8Bx8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODzAwAA'
    'AAAAAAAAAAAAAAD+Bw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODxAQAAAAAAAAAA'
    'AAAAAAD+gw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPD4AAAAAAAAAAAAAAAAAAD/'
    'gwcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPh8AAAAAAAAAAAAAAAAAAD/wQcAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHx8AAAAAAAAAAAAAAAAAID/wQMAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw+AAAAAAAAAAAAAAAAAID/4QMAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB4fAAAAAAAAAAAAAAAAAMD/4AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAJ8PAAAAAAAAAAAAAAAAAMD/8AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAgI8HAAAAAAAAAAAAAAAAAOB/8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAwMcHAAAAAAAAAAAAAAAAAOB/+AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAwOMDAAAAAAAAAAAAAAAAAPA/eAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA4PMBAAAAAAAAAAAAAAAAAPA/fAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8PkA'
    'AAAAAAAAAAAAAAAAAPgfPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+HwAAAAAAAAA'
    'AAAAAAAAAPgfPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfDwAAAAAAAAAAAAAAAAA'
    'APwPHgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPh4AAAAAAAAAAAAAAAAAAPwPHgAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHx8AAAAAAAAAAAAAAAAAAP4HHwAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAnw8AAAAAAAAAAAAAAAAAAP4HDwAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAzwcAAAAAAAAAAAAAAAAAAP6DDwAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADA5wMAAAAAAAAAAAAAAAAAAP+DBwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg8wEAAAAAAAAAAAAAAAAAAP/BBwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAADw+QAAAAAAAAAAAAAAAAAAgP/BAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAD4fAAAAAAAAAAAAAAAAAAAgP/gAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAB8PgAAAAAAAAAAAAAAAAAAwP/gAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA+'
    'HwAAAAAAAAAAAAAAAAAAwH/wAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAfDwAAAAAA'
    'AAAAAAAAAAAA4H/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICPBwAAAAAAAAAAAAAA'
    'AAAA4D/4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDHAwAAAAAAAAAAAAAAAAAA8D94'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODjAQAAAAAAAAAAAAAAAAAA8B98AAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDxAAAAAAAAAAAAAAAAAAAA+B88AAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh4AAAAAAAAAAAAAAAAAAAA+A8+AAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8AAAAAAAAAAAAAAAAAAAA/A8eAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB4eAAAAAAAAAAAAAAAAAAAA/AcfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAA8PAAAAAAAAAAAAAAAAAAAA/gcPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAgIcHAAAAAAAAAAAAAAAAAAAA/oMPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAwMMDAAAAAAAAAAAAAAAAAAAA/4MHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    '4OEBAAAAAAAAAAAAAAAAAAAA/8EHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8PAAAAAA'
    'AAAAAAAAAAAAAACA/8EDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeHgAAAAAAAAAAAAA'
    'AAAAAACA/+ADAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwAAAAAAAAAAAAAAAAAAADA'
    '/+ABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh4AAAAAAAAAAAAAAAAAAADA//ABAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8AAAAAAAAAAAAAAAAAAADgf/AAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAhwcAAAAAAAAAAAAAAAAAAADgf/gAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAwwMAAAAAAAAAAAAAAAAAAADwP3gAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg4QEAAAAAAAAAAAAAAAAAAADwP3wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAADw8AAAAAAAAAAAAAAAAAAAAAD4HzwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAB4eAAAAAAAAAAAAAAAAAAAAAD4Hz4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAA8PAAAAAAAAAAAAAAAAAAAAAD8Dx4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAeHgAAAAAAAAAAAAAAAAAAAAD8Dx8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwAA'
    'AAAAAAAAAAAAAAAAAAD+Bw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICH9wEAAAAAAAAA'
    'AAAAAAAAAAD+Bw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDD+wAAAAAAAAAAAAAAAAAA'
    'AAD/gwcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODh/QAAAAAAAAAAAAAAAAAAAAD/gwcA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwfgAAAAAAAAAAAAAAAAAAAAD/wQMAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh4PwAAAAAAAAAAAAAAAAAAAID/wQMAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADy8HwAAAAAAAAAAAAAAAAAAAID/4AEAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB7eDwAAAAAAAAAAAAAAAAAAAMD/4AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/vBwAAAAAAAAAAAAAAAAAAAMB/8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAgIf3AwAAAAAAAAAAAAAAAAAAAOB/8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAwMP7AQAAAAAAAAAAAAAAAAAAAOA/eAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA4OH9AAAAAAAAAAAAAAAAAAAAAPA/fAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8PB+'
    'AAAAAAAAAAAAAAAAAAAAAPAfPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeHg/AAAAAAAA'
    'AAAAAAAAAAAAAPgfPgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPLwfAAAAAAAAAAAAAAAA'
    'AAAAAPgPHgAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHt4PAAAAAAAAAAAAAAAAAAAAAPwP'
    'HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD+8HAAAAAAAAAAAAAAAAAAAAAPwHDwAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAh/cDAAAAAAAAAAAAAAAAAAAAAP6HDwAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAw/sBAAAAAAAAAAAAAAAAAAAAAP6DBwAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg4f0AAAAAAAAAAAAAAAAAAAAAAP/DBwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8H4AAAAAAAAAAAAAAAAAAAAAAP/BAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAB4eD8AAAAAAAAAAAAAAAAAAAAAgP/hAwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAA8vB8AAAAAAAAAAAAAAAAAAAAAgP/gAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAe3g8AAAAAAAAAAAAAAAAAAAAAwP/wAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAP'
    '7wcAAAAAAAAAAAAAAAAAAAAAwH/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICH5wMAAAAA'
    'AAAAAAAAAAAAAAAA4H/4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDD8wEAAAAAAAAAAAAA'
    'AAAAAAAA4D94AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODh+QAAAAAAAAAAAAAAAAAAAAAA'
    '8D98AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwfAAAAAAAAAAAAAAAAAAAAAAA8B88AAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh4PgAAAAAAAAAAAAAAAAAAAAAA+B8+AAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8HwAAAAAAAAAAAAAAAAAAAAAA+B8eAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB6eDwAAAAAAAAAAAAAAAAAAAAAA/A8fAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA/PBwAAAAAAAAAAAAAAAAAAAAAA/A8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAgIfnAwAAAAAAAAAAAAAAAAAAAAAA/ocPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAwMPzAQAAAAAAAAAAAAAAAAAAAAAA/ocHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAA4OH5AAAAAAAAAAAAAAAAAAAAAAAA/8MHAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    '8PB8AAAAAAAAAAAAAAAAAAAAAAAA/8MDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeHg+AAAA'
    'AAAAAAAAAAAAAAAAAACA/+EDAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwfAAAAAAAAAAAA'
    'AAAAAAAAAACA/+EBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHp4PAAAAAAAAAAAAAAAAAAAA'
    'AADA//ABAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD88DAAAAAAAAAAAAAAAAAAAAAADA//AA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAh+cBAAAAAAAAAAAAAAAAAAAAAADwf/gAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAw/MAAAAAAAAAAAAAAAAAAAAAAAD8f3wAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg4XkAAAAAAAAAAAAAAAAAAAAAAAD/PzwAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8DwAAAAAAAAAAAAAAAAAAAAAAAD/Pz4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAB4eB4AAAAAAAAAAAAAAAAAAAAAAID/Hx4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAA8/A8AAAAAAAAAAAAAAAAAAAAAAID/Hx8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAe/g8AAAAAAAAAAAAAAAAAAAAAAMD/jw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAP/wcAAAAAAAAAAAAAAAAAAAAAAMD/zw8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICH/wMA'
    'AAAAAAAAAAAAAAAAAAAAAOD/xwcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDD/wEAAAAAAAAA'
    'AAAAAAAAAAAAAOD/5wcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODh/wAAAAAAAAAAAAAAAAAA'
    'AAAAAHD/8wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwfwAAAAAAAAAAAAAAAAAAAAAAABD/'
    '+wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHj4PwAAAAAAAAAAAAAAAAAAAAAAAID/+QEAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADz8HwAAAAAAAAAAAAAAAAAAAAAAAID//QAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB7+DwAAAAAAAAAAAAAAAAAAAAAAAMD/fgAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA//BwAAAAAAAAAAAAAAAAAAAAAAAMD/fwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAgIf/AQAAAAAAAAAAAAAAAAAAAAAAAOD/PwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAwMP/AAAAAAAAAAAAAAAAAAAAAAAAAOD/HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAA4OF/AAAAAAAAAAAAAAAAAAAAAAAAAPD/DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA8PAfAAAAAAAAAAAAAAAAAACAAQAAAPD/DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAePgP'
    'AAAAAAAAAAAAAAAAAADgAAAAAPj/BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPPwHAAAAAAAA'
    'AAAAAAAAAAB4AAAAAPj/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHv4BAAAAAAAAAAAAAAAA'
    'AAA/AAAAAPz/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAD/8AAAAAAAAAAAAAAAAAAMA/AAAA'
    'APz/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAh38AAAAAAAAAAAAAAAAAAPAPAAAAAP7/AAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAwx8AAAAAAAAAAAAAAAAAAP4DAAAAAP5/AAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg4Q8AAAAAAAAAAAAAAAAAgP8DAAAAAP8/AAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8AcAAAAAAAAAAAAAAAAA4P8BAAAAAP8/AAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB4+AEAAAAAAAAAAAAAAAAA/P8AAAAAgP8fAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAA8/AAAAAAAAAAAAAAAAAAA/38AAAAAgP8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAefgAAAAAAAAAAAAAAAADA/z8AAAAAwP8PAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAPHwAAAAAAAAAAAAAAAAD4/z8AAAAAwP8HAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICH'
    'DwAAAAAAAAAAAAAAAAD+/x8AAAAA4P8DAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDDBwAAAAAA'
    'AAAAAAAAAMD//w8AAAAA4P8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODhAQAAAAAAAAAAAAAA'
    'APD//wcAAAAA8P8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwAAAAAAAAAAAAAAAAAPz//wcA'
    'AAAA8P8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHj4AAAAAAAAAAAAAAAAgP///wMAAAAA+H8A'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx8AAAAAAAAAAAAAAAA4P///wEAAAAA+D8AAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB48AAAAAAAAAAAAAAAA+P///wAAAAAA/D8AAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8eAAAAAAAAAAAAAAAA/////wAAAAAA/B8AAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAcPAAAAAAAAAAAAAADA////fwAAAAAA/gMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAwIMHAAAAAAAAAAAAAADw////PwAAAAAAfg4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAA4MEDAAAAAAAAAAAAAAD+////HwAAAAAAzwcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAA8OABAAAAAAAAAAAAAID//3/+DwAAAAAA+QMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'ePAAAAAAAAAAAAAAAOD//z/+DwAAAAAA/wMAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPHgAAAAA'
    'AAAAAAAAAPz//x//BwAAAACA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHjwAAAAAAAAAAAAA'
    'AP///4//AwAAAADA/wEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx4AAAAAAAAAAAAAwP//n4//'
    'AQAAAADA/wAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACABw8AAAAAAAAAAAAA+P//j8f/AQAAAADg'
    'fwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAgwcAAAAAAAAAAAAA/v//x8P/AAAAAADgfwAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADgwQMAAAAAAAAAAACA////w+N/AAAAAADwPwAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw4AEAAAAAAAAAAADw///P4+E/AAAAAADwPwAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB48AAAAAAAAAAAAAD8///j4fE/AAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAA8eAAAAAAAAAAAAAD////h8fAfAAAAAAD4HwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAePAAAAAAAAAAAAMD////x8PgPAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAPHgAAAAAAAAAAAMD///P4ePgHAAAAAAD8DwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AIAHDwAAAAAAAAAAAOD///l4fPwDAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMCDBwAA'
    'AAAAAAAAAPD//3h8PP4DAAAAAAD+BwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODBAwAAAAAAAAAA'
    'APD/fzw8Pv4BAAAAAID/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDgAQAAAAAAAAAAAPj/PTwe'
    'Hv8AAAAAAPD/AwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHjwAAAAAAAAAAAAAPh/PB4eD38AAAAA'
    'APj/AQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADx4AAAAAAAAAAAAAPw/Hh4Pj38AAAAAAPj/AQAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB48AAAAAAAAAAAAAP4fHw+Phz8AAAAAAPz/AAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA8eAAAAAAAAAAAAAP4fj4+Hxx8AAAAAAPz/AAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAgAcPAAAAAAAAAAAAAB+Pj4fHww8AAAAAAP5/AAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAwIMHAAAAAAAAAAAAAI+Px8fD4w8AAAAAAP5/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAA4MMDAAAAAAAAAAAAgI/Hx+Pj4QcAAAAAAP8/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAA8OEBAAAAAAAAAAAAwMfD4+Px8QMAAAAAAP8/AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAA+PAAAAAAAAAAAAAAwMPj4fHx+AEAAAAAgPsfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAeHgA'
    'AAAAAAAAAAAA4OPh8fD4+AAAAAAAgPgfAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwAAAAAAAAA'
    'AAAA4OHx8Ph4/AAAAAAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAHh4AAAAAAAAAAAAA8PHw'
    'eHh8fAAAAAAAAPwPAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8AAAAAAAAAAAAA+Ph4eHx8PgAA'
    'AAAAAP4HAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACAhwcAAAAAAAAAAAAA+Hh8PDw+HgAAAAAAAP4H'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADAwwMAAAAAAAAAAAAAfHw8Pj4+HwAAAAAAAP8DAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADg4QEAAAAAAAAAAAAAfDw+Hh8fDwAAAAAAAP8DAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAADw8AAAAAAAAAAAAAAAPj4eHx+fBwAAAAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAB4eAAAAAAAAAAAAAAAHh4fj4/fAwAAAAAAgP8BAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAAAAAAAAA8PAAAAAAAAAAAAAAAHw+Pj8//AQAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAAAAAAAAAeHgAAAAAAAAAAAACAD4+Px8f/AQAAAAAAwP8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
    'AAAAAAAPDwAAAAAAAAAAAACAj4fHx+f/AAAAAAAA4H8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAICH'
    'BwAAAAAAAAAAAADAh8fH5+d/AAAAAAAA4H8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAMDDAwAAAAAA'
    'AAAAAADAx8Pj4/s/DAAAAAAA8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAODhAQAAAAAAAAAAAADg'
    '4+Pj8///HwAAAAAA8D8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAPDwAAAAAAAAAAAAAADw4/Hx8f//'
    'HwAAAAAA+B8AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'
)

def change(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def D(a,b):
 global d
 d=change(d,a,b)
def S(a,b):
 global s
 s=change(s,a,b)
hud='''<div id="flight-hud" hidden><b id="flight-gauges" dir="rtl"></b><span id="flight-edge"></span><small dir="rtl"><bdi>↑/↓</bdi> או <bdi>W/S</bdi> גובה · <bdi>A/D</bdi> פנייה · <bdi>+/−</bdi> מנוע</small><div id="flight-altitude" aria-label="שליטה בגובה" role="group"><button type="button" data-alt="up" aria-label="עלייה">↑ עלייה</button><button type="button" data-alt="down" aria-label="ירידה">↓ ירידה</button></div></div>'''
ridehud='''<section id="delft-ground-hud" dir="rtl"><button type="button" id="ride-button" aria-pressed="false" hidden></button><button type="button" id="ride-brake" hidden>עצירה</button><button type="button" id="saddle-view" hidden>מבט מאחור</button><button type="button" id="ride-reverse" hidden>החלפת כיוון</button><div id="ride-prompt" hidden><span></span><b id="ride-speed" hidden></b></div></section>'''
D('F · טיסה מעל דלפט','G · טיסה מעל דלפט')
D('לחצו <bdi>F</bdi> כדי לעבור למטוס','לחצו <bdi>G</bdi> כדי לעבור למטוס')
D('<bdi>F</bdi> מחזיר לנקודת ההליכה ששמרתם.', '<bdi>G</bdi> מחזיר לנקודת ההליכה ששמרתם.')
D('<p class="controls">','<p>ליד התחנה מחכים אופניים, אופנוע ומכונית. סמנים ירוקים, כתומים וצהובים במפה מראים איפה הם. התקרבו ולחצו <bdi>F</bdi>; <bdi>W</bdi> מאיץ, <bdi>A/D</bdi> להיגוי, <bdi>S</bdi> או רווח לבלימה. עצרו ולחצו <bdi>F</bdi> כדי לרדת.</p><p class="controls">')
D('<aside aria-label=',ridehud+'<aside aria-label=')
D('</style>','''#delft-ground-hud{position:absolute;bottom:60px;left:12px;right:188px;z-index:4;display:flex;align-items:center;gap:5px;flex-wrap:wrap;justify-content:center}#delft-ground-hud button,#ride-prompt{background:#132b31ea;color:#f0f5e9;border:1px solid #789b94;border-radius:8px;padding:6px 9px;font-size:12px}#delft-ground-hud button[aria-pressed="true"]{background:#3b675d}#delft-ground-hud button:focus-visible{outline:2px solid #ffde9f}#ride-speed{margin-inline-start:7px;font-variant-numeric:tabular-nums}body.riding #view,body.riding #flight,body.flying #delft-ground-hud{display:none}@media(max-width:680px){#delft-ground-hud{bottom:64px;right:140px;}}@media(max-height:620px){dialog{max-height:88dvh;overflow:auto}}@media(max-width:450px){#delft-ground-hud{left:9px;right:139px}#delft-ground-hud .chip{min-height:36px}}</style>''')
D('function As(){Le.vx=0;Le.vz=0;ti.clear();bn=null;clearAltitudeControls();}', 'function As(){Le.vx=0;Le.vz=0;ti.clear();bn=null;}')
D('function qc(i,e){re.active||(Le.yaw-=i*.0036,Le.pitch=gi.clamp(Le.pitch-e*.00325,-1.06,1.12),kn=!0)}','function qc(i,e){if(re.active)return;if(delftGround.active)delftGround.glance(i);else Le.yaw-=i*.0036;Le.pitch=gi.clamp(Le.pitch-e*.00325,-1.06,1.12);kn=true;}')
D('function rl(i){if(re.active)return;', 'function rl(i){if(re.active||delftGround.active)return;')
D('"ArrowDown","ArrowLeft","KeyQ","KeyE"]','"ArrowDown","ArrowLeft","KeyQ","KeyE","Space"]')
D('function Ex(){cn.drawImage(Ts,0,0),cn.save();','function Ex(){cn.drawImage(Ts,0,0);showVehicleMarkers();cn.save();')
marker='function Id(i,e,t=!0)';p=d.index(marker);m=re.search(r'\bfunction ([\w$]+)\(i\)\{performance.now\(\)-md<1800',d[p-430:p]);assert m
oldStart=d.index('var $o=document.querySelector("#flight")');oldEnd=d.index('var xd=0;function Od',oldStart);
adapter=inputs['delft-transport-adapter.js'].replace('TdelftNotice',m[1]).replace('__ROAD_MASK__',inputs['delft-road-mask.b64'].strip());d=d[:oldStart]+adapter+'\n'+d[oldEnd:]
D('ti.clear();clearAltitudeControls();requestAnimationFrame(Od);','ti.clear();delftFlight.clear();requestAnimationFrame(Od);')
D('if(!_i.open&&re.active){const dt=Math.min(.24,elapsed),steps=Math.max(1,Math.ceil(dt/.03));for(let k=0;k<steps;k++)Fd(dt/steps,ti);}if(!_i.open&&!re.active)', '''if(!_i.open&&re.active)delftFlight.advance(elapsed);else if(!_i.open&&delftGround.active){
 const side=Number(ti.has('KeyD')||ti.has('ArrowRight'))-Number(ti.has('KeyA')||ti.has('ArrowLeft'));
 const forward=Number(ti.has('KeyW')||ti.has('ArrowUp'))-Number(ti.has('KeyS')||ti.has('ArrowDown'));
 if(delftGround.move(e,side,forward,ti.has('Space')))kn=true;
}if(!_i.open&&!re.active&&!delftGround.active)''')
D('kn&&(re.active?Nx():(wn.position.set(Le.x,Le.y,Le.z),wn.rotation.set(Le.pitch,Le.yaw,0,"YXZ")),', '(!re.active&&delftGround.ui()),kn&&(re.active?delftFlight.render():drawDelftRide(),')
D('if(!e.data.active&&document.pointerLockElement)document.exitPointerLock();','if(!e.data.active&&document.pointerLockElement)document.exitPointerLock();if(e.data.active&&!document.querySelector("dialog").open)document.querySelector("#world").focus({preventScroll:true});')
s=s[:embedded.start(1)]+base64.b64encode(gzip.compress(d.encode(),mtime=0)).decode()+s[embedded.end(1):]
a=s.index('const rideFootprints=new Map();');b=s.index('// Fine procedural wear',a);s=s[:a]+inputs['dizengoff-transport-adapter.js']+'\n'+s[b:]
S('<button id="live-toggle"','<button id="flight" class="chip" type="button" aria-pressed="false">G · טיסה מעל דיזנגוף</button><button id="live-toggle"')
S('<div id="ride-prompt"',hud+'<div id="ride-prompt"')
S('</style>','''#flight-hud{position:absolute;top:56px;left:50%;transform:translateX(-50%);display:grid;justify-items:center;gap:4px;min-width:275px;padding:9px 14px;background:#102529e8;color:#eaf5eb;border:1px solid #abc5be;border-radius:11px;z-index:6;pointer-events:none;font:13px system-ui}#flight-hud[hidden]{display:none}#flight-hud span{font-size:12px}#flight-hud small{font-size:11px;color:#b8d1c8}#flight-altitude{display:flex;gap:6px;pointer-events:auto}#flight-altitude button{padding:5px 11px;min-height:32px;border:1px solid #86a7a1;border-radius:7px;background:#294a4b;color:#f5f9ee;font:650 13px system-ui;touch-action:none}#flight-altitude button:hover{background:#4c7368}#flight-altitude button:focus-visible{outline:2px solid #ffde9f}body.flying .pad,body.flying .touch-hint,body.flying .reticle,body.flying #angle,body.riding #flight{display:none!important}#flight[aria-pressed="true"]{background:#d8e9d4;color:#15322e}@media(max-width:720px){#flight-hud{top:91px}#flight{order:11}}@media(pointer:coarse){#flight-altitude button{min-height:44px}}</style>''')
needle='באופניים ובאופנוע, <bdi>V</bdi> או כפתור המבט מחליפים בין הכידון למצלמה מאחורי הרוכב.'
if needle in s:S(needle,needle+' <bdi>G</bdi> עובר לטיסה מעל האזור וחזרה לאותה נקודת הליכה.')
S('function ff(i,t){SCBike.active?', 'function ff(i,t){if(dizFlight?.state.active)return;SCBike.active?')
S('function ml(i){SCBike.escape();','function ml(i){if(dizFlight?.state.active)return;SCBike.escape();')
S('if(window.streetScenePaused){qd=i;Ze.clear();requestAnimationFrame(yf);return;}', 'if(window.streetScenePaused){qd=i;Ze.clear();dizFlight?.clear();requestAnimationFrame(yf);return;}')
S('if(!Vi.open){!SCBike.active&&', 'if(!Vi.open&&dizFlight.state.active)dizFlight.advance(t);else if(!Vi.open){!SCBike.active&&')
S('let r=Jt.z>140?185:Jt.z>64?92:0;', 'let focusZ=dizFlight.state.active?dizFlight.state.z:Jt.z,r=focusZ>140?185:focusZ>64?92:0;')
S('(()=>{const p=SCBike.view();si.position.set', '(()=>{if(dizFlight.state.active){dizFlight.render();return;}const p=SCBike.view();si.position.set')
S('id="street-version">v0.2.7<','id="street-version">v0.2.8<')
S('<script>(()=>{','<script>'+inputs['street-transport.js']+'</script><script>(()=>{')
target.write_text(s)
if out.resolve()!=src.resolve():copyfile(src/'street-pedestrians-v1.bin',out/'street-pedestrians-v1.bin')
