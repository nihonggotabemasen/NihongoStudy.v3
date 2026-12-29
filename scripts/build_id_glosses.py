#!/usr/bin/env python3
"""Build a compact Japanese->Indonesian gloss map for this app from Jitendex JP-ID."""
import json, pathlib, urllib.request, zipfile, tempfile, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
LEVELS = ["n5", "n4", "n3", "n2", "n1"]
TARGETS = set()
for level in LEVELS:
    data = json.loads((ROOT / f"{level}.json").read_text(encoding="utf-8"))
    for item in data:
        TARGETS.add((item.get("word", ""), item.get("reading", "")))

URL = "https://github.com/philiaspaceai/jitendex-jp-id/releases/latest/download/jitendex-jp-id.zip"
def collect(node, out):
    if isinstance(node, str):
        value = re.sub(r"\\s+", " ", node).strip()
        if value and len(value) > 1 and not value.startswith(("http://", "https://")):
            out.append(value)
    elif isinstance(node, list):
        for value in node: collect(value, out)
    elif isinstance(node, dict):
        for key in ("content", "text", "title", "description"):
            if key in node: collect(node[key], out)

with tempfile.TemporaryDirectory() as tmp:
    archive = pathlib.Path(tmp) / "jitendex.zip"
    print("Downloading Jitendex JP-ID…", flush=True)
    urllib.request.urlretrieve(URL, archive)
    result = {}
    with zipfile.ZipFile(archive) as zf:
        banks = [n for n in zf.namelist() if re.search(r"term_bank_\\d+\\.json$", n)]
        if not banks: raise SystemExit("No Yomitan term banks found in dictionary archive")
        for name in banks:
            print("Reading", name, flush=True)
            rows = json.loads(zf.read(name))
            for row in rows:
                if not isinstance(row, list) or len(row) < 6: continue
                expression, reading = str(row[0]), str(row[1])
                key = (expression, reading)
                if key not in TARGETS: continue
                parts = []
                collect(row[5], parts)
                # Preserve order while removing duplicate fragments.
                unique = list(dict.fromkeys(parts))
                if unique:
                    result[expression + "|" + reading] = unique[:24]
    if len(result) < 100:
        raise SystemExit(f"Only {len(result)} matching Indonesian entries found; refusing to write incomplete data")
    output = ROOT / "data" / "id-glosses.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {len(result)} Indonesian vocabulary entries to {output}", flush=True)
