import { Composition } from "remotion";
import { CoinsShort } from "./CoinsShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="CoinsShort" component={CoinsShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
