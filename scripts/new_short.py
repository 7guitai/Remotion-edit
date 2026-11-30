"""ずんだもん＋四国めたんの縦型ショートを新しく作る（ひな形をコピーして登録する）。

使い方:
  python3 scripts/new_short.py <id>          例: python3 scripts/new_short.py notebooklm（縦型 1080×1920）
  python3 scripts/new_short.py <id> --wide   横動画（1920×1080）。コンポジション ID は <id>-wide

- src/shorts/<id>/ にひな形（script.json・theme.ts・scenes.tsx・Short.tsx など）をコピー
- src/shorts/index.ts に登録（コンポジション ID は <id>-short）
- すぐに `npx remotion studio` でプレビューできる（音声は generate_short_voice.py で後から作る）

ひな形の場所: .claude/skills/zunda-metan-short/templates/short/（縦）・templates/wide/（横）
"""

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = ROOT / ".claude" / "skills" / "zunda-metan-short" / "templates"
INDEX = ROOT / "src" / "shorts" / "index.ts"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    wide = "--wide" in sys.argv[1:]
    if len(args) != 1 or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", args[0]):
        raise SystemExit("使い方: python3 scripts/new_short.py <id> [--wide]（英小文字・数字・ハイフン）")
    sid = args[0]
    comp_id = f"{sid}-wide" if wide else f"{sid}-short"
    template = TEMPLATES / ("wide" if wide else "short")
    dest = ROOT / "src" / "shorts" / sid
    if dest.exists():
        raise SystemExit(f"{dest.relative_to(ROOT)} はもうあります")
    component = "".join(p.capitalize() for p in sid.split("-")) + "Short"
    const = sid.upper().replace("-", "_") + "_TIMELINE"

    shutil.copytree(template, dest)
    for f in dest.iterdir():
        if f.suffix in {".ts", ".tsx", ".json", ".txt"}:
            f.write_text(f.read_text(encoding="utf-8").replace("__ID__", sid).replace(f'"{sid}-short"', f'"{comp_id}"').replace("__Component__", component), encoding="utf-8")
    (ROOT / "public" / "shorts" / sid).mkdir(parents=True, exist_ok=True)

    index = INDEX.read_text(encoding="utf-8")
    index = index.replace(
        "// <new-short-imports>",
        f'import {{ {component} }} from "./{sid}/Short";\nimport {{ TIMELINE as {const} }} from "./{sid}/theme";\n// <new-short-imports>',
    )
    index = index.replace(
        "  // <new-short-entries>",
        f'  {{ id: "{comp_id}", component: {component}, durationInFrames: {const}.total'
        + (", width: 1920, height: 1080" if wide else "")
        + " },\n  // <new-short-entries>",
    )
    INDEX.write_text(index, encoding="utf-8")
    print(f"作成: src/shorts/{sid}/（コンポジション ID: {comp_id}・{'横 1920×1080' if wide else '縦 1080×1920'}）")
    print("次: script.json を書く → python3 scripts/generate_short_voice.py", sid, "→ npx remotion studio")


if __name__ == "__main__":
    main()
