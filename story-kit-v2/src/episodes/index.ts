// 1ファイル＝1本の動画。新しい話を作ったら、ここに import を1行と EPISODES に1行足す
import basuteiSofuStoryShort from "./basutei-sofu-story-short.json";
import bentoMemoStoryShort from "./bento-memo-story-short.json";
import chichiKageStoryShort from "./chichi-kage-story-short.json";
import hashiraSekurabeStoryShort from "./hashira-sekurabe-story-short.json";
import karaageOmakeStoryShort from "./karaage-omake-story-short.json";
import kiiroiKasaStoryShort from "./kiiroi-kasa-story-short.json";
import kippuSofuStoryShort from "./kippu-sofu-story-short.json";
import machigaiDenwaStoryShort from "./machigai-denwa-story-short.json";
import magattaYasaiStoryShort from "./magatta-yasai-story-short.json";
import otsukaiPurinStoryShort from "./otsukai-purin-story-short.json";
import sakaOjisanStoryShort from "./saka-ojisan-story-short.json";
import tokuninashiNikkiStoryShort from "./tokuninashi-nikki-story-short.json";
import toomawariHahaStoryShort from "./toomawari-haha-story-short.json";
import tegaraDorobouSukattoShort from "./tegara-dorobou-sukatto-short.json";
import tanaKuzushiChokottoShort from "./tana-kuzushi-chokotto-short.json";
import tanaKuzushiV2ChokottoShort from "./tana-kuzushi-v2-chokotto-short.json";
import yudoinTomaruChokottoShort from "./yudoin-tomaru-chokotto-short.json";
import saigoJunbanChokottoShort from "./saigo-junban-chokotto-short.json";
import okusekiChokottoShort from "./okuseki-chokotto-short.json";
import biyoChokottoShort from "./biyo-chokotto-short.json";
import mimaiChokottoShort from "./mimai-chokotto-short.json";
import yakkyokuChokottoShort from "./yakkyoku-chokotto-short.json";
import kamiChokottoShort from "./kami-chokotto-short.json";
import hoikuChokottoShort from "./hoiku-chokotto-short.json";
import suizokuChokottoShort from "./suizoku-chokotto-short.json";
import hanayaChokottoShort from "./hanaya-chokotto-short.json";
import wagashiChokottoShort from "./wagashi-chokotto-short.json";
import akikanChokottoShort from "./akikan-chokotto-short.json";
import ochakumiChokottoShort from "./ochakumi-chokotto-short.json";
import seibiChokottoShort from "./seibi-chokotto-short.json";
import haishaChokottoShort from "./haisha-chokotto-short.json";
import takuhaiChokottoShort from "./takuhai-chokotto-short.json";
import seikotsuChokottoShort from "./seikotsu-chokotto-short.json";
import poolChokottoShort from "./pool-chokotto-short.json";
import sentoChokottoShort from "./sento-chokotto-short.json";
import panyaChokottoShort from "./panya-chokotto-short.json";
import tokoyaChokottoShort from "./tokoya-chokotto-short.json";
import yuhanKikuChokottoShort from "./yuhan-kiku-chokotto-short.json";
import kinyoKaereChokottoShort from "./kinyo-kaere-chokotto-short.json";
import yoruEnpitsuStoryShort from "./yoru-enpitsu-story-short.json";
import mizuyoToomawariChokottoShort from "./mizuyo-toomawari-chokotto-short.json";
import getsuyoDenwaChokottoShort from "./getsuyo-denwa-chokotto-short.json";
import ichibanSaigoChokottoShort from "./ichiban-saigo-chokotto-short.json";
import mizuyoSakuraChokottoShort from "./mizuyo-sakura-chokotto-short.json";
import kinyoV3ChokottoShort from "./kinyo-v3-chokotto-short.json";
import hakenKaigiChokottoShort from "./haken-kaigi-chokotto-short.json";
import laundryChokottoShort from "./laundry-chokotto-short.json";
import sobaChokottoShort from "./soba-chokotto-short.json";
import kaigoChokottoShort from "./kaigo-chokotto-short.json";
import churinChokottoShort from "./churin-chokotto-short.json";
import denkiChokottoShort from "./denki-chokotto-short.json";
import kagiChokottoShort from "./kagi-chokotto-short.json";
import keitaiChokottoShort from "./keitai-chokotto-short.json";
import mugonChokottoShort from "./mugon-chokotto-short.json";
import ayamariChokottoShort from "./ayamari-chokotto-short.json";
import nukadokoChokottoShort from "./nukadoko-chokotto-short.json";
import emachanChokottoShort from "./emachan-chokotto-short.json";
import vipClaimerV3Short from "./vip-claimer-v3-short.json";
import seatSwapV3Short from "./seat-swap-v3-short.json";
import receiptMysteryV3Short from "./receipt-mystery-v3-short.json";
import memoTrashV3Short from "./memo-trash-v3-short.json";
import noisePlaylistV3Short from "./noise-playlist-v3-short.json";

