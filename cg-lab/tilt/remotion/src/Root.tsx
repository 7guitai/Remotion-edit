import { Composition } from "remotion";
import { TiltShort } from "./TiltShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="TiltShort" component={TiltShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
