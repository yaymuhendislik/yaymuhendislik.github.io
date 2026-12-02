#!/usr/bin/env python3
"""Sosyal medya paylaşım kaydı.

kayit.json tek kaynak; README.md bu dosyadan üretilir.
  python3 sosyal/kayit.py            -> README.md'yi yeniden üret
"""
import json, os
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
TR = timezone(timedelta(hours=3))


def tr_saat(iso):
    if not iso:
        return '-'
    return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(TR).strftime('%d.%m.%Y %H:%M')


def link(url, text):
    return f'[{text}]({url})' if url else '-'


def main():
    data = json.load(open(os.path.join(HERE, 'kayit.json'), encoding='utf-8'))
    rows = []
    for p in data['paylasimlar']:
        ig, fb = p.get('instagram') or {}, p.get('facebook') or {}
        files = ', '.join(f'[{os.path.basename(f)}]({f})' for f in p.get('dosyalar', []))
        rows.append(f"| **{p['no']:03d}** | {tr_saat(p.get('tarih'))} | {p['tur']} | {p['baslik']} | "
                    f"{link(ig.get('link'), 'Instagram')} | {link(fb.get('link'), 'Facebook')} | {p.get('durum', '')} | {files} |")
    out = f"""# Sosyal medya paylaşım kaydı

YAY Mühendislik'in Instagram (@yay_muhendislik) ve Facebook sayfasındaki tüm paylaşımlar burada numaralı olarak tutulur.
Saatler Türkiye saatidir. Her paylaşımın görseli/videosu ve metni kendi numaralı klasöründedir.
Kimlik numaraları (ID) `kayit.json` içindedir; bir paylaşımı silmek için numarasını söylemeniz yeterli.

| No | Tarih | Tür | Başlık | Instagram | Facebook | Durum | Dosyalar |
|---|---|---|---|---|---|---|---|
{chr(10).join(rows)}

_Bu tablo `kayit.json` dosyasından `python3 sosyal/kayit.py` ile üretilir; elle düzenlemeyin._
"""
    open(os.path.join(HERE, 'README.md'), 'w', encoding='utf-8').write(out)


if __name__ == '__main__':
    main()
