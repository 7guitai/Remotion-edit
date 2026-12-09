# 音だけで、ワイングラスは割れる？（共振）

ワイングラスをたたいて「自分の音」（520Hz）を見つけ、ちがう高さ（400Hz）では揺れないこと、ぴったり 520Hz で音を大きくすると揺れが積み重なって割れることを見せる 70 秒の縦動画。
後半は「共振がどこで使われているか」: クォーツ時計（32,768Hz）、ラジオの選局、こわい共振としてロンドンのミレニアム・ブリッジ（2000年、開通2日で閉鎖）。

| 手順 | コマンド |
|---|---|
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（グラスを割って Bullet で破片を計算 → data/shards.npy も書く） |
| 音 | `python3 audio/make_audio.py`（破片が机に落ちる時刻は data/shards.npy から） |
| Remotion 用データ | `python3 tools/export.py` → data/overlay.json（毎フレームの揺れ・周波数・音の大きさ） |
| 持ち出し用 | `blender -b data/resonance.blend -P blender/make_bundle.py`、list.txt は 1〜979 と 1531〜1680（H_use は静止画を使う） |
| レンダリング | Colab CLI（L4）。描けたフレームを 15 分ごとに render/full へ取り込む |
| 仕上げ | render/full → render/frames.mp4 → `bash tools/finish.sh` → out/resonance-short.mp4 |

しくみ:
- **揺れのモデル**（plan.py）: 共振の鋭さ Q≈600。400Hz では同じ 100dB でも揺れは 520Hz の約 1/245。
  520Hz では音の大きさを 78→104dB に上げ、揺れは音圧に比例して 0.37 秒の遅れでついていく。割れる限界に達したところで割れる。
- **見え方**: ふちが楕円にゆがむ (2,0) のモードをシェイプキーに。ストロボで見たように 1.6Hz でゆっくり、20 倍に拡大（画面に注記）。
- **割れ方**（blender/glass.py）: ボウルを 90 個のボロノイの破片に切り、Bullet で外向きに飛ばす。小さすぎる物体が苦手なので 10 倍の大きさで計算し、
  破片どうしは当てない（曲がった殻の凸包がはじめから重なるため）。脚は残る。
- **Remotion**: たたいた音のスペクトル、スピーカーの周波数と dB・グラスの揺れのメーター、ブランコと共振のグラフ、使われているところの図解（時計・ラジオ・橋）。

ナレーション: VOICEVOX:青山龍星
