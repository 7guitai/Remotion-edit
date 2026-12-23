import birthdayParadox from "./birthday-paradox.json";
import { BirthdayParadox } from "./BirthdayParadox";
import earthRope from "./20261030-pm-earth-rope.json";
import { EarthRope } from "./EarthRope";
import paperMoon from "./20261031-am-paper-moon.json";
import { PaperMoon } from "./PaperMoon";
import squareCube from "./20261031-pm-square-cube.json";
import { SquareCube } from "./SquareCube";
import falsePositive from "./20261101-am-false-positive.json";
import { FalsePositive } from "./FalsePositive";
import bookStack from "./20261101-pm-book-stack.json";
import { BookStack } from "./BookStack";
import kochSnowflake from "./20261102-am-koch-snowflake.json";
import { KochSnowflake } from "./KochSnowflake";
import ruleOf72 from "./20261102-pm-rule-of-72.json";
import { RuleOf72 } from "./RuleOf72";
import randomWalk from "./20261103-am-random-walk.json";
import { RandomWalk } from "./RandomWalk";
import raindrop from "./20261103-pm-raindrop.json";
import { Raindrop } from "./Raindrop";
import pigeonhole from "./20261104-am-pigeonhole.json";
import { Pigeonhole } from "./Pigeonhole";
import pizzaArea from "./20261104-pm-pizza-area.json";
import { PizzaArea } from "./PizzaArea";
import thirtySevenRule from "./20261105-am-37-rule.json";
import { ThirtySevenRule } from "./ThirtySevenRule";
import heatDiffusion from "./20261105-pm-heat-diffusion.json";
import { HeatDiffusion } from "./HeatDiffusion";
import onePercent from "./20261106-am-one-percent.json";
import { OnePercent } from "./OnePercent";
import cardShuffle from "./20261106-pm-card-shuffle.json";
import { CardShuffle } from "./CardShuffle";
import montyHall from "./20261107-am-monty-hall.json";
import { MontyHall } from "./MontyHall";
import honeycomb from "./20261107-pm-honeycomb.json";
import { Honeycomb } from "./Honeycomb";
import coinRace from "./20261211-v2-coin-race.json";
import { CoinRace } from "./CoinRace";
import geminiHelium from "./20261219-gemini-helium.json";
import { GeminiHelium } from "./GeminiHelium";
import { MathShortProps, Narration } from "./timeline";

// 縦型（9:16）の数学ショート。src/math-shorts/<id>.json がナレーション原稿
export const MATH_SHORTS: {
  id: string;
  title: string;
  component: React.FC<MathShortProps>;
  narration: Narration[];
  bgm: string | null;
}[] = [
  {
    id: birthdayParadox.id,
    title: birthdayParadox.title,
    component: BirthdayParadox,
    narration: birthdayParadox.slides,
    bgm: birthdayParadox.bgm.file,
  },
  {
    id: earthRope.id,
    title: earthRope.title,
    component: EarthRope,
    narration: earthRope.slides,
    bgm: earthRope.bgm.file,
  },
  {
    id: paperMoon.id,
    title: paperMoon.title,
    component: PaperMoon,
    narration: paperMoon.slides,
    bgm: paperMoon.bgm.file,
  },
  {
    id: squareCube.id,
    title: squareCube.title,
    component: SquareCube,
    narration: squareCube.slides,
    bgm: squareCube.bgm.file,
  },
  {
    id: falsePositive.id,
    title: falsePositive.title,
    component: FalsePositive,
    narration: falsePositive.slides,
    bgm: falsePositive.bgm.file,
  },
  {
    id: bookStack.id,
    title: bookStack.title,
    component: BookStack,
    narration: bookStack.slides,
    bgm: bookStack.bgm.file,
  },
  {
    id: kochSnowflake.id,
    title: kochSnowflake.title,
    component: KochSnowflake,
    narration: kochSnowflake.slides,
    bgm: kochSnowflake.bgm.file,
  },
  {
    id: ruleOf72.id,
    title: ruleOf72.title,
    component: RuleOf72,
    narration: ruleOf72.slides,
    bgm: ruleOf72.bgm.file,
  },
  {
    id: randomWalk.id,
    title: randomWalk.title,
    component: RandomWalk,
    narration: randomWalk.slides,
    bgm: randomWalk.bgm.file,
  },
  {
    id: raindrop.id,
    title: raindrop.title,
    component: Raindrop,
    narration: raindrop.slides,
    bgm: raindrop.bgm.file,
  },
  {
    id: pigeonhole.id,
    title: pigeonhole.title,
    component: Pigeonhole,
    narration: pigeonhole.slides,
    bgm: pigeonhole.bgm.file,
  },
  {
    id: pizzaArea.id,
    title: pizzaArea.title,
    component: PizzaArea,
    narration: pizzaArea.slides,
    bgm: pizzaArea.bgm.file,
  },
  {
    id: thirtySevenRule.id,
    title: thirtySevenRule.title,
    component: ThirtySevenRule,
    narration: thirtySevenRule.slides,
    bgm: thirtySevenRule.bgm.file,
  },
  {
    id: heatDiffusion.id,
    title: heatDiffusion.title,
    component: HeatDiffusion,
    narration: heatDiffusion.slides,
    bgm: heatDiffusion.bgm.file,
  },
  {
    id: onePercent.id,
    title: onePercent.title,
    component: OnePercent,
    narration: onePercent.slides,
    bgm: onePercent.bgm.file,
  },
  {
    id: cardShuffle.id,
    title: cardShuffle.title,
    component: CardShuffle,
    narration: cardShuffle.slides,
    bgm: cardShuffle.bgm.file,
  },
  {
    id: montyHall.id,
    title: montyHall.title,
    component: MontyHall,
    narration: montyHall.slides,
    bgm: montyHall.bgm.file,
  },
  {
    id: honeycomb.id,
    title: honeycomb.title,
    component: Honeycomb,
    narration: honeycomb.slides,
    bgm: honeycomb.bgm.file,
  },
  {
    id: coinRace.id,
    title: coinRace.title,
    component: CoinRace,
    narration: coinRace.slides,
    bgm: coinRace.bgm.file,
  },
  {
    id: geminiHelium.id,
    title: geminiHelium.title,
    component: GeminiHelium,
    narration: geminiHelium.slides,
    bgm: geminiHelium.bgm.file,
  },
];
