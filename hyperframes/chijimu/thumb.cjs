const {chromium}=require('playwright');const fs=require('fs');(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file:///home/user/chijimu/index.html');await p.waitForFunction('window.fr');
const d=await p.evaluate(()=>{TT=0;g.setTransform(1,0,0,1,0,0);g.save();g.translate(0,-420);g.scale(1,1.3);
pillar(155,62,{w:1080,mom:1,kids:0});g.restore();
// 右下がりの矢印
spr('ba4',9,{x:790,y:2090,h:900});spr('sb1',9,{x:285,y:2060,h:930});
st('毎年',300,250,250,{c:'#fff',o:'#b3140f',o2:'#fff',f:'Dela',w:.2});st('下がる線',540,520,238,{c:'#ffe91f',o:'#b3140f',o2:'#fff',f:'Dela',w:.2});
return document.getElementById('c').toDataURL('image/jpeg',.92)});fs.writeFileSync('out/thumb.jpg',Buffer.from(d.split(',')[1],'base64'));await b.close()})()
