#!/usr/bin/env python3
"""my_tv.m3u dagi kanallarni tekshiradi (ffprobe kerak: brew install ffmpeg).

Ishlatish:
  python3 check_streams.py                 # hammasini tekshirish
  python3 check_streams.py --shots 6       # + har kategoriyadan 6 ta skrinshot
Natija: report.csv, my_tv_working.m3u, screenshots/
"""
import argparse
import concurrent.futures as cf
import csv
import os
import re
import subprocess
import threading
from collections import defaultdict
from urllib.parse import urlparse

TIMEOUT = 15
PER_HOST = 2  # bitta serverga bir vaqtda nechta so'rov
_locks = defaultdict(lambda: threading.Semaphore(PER_HOST))


def host_lock(url):
    return _locks[urlparse(url).netloc]


def parse(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    for i, line in enumerate(lines):
        if line.startswith("#EXTINF") and i + 1 < len(lines):
            m = re.search(r'group-title="([^"]*)"', line)
            yield {"extinf": line, "name": line.rsplit(",", 1)[-1].strip(),
                   "cat": m.group(1) if m else "", "url": lines[i + 1].strip()}


def probe(ch):
    with host_lock(ch["url"]):
        return _probe(ch)


def _probe(ch):
    cmd = ["ffprobe", "-v", "error", "-rw_timeout", str(TIMEOUT * 1_000_000),
           "-select_streams", "v:0", "-show_entries", "stream=width,height",
           "-of", "csv=p=0", ch["url"]]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT + 5)
        out = r.stdout.strip().splitlines()
        if r.returncode == 0 and out and "," in out[0]:
            ch["ok"], ch["res"] = True, out[0].replace(",", "x")
        else:
            ch["ok"], ch["res"] = False, (r.stderr.strip().splitlines() or ["xato"])[-1][:80]
    except subprocess.TimeoutExpired:
        ch["ok"], ch["res"] = False, "timeout"
    return ch


def shot(ch, path):
    with host_lock(ch["url"]):
        return _shot(ch, path)


def _shot(ch, path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-rw_timeout", str(TIMEOUT * 1_000_000),
           "-i", ch["url"], "-ss", "3", "-frames:v", "1",
           "-vf", "scale=480:270:force_original_aspect_ratio=decrease,pad=480:270:(ow-iw)/2:(oh-ih)/2",
           path]
    try:
        subprocess.run(cmd, capture_output=True, timeout=TIMEOUT + 15)
    except subprocess.TimeoutExpired:
        pass
    return os.path.exists(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("playlist", nargs="?", default="my_tv.m3u")
    ap.add_argument("--workers", type=int, default=30)
    ap.add_argument("--shots", type=int, default=0)
    a = ap.parse_args()

    chans = list(parse(a.playlist))
    print(f"{len(chans)} ta kanal tekshirilmoqda...")
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(probe, c) for c in chans]
        for n, _ in enumerate(cf.as_completed(futs), 1):
            if n % 50 == 0 or n == len(futs):
                print(f"  {n}/{len(futs)} tekshirildi", flush=True)

    with open("report.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kategoriya", "kanal", "holat", "tafsilot", "url"])
        for c in chans:
            w.writerow([c["cat"], c["name"], "OK" if c["ok"] else "ISHLAMAYDI", c["res"], c["url"]])

    with open("my_tv_working.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for c in chans:
            if c["ok"]:
                f.write(f'{c["extinf"]}\n{c["url"]}\n')

    cats = dict.fromkeys(c["cat"] for c in chans)
    print(f"\n{'Kategoriya':20} {'Ishlaydi':>9} {'Jami':>6}   %")
    for cat in cats:
        g = [c for c in chans if c["cat"] == cat]
        ok = sum(c["ok"] for c in g)
        print(f"{cat:20} {ok:>9} {len(g):>6}  {100 * ok // max(len(g), 1):>3}%")
    ok = sum(c["ok"] for c in chans)
    print(f"{'JAMI':20} {ok:>9} {len(chans):>6}  {100 * ok // max(len(chans), 1):>3}%")

    if a.shots:
        os.makedirs("screenshots", exist_ok=True)
        jobs = []
        for cat in cats:
            good = [c for c in chans if c["cat"] == cat and c["ok"]]
            # bir xil nomli kanallarni takrorlamaslik
            uniq = list({c["name"].lower(): c for c in good}.values())
            jobs += [(c, i) for i, c in enumerate(uniq[: a.shots * 2])]
        safe = lambda s: re.sub(r"[^\w-]+", "_", s)
        with cf.ThreadPoolExecutor(a.workers) as ex:
            futs = {ex.submit(shot, c, f"screenshots/{safe(c['cat'])}__{i:02d}__{safe(c['name'])}.jpg"): c
                    for c, i in jobs}
            for f in cf.as_completed(futs):
                if f.exception():
                    print("! skrinshot xatosi:", futs[f]["name"], f.exception())
        print(f"\nSkrinshotlar: screenshots/ ({len(os.listdir('screenshots'))} ta)")

    print("Hisobot: report.csv | Faqat ishlaydiganlar: my_tv_working.m3u")


if __name__ == "__main__":
    main()
