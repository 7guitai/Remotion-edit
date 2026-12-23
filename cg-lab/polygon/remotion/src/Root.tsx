import { Composition } from "remotion";
import { PolygonShort } from "./PolygonShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="PolygonShort" component={PolygonShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
