import { loadFont } from "@remotion/fonts";
import { staticFile } from "remotion";

let fontsLoadedPromise: Promise<void> | null = null;

export const ensureFontsLoaded = (): Promise<void> => {
  if (!fontsLoadedPromise) {
    fontsLoadedPromise = Promise.all([
      loadFont({
        family: "BIZ UDPGothic",
        url: staticFile("fonts/BIZUDPGothic-Regular.ttf"),
        weight: "400",
      }),
      loadFont({
        family: "BIZ UDPGothic",
        url: staticFile("fonts/BIZUDPGothic-Bold.ttf"),
        weight: "700",
      }),
      loadFont({
        family: "JetBrains Mono",
        url: staticFile("fonts/JetBrainsMono-Medium.ttf"),
        weight: "500",
      }),
      loadFont({
        family: "Zen Kaku Gothic New",
        url: staticFile("fonts/ZenKakuGothicNew-Black.ttf"),
        weight: "900",
      }),
    ]).then(() => undefined);
  }
  return fontsLoadedPromise;
};
