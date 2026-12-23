import puppeteer from 'puppeteer-core';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';import fs from 'node:fs';
const browser=await puppeteer.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const shotDir=process.env.SHOTS||'screenshots';fs.mkdirSync(shotDir,{recursive:true});
const report={desktop:{},mobileEmulation:{},route:{},errors:[],network:[]};
let p=await browser.newPage();p.on('pageerror',e=>report.errors.push(e.toString()));p.on('console',m=>{if(m.type()==='error')report.errors.push(m.text());});p.on('request',q=>{if(q.url().startsWith('http') && !q.url().startsWith('http://127.0.0.1:9857/'))report.network.push(q.url());});
const url=process.env.TEST_URL || pathToFileURL(process.cwd()+'/../docs/index.html').href;
const q=()=>p.evaluate(()=>streetQA.inspect());
try{
 await p.setViewport({width:1360,height:850});await p.goto(url+'?qa');await p.waitForFunction(()=>window.streetQA?.inspect().frames>=2,{timeout:22000});
 let a=await q();assert(!a.inside && a.onWalk && a.webgl2);report.desktop.start=a;await p.screenshot({path:shotDir+'/dizengoff-view-1.jpg',quality:91});
 await p.mouse.move(690,440);await p.mouse.down();await p.mouse.move(741,427);await p.mouse.up();let l=await q();assert(Math.abs(l.heading-a.heading)>.09 && Math.abs(l.pitch-a.pitch)>.01,'desktop drag should rotate');
 await p.keyboard.down('w');await p.waitForFunction((ox,oz)=>{const s=streetQA.inspect();return Math.hypot(s.x-ox,s.z-oz)>.4;},{timeout:13000},l.x,l.z);await p.keyboard.up('w');let w=await q();assert(!w.inside);report.desktop.walkedMeters=Math.hypot(w.x-l.x,w.z-l.z);
 await p.click('#angle');await p.waitForFunction(()=>streetQA.inspect().angle===1);a=await q();assert(!a.inside && a.onWalk);report.desktop.secondView=a;await p.screenshot({path:shotDir+'/dizengoff-view-2.jpg',quality:91});
 await p.click('#help');assert(await p.$eval('dialog',e=>e.open));await p.click('#start');assert(!(await p.$eval('dialog',e=>e.open)));report.desktop.help=true;
 const sim=await p.evaluate(()=>{
 const Q=streetQA;
 const route=[[10.85,11.45],[1.7,11.0],[-4.93,11.28],[-5.32,6.8],[-5.48,4.11],[-6.24,1.9],[-11.56,1.72],[-11.55,-2.1],[-11.61,-5.67],[-10.8,-9.71],[-6.25,-11.15],[-.4,-11.05],[6.6,-10.95],[9.53,-11.18],[11.75,-8.23],[12.12,.43],[12.20,8.82],[10.85,11.45]];
 const sample=[];let delta=0,s=0,inside=false,blockedSegments=[];
 let track=[[11.7,16.3],[10.85,11.45]];for(let i=0;i<6;i++)track.push(...route.slice(1));
 Q.set(...track[0]);
 for(const [x,z] of track.slice(1)){let a=Q.inspect(),dx=x-a.x,dz=z-a.z,d=Math.hypot(dx,dz),n=Math.ceil(d/.11);for(let j=0;j<n;j++){const v=Q.inspect();Q.step(dx/n,dz/n);const w=Q.inspect();delta+=Math.hypot(w.x-v.x,w.z-v.z);s++;inside ||= w.inside;}
   const b=Q.inspect();const miss=Math.hypot(b.x-x,b.z-z);if(miss>.29)blockedSegments.push([x,z,miss]);if(sample.length<13)sample.push([x,z,Math.round(miss*100)/100]);}
 const before=Q.inspect();Q.set(-10.8,-20);for(let i=0;i<80;i++)Q.step(-.12,0); const building=Q.inspect();
 Q.set(81.7,-.2);for(let i=0;i<70;i++)Q.step(.15,0);const border=Q.inspect();
 return {distance:delta,durationAtWalkSpeed:delta/2.75,steps:s,inside,blockedSegments,samples:sample,buildingStopsAt:building.x,buildingBlocked:Q.blocked(-17,-20),borderStopsAt:border.x};
 });
 console.log('ROUTE',JSON.stringify(sim));report.route=sim;assert(!sim.inside);assert(sim.blockedSegments.length===0);assert(sim.durationAtWalkSpeed>=120);assert(sim.buildingBlocked && sim.buildingStopsAt>-15.1 && sim.buildingStopsAt<-13.3);assert.equal(sim.borderStopsAt,83);
 await p.setViewport({width:390,height:844,deviceScaleFactor:1,hasTouch:true,isMobile:true});await p.goto(url+'?qa');await p.waitForFunction(()=>window.streetQA?.inspect().frames>=2,{timeout:22000});assert(await p.$eval('body',b=>b.classList.contains('touch')));let m=await q();const pad=await p.$eval('.pad',e=>{const a=e.getBoundingClientRect();return{x:a.x+a.width/2,y:a.y+a.height/2};});
 const cd=await p.createCDPSession();const send=(type,points)=>cd.send('Input.dispatchTouchEvent',{type,touchPoints:points});
 await send('touchStart',[{x:pad.x,y:pad.y-34,id:1}]);await p.waitForFunction((x,z)=>{let t=streetQA.inspect();return Math.hypot(t.x-x,t.z-z)>.37;},{timeout:12000},m.x,m.z);await send('touchEnd',[]);let moved=await q();report.mobileEmulation.walkedMeters=Math.hypot(moved.x-m.x,moved.z-m.z);
 await send('touchStart',[{x:260,y:420,id:2}]);await send('touchMove',[{x:312,y:451,id:2}]);await send('touchEnd',[]);let looked=await q();assert(Math.abs(looked.heading-moved.heading)>.14 && Math.abs(looked.pitch-moved.pitch)>.04);report.mobileEmulation.lookChanged=true;
 const aButton=async()=>{const {x,y}=await p.$eval('#angle',e=>{const r=e.getBoundingClientRect();return {x:r.left+r.width/2,y:r.top+r.height/2};});await p.touchscreen.tap(x,y);};await aButton();await p.waitForFunction(()=>streetQA.inspect().angle===1);assert(!(await q()).inside);report.mobileEmulation.secondView=true;await aButton();await p.waitForFunction(()=>streetQA.inspect().angle===0);await p.screenshot({path:shotDir+'/dizengoff-phone.jpg',quality:91});
 assert.equal(report.errors.length,0);assert.equal(report.network.length,0);
}catch(e){console.error(e);process.exitCode=1;}finally{await browser.close();fs.writeFileSync('verification.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));}
