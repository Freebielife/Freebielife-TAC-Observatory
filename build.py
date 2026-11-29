"""Bundle a configured, independent observatory into one HTML file."""
import base64
import json
from pathlib import Path
from scripts.icon_pack import embedded_script
from scripts.snapshot_codec import encode, decode, offline_seed

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
template = (WEB / "page.html").read_text()
for marker, filename in (
    ("/*LOADER*/", "snapshot-loader.js"),
    ("/*MARKET_CAP*/", "market-cap.js"),
    ("/*STYLE*/", "style.css"),
    ("/*APP*/", "app.js"),
):
    content = (WEB / filename).read_text()
    if filename == "style.css":
        content += "\n" + (WEB / "telegram-taste.css").read_text()
    template = template.replace(marker, content)
template = template.replace("/*ICONS*/", embedded_script())
if (WEB / "project-logo.webp").exists():
    art = "data:image/webp;base64," + base64.b64encode((WEB / "project-logo.webp").read_bytes()).decode("ascii")
else:
    art = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMjggMTI4Ij48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImciPjxzdG9wIHN0b3AtY29sb3I9IiMyNzdjZDIiLz48c3RvcCBvZmZzZXQ9IjEiIHN0b3AtY29sb3I9IiMxNDJhNGUiLz48L2xpbmVhckdyYWRpZW50PjwvZGVmcz48cmVjdCB3aWR0aD0iMTI4IiBoZWlnaHQ9IjEyOCIgcng9IjMyIiBmaWxsPSJ1cmwoI2cpIi8+PHRleHQgeD0iNjQiIHk9IjcyIiB0ZXh0LWFuY2hvcj0ibWlkZGxlIiBmb250LXNpemU9IjM2IiBmb250LWZhbWlseT0ic3lzdGVtLXVpIiBmb250LXdlaWdodD0iODAwIiBmaWxsPSIjZTdmNWZmIj5UQUM8L3RleHQ+PC9zdmc+'
background = "data:image/svg+xml;base64," + base64.b64encode(
    b'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120">'
    b'<rect width="120" height="120" fill="#090e18"/>'
    b'<path d="M0 0L120 120M120 0L0 120" stroke="#25415a" stroke-opacity=".3"/>'
    b'</svg>').decode("ascii")
if (WEB / "project-background.webp").exists():
    background = "data:image/webp;base64," + base64.b64encode(
        (WEB / "project-background.webp").read_bytes()).decode("ascii")
template = template.replace("__PROJECT_ART__", art).replace("__PROJECT_BG__", background)
snapshot = json.loads((ROOT / "data/snapshot.json").read_text())
payload = encode(snapshot).replace("<", r"\u003c")
assert decode(payload) == snapshot
result = template.replace("__SNAPSHOT__", payload)
if len(result.encode("utf-8")) > 2200000:
    for row_limit in (20000, 10000, 5000, 2500, 1000, 500, 100):
        seed = offline_seed(snapshot, row_limit)
        payload = encode(seed).replace("<", r"\u003c")
        assert decode(payload) == seed
        result = template.replace("__SNAPSHOT__", payload)
        if len(result.encode("utf-8")) <= 2200000:
            break

if any(x in result for x in ("/*APP*/", "/*STYLE*/", "/*LOADER*/", "/*MARKET_CAP*/",
                             "__PROJECT_ART__", "__PROJECT_BG__", "__BADGE_")):
    raise ValueError("Unresolved template marker")
size = len(result.encode("utf-8"))
print(f"HTML bytes: {size}")
if size > 2500000:
    raise ValueError(f"HTML size {size} exceeds 2500000; last good index.html retained")
temporary = ROOT / "index.html.tmp"
temporary.write_text(result, encoding="utf-8")
temporary.replace(ROOT / "index.html")
