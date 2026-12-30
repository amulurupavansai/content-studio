"""Rebuild coverage.json after adding or changing a font here. Needs: pip install fonttools brotli"""
import glob, json, os
from fontTools.ttLib import TTFont

here = os.path.dirname(os.path.abspath(__file__))
cps = sorted(set().union(*(TTFont(f).getBestCmap() for f in glob.glob(os.path.join(here, "*.woff2")))))
ranges = []
for c in cps:
    if ranges and c == ranges[-1][1] + 1:
        ranges[-1][1] = c
    else:
        ranges.append([c, c])
with open(os.path.join(here, "coverage.json"), "w") as f:
    json.dump({"note": "code points the bundled fonts can draw; rebuilt by tools/fonts/coverage.py", "ranges": ranges}, f)
