import { Composition } from "remotion";
import { PendulumShort } from "./PendulumShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="PendulumShort"
    component={PendulumShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
