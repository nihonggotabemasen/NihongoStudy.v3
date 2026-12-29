#!/usr/bin/env python3
"""Generate Indonesian fallbacks for unmatched vocabulary and enrich JLPT grammar data.
Translations are machine-generated; review before treating as authoritative.
"""
import json, pathlib, time, urllib.parse, urllib.request, re, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
SEP="ZXQITEMSEPZXQ"
TRANSLATION_DISABLED=False

def translate_batch(items):
    """Translate in small batches with retries; never silently label English as Indonesian."""
    if not items: return []
    payload=(" "+SEP+" ").join(str(x).replace(SEP," ") for x in items)
    url="https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=id&dt=t&q="+urllib.parse.quote(payload)
    last_error=None
    for attempt in range(5):
        try:
            req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
            data=json.loads(urllib.request.urlopen(req,timeout=30).read().decode("utf-8"))
            out="".join(part[0] for part in data[0] if part and part[0])
            pieces=[x.strip(" \\n") for x in out.split(SEP)]
            if len(pieces)==len(items):
                time.sleep(0.35)
                return pieces
            raise ValueError("translation response did not preserve item boundaries")
        except Exception as e:
            last_error=e
            wait=min(2**attempt*2,30)
            print("Translation retry",attempt+1,"in",wait,"seconds:",str(e),flush=True)
            time.sleep(wait)
    raise RuntimeError("Indonesian translation failed after retries: "+str(last_error))

# Vocabulary: only fill the entries that have no JP-ID dictionary match.
gloss=json.loads((ROOT/"data/id-glosses.json").read_text(encoding="utf-8"))
for level in ["n1","n2","n3","n4","n5"]:
    path=ROOT/(level+".json")
    rows=json.loads(path.read_text(encoding="utf-8"))
    missing=[x for x in rows if not gloss.get(x.get("word","")+"|"+x.get("reading",""))]
    for start in range(0,len(missing),20):
        batch=missing[start:start+20]
        source=["; ".join(x.get("meanings",[])) for x in batch]
        translated=translate_batch(source)
        for item,meaning in zip(batch,translated):
            item["meaning_id"]=meaning
    if missing:
        path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(level, "fallbacks:",len(missing),flush=True)

# Vocabulary: translate every available example sentence for offline Indonesian study.
for level in ["n1", "n2", "n3", "n4", "n5"]:
    path = ROOT / (level + ".json")
    rows = json.loads(path.read_text(encoding="utf-8"))
    tasks = []
    for item in rows:
        for i, example in enumerate(item.get("examples", [])):
            if example.get("en") and (not example.get("id") or example.get("id","").strip().lower()==example.get("en","").strip().lower()):
                tasks.append((item, i, example["en"]))
    for start in range(0, len(tasks), 25):
        batch = tasks[start:start+25]
        translated = translate_batch([x[2] for x in batch])
        for (item, index, _), value in zip(batch, translated):
            item["examples"][index]["id"] = value
    if tasks:
        path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(level, "vocabulary example sentences translated:", len(tasks), flush=True)

# Grammar: translate the formation, explanatory notes and all example sentences.
for level in ["n5","n4","n3","n2","n1"]:
    path=ROOT/"data"/"grammar"/(level+".json")
    rows=json.loads(path.read_text(encoding="utf-8"))
    tasks=[]
    for g in rows:
        g["_translation_tasks"]=[]
        if g.get("meaning") and (not g.get("meaning_id") or g.get("meaning_id","").strip().lower()==g.get("meaning","").strip().lower()): g["_translation_tasks"].append(("meaning_id",g["meaning"]))
        if g.get("formation") and (not g.get("formation_id") or g.get("formation_id","").strip().lower()==g.get("formation","").strip().lower()): g["_translation_tasks"].append(("formation_id",g["formation"]))
        if g.get("notes") and (not g.get("notes_id") or g.get("notes_id","").strip().lower()==g.get("notes","").strip().lower()): g["_translation_tasks"].append(("notes_id",g["notes"]))
        for i,e in enumerate(g.get("examples",[])):
            if e.get("en") and (not e.get("id") or e.get("id","").strip().lower()==e.get("en","").strip().lower()): g["_translation_tasks"].append((f"example_{i}",e["en"]))
        tasks.extend((g,key,value) for key,value in g["_translation_tasks"])
    for start in range(0,len(tasks),20):
        batch=tasks[start:start+20]
        results=translate_batch([x[2] for x in batch])
        for (g,key,_),value in zip(batch,results):
            if key.startswith("example_"):
                g["examples"][int(key.split("_")[1])]["id"]=value
            else:
                g[key]=value
    for g in rows: g.pop("_translation_tasks",None)
    path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(level,"grammar patterns:",len(rows),"translated fields:",len(tasks),flush=True)
