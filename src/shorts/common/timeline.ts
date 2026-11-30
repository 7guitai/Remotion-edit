// 縦型ショート共通：セリフの長さ（timing.json）から、セリフとシーンの開始フレームを決める

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;
// セリフとセリフの間（フレーム）
const GAP = 4;
// 最初のセリフまでの間・最後のセリフ後の余韻
const HEAD = 6;
const TAIL = 30;
// シーンの切り替わりに入れる追加の間
const SCENE_GAP = 4;

export type CharacterId = "zundamon" | "metan";

export type Line = {
  who: CharacterId;
  face: string;
  // テロップ。{ } で囲んだ部分は強調色になる（例: "{無料}で使えるのだ"）
  text: string;
  speech?: string;
  // キャラの頭の上に出す感情マーク
  mark?: "!" | "?" | "♪" | "汗";
};

export type TimedLine = Line & {
  index: number;
  from: number;
  duration: number; // 音声の長さ（フレーム）
  end: number; // 次のセリフの開始
};

// シーンは type と lines 以外に、短編ごとに自由なキーを持てる
export type SceneSpec = { type: string; lines: Line[] } & Record<string, unknown>;

export type TimedScene<S extends SceneSpec = SceneSpec> = Omit<S, "lines"> & {
  from: number;
  end: number;
  lines: TimedLine[]; // from はシーン先頭からの相対値
};

// 章の切れ目（アイキャッチを入れる区間）
export type ChapterBreak = { from: number; to: number; index: number; chapter: string };

export type Timeline<S extends SceneSpec = SceneSpec> = {
  lines: TimedLine[];
  scenes: TimedScene<S>[];
  total: number;
  breaks: ChapterBreak[];
};

// chapterBreak: 章（scene.chapter）が変わるところに入れる間（フレーム）。アイキャッチ用。0 なら入れない
export const buildTimeline = <S extends SceneSpec>(scenesIn: S[], timing: number[], opts: { chapterBreak?: number } = {}): Timeline<S> => {
  const lines: TimedLine[] = [];
  const scenes: TimedScene<S>[] = [];
  const breaks: ChapterBreak[] = [];
  const chapters: string[] = [];
  let f = HEAD;
  let n = 0;
  scenesIn.forEach((scene, si) => {
    const chapter = (scene as { chapter?: string }).chapter;
    if (chapter && !chapters.includes(chapter)) chapters.push(chapter);
    if (si > 0) f += SCENE_GAP;
    const prevChapter = si > 0 ? (scenesIn[si - 1] as { chapter?: string }).chapter : undefined;
    if (si > 0 && opts.chapterBreak && chapter && chapter !== prevChapter) {
      breaks.push({ from: f, to: f + opts.chapterBreak, index: chapters.length, chapter });
      f += opts.chapterBreak;
    }
    const sceneFrom = si === 0 ? 0 : f;
    const sceneLines: TimedLine[] = [];
    scene.lines.forEach((line) => {
      const seconds = timing[n] ?? 1 + line.text.length * 0.1;
      const duration = Math.ceil(seconds * FPS);
      const tl: TimedLine = { ...line, index: n, from: f, duration, end: f + duration + GAP };
      lines.push(tl);
      sceneLines.push({ ...tl, from: tl.from - sceneFrom, end: tl.end - sceneFrom });
      f = tl.end;
      n++;
    });
    scenes.push({ ...scene, from: sceneFrom, end: f, lines: sceneLines } as TimedScene<S>);
  });
  const total = f + TAIL;
  // シーンは次のシーンの開始まで表示し続ける（切り替え時に空白を作らない）
  scenes.forEach((s, i) => {
    s.end = i + 1 < scenes.length ? scenes[i + 1].from : total;
  });
  return { lines, scenes, total, breaks };
};

export const lineAt = (lines: TimedLine[], frame: number): TimedLine => {
  let cur = lines[0];
  for (const l of lines) {
    if (l.from <= frame) cur = l;
  }
  return cur;
};
