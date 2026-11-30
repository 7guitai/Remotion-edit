// レイアウト定数と、文字量から下部スタックが safe area に収まるかを見積もる純粋関数（node --test で検証）
export const LAYOUT = {
  topCardTop: 0.075, // 画面高さ比
  photoTop: 0.255,
  photoHeight: 0.36,
  photoWidth: 0.9,
  stackTop: 0.64,
  safeBottom: 0.85, // 下端 15% は Shorts の UI 用に空ける
  stackLeft: 0.06,
  stackRight: 0.14, // 右側のボタン列を避ける
  cardBorderPx: 6,
  cardPadY: 18,
  cardPadX: 28,
  gapPx: 10,
  fontSize: 62,
  lineHeight: 1.25,
};

export const cardHeight = (text: string, fontScale = 1) =>
  text.split("\n").length * LAYOUT.fontSize * fontScale * LAYOUT.lineHeight +
  LAYOUT.cardPadY * 2 +
  LAYOUT.cardBorderPx * 2;

export const stackHeight = (items: { text: string; fontScale?: number }[]) =>
  items.reduce((h, it, i) => h + cardHeight(it.text, it.fontScale) + (i > 0 ? LAYOUT.gapPx : 0), 0);

export const stackFits = (items: { text: string; fontScale?: number }[], height: number) =>
  LAYOUT.stackTop * height + stackHeight(items) <= LAYOUT.safeBottom * height;

// 1 行の最大文字数（全角換算）がカード幅に収まるか
export const lineFits = (text: string, widthPx: number, fontScale = 1) => {
  const inner = widthPx - LAYOUT.cardPadX * 2 - LAYOUT.cardBorderPx * 2;
  return text.split("\n").every((l) => [...l].length * LAYOUT.fontSize * fontScale <= inner);
};
