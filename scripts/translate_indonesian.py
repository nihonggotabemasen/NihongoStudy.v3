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
TRANSLATION_CACHE = {}
UNRESOLVED_TRANSLATIONS = []

# Kata serapan yang memang lazim dan sah digunakan dalam bahasa Indonesia.
# Argos kadang mengembalikannya tanpa perubahan; itu bukan kegagalan terjemahan.
INDONESIAN_UNCHANGED_TERMS = {"absurd"}
# Kalimat sumber yang gagal diproses model diterjemahkan secara manual.
INDONESIAN_SENTENCE_FALLBACKS = {
    "spiders spin webs.": "Laba-laba membuat jaring.",
    "go for it!": "Ayo, lakukan!",
    "either day is ok.": "Kedua hari sama-sama boleh.",
    "stick it out.": "Bertahanlah sampai akhir.",
    "post no bills.": "Dilarang menempelkan pengumuman.",
    "all's fish that comes to the net.": "Apa pun yang berhasil didapat, itulah rezeki.",
    "all is fair in love and war.": "Dalam cinta dan perang, segala cara diperbolehkan.",
    "all's fair in love and war.": "Dalam cinta dan perang, segala cara diperbolehkan.",
    "nothing ventured, nothing gained.": "Tak ada hasil tanpa keberanian mengambil risiko.",
    "out of sight, out of mind.": "Jauh di mata, jauh di pikiran.",
    "when in rome, do as the romans do.": "Di mana bumi dipijak, di situ langit dijunjung.",
    "no road is long with good company.": "Perjalanan sejauh apa pun terasa singkat jika ditemani orang yang menyenangkan.",
    "old habits die hard.": "Kebiasaan lama sulit dihilangkan.",
    "birth is much, breeding is more.": "Kelahiran penting, tetapi didikan lebih penting.",
    "man is the hunter, woman is his game.": "Laki-laki adalah pemburu, perempuan adalah buruannya.",
}
# Fallback terverifikasi untuk token tunggal yang tidak dikenali model Argos.
INDONESIAN_WORD_FALLBACKS = {
    "extent": "cakupan", "scope": "cakupan", "range": "rentang",
    "degree": "tingkat", "level": "tingkat", "amount": "jumlah",
    "quantity": "jumlah", "purpose": "tujuan", "reason": "alasan",
    "cause": "penyebab", "effect": "dampak", "result": "hasil",
    "case": "kasus", "matter": "hal", "issue": "masalah",
    "content": "isi", "meaning": "arti", "form": "bentuk",
    "state": "keadaan", "condition": "kondisi", "situation": "situasi",
    "relation": "hubungan", "relationship": "hubungan",
    "difference": "perbedaan", "similarity": "kemiripan",
    "example": "contoh", "part": "bagian", "whole": "keseluruhan",
    "side": "sisi", "presence": "kehadiran", "absence": "ketiadaan",
    "increase": "peningkatan", "decrease": "penurunan", "change": "perubahan",
    "movement": "gerakan", "action": "tindakan", "activity": "kegiatan",
    "work": "pekerjaan", "business": "bisnis", "service": "layanan",
    "support": "dukungan", "help": "bantuan", "care": "perhatian",
    "attention": "perhatian", "interest": "minat", "feeling": "perasaan",
    "thought": "pikiran", "idea": "gagasan", "knowledge": "pengetahuan",
    "information": "informasi", "experience": "pengalaman", "memory": "ingatan",
    "habit": "kebiasaan", "custom": "adat", "rule": "aturan", "law": "hukum",
    "system": "sistem", "method": "metode", "way": "cara", "means": "sarana",
    "tool": "alat", "device": "perangkat", "material": "bahan",
    "object": "benda", "thing": "sesuatu", "person": "orang",
    "people": "orang-orang", "human": "manusia", "child": "anak",
    "adult": "orang dewasa", "family": "keluarga", "friend": "teman",
    "place": "tempat", "location": "lokasi", "area": "wilayah",
    "region": "daerah", "country": "negara", "world": "dunia",
    "society": "masyarakat", "community": "komunitas", "group": "kelompok",
    "company": "perusahaan", "school": "sekolah", "student": "siswa",
    "teacher": "guru", "book": "buku", "word": "kata", "language": "bahasa",
    "speech": "ucapan", "sound": "suara", "voice": "suara", "name": "nama",
    "number": "angka", "time": "waktu", "period": "periode", "moment": "saat",
    "old": "lama", "new": "baru", "young": "muda", "large": "besar",
    "small": "kecil", "high": "tinggi", "low": "rendah", "long": "panjang",
    "short": "pendek", "wide": "lebar", "narrow": "sempit", "deep": "dalam",
    "strong": "kuat", "weak": "lemah", "good": "baik", "bad": "buruk",
    "right": "benar", "wrong": "salah", "same": "sama", "different": "berbeda",
    "possible": "mungkin", "impossible": "mustahil", "necessary": "perlu",
    "important": "penting", "special": "khusus", "general": "umum",
    "usual": "biasa", "common": "umum", "rare": "langka", "simple": "sederhana",
    "complex": "rumit", "clear": "jelas", "unclear": "tidak jelas",
    "certain": "tertentu", "various": "berbagai", "several": "beberapa",
    "many": "banyak", "few": "sedikit", "more": "lebih", "less": "kurang",
    "most": "paling", "least": "paling sedikit", "all": "semua",
    "each": "setiap", "every": "setiap", "other": "lain", "another": "yang lain",
    "only": "hanya", "also": "juga", "even": "bahkan", "almost": "hampir",
    "already": "sudah", "still": "masih", "again": "lagi", "always": "selalu",
    "never": "tidak pernah", "often": "sering", "sometimes": "kadang-kadang",
    "usually": "biasanya", "perhaps": "mungkin", "maybe": "mungkin",
    "probably": "mungkin", "certainly": "tentu", "exactly": "tepat",
    "about": "sekitar", "around": "sekitar", "above": "di atas", "below": "di bawah",
    "before": "sebelum", "after": "sesudah", "during": "selama",
    "between": "di antara", "among": "di antara", "within": "di dalam",
    "without": "tanpa", "through": "melalui", "toward": "menuju",
    "against": "melawan", "under": "di bawah", "over": "di atas",
    "near": "dekat", "far": "jauh", "together": "bersama",
    "quickly": "dengan cepat", "slowly": "dengan lambat",
    "carefully": "dengan hati-hati", "easily": "dengan mudah",
    "directly": "secara langsung", "especially": "terutama",
    "particularly": "khususnya", "generally": "secara umum",
    "finally": "akhirnya", "recently": "baru-baru ini",
    "currently": "saat ini", "previously": "sebelumnya",
    "actually": "sebenarnya", "however": "namun",
    "therefore": "oleh karena itu", "although": "meskipun",
    "unless": "kecuali jika", "whether": "apakah", "while": "sementara",
    "since": "sejak", "until": "sampai", "because": "karena",
    "despite": "meskipun", "instead": "sebagai gantinya",
    "rather": "agak", "quite": "cukup", "very": "sangat",
    "too": "terlalu", "enough": "cukup", "indeed": "memang",
}

