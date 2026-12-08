import { Composition } from "remotion";
import { GaussShort } from "./GaussShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="GaussShort"
    component={GaussShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