// enter＝出方（最初の0.4秒）、anim＝そのあとずっと続く動き。どちらも足もと（下の真ん中）を軸に動く
export type Layer = {
  src: string; // public/story/ のファイル名
  x: number; // 中心の x（画面 1080×1920 の座標）
  y: number; // 上端の y（画面 1080×1920 の座標。上の帯 300px の下から場面）
  w: number; // 幅
  flip?: boolean; // 左右反転
  rot?: number; // 傾き（度）
  at?: number; // 出てくる秒（カットの頭から）
  enter?: "pop" | "slideL" | "slideR" | "rise" | "drop" | "fade" | "none";
  anim?: "breathe" | "bob" | "sway" | "shake" | "hop" | "float" | "nod" | "bow" | "jump" | "stretch" | "tremble" | "rage" | "lunge" | "wobble" | "laugh" | "sink" | "slam" | "none";
  outline?: boolean; // sukatto 形式：白いフチ（既定 true。物は false にしてもよい）
  srcW?: number; // 元画像の横の画素数（jiwatto カメラはこれ以上に引き伸ばさない。scripts/jiwatto.py が入れる）
  char?: boolean; // 人物（ズーム上限の計算に使う）
  speaking?: boolean; // v3：話者のみ発話リズムの微バウンス＆強調
};

// sukatto 形式（2ch スカッと風）だけで使う演出
export type Mark = {
  type:
    | "accent"
    | "anger"
    | "sweat"
    | "shock"
    | "exclaim"
    | "question"
    | "sparkle"
    | "gloomLines"
    | "blush"
    | "heart"
    | "word"
    | "zigzag"
    | "wavy"
    | "spike"
    | "glint"
    | "shockWedges"
    | "gloomMask"
    | "stamp"
    | "finger";
  text?: string; // word / stamp：書き文字（「ハッ！」「論破！」など）
  color?: string; // word / stamp の色
  rot?: number; // word / stamp / finger の傾き
  x: number;
  y: number;
  size: number;
  at?: number; // 出る秒
};
export type Se = { file: string; at?: number; volume?: number }; // public/se/ の効果音

// v3：Remotion ネイティブ高精細インサート小道具カード
export type CardProp =
  | {
      type: "line";
      sender: string;
      time?: string;
      messages: { from: "me" | "them"; text: string; time?: string; read?: boolean }[];
      highlightIdx?: number;
      x?: number;
      y?: number;
      w?: number;
    }
  | {
      type: "receipt";
      store: string;
      date?: string;
      items: { name: string; price: string; highlight?: boolean }[];
      total?: string;
      backNote?: string;
      showBack?: boolean;
      stamp?: string;
      x?: number;
      y?: number;
      w?: number;
    }
  | {
      type: "seating";
      title?: string;
      rows?: number;
      cols?: number;
      seatLabels?: string[];
      highlightSeat?: number;
      badSeat?: number;
      rotated?: boolean;
      targetLabel?: string;
      x?: number;
      y?: number;
      w?: number;
    }
  | {
      type: "playlist";
      db: number;
      time?: string;
      title?: string;
      tracks: { title: string; detail?: string; duration?: string; highlight?: boolean }[];
      status?: string;
      x?: number;
      y?: number;
      w?: number;
    }
  | {
      type: "document";
      docType?: "card" | "manual" | "memo" | "passbook" | "report";
      header: string;
      subheader?: string;
      lines: { label?: string; text: string; accent?: boolean }[];
      stamp?: string;
      x?: number;
      y?: number;
      w?: number;
    };

