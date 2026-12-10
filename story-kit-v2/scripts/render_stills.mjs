import { fileURLToPath } from "node:url";
// 指定したフレームの静止画をまとめて書き出す（確認用。ブラウザを1回だけ起動するので速い）
// 使い方: node scripts/render_stills.mjs <id> <フレーム番号のJSON配列ファイル> <出力フォルダ> [倍率]
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
const [, , id, framesFile, outDir, scale = "0.3"] = process.argv;
const frames = JSON.parse(fs.readFileSync(framesFile, "utf8"));
const serveUrl = await bundle({ entryPoint: fileURLToPath(new URL("../src/index.ts", import.meta.url)) });
const browser = await openBrowser("chrome", process.env.BROWSER ? { browserExecutable: process.env.BROWSER } : {});
const composition = await selectComposition({ serveUrl, id, puppeteerInstance: browser });
fs.mkdirSync(outDir, { recursive: true });
for (const f of frames) {
  const out = `${outDir}/f${String(f).padStart(6, "0")}.png`;
  await renderStill({ composition, serveUrl, frame: f, output: out, scale: Number(scale), puppeteerInstance: browser, timeoutInMilliseconds: 120000 });
  process.stdout.write(`${f} `);
}
await browser.close({ silent: true });
console.log("done");
