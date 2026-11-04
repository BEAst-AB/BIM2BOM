import { Composition } from "remotion";
import { Kedjan, TOTAL_FRAMES } from "./Kedjan";

export const RemotionRoot = () => (
  <Composition id="Kedjan" component={Kedjan} durationInFrames={TOTAL_FRAMES} fps={30} width={1920} height={1080} />
);
