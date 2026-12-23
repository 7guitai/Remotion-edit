import { Composition } from "remotion";
import { TissueShort } from "./TissueShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="TissueShort" component={TissueShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
