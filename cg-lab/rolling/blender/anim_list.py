import json
E = json.load(open(__import__("pathlib").Path(__file__).resolve().parent.parent / "edit.json"))
print(" ".join(str(f) for f in range(1, int(round(E["duration"] * E["fps"])) + 1)))
