import { Composition } from "remotion";
import { FrictionLong } from "./FrictionLong";
import { Thumb } from "./Thumb";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <>
    <Composition id="FrictionLong" component={FrictionLong} durationInFrames={tl.nfr} fps={tl.fps} width={1920} height={1080} />
    <Composition id="Thumb" component={Thumb} durationInFrames={1} fps={24} width={1280} height={720} />
  </>
);