export type StorySlide = {
  type: "story";
  text: string; // 字幕（\n で改行。1行10文字前後・2〜3行。**強調語** 可）
  speech?: string; // 読み上げ用（「、」で間。誤読はひらがなで）
  seconds: number; // カットの長さ。読み上げがあれば「読み上げ＋0.8秒」より短くならない
  textSize?: number; // 字幕の大きさ（省略で自動：一番長い行が横幅に収まる大きさ、最大92px）
  bg?: string; // public/story/ の背景
  bgColor?: string; // 背景なしのときの色
  bgBlur?: boolean;
  layers?: Layer[];
  past?: boolean; // 回想（セピア）
  note?: { text: string; x: number; y: number; w: number; rot?: number; at?: number; color?: string }; // 手書き風のメモ（at はフレーム）
  pile?: boolean; // 山のようなメモ（弁当のメモの話専用。最後の1枚は「今日も\nがんばれ」）
  endCard?: boolean; // 最後の言葉だけの暗い画面
  // ↓ sukatto 形式
  cap?: "red" | "blue" | "green" | "orange" | "black" | "navy" | "pink" | "purple"; // 字幕の色（話し手の色分け）
  capHighlight?: string; // v3：字幕内のハイライト色（#ffe600 等）
  flash?: boolean; // カットの頭で光る
  flashColor?: string; // v3：フラッシュの色（既定 #fff）
  bgmMute?: boolean; // このカットだけ BGM を止める（決めの一言）
  hold?: number; // v2：読み上げのあとに足す間（秒）
  pitch?: number; // VOICEVOX pitchScale（感情の強いセリフだけ +0.03〜0.06）
  intonation?: number; // VOICEVOX intonationScale（既定 1.0、強い感情は 1.2〜1.4）
  focus?: [number, number]; // カメラの注目点（0〜1）
  z?: [number, number]; // カメラのズーム（始め, 終わり）
  who?: string; // v2：字幕の上に出す話し手の名札（例「田村先輩」）
  fx?:
    | "shuchu"
    | "burstRed"
    | "burstYellow"
    | "gloom"
    | "sparkle"
    | "spiral"
    | "spiralBlue"
    | "burstManga"
    | "darkVignette"
    | "warmGlow"; // 背景の上・人物の下の演出
  fxColor?: string;
  marks?: Mark[];
  card?: CardProp; // v3：高精細インサート小道具カード
  camera?: "shake";
  se?: Se | Se[];
  speaker?: number; // このカットだけ声を変える（VOICEVOX）
  speed?: number;
  zoom?: "in" | "out" | "left" | "right"; // chokotto：ケンバーンズの向き（省略でカット番号から自動）
  shot?: "hook" | "bust" | "face" | "anger" | "panR" | "panL" | "still"; // camera jiwatto のショットの型
};

