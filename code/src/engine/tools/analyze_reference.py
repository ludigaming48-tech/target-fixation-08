#!/usr/bin/env python3
"""analyze_reference.py - "give Claude eyes": MEASURE a reference short instead of describing it.
Usage:  python3 analyze_reference.py <video.mp4> [outdir] [--lang ind]
Needs: ffmpeg + ffprobe on PATH.  Optional (captions/words): tesseract + `pip install pytesseract opencv-python numpy`.
Writes into outdir (default ./analysis_<name>/):
  sheet_01.png ...   contact sheets, 1 frame / 1.5 s (look at ALL of them before writing rules)
  report.json        duration, size, fps, loudness (LUFS), cut list, shot-length stats, words/s
  captions.tsv       word-synced captions read from the picture (time<TAB>text) - the narration, with timing
  captions.txt       the same, collapsed to one line per caption change
Cuts: a hard-cut detector also counts fast camera moves, so the number is an UPPER bound (see 01_WORKFLOW.md, Step 1).
"""
import json, os, re, subprocess, sys, statistics, glob, shutil

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

def probe(v):
    j = json.loads(run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', v]).stdout)
    s = next(x for x in j['streams'] if x['codec_type'] == 'video')
    num, den = (s.get('r_frame_rate', '30/1').split('/') + ['1'])[:2]
    return {'duration': float(j['format']['duration']), 'width': s['width'], 'height': s['height'], 'fps': round(float(num) / float(den), 2),
            'has_audio': any(x['codec_type'] == 'audio' for x in j['streams'])}

def loudness(v):
    r = run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-'])
    m = re.search(r'I:\s+(-?[\d.]+) LUFS', r.stderr[r.stderr.rfind('Summary'):]) if 'Summary' in r.stderr else None
    lra = re.findall(r'LRA:\s+([\d.]+) LU', r.stderr)
    return {'lufs': float(m.group(1)) if m else None, 'lra': float(lra[-1]) if lra else None}

def cuts(v, thr=0.3):
    r = run(['ffmpeg', '-hide_banner', '-i', v, '-vf', f"select='gt(scene,{thr})',showinfo", '-f', 'null', '-'])
    return [float(x) for x in re.findall(r'pts_time:([0-9.]+)', r.stderr)]

def sheets(v, out):
    run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=1/1.5,scale=240:-1,tile=5x3', os.path.join(out, 'sheet_%02d.png'), '-y'])

def captions(v, out, h, w, lang):
    try:
        import cv2, numpy as np, pytesseract
    except ImportError:
        print('  (no OCR: install tesseract + pytesseract + opencv-python to get captions.tsv)'); return None
    if not shutil.which('tesseract'):
        print('  (tesseract not found - skipping captions)'); return None
    fr = os.path.join(out, '_cap'); os.makedirs(fr, exist_ok=True)
    # caption band: ~70 % of the frame height (02_STORY_FORMULA.md); crop 13 % of the height around it
    y0, hh = int(h * 0.61), int(h * 0.13)
    run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps=10,crop={w}:{hh}:0:{y0}', os.path.join(fr, 'c_%04d.png'), '-y'])
    rows = []
    for i, p in enumerate(sorted(glob.glob(os.path.join(fr, 'c_*.png')))):
        g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
        m = cv2.resize(cv2.bitwise_not(((g > 235) * 255).astype(np.uint8)), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        t = pytesseract.image_to_string(m, config='--psm 7' + (f' -l {lang}' if lang else '')).strip().replace('\n', ' ')
        t = re.sub(r'[^\w\"\'?!.,:\-]+', ' ', t).strip()
        rows.append((i / 10, t if re.search(r'[A-Za-z]{2,}', t) else ''))
    shutil.rmtree(fr, ignore_errors=True)
    with open(os.path.join(out, 'captions.tsv'), 'w') as f:
        for t, w_ in rows: f.write(f'{t:.1f}\t{w_}\n')
    last, lines = None, []
    for t, w_ in rows:
        if w_ and w_ != last: lines.append(f'{t:5.1f}  {w_}')
        if w_: last = w_
    open(os.path.join(out, 'captions.txt'), 'w').write('\n'.join(lines))
    return rows

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a: print(__doc__); sys.exit(1)
    v = a[0]; out = a[1] if len(a) > 1 else 'analysis_' + re.sub(r'\W+', '_', os.path.splitext(os.path.basename(v))[0])[:40]
    lang = sys.argv[sys.argv.index('--lang') + 1] if '--lang' in sys.argv else None
    os.makedirs(out, exist_ok=True)
    info = probe(v); print('video', info)
    rep = dict(info)
    if info['has_audio']: rep['loudness'] = loudness(v)
    c = cuts(v); edges = [0.0] + c + [info['duration']]; d = [b - a_ for a_, b in zip(edges, edges[1:])]
    rep['cuts'] = c; rep['shots'] = {'count': len(d), 'mean_s': round(statistics.mean(d), 2), 'median_s': round(statistics.median(d), 2), 'min_s': round(min(d), 2), 'max_s': round(max(d), 2),
        'under_1s': sum(x < 1 for x in d), '1_to_2s': sum(1 <= x < 2 for x in d), '2_to_4s': sum(2 <= x < 4 for x in d), '4s_plus': sum(x >= 4 for x in d)}
    sheets(v, out)
    rows = captions(v, out, info['height'], info['width'], lang)
    if rows:
        rep['note'] = 'captions.txt is raw OCR (outline text, motion blur): clean it by hand, then words/s = clean word count / duration'
    json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), indent=1)
    print(json.dumps({k: v_ for k, v_ in rep.items() if k != 'cuts'}, indent=1)); print('->', out)

if __name__ == '__main__': main()
