#!/usr/bin/env python3
"""Reel gate (Kris, Dec 22 2026, Phase 4B): the measurable half of the permanent video quality standard.

    python3 reel_gate.py URL_OR_FILE [more...]      one line per reel: PASS or FAIL with the reasons
    python3 reel_gate.py --json list.json out.json  list.json = [{"id":1,"url":"..."}]

FAIL when: not 1080x1920, no audio or not 48 kHz, under 24 fps, first frame blank or half drawn, last frame blank,
or picture bitrate under 400 kb/s. WARN (look at it, do not hold): over 60 s, since Instagram stories cut it there.
What a script cannot judge (overlapping text, wrong picture for the words, unreadable disclosure, CTA page works) still
needs the full-length look described in studio/ops/SYSTEM.md, section "Permanent video quality standard".
"""
import sys, json, subprocess, os, tempfile, urllib.request
import numpy as np, cv2

def probe(p):
    j = json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p],capture_output=True,text=True).stdout or '{}')
    v = next((s for s in j.get('streams',[]) if s['codec_type']=='video'),{}); a = next((s for s in j.get('streams',[]) if s['codec_type']=='audio'),{})
    n,d = (v.get('r_frame_rate','0/1').split('/')+['1'])[:2]
    return dict(w=v.get('width'),h=v.get('height'),fps=float(n)/max(float(d),1),vbr=int(v.get('bit_rate') or 0)//1000,sr=int(a.get('sample_rate') or 0),dur=float(j.get('format',{}).get('duration') or 0))

def detail(f):
    """Share of the frame carrying real edges (text, photos, cards), ignoring faint background grids."""
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2GRAY),(3,3),0)
    return float((cv2.Canny(g,60,150)>0).mean()*100)

def frame(cap,i):
    cap.set(cv2.CAP_PROP_POS_FRAMES,i); ok,f = cap.read(); return f if ok else None

def check(src):
    tmp = None; p = src
    if src.startswith('http'):
        tmp = tempfile.NamedTemporaryFile(suffix='.mp4',delete=False); tmp.write(urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':'Mozilla/5.0'}),timeout=90).read()); tmp.close(); p = tmp.name
    m = probe(p); bad = []; warn = []
    c = cv2.VideoCapture(p); n = int(c.get(7)); fps = m['fps'] or 30
    first = frame(c,0); settled = [frame(c,min(n-1,int(t*fps))) for t in (1.0,1.5,2.0)]
    last = next((f for f in (frame(c,n-1-k) for k in range(0,6)) if f is not None),None)
    body = [frame(c,int(n*q)) for q in (.2,.35,.5,.65,.8)]
    c.release()
    if tmp: os.unlink(tmp.name)
    d0 = detail(first) if first is not None else 0; ds = float(np.median([detail(f) for f in settled if f is not None] or [0])); de = detail(last) if last is not None else 0
    db = float(np.median([detail(f) for f in body if f is not None] or [0]))
    if (m['w'],m['h']) != (1080,1920): bad.append(f"size {m['w']}x{m['h']}, needs 1080x1920")
    if not m['sr']: bad.append('no audio')
    elif m['sr'] != 48000: bad.append(f"audio {m['sr']} Hz, needs 48000")
    if m['fps'] < 24: bad.append(f"{m['fps']:.0f} fps")
    if m['vbr'] and m['vbr'] < 400: bad.append(f"picture only {m['vbr']} kb/s")
    if d0 < 0.25 or d0 < 0.45*ds: bad.append(f'first frame not fully drawn (detail {d0:.2f} against {ds:.2f} once settled)')
    if de < 0.25 or de < 0.12*db: bad.append(f'last frame blank or nearly blank (detail {de:.2f} against {db:.2f})')
    if m['dur'] > 60: warn.append(f"{m['dur']:.0f} s, stories stop at 60")
    return dict(ok=not bad,bad=bad,warn=warn,first=round(d0,2),settled=round(ds,2),last=round(de,2),**{k:(round(v,1) if isinstance(v,float) else v) for k,v in m.items()})

if __name__ == '__main__':
    if sys.argv[1:2] == ['--json']:
        L = json.load(open(sys.argv[2])); R = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
        for x in L:
            if x['url'] in R: continue
            try: R[x['url']] = check(x['url'])
            except Exception as e: R[x['url']] = dict(ok=None,bad=[f'could not read: {e}'[:120]],warn=[])
            json.dump(R,open(sys.argv[3],'w'))
        print('checked',len(R),'failed',sum(1 for r in R.values() if r['ok'] is False),'unread',sum(1 for r in R.values() if r['ok'] is None))
    else:
        for s in sys.argv[1:]:
            r = check(s); print('PASS' if r['ok'] else 'FAIL', s[-60:], '; '.join(r['bad']+['warn: '+w for w in r['warn']]), {k:r[k] for k in('first','settled','last','vbr','dur')})
