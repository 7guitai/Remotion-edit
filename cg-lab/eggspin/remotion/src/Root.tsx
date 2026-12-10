import { Composition } from "remotion";
import { EggSpinShort } from "./EggSpinShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="EggSpinShort" component={EggSpinShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
