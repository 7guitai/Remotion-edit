import { Composition } from "remotion";
import { VacuumShort } from "./VacuumShort";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition
    id="VacuumShort"
    component={VacuumShort}
    durationInFrames={Math.round(edit.duration * edit.fps)}
    fps={edit.fps}
    width={edit.width}
    height={edit.height}
  />
);
