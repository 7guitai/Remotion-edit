import React from "react";
import { interpolate } from "remotion";
import { CardProp } from "./episodes";
import { fontFamily, popFamily } from "./theme";

const easeOutBack = (t: number) => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};

export const CardOverlay: React.FC<{ card: CardProp; frame: number; head?: number; first?: boolean }> = ({ card, frame, head = 0, first }) => {
  const p = first ? 1 : Math.min(1, frame / 10);
  const sc = first ? 1 : Math.max(0.75, easeOutBack(p));
  const op = first ? 1 : Math.min(1, frame / 5);
  const cx = card.x ?? 540;
  const cy = card.y ?? 1080;
  const w = card.w ?? (card.type === "seating" || card.type === "playlist" ? 950 : card.type === "receipt" ? 920 : 940);

  return (
    <div
      style={{
        position: "absolute",
        left: cx - w / 2,
        top: cy - head,
        width: w,
        transform: `translateY(-50%) scale(${sc})`,
        opacity: op,
        zIndex: 4,
      }}
    >
      {card.type === "line" ? <LineCard card={card} frame={frame} /> : null}
      {card.type === "receipt" ? <ReceiptCard card={card} frame={frame} /> : null}
      {card.type === "seating" ? <SeatingCard card={card} frame={frame} /> : null}
      {card.type === "playlist" ? <PlaylistCard card={card} frame={frame} /> : null}
      {card.type === "document" ? <DocumentCard card={card} frame={frame} /> : null}
    </div>
  );
};