export type Episode = {
  id: string;
  style?: "story" | "sukatto" | "chokotto"; // sukatto＝2ch スカッと風（SukattoPage）、chokotto＝v2/v3（SukattoPage＋0秒目完成画面・ループ終わり）
  seCredit?: string;
  title: string;
  storyTitle: string[]; // 上の帯 [シリーズ名, 作品名]（pill 時は [シリーズ名, 前半黒字, 赤強調後半] も可）
  voice?: { speaker: number; speed: number; name: string };
  bgm?: { file: string; title: string; credit: string; page?: string; opentracks?: number; track?: number };
  bgmVolume?: number;
  // chokotto：真相のカットで BGM を切り替える。bgm2 は slides[bgm2At] の頭から流れる
  bgm2?: { file: string; title: string; credit: string; page?: string; opentracks?: number; track?: number };
  bgm2At?: number;
  bgm2Volume?: number;
  // 3 曲目（真相〜後日談）。bgm3 は slides[bgm3At] の頭から流れる
  bgm3?: { file: string; title: string; credit: string; page?: string; opentracks?: number; track?: number };
  bgm3At?: number;
  bgm3Volume?: number;
  fps?: number; // 書き出しのフレームレート（既定 30。chokotto は 60 にできる）
  head?: "two" | "one" | "pill"; // two＝2 行の帯。one＝金文字 1 行。pill＝v3 参考動画準拠（発光シリーズ＋白ピル赤強調）
  headAccent?: string; // v3 pill：白ピル内で赤文字にする後半フレーズ
  headGlow?: string; // v3 pill：シリーズ見出しの発光色（既定 rgba(255,210,50,0.85)）
  seriesLabel?: string; // head one：帯の左上に小さく出すシリーズ名（例「感動の名セリフ集」）
  camera?: "jiwatto"; // カメラの型：jiwatto＝ハードカット・1カット1回の等速ズーム・パン・怒りの揺れ（docs/camera-spec-jiwatto.md）
  capStyle?: "outline" | "pop"; // outline＝白文字＋色フチ、pop＝v3 参考動画準拠（3層極太ポップ体＋縦グラデ＋白中縁＋黒外縁）
  charStyle?: "sticker" | "clean"; // v3：clean＝安っぽい白縁なし＋立体シャドウ
  voiceNames?: string[];
  description?: string;
  hashtags?: string[];
  illustrations?: Record<string, { credit?: string }>;
  slides: StorySlide[];
};

export const EPISODES: Episode[] = [
  mizuyoToomawariChokottoShort as unknown as Episode,
  getsuyoDenwaChokottoShort as unknown as Episode,
  ichibanSaigoChokottoShort as unknown as Episode,
  mizuyoSakuraChokottoShort as unknown as Episode,
  kinyoV3ChokottoShort as unknown as Episode,
  hakenKaigiChokottoShort as unknown as Episode,
  basuteiSofuStoryShort,
  bentoMemoStoryShort,
  chichiKageStoryShort,
  hashiraSekurabeStoryShort,
  karaageOmakeStoryShort,
  kiiroiKasaStoryShort,
  kippuSofuStoryShort,
  machigaiDenwaStoryShort,
  magattaYasaiStoryShort,
  otsukaiPurinStoryShort,
  sakaOjisanStoryShort,
  tokuninashiNikkiStoryShort,
  tegaraDorobouSukattoShort,
  tanaKuzushiChokottoShort,
  tanaKuzushiV2ChokottoShort,
  toomawariHahaStoryShort,
  yoruEnpitsuStoryShort,
  yudoinTomaruChokottoShort,
  saigoJunbanChokottoShort,
  kinyoKaereChokottoShort,
  yuhanKikuChokottoShort,
  okusekiChokottoShort,
  biyoChokottoShort,
  mimaiChokottoShort,
  yakkyokuChokottoShort,
  kamiChokottoShort,
  hoikuChokottoShort,
  suizokuChokottoShort,
  hanayaChokottoShort,
  wagashiChokottoShort,
  akikanChokottoShort,
  ochakumiChokottoShort,
  seibiChokottoShort,
  haishaChokottoShort,
  takuhaiChokottoShort,
  seikotsuChokottoShort,
  poolChokottoShort,
  sentoChokottoShort,
  panyaChokottoShort,
  tokoyaChokottoShort,
  ayamariChokottoShort,
  nukadokoChokottoShort,
  emachanChokottoShort,
  mugonChokottoShort,
  keitaiChokottoShort,
  kagiChokottoShort,
  denkiChokottoShort,
  churinChokottoShort,
  kaigoChokottoShort,
  sobaChokottoShort,
  laundryChokottoShort,
  vipClaimerV3Short,
  seatSwapV3Short,
  receiptMysteryV3Short,
  memoTrashV3Short,
  noisePlaylistV3Short,
] as unknown as Episode[];

export const getEpisode = (id: string): Episode => {
  const ep = EPISODES.find((e) => e.id === id);
  if (!ep) throw new Error(`エピソードがありません: ${id}`);
  return ep;
};
