import { Composition } from "remotion";
import { EggsShort } from "./EggsShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="EggsShort" component={EggsShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
