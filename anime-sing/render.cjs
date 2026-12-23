// node render.cjs            … 全編を out/anime-sing.mp4 に書き出す（60fps）
// node render.cjs still 1.2 9 … 指定した秒の静止画を out/still-*.png に
const { chromium } = require('playwright'), { spawn, execFileSync } = require('child_process'), path = require('path'), fs = require('fs'), os = require('os');
const D = __dirname, OUT = path.join(D, 'out'), FPS = 60, args = process.argv.slice(2);
const open = async b => { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => { console.error(e); process.exit(1); }); await p.goto('file://' + path.join(D, 'index.html')); await p.waitForFunction('window.draw'); return p; };
const grab = (p, t, type, q) => p.evaluate(([t, type, q]) => { draw(t); return document.getElementById('c').toDataURL(type, q).split(',')[1]; }, [t, type, q]).then(s => Buffer.from(s, 'base64'));
(async () => {
  if (args[0] === 'still') { const b = await chromium.launch(), p = await open(b); for (const t of args.slice(1)) fs.writeFileSync(path.join(OUT, `still-${(+t).toFixed(2).padStart(5, '0')}.png`), await grab(p, +t, 'image/png')); return b.close(); }
  const dur = JSON.parse(fs.readFileSync(path.join(OUT, 'timeline.js'), 'utf8').replace('window.TL=', '')).dur, N = Math.round(dur * FPS), J = Math.max(1, os.cpus().length), parts = [];
  await Promise.all(Array.from({ length: J }, async (_, j) => {
    const b = await chromium.launch(), p = await open(b), a = Math.floor(N * j / J), e = Math.floor(N * (j + 1) / J), f = path.join(OUT, `part${j}.mp4`); parts[j] = f;
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', FPS, '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', '15', '-threads', '1', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', f], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((ok, ng) => ff.on('close', c => c ? ng(new Error('ffmpeg ' + c)) : ok()));
    for (let i = a; i < e; i++) { if (!ff.stdin.write(await grab(p, i / FPS, 'image/jpeg', .96))) await new Promise(r => ff.stdin.once('drain', r)); if ((i - a) % 100 === 0) console.log(j, i - a, '/', e - a); }
    ff.stdin.end(); await done; await b.close();
  }));
  fs.writeFileSync(path.join(OUT, 'parts.txt'), parts.map(f => `file '${f}'`).join('\n'));
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(OUT, 'parts.txt'), '-i', path.join(OUT, 'audio.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', path.join(OUT, 'anime-sing.mp4')]);
  parts.forEach(f => fs.unlinkSync(f)); console.log('できた: out/anime-sing.mp4');
})();
