import { Composition } from "remotion";
import { DominoShort } from "./DominoShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="DominoShort"
    component={DominoShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
