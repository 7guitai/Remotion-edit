import { Composition } from "remotion";
import { CardhouseShort } from "./CardhouseShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="CardhouseShort"
    component={CardhouseShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
