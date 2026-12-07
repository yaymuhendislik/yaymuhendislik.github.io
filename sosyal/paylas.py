#!/usr/bin/env python3
"""Taslak klasöründeki bir gönderiyi Instagram + Facebook'ta paylaşır ve kayda ekler.

  python3 sosyal/paylas.py next      -> sıradaki bekleyen taslağı paylaş
  python3 sosyal/paylas.py 3         -> taslak/03'ü paylaş
  python3 sosyal/paylas.py liste     -> bekleyen taslakları göster

Gereksinim: graph.facebook.com için sayfa belirteci ortamın ağ sırrında olmalı (proxy ekler).
Reels için video dosyası GitHub'a gönderilmiş (push) bir commit'te olmalı; Instagram videoyu
raw.githubusercontent.com adresinden çeker.
"""
import json, os, subprocess, sys, time, shutil
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
G = 'https://graph.facebook.com/v21.0'
REPO = 'yaymuhendislik/yaymuhendislik.github.io'


def curl(*args):
    r = subprocess.run(['curl', '-sS', '-g', *args], capture_output=True, text=True)
    try:
        d = json.loads(r.stdout)
    except Exception:
        raise SystemExit(f'Beklenmeyen yanıt: {r.stdout[:300]} {r.stderr[:300]}')
    if isinstance(d, dict) and 'error' in d:
        raise SystemExit('Graph API hatası: ' + json.dumps(d['error'], ensure_ascii=False))
    return d


def get(path, **q):
    qs = '&'.join(f'{k}={v}' for k, v in q.items())
    return curl(f'{G}/{path}' + (f'?{qs}' if qs else ''))


def post(path, files=None, **fields):
    a = ['-X', 'POST', f'{G}/{path}']
    for k, v in fields.items():
        a += ['--form-string', f'{k}={v}']
    for k, v in (files or {}).items():
        a += ['-F', f'{k}=@{v}']
    return curl(*a)


def git(*a):
    return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True).stdout.strip()


def taslaklar():
    d = os.path.join(HERE, 'taslak')
    out = []
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, n, 'bilgi.json')
        if os.path.exists(p):
            b = json.load(open(p, encoding='utf-8'))
            b['dir'] = os.path.join(d, n)
            out.append(b)
    return out


def ig_wait_publish(ig, cid):
    for _ in range(60):
        st = get(cid, fields='status_code').get('status_code')
        if st == 'FINISHED':
            break
        if st in ('ERROR', 'EXPIRED'):
            raise SystemExit(f'Instagram medyayı işleyemedi: {st}')
        time.sleep(10)
    else:
        raise SystemExit('Instagram işleme zaman aşımı')
    mid = post(f'{ig}/media_publish', creation_id=cid)['id']
    info = get(mid, fields='permalink,timestamp')
    return mid, info.get('permalink'), info.get('timestamp')


def paylas(t):
    kayit_p = os.path.join(HERE, 'kayit.json')
    kayit = json.load(open(kayit_p, encoding='utf-8'))
    ig = kayit['hesaplar']['instagram']['id']
    page = kayit['hesaplar']['facebook']['id']
    metin = open(os.path.join(t['dir'], 'metin.txt'), encoding='utf-8').read().strip()
    medya = os.path.join(t['dir'], t['medya'])
    rel = os.path.relpath(medya, ROOT)
    now = datetime.now(timezone.utc).isoformat(timespec='seconds')
    if t['tur'] == 'Reels':
        c = git('log', '-1', '--format=%H', '--', rel)
        br = git('rev-parse', '--abbrev-ref', 'HEAD')
        if not c or subprocess.run(['git', '-C', ROOT, 'merge-base', '--is-ancestor', c, f'origin/{br}']).returncode:
            raise SystemExit(f'{rel} önce commit edilip GitHub’a gönderilmeli (push).')
        url = f'https://raw.githubusercontent.com/{REPO}/{c}/{rel}'
        fb = post(f'{page}/videos', files={'source': medya}, title=t['baslik'], description=metin)
        fb_id = fb['id']
        fb_link = f'https://www.facebook.com/reel/{fb_id}/'
        cid = post(f'{ig}/media', media_type='REELS', video_url=url, caption=metin, share_to_feed='true')['id']
        mid, ig_link, ig_ts = ig_wait_publish(ig, cid)
        fbrec = {'id': fb_id, 'link': fb_link}
    else:
        fb = post(f'{page}/photos', files={'source': medya}, message=metin)
        foto, post_id = fb['id'], fb.get('post_id')
        img = get(foto, fields='images')['images'][0]['source']
        fb_link = get(post_id, fields='permalink_url').get('permalink_url') if post_id else None
        cid = post(f'{ig}/media', image_url=img, caption=metin)['id']
        mid, ig_link, ig_ts = ig_wait_publish(ig, cid)
        fbrec = {'id': post_id, 'foto_id': foto, 'link': fb_link}
    no = max([p['no'] for p in kayit['paylasimlar']] + [0]) + 1
    hedef = os.path.join(HERE, f'{no:03d}')
    os.makedirs(hedef, exist_ok=True)
    shutil.copy(medya, os.path.join(hedef, t['medya']))
    shutil.copy(os.path.join(t['dir'], 'metin.txt'), os.path.join(hedef, 'metin.txt'))
    kayit['paylasimlar'].append({
        'no': no, 'tarih': now, 'tur': t['tur'], 'baslik': t['baslik'],
        'instagram': {'id': mid, 'link': ig_link, 'tarih': ig_ts},
        'facebook': fbrec, 'durum': 'Yayında',
        'dosyalar': [f'{no:03d}/{t["medya"]}', f'{no:03d}/metin.txt'],
    })
    json.dump(kayit, open(kayit_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(kayit_p, 'a').write('\n')
    shutil.rmtree(t['dir'])
    subprocess.run([sys.executable, os.path.join(HERE, 'kayit.py')], check=True)
    print(f'PAYLASILDI {no:03d} | {t["baslik"]} | {ig_link} | {fbrec["link"]}')


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else 'liste'
    ts = taslaklar()
    if arg == 'liste':
        for t in ts:
            print(f"{t['sira']:02d} {t['tur']:7s} {t['baslik']}")
        print(f'{len(ts)} taslak bekliyor')
        return
    if not ts:
        print('BEKLEYEN_TASLAK_YOK')
        return
    t = ts[0] if arg == 'next' else next((x for x in ts if x['sira'] == int(arg)), None)
    if not t:
        raise SystemExit(f'Taslak {arg} bulunamadı')
    paylas(t)


if __name__ == '__main__':
    main()
