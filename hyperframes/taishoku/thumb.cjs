const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file:///home/user/w/tai/index.html');await p.waitForFunction('window.fr');
const d=await p.evaluate(()=>{TT=.2;CI=0;g.setTransform(1,0,0,1,0,0);g.fillStyle='#0b1024';g.fillRect(0,0,W,H);
const G=g.createRadialGradient(540,1300,60,540,1300,1100);G.addColorStop(0,'#46618f');G.addColorStop(1,'#0a0f22');g.fillStyle=G;g.fillRect(0,0,W,H);
me('sh',0,{h:1260,y:1990,x:600});
g.fillStyle='rgba(8,12,28,.55)';g.fillRect(0,0,W,700);
st('退職代行です',540,150,150,{c:'#fff',o:'#0b1024',f:'Dela',w:.16});st('辞めるのは',540,345,150,{c:'#fff',o:'#0b1024',f:'Dela',w:.16});st('あなたです',540,570,196,{c:'#ffe14d',o:'#b3121f',o2:'#fff',f:'Dela',w:.18});
return document.getElementById('c').toDataURL('image/jpeg',.92)});fs.writeFileSync('out/thumb.jpg',Buffer.from(d.split(',')[1],'base64'));await b.close()})()
