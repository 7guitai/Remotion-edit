/**
 * 物理エンジンチャンネル（今から雑学チャンネル / zatsugaku）への YouTube アップローダー。
 * クラウドの Claude Code セッションからも動くよう、依存パッケージなし（fetch のみ）で書いている。
 *
 * 認証情報はリポジトリに置かず、環境変数から読む（このリポジトリは公開）:
 *   YT_CLIENT_ID / YT_CLIENT_SECRET（共通）
 *   YT_REFRESH_TOKEN（zatsugaku）/ YT_REFRESH_TOKEN_MATH / YT_REFRESH_TOKEN_CHOKOTTO / YT_REFRESH_TOKEN_ZUNDAMON
 *   投稿先は --channel=zatsugaku|math|chokotto|zundamon（省略時 zatsugaku）
 *
 * 使い方:
 *   npm run upload -- --list
 *   npm run upload -- --video=out/x.mp4 --title="タイトル #Shorts" --description="..." [--privacy=private|unlisted|public]
 *   npm run upload -- --video=out/x.mp4 --title="..." --publish-at=2026-12-08T18:00:00+09:00
 *   オプション: --desc-file=path --tags=a,b --thumb=path --thumb-sec=1.5（-1 でサムネ設定なし）--category-id=28
 */
import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

/**
 * 投稿先チャンネル。--channel=<key> で選ぶ（省略時は zatsugaku）。
 * YT_CLIENT_ID / YT_CLIENT_SECRET は全チャンネル共通、リフレッシュトークンだけチャンネルごとに分ける。
 */
const CHANNELS: Record<string, { id: string; name: string; tokenEnv: string; tags: string[] }> = {
  zatsugaku: {
    id: "UCwPKeY7iZtT6VY32O0HGEew",
    name: "今から雑学チャンネル",
    tokenEnv: "YT_REFRESH_TOKEN",
    tags: ["物理エンジン", "シミュレーション", "雑学", "実験", "Shorts", "今から雑学"],
  },
  math: {
    id: "UC1m21DavOnE-FYIDX6UuPlw",
    name: "直感が裏切る数学",
    tokenEnv: "YT_REFRESH_TOKEN_MATH",
    tags: ["数学", "雑学", "Shorts"],
  },
  chokotto: {
    id: "UCIx-AuvNuqnkS3Ke4uGIW8Q",
    name: "ちょこっと日和",
    tokenEnv: "YT_REFRESH_TOKEN_CHOKOTTO",
    tags: ["Shorts"],
  },
  zundamon: {
    id: "UCKbSAw7GqfaZL0TxHw6D96A",
    name: "ずんだもんのAIノート",
    tokenEnv: "YT_REFRESH_TOKEN_ZUNDAMON",
    tags: ["ずんだもん", "AI", "Shorts"],
  },
};
type Channel = (typeof CHANNELS)[string];
const API = "https://www.googleapis.com/youtube/v3";
const UPLOAD_API = "https://www.googleapis.com/upload/youtube/v3";

type Args = Record<string, string | boolean>;

function parseArgs(argv: string[]): Args {
  const out: Args = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) continue;
    const eq = a.indexOf("=");
    if (eq > 0) {
      out[a.slice(2, eq)] = a.slice(eq + 1);
    } else if (i + 1 < argv.length && !argv[i + 1].startsWith("--")) {
      out[a.slice(2)] = argv[++i];
    } else {
      out[a.slice(2)] = true;
    }
  }
  return out;
}

function str(args: Args, key: string, fallback = ""): string {
  const v = args[key];
  return typeof v === "string" ? v : fallback;
}

async function getAccessToken(channel: Channel): Promise<string> {
  const { YT_CLIENT_ID, YT_CLIENT_SECRET } = process.env;
  const YT_REFRESH_TOKEN = process.env[channel.tokenEnv];
  if (!YT_CLIENT_ID || !YT_CLIENT_SECRET || !YT_REFRESH_TOKEN) {
    throw new Error(
      `環境変数 YT_CLIENT_ID / YT_CLIENT_SECRET / ${channel.tokenEnv} が未設定です。` +
        "クラウド環境の設定（Environment variables）に登録してください。",
    );
  }
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: YT_CLIENT_ID,
      client_secret: YT_CLIENT_SECRET,
      refresh_token: YT_REFRESH_TOKEN,
      grant_type: "refresh_token",
    }),
  });
  const json = (await res.json()) as { access_token?: string; error?: string; error_description?: string };
  if (!res.ok || !json.access_token) {
    throw new Error(`アクセストークンの取得に失敗: ${res.status} ${json.error ?? ""} ${json.error_description ?? ""}`);
  }
  return json.access_token;
}