const LineCard: React.FC<{ card: Extract<CardProp, { type: "line" }>; frame: number }> = ({ card, frame }) => (
  <div
    style={{
      borderRadius: 34,
      overflow: "hidden",
      border: "7px solid #1b2230",
      background: "#7494c0",
      fontFamily,
      boxShadow: "0 16px 32px rgba(0,0,0,0.45)",
    }}
  >
    <div
      style={{
        background: "#233047",
        color: "#fff",
        padding: "24px 32px",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-between",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
        <span style={{ fontSize: 38, fontWeight: 700, opacity: 0.85 }}>＜</span>
        <span style={{ fontSize: 46, fontWeight: 900 }}>{card.sender}</span>
      </div>
      <span style={{ fontSize: 32, opacity: 0.75, fontWeight: 700 }}>{card.time ?? ""}</span>
    </div>
    <div style={{ padding: "28px 26px 32px", display: "flex", flexDirection: "column", gap: 22 }}>
      {card.messages.map((m, i) => {
        const isMe = m.from === "me";
        const hi = card.highlightIdx === i;
        const msgPop = Math.min(1, Math.max(0, (frame - i * 4) / 6));
        return (
          <div
            key={i}
            style={{
              display: "flex",
              justifyContent: isMe ? "flex-end" : "flex-start",
              alignItems: "flex-end",
              gap: 12,
              opacity: msgPop,
              transform: `translateY(${(1 - msgPop) * 14}px)`,
            }}
          >
            {isMe ? (
              <div style={{ fontSize: 24, color: "#eaf2ff", textAlign: "right", lineHeight: 1.25, fontWeight: 700 }}>
                {m.read !== false ? <div>既読</div> : null}
                {m.time ? <div>{m.time}</div> : null}
              </div>
            ) : null}
            <div
              style={{
                maxWidth: "82%",
                background: isMe ? "#8de055" : "#ffffff",
                color: "#1a1a1a",
                fontSize: 42,
                fontWeight: 800,
                lineHeight: 1.38,
                padding: "20px 26px",
                borderRadius: 24,
                border: hi ? "6px solid #e8121e" : "2px solid rgba(0,0,0,0.08)",
                boxShadow: hi ? "0 0 22px rgba(255, 220, 40, 0.85)" : "0 4px 10px rgba(0,0,0,0.12)",
                whiteSpace: "pre-wrap",
              }}
            >
              {m.text}
            </div>
            {!isMe && m.time ? (
              <div style={{ fontSize: 24, color: "#eaf2ff", fontWeight: 700 }}>{m.time}</div>
            ) : null}
          </div>
        );
      })}
    </div>
  </div>
);

const ReceiptCard: React.FC<{ card: Extract<CardProp, { type: "receipt" }>; frame: number }> = ({ card, frame }) => {
  const circleProg = interpolate(frame, [6, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zigzag = Array.from({ length: 24 })
    .map((_, i) => `${i * 34},18 ${i * 34 + 17},0`)
    .join(" ");
  if (card.showBack) {
    return (
      <div
        style={{
          background: "#f7f3e8",
          border: "6px solid #333",
          borderRadius: 18,
          padding: "44px 46px",
          fontFamily,
          position: "relative",
          transform: "rotate(-1.5deg)",
          boxShadow: "0 16px 32px rgba(0,0,0,0.45)",
        }}
      >
        <div style={{ fontSize: 30, color: "#666", fontWeight: 800, marginBottom: 16, borderBottom: "3px dashed #aaa", paddingBottom: 10 }}>
          レシート裏面メモ
        </div>
        <div
          style={{
            fontFamily: "YujiSyukuStory, NotoSansJP",
            fontSize: 64,
            fontWeight: 900,
            color: "#a80c14",
            lineHeight: 1.48,
            whiteSpace: "pre-wrap",
            textAlign: "center",
            padding: "22px 8px 34px",
          }}
        >
          {card.backNote ?? ""}
        </div>
        {card.stamp ? (
          <div
            style={{
              position: "absolute",
              right: 34,
              bottom: 24,
              border: "7px solid #d91e2a",
              color: "#d91e2a",
              background: "rgba(255,255,255,0.92)",
              fontSize: 44,
              fontWeight: 900,
              padding: "6px 20px",
              borderRadius: 12,
              transform: "rotate(-12deg)",
            }}
          >
            {card.stamp}
          </div>
        ) : null}
      </div>
    );
  }
  return (
    <div style={{ position: "relative", fontFamily, filter: "drop-shadow(0 8px 10px rgba(0,0,0,0.34))" }}>
      <svg width="100%" height="18" viewBox="0 0 800 18" preserveAspectRatio="none" style={{ display: "block" }}>
        <polygon points={`0,18 ${zigzag} 800,18`} fill="#fcfcf9" />
      </svg>
      <div style={{ background: "#fcfcf9", padding: "28px 46px 36px", color: "#1d1d1d", borderLeft: "2px solid #ddd", borderRight: "2px solid #ddd" }}>
        <div style={{ textAlign: "center", fontSize: 46, fontWeight: 900, letterSpacing: "0.06em" }}>{card.store}</div>
        {card.date ? <div style={{ textAlign: "center", fontSize: 28, color: "#555", marginTop: 6, fontWeight: 700 }}>{card.date}</div> : null}
        <div style={{ borderTop: "3px dashed #999", margin: "20px 0" }} />
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {card.items.map((it, i) => (
            <div
              key={i}
              style={{
                position: "relative",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                fontSize: 40,
                fontWeight: it.highlight ? 900 : 700,
                color: it.highlight ? "#c8102e" : "#222",
                padding: "10px 14px",
                background: it.highlight ? "rgba(255, 230, 80, 0.38)" : "transparent",
                borderRadius: 10,
              }}
            >
              <span>{it.name}</span>
              <span>{it.price}</span>
              {it.highlight ? (
                <svg width="100%" height="100%" viewBox="0 0 700 70" preserveAspectRatio="none" style={{ position: "absolute", inset: -4, overflow: "visible", pointerEvents: "none" }}>
                  <ellipse
                    cx="350"
                    cy="35"
                    rx="358"
                    ry="36"
                    fill="none"
                    stroke="#e8121e"
                    strokeWidth="8"
                    strokeDasharray="1500"
                    strokeDashoffset={1500 * (1 - circleProg)}
                  />
                </svg>
              ) : null}
            </div>
          ))}
        </div>
        {card.total ? (
          <>
            <div style={{ borderTop: "3px dashed #999", margin: "20px 0 16px" }} />
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 46, fontWeight: 900 }}>
              <span>合計</span>
              <span>{card.total}</span>
            </div>
          </>
        ) : null}
      </div>
      <svg width="100%" height="18" viewBox="0 0 800 18" preserveAspectRatio="none" style={{ display: "block", transform: "rotate(180deg)" }}>
        <polygon points={`0,18 ${zigzag} 800,18`} fill="#fcfcf9" />
      </svg>
    </div>
  );
};

const SeatingCard: React.FC<{ card: Extract<CardProp, { type: "seating" }>; frame: number }> = ({ card, frame }) => {
  const rows = card.rows ?? 4;
  const cols = card.cols ?? 4;
  const total = rows * cols;
  const labels = card.seatLabels ?? Array.from({ length: total }, (_, i) => String(i + 1));
  const rotDeg = card.rotated ? interpolate(frame, [4, 22], [0, 180], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 0;
  const pulse = 1 + 0.04 * Math.sin(frame * 0.4);
  return (
    <div style={{ background: "#fffdf7", border: "7px solid #2b2b2b", borderRadius: 28, padding: "26px 30px 30px", fontFamily, boxShadow: "0 16px 32px rgba(0,0,0,0.45)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
        <span style={{ fontSize: 42, fontWeight: 900, color: "#1d3aa6" }}>{card.title ?? "席替え表"}</span>
        {card.targetLabel ? (
          <span style={{ background: "#e8121e", color: "#fff", fontSize: 34, fontWeight: 900, padding: "8px 18px", borderRadius: 999 }}>
            {card.targetLabel}
          </span>
        ) : null}
      </div>
      <div style={{ background: "#1b5e3a", color: "#fff", textAlign: "center", fontSize: 36, fontWeight: 900, padding: "12px 0", borderRadius: 12, border: "5px solid #8b5a2b", marginBottom: 20 }}>
        黒板（教卓）
      </div>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: `repeat(${cols}, 1fr)`,
          gap: 14,
          transform: `rotate(${rotDeg}deg)`,
          transformOrigin: "50% 50%",
        }}
      >
        {Array.from({ length: total }).map((_, i) => {
          const isHi = card.highlightSeat === i + 1;
          const isBad = card.badSeat === i + 1;
          return (
            <div
              key={i}
              style={{
                background: isHi ? "#ffe14a" : isBad ? "#4b4f5e" : "#eef3fb",
                color: isBad ? "#fff" : "#1a1a1a",
                border: isHi ? "6px solid #e8121e" : isBad ? "5px solid #111" : "3px solid #9db4d4",
                borderRadius: 16,
                height: 102,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontSize: 46,
                fontWeight: 900,
                transform: `rotate(${-rotDeg}deg) scale(${isHi ? pulse : 1})`,
              }}
            >
              {labels[i]}
            </div>
          );
        })}
      </div>
    </div>
  );
};

const PlaylistCard: React.FC<{ card: Extract<CardProp, { type: "playlist" }>; frame: number }> = ({ card, frame }) => {
  const pct = Math.min(100, Math.max(15, card.db));
  const meterWobble = Math.sin(frame * 0.65) * 4;
  return (
    <div style={{ background: "#141926", border: "7px solid #35415c", borderRadius: 32, padding: "26px 30px", color: "#fff", fontFamily, boxShadow: "0 16px 32px rgba(0,0,0,0.45)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 18 }}>
        <span style={{ fontSize: 34, fontWeight: 900, color: "#9ec5ff" }}>{card.title ?? "騒音計・再生記録"}</span>
        <span style={{ fontSize: 34, fontWeight: 900, color: "#ff5c70" }}>{card.time ?? "02:14"}</span>
      </div>
      <div style={{ background: "#0b0f17", borderRadius: 20, padding: "20px 24px", marginBottom: 20, border: "2px solid #2b354b" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 12 }}>
          <span style={{ fontSize: 30, color: "#b6c2d9", fontWeight: 800 }}>計測音量レベル</span>
          <span style={{ fontFamily: popFamily, fontSize: 68, color: card.db >= 65 ? "#ff384c" : "#4fe38b" }}>{card.db} dB</span>
        </div>
        <div style={{ height: 30, background: "#232b3e", borderRadius: 999, overflow: "hidden" }}>
          <div
            style={{
              width: `${Math.min(100, pct + meterWobble)}%`,
              height: "100%",
              background: card.db >= 65 ? "linear-gradient(90deg, #ffaa00, #ff1e38)" : "linear-gradient(90deg, #32d583, #a6f4c5)",
              borderRadius: 999,
            }}
          />
        </div>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {card.tracks.map((tr, i) => (
          <div
            key={i}
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              padding: "14px 18px",
              borderRadius: 16,
              background: tr.highlight ? "rgba(255, 56, 76, 0.24)" : "rgba(255,255,255,0.08)",
              border: tr.highlight ? "4px solid #ff4d61" : "2px solid rgba(255,255,255,0.12)",
            }}
          >
            <div>
              <div style={{ fontSize: 38, fontWeight: 900, color: tr.highlight ? "#ffe46a" : "#fff" }}>{tr.title}</div>
              {tr.detail ? <div style={{ fontSize: 26, color: "#cbd5e8", fontWeight: 700, marginTop: 2 }}>{tr.detail}</div> : null}
            </div>
            {tr.duration ? <div style={{ fontSize: 30, fontWeight: 900, color: "#9ec5ff" }}>{tr.duration}</div> : null}
          </div>
        ))}
      </div>
      {card.status ? (
        <div style={{ marginTop: 18, textAlign: "center", background: "#ffe14a", color: "#111", fontSize: 38, fontWeight: 900, padding: "12px 18px", borderRadius: 14 }}>
          {card.status}
        </div>
      ) : null}
    </div>
  );
};

const DocumentCard: React.FC<{ card: Extract<CardProp, { type: "document" }>; frame: number }> = ({ card, frame }) => {
  const isCard = card.docType === "card";
  const accentBg = card.docType === "manual" ? "#1d3aa6" : card.docType === "report" ? "#1c5e3a" : card.docType === "passbook" ? "#265599" : "#1c2233";
  const stampScale = card.stamp ? (frame < 5 ? 1.5 - (frame / 5) * 0.5 : 1) : 1;
  return (
    <div
      style={{
        background: isCard ? "linear-gradient(135deg, #fffdf6 0%, #f5ecd7 100%)" : "#fffef9",
        border: `7px solid ${accentBg}`,
        borderRadius: isCard ? 24 : 20,
        overflow: "hidden",
        fontFamily,
        position: "relative",
        boxShadow: "0 16px 32px rgba(0,0,0,0.45)",
      }}
    >
      <div style={{ background: accentBg, color: "#fff", padding: "20px 30px", display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
        <span style={{ fontSize: 44, fontWeight: 900, letterSpacing: "0.03em" }}>{card.header}</span>
        {card.subheader ? <span style={{ fontSize: 30, fontWeight: 800, color: "#ffe14a", whiteSpace: "nowrap" }}>{card.subheader}</span> : null}
      </div>
      <div style={{ padding: "26px 30px 32px", display: "flex", flexDirection: "column", gap: 16 }}>
        {card.lines.map((ln, i) => (
          <div
            key={i}
            style={{
              display: "flex",
              alignItems: "baseline",
              gap: 16,
              padding: "12px 16px",
              borderRadius: 14,
              background: ln.accent ? "rgba(255, 224, 70, 0.38)" : "rgba(0,0,0,0.035)",
              borderLeft: ln.accent ? "9px solid #e8121e" : "5px solid #cbd5e1",
            }}
          >
            {ln.label ? <span style={{ fontSize: 30, fontWeight: 900, color: "#475569", minWidth: 145, flexShrink: 0 }}>{ln.label}</span> : null}
            <span style={{ fontSize: ln.accent ? 44 : 38, fontWeight: 900, color: ln.accent ? "#c8102e" : "#1e293b", lineHeight: 1.32, whiteSpace: "pre-wrap" }}>
              {ln.text}
            </span>
          </div>
        ))}
      </div>
      {card.stamp ? (
        <div
          style={{
            position: "absolute",
            right: 26,
            bottom: 22,
            border: "7px solid #e8121e",
            color: "#e8121e",
            background: "rgba(255,255,255,0.94)",
            fontFamily: popFamily,
            fontSize: 48,
            padding: "6px 22px",
            borderRadius: 14,
            transform: `rotate(-11deg) scale(${stampScale})`,
          }}
        >
          {card.stamp}
        </div>
      ) : null}
    </div>
  );
};
