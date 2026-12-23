import { Composition } from "remotion";
import { RubberShort } from "./RubberShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="RubberShort" component={RubberShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
