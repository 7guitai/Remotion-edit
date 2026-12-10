import { Composition } from "remotion";
import { BallStackShort } from "./BallStackShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="BallStackShort" component={BallStackShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
