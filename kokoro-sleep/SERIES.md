# 夜の心理学シリーズ（ちょこっと日和・60分睡眠動画）運用メモ

- 公開: 毎週 月・水・土 20:00 JST（予約公開）。制作は前日（日・火・金）にクラウドで行う。
- 再生リスト: PLIumCLX7PpmE「【睡眠導入・聞き流し60分】夜の心理学シリーズ」（公開）。新作は必ず追加。
- 定期タスク（日・火・金 13:41 JST）が翌日分を作る。**翌日 20:00 にシリーズ動画がすでに予約済みならスキップ**して一言報告だけする。
- 20時枠は Zenbook の自動投稿（Drive `動画制作/v2アップ待ち` の横動画）と同じ枠。アップ前に、同じ日の 20:00 JST に予約済み動画がないか、v2アップ待ち直下に横動画が待っていないか確認する（Drive コネクタが無いときは YouTube の予約一覧だけで判断してよい）。

## 公開済み・予約済み
| # | id | テーマ | YouTube | 公開 |
|---|----|-------|---------|------|
| 1 | sleep-overthinking-60min | 考えごとが止まらない夜に | 3d1k7Ag_8UI | 12/9 |
| 2 | sleep-kizukai-60min | 人に気を使いすぎて疲れた夜に | qoqvhBrkIA8 | 12/10 (木) 20:00 |
| 3 | sleep-isshukan-60min | がんばりすぎた一週間の終わりに | 71VB8DpkLys | 12/12 (土) 20:00 |
| 4 | sleep-yonaka-60min | 夜中に目が覚めても大丈夫 | jTG5e4X6wKc | 12/14 (月) 20:00 |
| 5 | sleep-netsuke-60min | 寝つけなくても大丈夫 | 6KirM8QCx5w | 12/16 (水) 20:00 |
| 6 | sleep-asai-60min | 眠りが浅いと感じる夜に | hHDx6IWpFZU | 12/19 (土) 20:00 |
| 7 | sleep-hayaoki-60min | 朝早く目が覚めても大丈夫 | slvakS1OvxI | 12/21 (月) 20:00 |
| 8 | sleep-sabishii-60min | ひとりの夜がさみしいときに | l8B3H-7JkB8 | 12/23 (水) 20:00 |

**12/15時点**: 第4弾（上位テーマ）は公開18時間で96回、第2・3弾の3〜4倍 → 方針は有効。台本は初稿で約8,000字になりがちなので、最初から1章25行・合計10,000字以上を目安に書く。

**テーマ選びの学び（12/13）**: 第1弾は再生の93%が「関連動画」から。ひととき心理学の98万回動画とほぼ同じテーマ・言い回しだったため、その横に表示された。第2弾（気疲れ）は関連動画からの流入がほぼなし。→ 新作は、伸びている睡眠心理学動画（YouTube API の search で `睡眠導入 心理学 聞き流し` を order=viewCount、直近半年）の上位テーマ・キーワードに寄せる（タイトルの丸写しはしない）。上位例: 夜中に目が覚めても大丈夫(168万) / 寝つけなくても大丈夫(82万) / 考えごとが止まらない夜(98万・70万) / 眠りが浅い・眠った気がしない朝(50万・34万) / 朝早く目が覚めても大丈夫(41万) / 人に気をつかって疲れた夜(28万)。「50代からの」を付けた動画も多い。

**12/22 再検索の上位（未使用）**: 年をとる不安で眠れない夜に(17万) / 疲れているのに眠れない夜に(15万) / 冬の朝布団から出られなくても大丈夫(10万) / 夜中のトイレのあとも眠れる(8.6万) / やさしい人ほど夜にどっと疲れる(25万)。12/22時点の再生: 第5弾40・第6弾34・第7弾29（関連動画の伸びは数日で止まる）。

テーマ候補（未使用）: 自分を責めてしまう夜に / 将来が不安な夜に / 人間関係に疲れた日曜の夜に / 誰にも言えない悩みがある夜に / 家族のことで心がざわつく夜に / 失敗を引きずっている夜に / がんばる理由がわからなくなった夜に。過去回と章の中身（研究・比喩）が重ならないようにする。

## クラウドでの作り方（1本 約1.5時間、うちレンダリング約40分）
1. `sudo dockerd &` → `sudo docker run -d --network host voicevox/voicevox_engine:cpu-latest`（`curl localhost:50021/version` で確認。エンジン無しだと web API に落ちて遅く、声も変わるので必ず確認）
2. 台本は `episodes/<id>.txt` に書く（書式は `scripts/txt_to_episode.py` 冒頭）。20章、1章 18〜25行、合計 約11,000字が目安。字幕1行28字以内。
3. `python3 -I scripts/txt_to_episode.py episodes/<id>.txt episodes/sleep-overthinking-60min.json episodes/<id>.json`
4. `python3 scripts/fetch_and_voice.py --script episodes/<id>.json` → 合計 57〜60分か確認。足りなければ行を足すか `!outroSeconds`（音楽だけの時間、360〜480）で調整し、概要文の「最後のN分間」も合わせる。
5. サムネは「A 定番型」（12/11 ユーザー採用）: 台本に `!thumbCatch: <下の黄色い安心ワード 12字前後、例: 人に合わせなくていい / 考えすぎる夜も大丈夫>` を書き、`python3 -I scripts/make_thumb_a.py --script episodes/<id>.json` → `out/<id>/<id>-thumbnail-a.jpg` をアップの --thumb に使う。写真は明るめ・暖色のものを選ぶ。
6. `nohup python3 scripts/build_sleep_video.py --script episodes/<id>.json &`（約40分）→ サムネとコンタクトシート確認、`ffmpeg -v error -i out/<id>/<id>.mp4 -f null -`
7. アップ: デフォルトブランチの `physics-lab/scripts/upload-youtube.ts` を取り出して `node --experimental-strip-types upload-youtube.ts --channel=chokotto --video=... --desc-file=(1行目タイトル+概要欄) --tags=... --category-id=22 --thumb=...png --publish-at=YYYY-MM-DDT20:00:00+09:00`
8. 再生リストに追加、mp4 を video-files ブランチに分割保存、この表を更新してコミット。
- 概要欄の目次の直前に再生リストへのリンク（▼ 夜の心理学シリーズ…）を入れる。
