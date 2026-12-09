import React from "react";
import { Composition } from "remotion";
import edit from "../../edit.json";
import { BrachistochroneShort } from "./BrachistochroneShort";

export const RemotionRoot: React.FC = () => (
  <Composition
    id="BrachistochroneShort"
    component={BrachistochroneShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
