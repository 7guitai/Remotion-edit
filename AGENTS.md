# このリポジトリで動画を作るエージェントへ

YouTube動画を作るためのリポジトリ。頼まれたチャンネルの手順書を**必ず最初に読み**、その手順で進める。

| チャンネル | 手順書 | 道具 | アップロード |
|---|---|---|---|
| ちょこっと日和 | `.agents/skills/chokotto-short/SKILL.md` | `chokotto/` | `bash chokotto/upload.sh` |
| 直感が裏切る数学（AIの解説ショート） | `.agents/skills/ai-short/SKILL.md` | `hf-shorts/` | `bash .agents/upload.sh math` |
| 直感が裏切る数学（ほかのショートとロング） | `.agents/skills/math-video/SKILL.md` | `math-3d/`（ショートの標準） `src/math-shorts/` `dsa-explainer/` | `bash .agents/upload.sh math` |
| ずんだもんのAIノート | `.agents/skills/zundamon-ainote/SKILL.md` | `zundamon/` | `bash .agents/upload.sh zundamon` |
| 今から雑学チャンネル | `.agents/skills/zatsugaku-video/SKILL.md` | `cg-lab/` | `bash .agents/upload.sh zatsugaku` |
| コノハのAI工作室 | `.agents/skills/konoha-explainer/SKILL.md` | `explainer/` | なし（チャンネル未開設） |

「ショート作って」だけでチャンネル名が無ければ、ちょこっと日和のこと。「AIの解説ショート」「AIの新しいモデルの紹介」は、直感が裏切る数学の `ai-short`。

- 返事は日本語。結論から短く書く。
- 頼まれた本数だけ作る。頼まれていないチャンネルの動画を作ったり、毎日投稿を始めたりしない。
- 準備は `bash .agents/prepare.sh <名前>`（ちょこっと日和は自動の準備だけで足りる）。Remotion を使う前に `. .agents/env.sh`。
- 立ち絵、いらすとや、BGM、効果音、背景、録画、声、完成動画はコミットしない（再配布できない。このリポジトリは公開）。立ち絵などは非公開の素材リポジトリの zip から入る。
- APIキーやトークンをファイル、コミット、返事に書かない。環境変数から読むだけにする。
- YouTubeの動画を消さない。公開・公開予約は、ユーザーがその動画を見てOKと言ってから。それまでは非公開で上げる。
- 作業は新しいブランチで行い、既定のブランチへ直接 push しない。
- `hyperframes/` `story-kit-v2/` と、`src/episodes/` は古い版なので使わない。物理エンジンのショートは `physics-lab/README.md`。
