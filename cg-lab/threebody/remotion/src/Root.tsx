import { Composition } from "remotion";
import { ThreeBodyShort } from "./ThreeBodyShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="ThreeBodyShort"
    component={ThreeBodyShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
