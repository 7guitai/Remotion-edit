import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// 解説ショートで定番の極太ゴシック（Noto Sans JP Black, SIL OFL 1.1。public/fonts に同梱）
export const heavyFont = "NotoSansJPBlack";
loadFont({ family: heavyFont, url: staticFile("fonts/NotoSansJP-Black.ttf"), weight: "900" });
