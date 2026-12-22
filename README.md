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

Kategoriyalar: Setanta Sports, Sport, O'zbek kanallari, Arab kanallari, Relax / Wild life, Kinolar.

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

- `cinerama.uz` manbalari avtomatik yig'ishdan chiqarilgan, lekin `build_playlist.py` dagi `MANUAL` ro'yxatidagi `stream8.cinerama.uz` havolalari tekshirilgan va ishlaydi (Setanta 1/2, O'zbek kanallari). `stream2.cinerama.uz` (Discovery, NatGeo va h.k.) 403 qaytaradi, qo'shilmadi.
- Setanta Sports alohida kategoriya: 1, 2 (cinerama), 3 va Sports+ Georgia.
- Bepul IPTV havolalari vaqt o'tishi bilan ishlamay qoladi; ba'zilari faqat VPN bilan ochiladi.

Manbalar: [iptv-org/iptv](https://github.com/iptv-org/iptv), [slava-67/TV](https://github.com/slava-67/TV).