async function api<T>(token: string, url: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(url, {
    ...init,
    headers: { Authorization: `Bearer ${token}`, ...(init.headers ?? {}) },
  });
  const text = await res.text();
  if (!res.ok) throw new Error(`YouTube API ${res.status}: ${text.slice(0, 500)}`);
  return (text ? JSON.parse(text) : {}) as T;
}

async function getChannel(token: string, channel: Channel) {
  const r = await api<{ items: any[] }>(token, `${API}/channels?part=snippet,contentDetails&mine=true`);
  const ch = r.items?.[0];
  if (!ch) throw new Error("チャンネルが見つかりません");
  if (ch.id !== channel.id) {
    throw new Error(
      `想定外のチャンネルです: ${ch.snippet.title} (${ch.id})。${channel.tokenEnv} が ${channel.name} のトークンか確認してください。`,
    );
  }
  return ch;
}

async function listRecent(token: string, channel: Channel, max = 15) {
  const ch = await getChannel(token, channel);
  console.log(`Channel: ${ch.snippet.title} (${ch.id})`);
  const uploads = ch.contentDetails.relatedPlaylists.uploads;
  const pl = await api<{ items?: any[] }>(
    token,
    `${API}/playlistItems?part=contentDetails&playlistId=${uploads}&maxResults=${max}`,
  );
  const ids = (pl.items ?? []).map((it) => it.contentDetails.videoId);
  if (ids.length === 0) return console.log("(no videos)");
  const vids = await api<{ items: any[] }>(token, `${API}/videos?part=snippet,status&id=${ids.join(",")}`);
  for (const v of vids.items) {
    const priv = (v.status?.privacyStatus ?? "").padEnd(8);
    const when = (v.status?.publishAt || v.snippet?.publishedAt || "").padEnd(20);
    console.log(`  ${v.id} | ${priv} | ${when} | ${v.snippet.title}`);
  }
}

function findFfmpeg(): string[] {
  try {
    execFileSync("ffmpeg", ["-version"], { stdio: "ignore" });
    return ["ffmpeg"];
  } catch {
    // Remotion 同梱の ffmpeg を使う
    return ["npx", "remotion", "ffmpeg"];
  }
}

function extractThumbnail(video: string, sec: number): string {
  const out = path.join(tmpdir(), `${path.parse(video).name}_thumb.jpg`);
  const [cmd, ...pre] = findFfmpeg();
  execFileSync(
    cmd,
    [...pre, "-y", "-loglevel", "error", "-ss", sec.toFixed(2), "-i", video, "-frames:v", "1", "-q:v", "2", out],
    { stdio: "inherit", shell: process.platform === "win32" },
  );
  return out;
}

