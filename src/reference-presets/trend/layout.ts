// 参考フレーム（1080x1920）から採寸したレイアウトと、テロップの自動フィット（純粋関数・node --test で検証）
export const W = 1080;
export const H = 1920;

export const BOX = {
  // 上段カードは下端を写真の上端に重ねて固定し、行数に応じて上へ伸ばす（参考と同じく写真と隙間を作らない）
  top: { x: 81, minY: 110, bottomY: 646, w: 918, maxH: 536, maxSize: 96, minSize: 52 },
  photo: { x: 167, y: 634, w: 746, h: 568 },
  bottom: { x: 59, y: 1206, w: 962, maxH: 426, maxSize: 122, minSize: 52 }, // 下端 15%（1632px 以降）は空ける
};
export const CARD = { border: 7, padX: 24, padY: 14, shadow: 10, lineHeight: 1.2, gap: 14 };

// 全角 1、半角 0.55 として 1 行の幅（em）を見積もる
export const lineEm = (line: string) => [...line].reduce((w, ch) => w + (/[\x20-\x7e｡-ﾟ]/.test(ch) ? 0.55 : 1), 0);

export const cardChrome = () => CARD.padY * 2 + CARD.border * 2;

// 幅と高さの両方に収まる最大の文字サイズ
export const fitCard = (text: string, width: number, maxH: number, maxSize: number, minSize: number) => {
  const lines = text.split("\n");
  const inner = width - CARD.padX * 2 - CARD.border * 2;
  const byWidth = Math.floor(inner / Math.max(...lines.map(lineEm)));
  const byHeight = Math.floor((maxH - cardChrome()) / (lines.length * CARD.lineHeight));
  const fontSize = Math.max(minSize, Math.min(maxSize, byWidth, byHeight));
  const height = lines.length * fontSize * CARD.lineHeight + cardChrome();
  return { fontSize, height, fits: byWidth >= minSize && byHeight >= minSize };
};

// 下部の積み上げ（1〜3 段）。段数に応じて 1 枚あたりの高さを割り当てる
export const fitStack = (texts: string[], scale = 1) => {
  const n = texts.length;
  const each = (BOX.bottom.maxH - CARD.gap * (n - 1)) / n;
  const maxSize = (n === 1 ? BOX.bottom.maxSize : n === 2 ? 96 : 80) * scale;
  const fits = texts.map((t) => fitCard(t, BOX.bottom.w, each, maxSize, 44));
  // 段ごとに大きさがばらつかないよう最小値に揃える
  const fontSize = Math.min(...fits.map((f) => f.fontSize));
  const heights = texts.map((t) => t.split("\n").length * fontSize * CARD.lineHeight + cardChrome());
  const total = heights.reduce((a, b) => a + b, 0) + CARD.gap * (n - 1);
  return { fontSize, heights, total, fits: fits.every((f) => f.fits) && total <= BOX.bottom.maxH };
};
