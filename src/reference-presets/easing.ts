import { Easing } from "remotion";
import type { EasingName } from "./types";

// 分析の easing 候補名 → Remotion の Easing
export const toEasing = (name?: EasingName | null) => {
  switch (name) {
    case "ease-in":
      return Easing.in(Easing.quad);
    case "ease-out":
      return Easing.out(Easing.quad);
    case "ease-in-out":
      return Easing.inOut(Easing.quad);
    default:
      return Easing.linear;
  }
};
