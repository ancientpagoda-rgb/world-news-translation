#!/usr/bin/env python3
"""Add offline kana readings so Japanese TTS does not need a hosted audio API."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "world-news.json"

try:
    from pykakasi import kakasi
except ImportError as error:
    raise SystemExit("pykakasi is required for Japanese speech readings") from error

converter = kakasi()

# pykakasi reads some compounds one kanji at a time and picks the wrong reading
# (e.g. 動植物園 -> どうしょくぶつその). Replace known compounds with their kana
# reading before conversion; longest compounds first.
COMPOUND_READINGS = {
    "動植物園": "どうしょくぶつえん",
    "動物公園": "どうぶつこうえん",
    "森林公園": "しんりんこうえん",
    "記念公園": "きねんこうえん",
    "動物園": "どうぶつえん",
    "植物園": "しょくぶつえん",
    "遊園地": "ゆうえんち",
    "幼稚園": "ようちえん",
    "保育園": "ほいくえん",
    "果樹園": "かじゅえん",
    "庭園": "ていえん",
    "楽園": "らくえん",
    "霊園": "れいえん",
    "農園": "のうえん",
    "学園": "がくえん",
    "公園": "こうえん",
}


def kana_reading(headline):
    for compound in sorted(COMPOUND_READINGS, key=len, reverse=True):
        headline = headline.replace(compound, COMPOUND_READINGS[compound])
    return "".join(part["hira"] for part in converter.convert(headline)).strip()

rows = json.loads(DATA_PATH.read_text(encoding="utf-8"))
changed = 0
for row in rows:
    if str(row.get("language") or row.get("nativeLanguage") or "").lower().split("-", 1)[0] != "ja":
        continue
    headline = str(row.get("headline") or "").strip()
    if not headline:
        continue
    reading = kana_reading(headline)
    if reading and (row.get("speechText") != reading or row.get("speechWords") != []):
        row["speechText"] = reading
        row["speechWords"] = []
        row.pop("speechIpaWords", None)
        row.pop("speechIpaGroups", None)
        changed += 1

DATA_PATH.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Japanese speech readings updated for {changed} headlines")