def translate_batch(items):
    """Translate locally with Argos; no rate-limited public translation API."""
    if not items:
        return []
    results = []
    for item in items:
        source_text = str(item)
        cache_key = source_text.strip().lower()
        if cache_key in TRANSLATION_CACHE:
            results.append(TRANSLATION_CACHE[cache_key])
            continue
        value = None
        last_error = None
        # Retry transient model/runtime errors without aborting the whole dataset.
        for attempt in range(3):
            try:
                value = TRANSLATOR.translate(source_text)
                if value and value.strip():
                    break
                last_error = "empty translation"
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
            time.sleep(0.4 * (attempt + 1))
        source = source_text.strip()
        key = source.lower()
        if not value or not value.strip():
            UNRESOLVED_TRANSLATIONS.append({"source": source, "reason": last_error or "empty translation"})
            results.append("")
            continue
        if value.strip().lower() == key:
            if key in INDONESIAN_SENTENCE_FALLBACKS:
                value = INDONESIAN_SENTENCE_FALLBACKS[key]
            elif key in INDONESIAN_WORD_FALLBACKS:
                value = INDONESIAN_WORD_FALLBACKS[key]
            elif key in INDONESIAN_UNCHANGED_TERMS:
                value = source
            else:
                UNRESOLVED_TRANSLATIONS.append({"source": source, "reason": "model returned unchanged English"})
                results.append("")
                continue
        TRANSLATION_CACHE[cache_key] = value
        results.append(value)
    return results

# Vocabulary: only fill the entries that have no JP-ID dictionary match.
gloss=json.loads((ROOT/"data/id-glosses.json").read_text(encoding="utf-8"))
for level in ["n1","n2","n3","n4","n5"]:
    path=ROOT/(level+".json")
    rows=json.loads(path.read_text(encoding="utf-8"))
    missing=[x for x in rows if not x.get("meaning_id") and not gloss.get(x.get("word","")+"|"+x.get("reading",""))]
    for start in range(0,len(missing),20):
        batch=missing[start:start+20]
        source=["; ".join(x.get("meanings",[])) for x in batch]
        translated=translate_batch(source)
        for item,meaning in zip(batch,translated):
            if meaning:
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
            if value:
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
            if not value:
                continue
            if key.startswith("example_"):
                g["examples"][int(key.split("_")[1])]["id"]=value
            else:
                g[key]=value
    for g in rows: g.pop("_translation_tasks",None)
    path.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(level,"grammar patterns:",len(rows),"translated fields:",len(tasks),flush=True)

# Save one consolidated review report instead of stopping at the first unsupported phrase.
report_path = ROOT / "translation-review.json"
unique = {}
for entry in UNRESOLVED_TRANSLATIONS:
    unique.setdefault(entry["source"].strip().lower(), entry)
report = sorted(unique.values(), key=lambda x: x["source"].lower())
report_path.write_text(json.dumps({
    "unresolved_count": len(report),
    "items": report,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Unresolved translations collected:", len(report), flush=True)
print("Review report:", report_path.name, flush=True)
