import React from "react";
import { Composition } from "remotion";
import edit from "../../edit.json";
import { WheelShort } from "./WheelShort";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="WheelShort"
    component={WheelShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
