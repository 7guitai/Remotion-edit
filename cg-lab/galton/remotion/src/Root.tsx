import { Composition } from "remotion";
import { GaltonShort } from "./GaltonShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="GaltonShort"
    component={GaltonShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
