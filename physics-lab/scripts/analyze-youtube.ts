/**
 * 物理エンジンチャンネルの投稿済み動画を分析する（読み取りのみ）。
 *   npm run analyze                # 全動画の再生数・高評価・コメント・長さ → analytics/videos.json
 * YouTube Analytics API（yt-analytics.readonly）の権限があれば、視聴維持率・平均視聴時間・登録者増も取る。
 * 認証は upload と同じ環境変数（YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN）。値は表示しない。
 */
import { writeFileSync, mkdirSync } from "node:fs";

const API = "https://www.googleapis.com/youtube/v3";
const YTA = "https://youtubeanalytics.googleapis.com/v2/reports";

async function token(): Promise<string> {
  const { YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN } = process.env;
  if (!YT_CLIENT_ID || !YT_CLIENT_SECRET || !YT_REFRESH_TOKEN) throw new Error("YT_* の環境変数がありません");
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ client_id: YT_CLIENT_ID, client_secret: YT_CLIENT_SECRET, refresh_token: YT_REFRESH_TOKEN, grant_type: "refresh_token" }),
  });
  const j = (await res.json()) as { access_token?: string; scope?: string; error?: string };
  if (!j.access_token) throw new Error(`token: ${j.error}`);
  console.log("SCOPES:", j.scope);
  return j.access_token;
}

async function get<T>(tk: string, url: string): Promise<T> {
  const r = await fetch(url, { headers: { Authorization: `Bearer ${tk}` } });
  const t = await r.text();
  if (!r.ok) throw new Error(`${r.status} ${t.slice(0, 300)}`);
  return JSON.parse(t) as T;
}

const sec = (iso: string) => {
  const m = iso.match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/);
  return m ? (+(m[1] ?? 0)) * 3600 + (+(m[2] ?? 0)) * 60 + +(m[3] ?? 0) : 0;
};

async function main() {
  const tk = await token();
  const ch = (await get<any>(tk, `${API}/channels?part=snippet,statistics,contentDetails&mine=true`)).items[0];
  console.log(`CHANNEL: ${ch.snippet.title} subs=${ch.statistics.subscriberCount} views=${ch.statistics.viewCount} videos=${ch.statistics.videoCount}`);
  const uploads = ch.contentDetails.relatedPlaylists.uploads;
  const ids: string[] = [];
  let page = "";
  do {
    const r = await get<any>(tk, `${API}/playlistItems?part=contentDetails&maxResults=50&playlistId=${uploads}${page ? `&pageToken=${page}` : ""}`);
    ids.push(...r.items.map((i: any) => i.contentDetails.videoId));
    page = r.nextPageToken ?? "";
  } while (page);
  const vids: any[] = [];
  for (let i = 0; i < ids.length; i += 50) {
    const r = await get<any>(tk, `${API}/videos?part=snippet,statistics,contentDetails,status&id=${ids.slice(i, i + 50).join(",")}`);
    vids.push(...r.items);
  }
  const rows = vids.map((v) => ({
    id: v.id,
    title: v.snippet.title,
    published: v.snippet.publishedAt,
    privacy: v.status.privacyStatus,
    dur: sec(v.contentDetails.duration),
    views: +(v.statistics.viewCount ?? 0),
    likes: +(v.statistics.likeCount ?? 0),
    comments: +(v.statistics.commentCount ?? 0),
  }));
  // Analytics API（権限があれば）
  try {
    const start = "2020-01-01";
    const end = new Date().toISOString().slice(0, 10);
    const r = await get<any>(tk, `${YTA}?ids=channel==MINE&startDate=${start}&endDate=${end}&dimensions=video&metrics=views,averageViewDuration,averageViewPercentage,subscribersGained,likes,shares&sort=-views&maxResults=200`);
    const idx = Object.fromEntries(r.columnHeaders.map((c: any, i: number) => [c.name, i]));
    for (const row of r.rows ?? []) {
      const x = rows.find((y) => y.id === row[idx.video]);
      if (x) Object.assign(x, { avgDur: row[idx.averageViewDuration], avgPct: row[idx.averageViewPercentage], subs: row[idx.subscribersGained], shares: row[idx.shares] });
    }
    console.log("ANALYTICS: OK");
    try {
      const tr = await get<any>(tk, `${YTA}?ids=channel==MINE&startDate=${start}&endDate=${end}&dimensions=insightTrafficSourceType&metrics=views`);
      console.log("TRAFFIC:", JSON.stringify(tr.rows));
      const geo = await get<any>(tk, `${YTA}?ids=channel==MINE&startDate=${start}&endDate=${end}&dimensions=country&metrics=views&sort=-views&maxResults=8`);
      console.log("COUNTRY:", JSON.stringify(geo.rows));
    } catch (e) {
      console.log("TRAFFIC: N/A", String(e).slice(0, 120));
    }
  } catch (e) {
    console.log("ANALYTICS: N/A", String(e).slice(0, 160));
  }
  rows.sort((a, b) => b.views - a.views);
  mkdirSync("analytics", { recursive: true });
  writeFileSync("analytics/videos.json", JSON.stringify(rows, null, 1));
  for (const r of rows) {
    const extra = (r as any).avgPct !== undefined ? ` ret=${(r as any).avgPct?.toFixed?.(0)}% avg=${(r as any).avgDur}s subs+${(r as any).subs}` : "";
    console.log(`${String(r.views).padStart(7)} ${String(r.likes).padStart(4)}♥ ${String(r.comments).padStart(3)}c ${String(r.dur).padStart(3)}s ${r.published.slice(0, 10)} ${r.privacy.padEnd(8)} ${r.title}${extra}`);
  }
}

main().catch((e) => {
  console.error("ERROR:", e.message);
  process.exit(1);
});
