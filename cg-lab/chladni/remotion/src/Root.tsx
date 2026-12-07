import { Composition } from "remotion";
import { ChladniShort } from "./ChladniShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="ChladniShort"
    component={ChladniShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={1080}
    height={1920}
  />
);
