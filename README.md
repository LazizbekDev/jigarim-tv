# jigarim-tv

Ochiq IPTV playlistlardan shaxsiy kategoriyalar bo'yicha yig'ilgan playlist.

**Pleyerga qo'yiladigan havola:**

```
https://raw.githubusercontent.com/LazizbekDev/jigarim-tv/main/my_tv.m3u
```

**Faqat tekshirilgan, ishlaydigan kanallar** (qo'lda yangilanadi, `check_streams.py` orqali):

```
https://raw.githubusercontent.com/LazizbekDev/jigarim-tv/main/my_tv_working.m3u
```

Kategoriyalar: Sport, O'zbek kanallari, Arab kanallari, Relax / Wild life, Kinolar.

Playlist har kuni GitHub Actions orqali avtomatik yangilanadi.

## Fayllar

| Fayl | Vazifasi |
|---|---|
| `build_playlist.py` | Manbalarni yuklab, kategoriyalarga ajratadi → `my_tv.m3u` |
| `check_streams.py` | Kanallar ishlashini tekshiradi (ffmpeg kerak) → `report.csv`, `my_tv_working.m3u`, `screenshots/` |

```bash
python3 build_playlist.py            # playlistni qayta yig'ish
python3 check_streams.py --shots 4   # tekshirish + har kategoriyadan 4 ta skrinshot
```

Kategoriyalarni `build_playlist.py` dagi `CATEGORIES`, manbalarni `SOURCES` ro'yxatida o'zgartirasiz.

## Eslatmalar

- `cinerama.uz` havolalari chiqarib tashlangan: ular obunasiz faqat reklama ko'rsatadi.
- Setanta Sports 1 va 2 uchun ochiq manbalarda hozircha ishlaydigan havola yo'q (geo-blok/403). Ishlayotgani: Setanta Sports 3 va Setanta Sports+ Georgia.
- O'zbek kanallari ochiq manbalarda kam va ko'pi geo-blok: ishlayotgani Navo, Kinoteatr, ITV Cinema, Biz TV.
- Bepul IPTV havolalari vaqt o'tishi bilan ishlamay qoladi; ba'zilari faqat VPN bilan ochiladi.

Manbalar: [iptv-org/iptv](https://github.com/iptv-org/iptv), [slava-67/TV](https://github.com/slava-67/TV).
