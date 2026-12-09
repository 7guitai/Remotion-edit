import { Composition } from "remotion";
import { ResonanceShort } from "./ResonanceShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="ResonanceShort"
    component={ResonanceShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
