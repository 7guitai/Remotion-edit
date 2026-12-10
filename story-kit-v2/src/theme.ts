import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// フォントは public/fonts に同梱（M PLUS Rounded 1c と Yuji Syuku、どちらも OFL）
export const fontFamily = "MPLUSRounded";
loadFont({ family: fontFamily, url: staticFile("fonts/MPLUSRounded1c-Medium.ttf"), weight: "500" });
loadFont({ family: fontFamily, url: staticFile("fonts/MPLUSRounded1c-ExtraBold.ttf"), weight: "800" });
loadFont({ family: fontFamily, url: staticFile("fonts/MPLUSRounded1c-Black.ttf"), weight: "900" });

export const FPS = 30;
// 読み上げはカットの頭から LEAD_IN フレーム遅れて始まる
export const LEAD_IN = 6;
