import { Composition } from "remotion";
import { ChimeShort } from "./ChimeShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="ChimeShort"
    component={ChimeShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
