import { Composition } from "remotion";
import { CupsShort } from "./CupsShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="CupsShort" component={CupsShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
