import { Composition } from "remotion";
import { RollingShort } from "./RollingShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="RollingShort"
    component={RollingShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
