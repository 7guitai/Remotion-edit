---
name: zatsugaku-video
description: YouTube「今から雑学チャンネル」の3DCG物理ショート（何個で〜？）と、ずんだもん×めたんの実験クイズロングを作るときに使う。「雑学ショート」「3DCGの実験動画」など。
---
# 今から雑学チャンネル

木の机のある明るい部屋を Blender Cycles で描き、「何個で〜？」を段階的に見せる。道具は `cg-lab/`。
2026-12-14 からユーザーの希望で制作を止めている。頼まれた1本だけを作り、毎日投稿は再開しない。

## ショートの型（15〜25秒、縦、ナレーションなし）
- 題名は「○○何個で〜？」。画面の上に問いを1行と数字、下20%は空ける。
- 1コマ目から動く。4〜6段階で増やし、見せ場は最後。最後のコマから冒頭へ自然につながる。
- 段ごとにカットで切り替える。ぶつかる瞬間、つぶれる瞬間だけスロー。
- 主役は物の音。段が上がるごとに音程を上げる。BGMは小さく（0.13倍）。
- 解説や「あなたは何個だと思いましたか？」は入れない。部屋は共通のものを使い、屋外や three.js にしない。
- 強さや個数は計算か実測の資料で決め、条件を概要欄に書く。

見本: `pasta`・`tissue`（段ごとのカット）、`polygon`（転がる）、`ballstack`（はねる）、`cups`（つぶれる）、`marbles`（たくさんの剛体）。

### 手順（一番上で `. .agents/env.sh` をしてから）
1. `bash .agents/prepare.sh zatsugaku`、`bash .agents/upload.sh list zatsugaku` でかぶりを見る。
2. `cg-lab/pasta` を `cg-lab/<id>` に写す（`node_modules` `render` `out` `assets` は除く）。中の `pasta` という名前を全部 `<id>` に変える。
   書き換える所: `plan.py`（段と時刻）、`blender/_parts/main.py`（物と動き）、`audio/make_audio.py`（音）、`remotion/src/`（文字）、`tools/make_thumb.py`、`description.txt`。
   `blender/build_scene.py` は `tools/assemble.py` が `cardhouse` の部屋と合わせて自動で作るので、直接書かない。
3. **下見**: `python3 plan.py && python3 tools/assemble.py && bash tools/download_assets.sh`、`~/.cache/blender/blender -b -P blender/build_scene.py -- --spp=16`。
   各段の数コマだけ小さく描いて構図を見る（`blender/render_batch.py -- 出力先 コマ番号の一覧ファイル`）。1コマ十数秒かかる。
4. **本番の絵はColabのGPUで描く**（このリモート環境では何時間もかかる）。
   - `python3 -m pip install google-colab-cli keyrings.alt`、`export PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring`
   - 新しい会話ではログインが切れている。`colab sessions` が出すURLをユーザーに開いてもらい、認証コードを入れる。コードやトークンをファイルに残さない。
   - `bash cg-lab/pack_colab.sh <id>` → `colab new -s x --gpu L4` → `render/src.tgz` と `tools/colab_render.sh` を `/content/` に送り、`nohup` で実行 → `/content/progress.log` を見る → `/content/frames.mp4` を持ち帰る → **必ず `colab stop`**。
   - 目安は1本で45分、約2ユニット。L4は同時に1台まで。細かい引数は `colab --help` で確かめる。
   - Colabを使えないときは、`src.tgz` と手順を渡して止まる。粗い絵で完成扱いにしない。
5. `bash cg-lab/finish_short.sh <id> frames.mp4` → `cg-lab/<id>/out/<id>.mp4`。
6. 描いたコマから `python3 tools/make_thumb.py render/full/fXXXX.png` でサムネを作る。
7. `bash .agents/upload.sh zatsugaku cg-lab/<id>/out/<id>.mp4 "題名 #Shorts" cg-lab/<id>/description.txt cg-lab/<id>/out/thumbnail.jpg`

`marbles/sim/sim_rb.py` の剛体計算だけは `pip install bpy` が要る。計算済みの結果は `data/sim.npz` にある。

## 実験クイズのロング（横、2分半〜6分）
`cg-lab/long-count3` が最新の見本。ずんだもん（3）のボケと、めたん（2）のツッコミ。実験映像はショートで描いたコマを使うので、先にその2〜3本の `render/full/` が要る。

1. `bash .agents/prepare.sh zatsugaku-long`（立ち絵、効果音、BGM）。
2. `cg-lab/long-count3` を写し、`build_script2.py` に台本を書く → `script2.json`。
3. `python3 audio/voice2.py` → `python3 plan2.py` → 使うショートごとに `BG=0 python3 ../<ショート>/audio/make_audio.py`（実験の音だけ）→ `python3 audio/make_audio2.py`。
4. `remotion/public/<ショート>` を `../../../<ショート>/render/full` へのリンクにし、`audio/out/mix2.wav` を `remotion/public/audio/` に**コピー**する（リンクだと読めない）。
5. `cd remotion && npm install && npx remotion render Comic ../out/raw.mp4 --concurrency=4` → loudnorm -14 LUFS。サムネは `npx remotion still Thumb`。

効いた工夫:
- 冒頭で答えを見せない。予想の時間は映像を止める。結果のカードは映像の決定的な瞬間に合わせ、声を0.5〜0.8秒遅らせて実験の音を先に聞かせる。
- 実験映像の開始は段の頭より0.04〜0.06秒あとにする。ちょうどだと前の段の絵が1コマ出る。
- 字幕は2行まで。字幕を言い換えたら読みもそろえる。効果音は小さく。
