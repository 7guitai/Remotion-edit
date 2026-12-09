import { Composition } from "remotion";
import { ReuleauxShort } from "./ReuleauxShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="ReuleauxShort"
    component={ReuleauxShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={1080}
    height={1920}
  />
);
