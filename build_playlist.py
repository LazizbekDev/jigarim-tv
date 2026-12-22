#!/usr/bin/env python3
"""Ochiq IPTV playlistlardan o'z kategoriyalaringiz bo'yicha yangi .m3u yasaydi.

Ishlatish:  python3 build_playlist.py   ->  my_tv.m3u
"""
import re
import urllib.request

IPTV_ORG = "https://iptv-org.github.io/iptv/"
GH = "https://raw.githubusercontent.com/"

# Kategoriya -> (manba group-title'lari, kanal nomi uchun regex). Tartib muhim:
# kanal birinchi mos kelgan kategoriyaga tushadi, pleyerda ham shu tartibda chiqadi.
CATEGORIES = [
    ("Setanta Sports", [], r"setanta"),
    ("Sport", [], r"bein|eurosport|\bsport|спорт|arena sport|digi sport|dazn|\bespn|sky sports|"
     r"alkass|ssc\b|abu dhabi sports|dubai sports|\bufc\b|\bwwe\b|\bnba\b|\bnfl\b|football|futbol|\bf1\b"),
    ("O'zbek kanallari", ["Узбекистан"],
     r"\b(uz|uzbek|o'?zbekiston|yoshlar|toshkent|sevimli|zo'?r tv|zor tv|milliy|"
     r"mening yurtim|mahalla|madaniyat|bolajon|nurafshon|taraqqiyot|istiqlol|my5|navo|biz ?tv|"
     r"biz ?cinema|biz ?music|cheksiz|mimi ?tv|kinoteatr|uzreport|dunyo|renessans|navruz|"
     r"zamin|oilaviy|ozbekiston|узбекистан|\.uz@)\b"),
    ("Arab kanallari", [],
     r"jazeera|al arabiya|alarabiya|\bmbc\b|rotana|dubai|abu dhabi|sharjah|"
     r"saudi|qatar|kuwait|\boman\b|bahrain|egypt|\bnile\b|al ?hayat|cbc|\bon e\b|lbc|mtv lebanon|"
     r"al ?mayadeen|al ?ghad|sama dubai|\bksa\b|\bsbc\b|\bnoor\b|ten tv|\bcairo\b|al ?nahar|"
     r"al ?kahera|\bmbc\b|tele ?liban|\bom tv|\bsky news arabia|\bcn arabia|spacetoon|\bnilesat"),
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
    # --- qo'shimcha manbalar ---
    (IPTV_ORG + "languages/uzb.m3u", "O'zbek kanallari"),
    (IPTV_ORG + "categories/sports.m3u", "Sport"),
    (IPTV_ORG + "categories/science.m3u", ("Relax / Wild life", WILD)),
    (IPTV_ORG + "countries/sa.m3u", "Arab kanallari"),
    (IPTV_ORG + "countries/ae.m3u", "Arab kanallari"),
    (IPTV_ORG + "countries/qa.m3u", "Arab kanallari"),
    (IPTV_ORG + "countries/eg.m3u", "Arab kanallari"),
    (IPTV_ORG + "countries/kw.m3u", "Arab kanallari"),
    (IPTV_ORG + "countries/ru.m3u", None),
    (GH + "kilirushi/iptv/0f159cbd084d7af87257d77c3ff465f3a5b0a745/cate/bein_sport.m3u", "Sport"),
    (GH + "blackbirdstudiorus/LoganetXIPTV/cf0d7815a219eeb3aa3f58c521cb2995c8a3f505/LoganetXAll.m3u", None),
    (GH + "JekaLich/smtk/657e22a0fd31578f94657737f2fd6c3f77b13ef7/TV.m3u", None),
    (GH + "judy-gotv/iptv/46373373b9bfe7f2e5821b258ab4e347c302af2a/UDPTV.m3u", None),
    (GH + "Free-TV/IPTV/master/playlist.m3u8", None),
]

# Qo'lda qo'shilgan, tekshirilgan kanallar: (kategoriya, nom, havola).
# Ular har doim ro'yxat boshiga qo'yiladi va EXCLUDE_HOSTS ga bog'liq emas.
CIN = "https://stream8.cinerama.uz/"
MANUAL = [
    ("Setanta Sports", "Setanta Sports 1", CIN + "1263/playlist.m3u8"),
    ("Setanta Sports", "Setanta Sports 2", CIN + "1264/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "O'zbekiston", CIN + "1001/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "O'zbekiston 24", CIN + "1011/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Yoshlar", CIN + "1002/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Sevimli TV", CIN + "1017/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Zo'r TV", CIN + "1016/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "MY5", CIN + "1217/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Milliy", CIN + "1014/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "UzReport TV", CIN + "1015/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Sport TV (UZ)", CIN + "1004/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "Futbol TV (UZ)", "http://stream3.cinerama.uz/1010/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "Bolajon", CIN + "1007/playlist.m3u8"),
    ("O'zbek kanallari", "Navo (1080p)", CIN + "1008/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Kinoteatr (1080p)", CIN + "1009/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Toshkent", CIN + "1003/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Dunyo bo'ylab", CIN + "1006/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Mahalla", CIN + "1013/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Madaniyat va ma'rifat", CIN + "1005/tracks-v1a1/playlist.m3u8"),
    ("O'zbek kanallari", "Muz TV Uzbekistan", CIN + "1063/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "FTV", CIN + "1018/playlist.m3u8"),
    ("O'zbek kanallari", "Aqlvoy", CIN + "1205/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "Farg'ona MTRK", CIN + "1458/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "Navoiy MTRK", CIN + "1460/tracks-v1a1/mono.m3u8"),
    ("O'zbek kanallari", "Qoraqalpog'iston", CIN + "1467/playlist.m3u8"),
    ("O'zbek kanallari", "Renessans TV", CIN + "1221/tracks-v1a1/playlist.m3u8"),
    ("Relax / Wild life", "BBC Earth",
     "https://amg00793-amg00793c6-xumo-us-2669.playouts.now.amagi.tv/BBCStudios-BBCEarthA-hls/playlist.m3u8"),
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


def categorize(name, group, line=""):
    tid = re.search(r'tvg-id="([^"]*)"', line)
    text = name + " " + (tid.group(1) if tid else "")
    for cat, groups, pattern in CATEGORIES:
        if any(g in group for g in groups) or re.search(pattern, text, re.I):
            return cat
    return None


def main():
    out = {cat: [] for cat, _, _ in CATEGORIES}
    seen = {url for _, _, url in MANUAL}
    for cat, name, url in MANUAL:
        out[cat].append(f'#EXTINF:-1 group-title="{cat}",{name}\n{url}')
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
                cat = categorize(name, group, line)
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
