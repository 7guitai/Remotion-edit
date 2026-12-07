import { Composition } from "remotion";
import { SpoonShort } from "./SpoonShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="SpoonShort"
    component={SpoonShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
