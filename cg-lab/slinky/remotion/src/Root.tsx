import { Composition } from "remotion";
import { SlinkyShort } from "./SlinkyShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="SlinkyShort"
    component={SlinkyShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
