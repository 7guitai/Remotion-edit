import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

// フォントは public/fonts に同梱（M PLUS Rounded 1c・Noto Sans JP・Mochiy Pop One、すべて OFL）
export const roundFamily = "MPLUSRounded";
// 帯・字幕は潰れにくい角ゴシック（Noto Sans JP、OFL）
export const fontFamily = "NotoSansJP";
// v3：参考動画（スカッとネコ）の極太ポップ字幕用（Mochiy Pop One、OFL）
export const popFamily = "MochiyPopOne";

loadFont({ family: fontFamily, url: staticFile("fonts/NotoSansJP-700.ttf"), weight: "700" });
loadFont({ family: fontFamily, url: staticFile("fonts/NotoSansJP-900.ttf"), weight: "900" });
loadFont({ family: roundFamily, url: staticFile("fonts/MPLUSRounded1c-Medium.ttf"), weight: "500" });
loadFont({ family: roundFamily, url: staticFile("fonts/MPLUSRounded1c-ExtraBold.ttf"), weight: "800" });
loadFont({ family: roundFamily, url: staticFile("fonts/MPLUSRounded1c-Black.ttf"), weight: "900" });
loadFont({ family: popFamily, url: staticFile("fonts/MochiyPopOne-Regular.ttf"), weight: "400" });
loadFont({ family: popFamily, url: staticFile("fonts/MochiyPopOne-Regular.ttf"), weight: "900" });

export const FPS = 30;
// 読み上げはカットの頭から LEAD_IN フレーム遅れて始まる
export const LEAD_IN = 6;
