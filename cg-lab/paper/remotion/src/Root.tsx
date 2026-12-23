import { Composition } from "remotion";
import { PaperShort } from "./PaperShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="PaperShort" component={PaperShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
