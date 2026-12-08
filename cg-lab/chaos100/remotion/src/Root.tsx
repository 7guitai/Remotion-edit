import { Composition } from "remotion";
import { Chaos100Short } from "./Chaos100Short";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="Chaos100Short"
    component={Chaos100Short}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
