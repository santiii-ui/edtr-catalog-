"""Validates pool.json and writes catalog.json, the file the edtr. app reads.
Runs weekly in GitHub Actions (no one needs to touch it) and on every edit.
'Trending' and 'New' rotate by ISO week so the app shows fresh picks each week.
Standard library only."""
import datetime, hashlib, json, pathlib, sys

SHAPES = {"none", "linear", "circle", "heart", "star", "diamond", "blinds", "clock", "doors", "noise", "luma"}
MOTIONS = {"none", "slide", "push", "zoom", "spin", "whip", "cube", "curl", "stretch", "flip"}
FX = {"blur", "glitch", "rgbSplit", "flash", "lightLeak", "filmBurn", "ripple", "pixelate", "shake"}
XFADE = {"fade", "fadefast", "fadeslow", "fadeblack", "fadewhite", "dissolve", "pixelize", "radial", "circleopen",
         "circleclose", "vertopen", "vertclose", "horzopen", "horzclose", "hlslice", "hrslice", "vuslice", "vdslice",
         "wipeleft", "wiperight", "wipeup", "wipedown", "slideleft", "slideright", "slideup", "slidedown",
         "smoothleft", "smoothright", "smoothup", "smoothdown", "zoomin", "squeezeh", "squeezev", "distance"}
GRADE_KEYS = {"exposure": (-2, 2), "contrast": (-100, 100), "saturation": (-100, 100), "vibrance": (-100, 100),
              "temperature": (-100, 100), "tint": (-100, 100), "highlights": (-100, 100), "shadows": (-100, 100),
              "fade": (0, 100), "grain": (0, 100), "vignette": (0, 100)}

def fail(msg):
    print("ERROR:", msg); sys.exit(1)

def check(pool):
    ids = set()
    for t in pool["transitions"]:
        i = t["id"]
        if i in ids: fail(f"duplicate id {i}")
        ids.add(i)
        if not 100 <= t["durationMs"] <= 3000: fail(f"{i}: durationMs out of range")
        if t["mask"]["shape"] not in SHAPES: fail(f"{i}: unknown mask shape")
        if t["motion"]["type"] not in MOTIONS: fail(f"{i}: unknown motion")
        for k, v in t["fx"].items():
            if k not in FX: fail(f"{i}: unknown fx {k}")
            if k != "flash" and not 0 <= v <= 1: fail(f"{i}: fx {k} must be 0..1")
        if t["export"]["xfade"] not in XFADE: fail(f"{i}: unknown FFmpeg xfade")
    for f in pool["filters"]:
        i = f["id"]
        if i in ids: fail(f"duplicate id {i}")
        ids.add(i)
        for k, v in f["grade"].items():
            if k in GRADE_KEYS:
                lo, hi = GRADE_KEYS[k]
                if not lo <= v <= hi: fail(f"{i}: {k} out of range")
            elif k in ("splitShadows", "splitHighlights"):
                if not (0 <= v[0] <= 360 and 0 <= v[1] <= 100): fail(f"{i}: {k} bad")
            elif k == "lut":
                if not (v["url"].startswith("https://") and len(v["sha256"]) == 64 and v.get("licence") in ("CC0", "MIT", "Apache-2.0", "CC-BY-4.0")):
                    fail(f"{i}: lut needs https url, sha256 and an allowed licence")
            else: fail(f"{i}: unknown grade key {k}")

def pick(items, week, n, salt):
    ranked = sorted(items, key=lambda x: hashlib.sha256(f"{salt}{week}{x['id']}".encode()).hexdigest())
    popular = [x for x in ranked if "popular" in x["tags"]]
    rest = [x for x in ranked if "popular" not in x["tags"]]
    return [x["id"] for x in (popular[: n // 2] + rest)[:n]]

def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    pool = json.loads((root / "pool.json").read_text())
    if pool.get("schema") != 1: fail("schema must be 1")
    check(pool)
    today = datetime.date.today()
    week = f"{today.isocalendar()[0]}-W{today.isocalendar()[1]:02d}"
    cat = {"schema": 1, "week": week, "minAppVersion": "1.0.0",
           "trending": {"transitions": pick(pool["transitions"], week, 8, "t"), "filters": pick(pool["filters"], week, 6, "f")},
           "new": {"transitions": pick(pool["transitions"], week, 4, "nt"), "filters": pick(pool["filters"], week, 3, "nf")},
           "transitions": pool["transitions"], "filters": pool["filters"]}
    (root / "catalog.json").write_text(json.dumps(cat, indent=1) + "\n")
    print("catalog.json OK for", week, "-", len(cat["transitions"]), "transitions,", len(cat["filters"]), "filters")

main()
