import React from "react";
import { Composition } from "remotion";
import edit from "../../edit.json";
import { BlackholeShort } from "./BlackholeShort";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="BlackholeShort"
    component={BlackholeShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
