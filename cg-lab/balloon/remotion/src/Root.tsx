import { Composition } from "remotion";
import { BalloonShort } from "./BalloonShort";
import { DURATION } from "./plan";
import edit from "../../edit.json";

export const Root: React.FC = () => (
  <Composition id="BalloonShort" component={BalloonShort} durationInFrames={Math.round(DURATION * edit.fps)}
    fps={edit.fps} width={edit.width} height={edit.height} />
);
