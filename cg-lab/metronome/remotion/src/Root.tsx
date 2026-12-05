import { Composition } from "remotion";
import { MetronomeShort } from "./MetronomeShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="MetronomeShort"
    component={MetronomeShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
