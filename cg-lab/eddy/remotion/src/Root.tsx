import { Composition } from "remotion";
import { EddyShort } from "./EddyShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="EddyShort"
    component={EddyShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
