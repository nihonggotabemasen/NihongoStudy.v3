#!/usr/bin/env python3
"""Generate Indonesian fallbacks for unmatched vocabulary and enrich JLPT grammar data using Argos.
Translations are machine-generated; review before treating as authoritative.
"""
import json, pathlib, time, re, sys
import argostranslate.package
import argostranslate.translate
# Argos' bundled legacy Stanza tokenizer checkpoints require the pre-2.6
# torch.load default. These model files come from the Argos package index.
import torch
_original_torch_load = torch.load
def _trusted_model_load(*args, **kwargs):
    kwargs["weights_only"] = False
    return _original_torch_load(*args, **kwargs)
torch.load = _trusted_model_load

ROOT=pathlib.Path(__file__).resolve().parents[1]

def setup_translation():
    """Install the open-source English-to-Indonesian model once per CI run."""
    installed = argostranslate.translate.get_installed_languages()
    en = next((x for x in installed if x.code == "en"), None)
    idn = next((x for x in installed if x.code == "id"), None)
    if en and idn and en.get_translation(idn):
        return en.get_translation(idn)
    argostranslate.package.update_package_index()
    packages = argostranslate.package.get_available_packages()
    package = next((p for p in packages if p.from_code == "en" and p.to_code == "id"), None)
    if package is None:
        raise RuntimeError("Open-source English-to-Indonesian model is unavailable")
    model_path = package.download()
    argostranslate.package.install_from_path(model_path)
    installed = argostranslate.translate.get_installed_languages()
    en = next(x for x in installed if x.code == "en")
    idn = next(x for x in installed if x.code == "id")
    return en.get_translation(idn)

TRANSLATOR = setup_translation()

# Kata serapan yang memang lazim dan sah digunakan dalam bahasa Indonesia.
# Argos kadang mengembalikannya tanpa perubahan; itu bukan kegagalan terjemahan.
INDONESIAN_UNCHANGED_TERMS = {"absurd"}

def translate_batch(items):
    """Translate locally with Argos; no rate-limited public translation API."""
    if not items:
        return []
    results = []
    for item in items:
        value = TRANSLATOR.translate(str(item))
        if not value:
            raise RuntimeError("Translation returned empty text: " + str(item)[:100])
        if value.strip().lower() == str(item).strip().lower():
            if str(item).strip().lower() in INDONESIAN_UNCHANGED_TERMS:
                value = str(item).strip()
            else:
                raise RuntimeError("Translation returned unchanged text that is not approved as Indonesian: " + str(item)[:100])
        results.append(value)
    return results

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

# translation backend compatibility patch marker
