// node scripts/stills.mjs out/<id>-props.json outDir [fraction=0.85]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
import path from "path";
const [propsPath, outDir, fracArg] = process.argv.slice(2);
const frac = parseFloat(fracArg ?? "0.85");
const props = JSON.parse(fs.readFileSync(propsPath, "utf8"));
fs.mkdirSync(outDir, { recursive: true });
const browserExecutable = process.env.REMOTION_BROWSER ?? "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const comp = await selectComposition({ serveUrl, id: "PaperTechVideo", inputProps: props, browserExecutable });
const only = process.env.ONLY ? process.env.ONLY.split(",") : null;
for (const sc of props.brief.scenes) {
  if (only && !only.includes(sc.id)) continue;
  const f = sc.startFrame + Math.floor(sc.durationFrames * frac);
  const out = path.join(outDir, `${sc.id}.png`);
  await renderStill({ composition: comp, serveUrl, output: out, frame: f, inputProps: props, browserExecutable, scale: 0.5 });
  console.log("still", out);
}
