import { Composition } from "remotion";
import { MarblesShort } from "./MarblesShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="MarblesShort" component={MarblesShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