async function waitForProcessing(token: string, id: string, timeoutMs = 10 * 60_000): Promise<boolean> {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    const r = await api<{ items: any[] }>(token, `${API}/videos?part=processingDetails,status&id=${id}`);
    const v = r.items?.[0];
    const ps = v?.processingDetails?.processingStatus;
    if (ps === "succeeded" || v?.status?.uploadStatus === "processed") return true;
    if (ps === "failed" || v?.status?.uploadStatus === "failed" || v?.status?.uploadStatus === "rejected") return false;
    await new Promise((r) => setTimeout(r, 10_000));
  }
  return false;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const key = str(args, "channel", "zatsugaku");
  const channel = CHANNELS[key];
  if (!channel) throw new Error(`--channel が不正: ${key}（${Object.keys(CHANNELS).join(" / ")}）`);
  const token = await getAccessToken(channel);

  if (args.list) return listRecent(token, channel);

  const videoArg = str(args, "video");
  if (!videoArg) throw new Error("--video が必要です（一覧だけなら --list）");
  const video = path.resolve(videoArg);
  if (!existsSync(video)) throw new Error(`動画が見つかりません: ${video}`);

  let title = str(args, "title").trim();
  let description = str(args, "description").trim();
  const descFile = str(args, "desc-file");
  if (descFile) {
    const lines = readFileSync(descFile, "utf-8").split(/\r?\n/);
    if (!title && lines.length) title = lines[0].trim();
    if (!description && lines.length > 1) description = lines.slice(1).join("\n").trim();
  }
  if (!title) throw new Error("タイトルが必要です（--title か --desc-file）");
  title = title.slice(0, 100);

  const tags = (str(args, "tags") || channel.tags.join(","))
    .split(",")
    .map((t) => t.trim())
    .filter(Boolean);
  const publishAtRaw = str(args, "publish-at").trim();
  let publishAt: string | undefined;
  if (publishAtRaw) {
    const d = new Date(publishAtRaw);
    if (Number.isNaN(d.getTime())) throw new Error(`--publish-at の形式が不正: ${publishAtRaw}`);
    if (d.getTime() <= Date.now()) throw new Error(`--publish-at が過去の日時です: ${publishAtRaw}`);
    publishAt = d.toISOString().replace(/\.\d{3}Z$/, "Z");
  }
  const privacy = publishAt ? "private" : str(args, "privacy", "private");
  if (!["private", "unlisted", "public"].includes(privacy)) throw new Error(`--privacy が不正: ${privacy}`);

  await getChannel(token, channel); // 投稿先チャンネルの確認

  const body = {
    snippet: {
      title,
      description,
      tags,
      categoryId: str(args, "category-id", "28"),
      defaultLanguage: "ja",
      defaultAudioLanguage: "ja",
    },
    status: { privacyStatus: privacy, selfDeclaredMadeForKids: false, ...(publishAt ? { publishAt } : {}) },
  };

  const size = statSync(video).size;
  console.log(`Uploading to ${channel.name} (${key}): ${path.basename(video)} (${(size / 1e6).toFixed(1)} MB)`);
  const init = await fetch(`${UPLOAD_API}/videos?uploadType=resumable&part=snippet,status`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json; charset=UTF-8",
      "X-Upload-Content-Type": "video/mp4",
      "X-Upload-Content-Length": String(size),
    },
    body: JSON.stringify(body),
  });
  const location = init.headers.get("location");
  if (!init.ok || !location) throw new Error(`アップロード開始に失敗: ${init.status} ${(await init.text()).slice(0, 500)}`);

  const put = await fetch(location, {
    method: "PUT",
    headers: { "Content-Type": "video/mp4", "Content-Length": String(size) },
    body: readFileSync(video),
  });
  const putText = await put.text();
  if (!put.ok) throw new Error(`アップロードに失敗: ${put.status} ${putText.slice(0, 500)}`);
  const id = JSON.parse(putText).id as string;

  console.log(`UPLOADED_ID: ${id}`);
  console.log(`URL: https://youtube.com/shorts/${id}`);
  console.log(publishAt ? `SCHEDULED_UTC: ${publishAt}` : `PRIVACY: ${privacy}`);

  const thumbSec = Number(str(args, "thumb-sec", "1.5"));
  let thumb = str(args, "thumb") ? path.resolve(str(args, "thumb")) : "";
  if (!thumb && thumbSec >= 0) thumb = extractThumbnail(video, thumbSec);
  if (!thumb || !existsSync(thumb)) return;

  console.log("Waiting for YouTube processing before setting thumbnail...");
  console.log(`PROCESSING_OK: ${await waitForProcessing(token, id)}`);
  const mime = thumb.toLowerCase().endsWith(".png") ? "image/png" : "image/jpeg";
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      await api(token, `${UPLOAD_API}/thumbnails/set?videoId=${id}&uploadType=media`, {
        method: "POST",
        headers: { "Content-Type": mime },
        body: readFileSync(thumb),
      });
      console.log("THUMBNAIL_SET: OK");
      return;
    } catch (e) {
      console.log(`THUMB_RETRY ${attempt}/3: ${(e as Error).message}`);
      await new Promise((r) => setTimeout(r, 10_000));
    }
  }
}

main().catch((e) => {
  console.error(`ERROR: ${(e as Error).message}`);
  process.exit(1);
});
