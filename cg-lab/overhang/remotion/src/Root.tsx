import { Composition } from "remotion";
import { OverhangShort } from "./OverhangShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="OverhangShort"
    component={OverhangShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
