import { Composition } from "remotion";
import { PastaShort } from "./PastaShort";
import tl from "../../data/timeline.json";

export const Root: React.FC = () => (
  <Composition id="PastaShort" component={PastaShort} durationInFrames={tl.nfr} fps={tl.fps} width={1080} height={1920} />
);
