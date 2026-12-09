import { Composition } from "remotion";
import { TrainShort } from "./TrainShort";
import { DURATION } from "./plan";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition id="TrainShort" component={TrainShort} durationInFrames={Math.round(DURATION * edit.fps)}
    fps={edit.fps} width={edit.width} height={edit.height} />
);
