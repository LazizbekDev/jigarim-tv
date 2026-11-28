#!/usr/bin/env python3
"""Ochiq IPTV playlistlardan o'z kategoriyalaringiz bo'yicha yangi .m3u yasaydi.

Ishlatish:  python3 build_playlist.py   ->  my_tv.m3u
"""
import re
import urllib.request

IPTV_ORG = "https://iptv-org.github.io/iptv/"

# Kategoriya -> (manba group-title'lari, kanal nomi uchun regex). Tartib muhim:
# kanal birinchi mos kelgan kategoriyaga tushadi, pleyerda ham shu tartibda chiqadi.
CATEGORIES = [
    ("Sport", [], r"setanta\s*sports?\s*[12]\b"),
    ("O'zbek kanallari", ["Узбекистан"],
     r"\b(uz|uzbek|o'?zbekiston|yoshlar|toshkent|sevimli|zo'?r tv|zor tv|milliy|"
     r"mening yurtim|mahalla|madaniyat|bolajon|nurafshon|taraqqiyot|istiqlol|my5)\b"),
    ("Arab kanallari", [],
     r"jazeera|al arabiya|alarabiya|\bmbc\b|rotana|dubai|abu dhabi|sharjah|"
     r"saudi|qatar|kuwait|\boman\b|bahrain|egypt|\bnile\b"),
    ("Relax / Wild life", ["RELAX"],
     r"wild|animal|nat ?geo|national geographic|nature|planet|планет|природ|"
     r"животн|зоопарк|охот|рыбал"),
    ("Kinolar", ["Кинозалы", "KINO+"],
     r"кино|kino|cinema|tv1000|viju|hollywood|bollywood|film|movie|дорама"),
]

# Manbalar: (havola, majburiy kategoriya yoki None). None bo'lsa kanal yuqoridagi
# qoidalar bo'yicha ajratiladi; kategoriya berilgan bo'lsa, hamma kanal o'sha yerga
# tushadi. ("Kategoriya", "regex") ko'rinishida bersangiz, faqat nomi regexga mos
# keladiganlari olinadi. Yuqoridagi manba ustun: bir xil havola ikkinchi marta olinmaydi.
WILD = r"wild|animal|nature|planet|ocean|safari|zoo|outdoor|fish|hunt|earth|природ|животн"
SOURCES = [
    (IPTV_ORG + "countries/uz.m3u", "O'zbek kanallari"),
    (IPTV_ORG + "languages/ara.m3u", "Arab kanallari"),
    (IPTV_ORG + "categories/relax.m3u", "Relax / Wild life"),
    (IPTV_ORG + "categories/outdoor.m3u", ("Relax / Wild life", WILD)),
    (IPTV_ORG + "categories/documentary.m3u", ("Relax / Wild life", WILD)),
    ("https://raw.githubusercontent.com/slava-67/TV/refs/heads/IPTV/tva.m3u", None),
    (IPTV_ORG + "categories/movies.m3u", "Kinolar"),
]

EXCLUDE = re.compile(r"18\+|xxx|adult|porn|ревизия|матч", re.I)
EXCLUDE_GROUPS = ("♥18+",)
# Bu serverlar obunasiz faqat reklama ko'rsatadi yoki doim bloklaydi
EXCLUDE_HOSTS = ("cinerama.uz", "stream.mcquack.net")


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def parse(text):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.startswith("#EXTINF"):
            continue
        url = next((l.strip() for l in lines[i + 1:i + 4]
                    if l.strip() and not l.startswith("#")), None)
        if not url:
            continue
        m = re.search(r'group-title="([^"]*)"', line)
        name = line.rsplit(",", 1)[-1].strip()
        yield line, name, m.group(1) if m else "", url


def categorize(name, group):
    for cat, groups, pattern in CATEGORIES:
        if any(g in group for g in groups) or re.search(pattern, name, re.I):
            return cat
    return None


def main():
    out = {cat: [] for cat, _, _ in CATEGORIES}
    seen = set()
    for src, forced in SOURCES:
        try:
            text = fetch(src)
        except Exception as e:
            print(f"! {src} yuklanmadi: {e}")
            continue
        for line, name, group, url in parse(text):
            if (url in seen or group in EXCLUDE_GROUPS or EXCLUDE.search(name)
                    or any(h in url for h in EXCLUDE_HOSTS)):
                continue
            if forced is None:
                cat = categorize(name, group)
            elif isinstance(forced, tuple):
                cat = forced[0] if re.search(forced[1], name, re.I) else None
            else:
                cat = forced
            if not cat:
                continue
            seen.add(url)
            attrs = re.sub(r'\s*group-title="[^"]*"', "", line.rsplit(",", 1)[0])
            out[cat].append(f'{attrs} group-title="{cat}",{name}\n{url}')

    with open("my_tv.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for cat, items in out.items():
            f.write("\n".join(items) + ("\n" if items else ""))
            print(f"{cat:20} {len(items)} ta")
    print("Tayyor: my_tv.m3u")


if __name__ == "__main__":
    main()
