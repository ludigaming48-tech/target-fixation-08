#!/usr/bin/env python3
"""analyze_deep.py - measure a reference short on the 19 style dimensions (see references/12_STYLE_BIBLE_19.md).
  python3 analyze_deep.py <video.mp4> [outdir]          -> outdir/deep.json + outdir/overview.png (24-frame contact sheet)
Needs: ffmpeg/ffprobe, numpy, opencv-python, scikit-learn, scipy (pytesseract + tesseract optional: caption text sampling).
What is measured (all numbers are properties of the file you give it, i.e. of a downloaded copy - not of the original master):
  resolution/fps/bitrate | cuts + shot lengths + cut rhythm | camera motion per shot (static / push-in / pull-out / pan / tilt / shake) | sharpness (Laplacian variance, native and at 1080 px wide)
  colour (palette, brightness, saturation, warm share, vignette) | audio (LUFS, LRA, floor, onset density, voice-band share) | captions (band position, size, colour, change rate)
  effects (flash frames, shake, whip pans) | composition (white ball-head size + position, only for stick-figure styles)."""
import json, os, re, subprocess, sys, math, statistics
import numpy as np, cv2

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def probe(v):
    j = json.loads(run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', v]).stdout)
    s = next(x for x in j['streams'] if x['codec_type'] == 'video'); n, d = (s.get('r_frame_rate', '30/1').split('/') + ['1'])[:2]
    return {'width': s['width'], 'height': s['height'], 'fps': round(float(n) / float(d), 2), 'duration_s': round(float(j['format']['duration']), 2), 'bitrate_kbps': round(int(j['format'].get('bit_rate', 0)) / 1000),
            'has_audio': any(x['codec_type'] == 'audio' for x in j['streams']), 'codec': s['codec_name']}

def frames(v, vf, w, h, pix='gray', ch=1):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', v, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', pix, '-'], stdout=subprocess.PIPE); n = w * h * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape((h, w) if ch == 1 else (h, w, ch))
    p.stdout.close(); p.wait()

def cuts(v, thr=0.3):
    r = run(['ffmpeg', '-hide_banner', '-i', v, '-vf', f"select='gt(scene,{thr})',showinfo", '-f', 'null', '-'])
    return [float(x) for x in re.findall(r'pts_time:([0-9.]+)', r.stderr)]

# ------------------------------------------------------------------ motion (camera)
def motion(v, info, cut_t):
    W, H = 160, int(round(160 * info['height'] / info['width'] / 2) * 2); fps = 10
    prev = None; rows = []; lum = []; idx = 0; cutf = set(int(round(t * fps)) for t in cut_t)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); xs -= W / 2; ys -= H / 2; r2 = (xs ** 2 + ys ** 2).sum()
    for f in frames(v, f'fps={fps},scale={W}:{H}:flags=area,format=gray', W, H):
        g = cv2.GaussianBlur(f, (3, 3), 0); lum.append(float(f.mean()))
        if prev is not None and idx not in cutf and (idx - 1) not in cutf and (idx + 1) not in cutf:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 2, 9, 2, 5, 1.1, 0)
            fx, fy = fl[..., 0], fl[..., 1]; rows.append((idx, float(np.median(fx)), float(np.median(fy)), float((xs * fx + ys * fy).sum() / r2), float(np.abs(fl).mean())))
        else: rows.append((idx, None, None, None, None))
        prev = g; idx += 1
    return rows, lum, W, fps

def classify(shots, rows, W, fps):
    out = []
    for a, b in shots:
        i0, i1 = int(round(a * fps)), int(round(b * fps)); seg = [r for r in rows[i0:i1] if r[1] is not None]
        if len(seg) < 4: out.append({'t': round(a, 2), 'len': round(b - a, 2), 'cls': 'flash-cut'}); continue
        dx = np.array([r[1] for r in seg]); dy = np.array([r[2] for r in seg]); z = np.array([r[3] for r in seg])
        tx, ty, zr = float(np.mean(dx) / W * fps), float(np.mean(dy) / W * fps), float(np.mean(z) * fps)   # fraction of frame width per second / relative scale per second
        # high-pass of translation = shake
        k = 5; hp = lambda s: s - np.convolve(s, np.ones(k) / k, mode='same'); shake = float(np.sqrt(np.mean(hp(dx) ** 2 + hp(dy) ** 2)) / W * fps) if len(dx) >= k else 0.0
        mag = float(np.mean([r[4] for r in seg]))
        if abs(zr) > 0.035 and abs(zr) > 1.6 * abs(tx): cls = 'push-in' if zr > 0 else 'pull-out'
        elif abs(tx) > 0.05 and abs(tx) > abs(ty): cls = 'pan-L' if tx > 0 else 'pan-R'      # picture moves right = camera pans left
        elif abs(ty) > 0.05: cls = 'tilt-up' if ty > 0 else 'tilt-down'
        elif mag < 0.12: cls = 'static'
        else: cls = 'object-motion'                                                           # camera still / small drift, things move
        out.append({'t': round(a, 2), 'len': round(b - a, 2), 'cls': cls, 'zoom_per_s': round(zr, 3), 'pan_per_s': round(tx, 3), 'tilt_per_s': round(ty, 3), 'shake': round(shake, 3), 'flow': round(mag, 3)})
    return out

# ------------------------------------------------------------------ sharpness / colour / composition / captions (native-ish frames)
def edge_ratio(g):
    """blur detector that does not depend on how much texture a frame has: strongest gradients relative to the frame's own contrast (a sharp edge ~ 0.4-0.5; motion blur / depth-of-field / upscaling lower it)"""
    g = g.astype(np.float32); gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3); m = np.sqrt(gx * gx + gy * gy) / 8.0
    return float(np.percentile(m, 99.5) / max(25.0, float(np.percentile(g, 98) - np.percentile(g, 2))))

def pass_frames(v, info, ret_fps=2):
    W = 360; H = int(round(W * info['height'] / info['width'] / 2) * 2)
    edge_native, sh_native, sh_1080, pix, vign, hsv_s, hsv_v, lumstd, warm, heads, capframes = [], [], [], [], [], [], [], [], [], [], []
    # native-resolution frames at 1 fps for sharpness
    nw, nh = info['width'], info['height']
    for f in frames(v, 'fps=1', nw, nh, 'bgr24', 3):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); sh_native.append(float(cv2.Laplacian(g, cv2.CV_64F).var())); edge_native.append(edge_ratio(g))
        g2 = cv2.resize(g, (1080, int(round(1080 * nh / nw))), interpolation=cv2.INTER_LINEAR); sh_1080.append(float(cv2.Laplacian(g2, cv2.CV_64F).var()))
    # 360 px frames at 5 fps for colour, captions, heads
    n = 0
    for f in frames(v, f'fps=5,scale={W}:{H}:flags=area', W, H, 'bgr24', 3):
        n += 1; g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        if n % 5 == 1:
            hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); pix.append(cv2.resize(f, (45, H // 8), interpolation=cv2.INTER_AREA).reshape(-1, 3))
            hsv_s.append(float(hsv[..., 1].mean() / 255)); hsv_v.append(float(hsv[..., 2].mean() / 255)); lumstd.append(float(g.std() / 255))
            m = hsv[..., 1] > 64; hh = hsv[..., 0].astype(np.float32) * 2
            warm.append(float((((hh < 70) | (hh > 330)) & m).sum() / max(1, m.sum())))
            ch, cw = int(H * 0.15), int(W * 0.15); corners = np.mean([g[:ch, :cw].mean(), g[:ch, -cw:].mean(), g[-ch:, :cw].mean(), g[-ch:, -cw:].mean()]); cen = g[int(H * .35):int(H * .65), int(W * .35):int(W * .65)].mean()
            vign.append(float(corners / max(1.0, cen)))
        # caption letters: small bright components with a dark outline, similar height, several on one text line (heads / clouds are big blobs)
        Wm = (g > 228).astype(np.uint8); Dm = cv2.dilate((g < 80).astype(np.uint8), np.ones((3, 3), np.uint8)); n_, lab, st, cen = cv2.connectedComponentsWithStats(Wm, connectivity=8); lets = []
        for i in range(1, n_):
            x, y, w_, h_, a_ = st[i]
            if 0.012 * H < h_ < 0.075 * H and 0.004 * W < w_ < 0.09 * W and a_ > 0.35 * w_ * h_ * 0.25 and Dm[max(0, y - 1):y + h_ + 1, max(0, x - 1):x + w_ + 1].mean() > 0.35: lets.append((cen[i][0], cen[i][1], w_, h_))
        capframes.append((lets, cv2.resize(Wm * 255, (48, 96), interpolation=cv2.INTER_AREA)))
        # white ball head: near-white, low saturation, circular blob
        if n % 2 == 1:
            b, gg, r = f[..., 0].astype(np.int16), f[..., 1].astype(np.int16), f[..., 2].astype(np.int16); mn = np.minimum(np.minimum(b, gg), r); mx = np.maximum(np.maximum(b, gg), r)
            mask = ((mn > 200) & (mx - mn < 40)).astype(np.uint8); mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); best = None
            for c in cs:
                a = cv2.contourArea(c)
                if a < 0.0015 * W * H or a > 0.35 * W * H: continue
                p = cv2.arcLength(c, True); circ = 4 * math.pi * a / (p * p + 1e-6)
                if circ > 0.82 and (best is None or a > best[0]): (x, y), rad = cv2.minEnclosingCircle(c); best = (a, circ, 2 * rad / W, x / W, y / H)
            heads.append(best)
    return dict(edge_native=edge_native, sh_native=sh_native, sh_1080=sh_1080, pix=pix, vign=vign, s=hsv_s, v=hsv_v, lstd=lumstd, warm=warm, heads=heads, capframes=capframes, W=W, H=H, nfr=n)

def palette(pix, k=8):
    from sklearn.cluster import KMeans
    P = np.concatenate(pix); rng = np.random.default_rng(1); P = P[rng.choice(len(P), min(len(P), 40000), replace=False)]
    lab = cv2.cvtColor(P.reshape(-1, 1, 3), cv2.COLOR_BGR2LAB).reshape(-1, 3).astype(np.float32); km = KMeans(k, n_init=3, random_state=1).fit(lab)
    cnt = np.bincount(km.labels_, minlength=k) / len(lab); out = []
    for i in np.argsort(-cnt):
        c = cv2.cvtColor(np.uint8([[km.cluster_centers_[i]]]), cv2.COLOR_LAB2BGR)[0, 0]; out.append({'hex': '#%02x%02x%02x' % (c[2], c[1], c[0]), 'share': round(float(cnt[i]), 3)})
    return out

def captions(pf, info, v):
    W, H, cf = pf['W'], pf['H'], pf['capframes']; nfr = max(1, len(cf)); bins = {}
    for i, (lets, _) in enumerate(cf):                      # a text line = >= 3 letters whose centres share one row bin
        rowc = {}
        for cx, cy, w_, h_ in lets: rowc.setdefault(int(cy // 8), []).append((cy, h_))
        for k, L in rowc.items():
            if len(L) >= 3: bins.setdefault(k, []).append((i, float(np.median([l[0] for l in L])), float(np.median([l[1] for l in L]))))
    if not bins: return {'present': False}
    k = max(bins, key=lambda b: len(bins[b])); fr = len(set(i for i, _, _ in bins[k])) / nfr
    if fr < 0.12: return {'present': False, 'best_row_freq': round(fr, 2)}
    cy = float(np.median([c for _, c, _ in bins[k]])); hh = float(np.median([h for _, _, h in bins[k]])); on = sorted(set(i for i, _, _ in bins[k]))
    y0, y1 = int(cy - 2.2 * hh), int(cy + 2.2 * hh); ev = 0; last = None; onset = np.zeros(nfr, bool); onset[on] = True
    for i in range(nfr):
        if not onset[i]: last = None; continue
        m = cf[i][1][max(0, int(y0 / H * 96)):int(y1 / H * 96) + 1].astype(np.int16)
        if last is not None and np.abs(m - last).mean() > 6.0: ev += 1
        last = m
    on_t = len(on) / 5.0; res = {'present': True, 'line_center_y_pct': round(cy / H * 100, 1), 'letter_height_pct_of_frame': round(hh / H * 100, 2), 'frames_with_caption_pct': round(100 * len(on) / nfr, 1),
                                'caption_changes': ev, 'changes_per_s_when_on': round(ev / max(1e-6, on_t), 2), 'on_time_s': round(on_t, 1)}
    try:
        import pytesseract, shutil
        if shutil.which('tesseract'):
            got = []; cols = []; nw, nh = info['width'], info['height']; ya, yb = max(0, int((cy - 2.4 * hh) / H * nh)), min(nh, int((cy + 2.4 * hh) / H * nh))
            for j, f in enumerate(frames(v, 'fps=1/2', nw, nh, 'bgr24', 3)):
                im = f[ya:yb]; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = (g > 225).astype(np.uint8) * 255
                if m.mean() < 6: continue
                t = pytesseract.image_to_string(cv2.resize(cv2.bitwise_not(m), None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC), config='--psm 7').strip().replace('\n', ' ')
                if re.search(r'[A-Za-z]{3,}', t): got.append(t)
                px = im[g > 225]
                if len(px): cols.append(np.median(px, axis=0))
                if len(got) >= 10: break
            res['sample_text'] = got
            if cols: c = np.median(np.array(cols), axis=0); res['text_rgb'] = [int(c[2]), int(c[1]), int(c[0])]
    except Exception as e: res['ocr'] = 'skipped: ' + type(e).__name__
    return res

# ------------------------------------------------------------------ audio
def audio(v):
    r = run(['ffmpeg', '-hide_banner', '-i', v, '-af', 'ebur128=peak=true', '-f', 'null', '-']); s = r.stderr[r.stderr.rfind('Summary'):] if 'Summary' in r.stderr else ''
    lufs = re.search(r'I:\s+(-?[\d.]+) LUFS', s); lra = re.search(r'LRA:\s+([\d.]+) LU', s); tp = re.search(r'Peak:\s+(-?[\d.]+) dBFS', s)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True); x = np.frombuffer(p.stdout, np.float32)
    if len(x) < 16000: return {'present': False}
    hop = 160; n = (len(x) - 400) // hop; fr = np.lib.stride_tricks.sliding_window_view(x, 400)[::hop][:n]
    win = np.hanning(400).astype(np.float32); S = np.abs(np.fft.rfft(fr * win, axis=1)) + 1e-9; rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    freqs = np.fft.rfftfreq(400, 1 / 16000); flux = np.maximum(0, np.diff(np.log(S), axis=0)).sum(1)
    from scipy.signal import find_peaks
    pk, _ = find_peaks(flux, height=flux.mean() + 2.5 * flux.std(), distance=15); loud = rms > np.percentile(rms, 40)
    centroid = float((S[loud] * freqs).sum() / S[loud].sum()); vb = float(S[loud][:, (freqs > 300) & (freqs < 3400)].sum() / S[loud].sum())
    return {'present': True, 'lufs': float(lufs.group(1)) if lufs else None, 'lra_lu': float(lra.group(1)) if lra else None, 'true_peak_dbfs': float(tp.group(1)) if tp else None,
            'floor_db_p10': round(float(np.percentile(rms, 10)), 1), 'median_db': round(float(np.percentile(rms, 50)), 1), 'silence_pct(<-50dB)': round(float((rms < -50).mean()) * 100, 1),
            'onsets_per_min': round(len(pk) / (len(x) / 16000 / 60), 1), 'spectral_centroid_hz': round(centroid), 'voice_band_share': round(vb, 2)}


# ------------------------------------------------------------------ per-second camera windows + soft transitions (continuous-camera styles have almost no hard cuts)
def windows(rows, W, fps, dur, hard_cut_t):
    out = []; cutw = set(int(t) for t in hard_cut_t)
    for w in range(int(dur)):
        seg = [r for r in rows[int(w * fps):int((w + 1) * fps)] if r[1] is not None]
        if w in cutw or len(seg) < 6: out.append('cut'); continue
        dx = np.array([r[1] for r in seg]); dy = np.array([r[2] for r in seg]); z = np.array([r[3] for r in seg]); mag = float(np.mean([r[4] for r in seg]))
        tx, ty, zr = float(dx.mean() / W * fps), float(dy.mean() / W * fps), float(z.mean() * fps)
        hp = lambda a: a - np.convolve(a, np.ones(5) / 5, mode='same'); shake = float(np.sqrt(np.mean(hp(dx) ** 2 + hp(dy) ** 2)) / W * fps)
        if max(abs(tx), abs(ty)) > 0.45 or abs(zr) > 0.45: out.append('whip')
        elif abs(zr) > 0.035 and abs(zr) > 1.6 * abs(tx): out.append('push-in' if zr > 0 else 'pull-out')
        elif abs(tx) > 0.05 and abs(tx) > abs(ty): out.append('pan-L' if tx > 0 else 'pan-R')
        elif abs(ty) > 0.05: out.append('tilt-up' if ty > 0 else 'tilt-down')
        elif shake > 0.06: out.append('shake')
        elif mag < 0.12: out.append('static')
        else: out.append('object-motion')
    return out

def soft_events(v, thr=0.1):
    r = run(['ffmpeg', '-hide_banner', '-i', v, '-vf', f"select='gt(scene,{thr})',showinfo", '-f', 'null', '-'])
    t = [float(x) for x in re.findall(r'pts_time:([0-9.]+)', r.stderr)]; out = []
    for x in t:                                            # merge events closer than 0.5 s (one transition)
        if not out or x - out[-1] > 0.5: out.append(x)
    return out

def main():
    if len(sys.argv) < 2: print(__doc__); sys.exit(1)
    v = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else 'deep_' + re.sub(r'\W+', '_', os.path.splitext(os.path.basename(v))[0])[:36]; os.makedirs(out, exist_ok=True)
    info = probe(v); rep = {'file': os.path.basename(v), 'video': info}
    ct = cuts(v); edges = [0.0] + ct + [info['duration_s']]; shots = list(zip(edges, edges[1:])); L = [b - a for a, b in shots]
    rep['cuts'] = {'count': len(ct), 'shot_len_mean_s': round(statistics.mean(L), 2), 'median_s': round(statistics.median(L), 2), 'min_s': round(min(L), 2), 'max_s': round(max(L), 2),
                   'cv': round(statistics.pstdev(L) / statistics.mean(L), 2), 'under_1s': sum(x < 1 for x in L), '1_2s': sum(1 <= x < 2 for x in L), '2_4s': sum(2 <= x < 4 for x in L), '4s_plus': sum(x >= 4 for x in L),
                   'first_5s_cuts': sum(t < 5 for t in ct), 'cuts_per_10s': [sum(a <= t < a + 10 for t in ct) for a in range(0, int(info['duration_s']), 10)], 'times': [round(t, 2) for t in ct]}
    rows, lum, W, fps = motion(v, info, ct); sc = classify(shots, rows, W, fps); cnt = {}
    for s in sc: cnt[s['cls']] = cnt.get(s['cls'], 0) + 1
    tt = {}
    for s in sc: tt[s['cls']] = round(tt.get(s['cls'], 0) + s['len'], 1)
    sk = [s['shake'] for s in sc if 'shake' in s]
    flash = sum(1 for i in range(1, len(lum) - 1) if lum[i] - max(lum[i - 1], lum[i + 1]) > 25)
    rep['camera'] = {'shots_by_class': cnt, 'seconds_by_class': tt, 'moving_share_pct': round(100 * sum(l for c, l in tt.items() if c not in ('static', 'flash-cut', 'object-motion')) / info['duration_s'], 1),
                     'median_push_zoom_per_s': round(float(np.median([s['zoom_per_s'] for s in sc if s['cls'] == 'push-in'] or [0])), 3), 'shake_median': round(float(np.median(sk or [0])), 3), 'flash_frames': flash,
                     'pattern_first_14': [s['cls'] for s in sc[:14]]}
    cw = windows(rows, W, fps, info['duration_s'], ct); soft = soft_events(v); share = {k: round(100 * cw.count(k) / len(cw), 1) for k in sorted(set(cw))}
    rep['camera']['window_share_pct'] = share; rep['camera']['moving_windows_pct'] = round(100 * sum(1 for c in cw if c in ('push-in', 'pull-out', 'pan-L', 'pan-R', 'tilt-up', 'tilt-down', 'whip')) / len(cw), 1)
    rep['cuts']['soft_events_thr0.1'] = len(soft); rep['cuts']['visual_change_events_per_10s'] = round(len(soft) / info['duration_s'] * 10, 1)
    rep['cuts']['edit_style'] = 'hard-cut' if len(ct) / info['duration_s'] > 0.25 else ('mixed' if len(ct) / info['duration_s'] > 0.08 else 'continuous-camera')
    pf = pass_frames(v, info)
    sn, s1 = np.array(pf['sh_native']), np.array(pf['sh_1080'])
    en = np.array(pf['edge_native']); rep['edge'] = {'edge_ratio_median': round(float(np.median(en)), 3), 'edge_ratio_p10': round(float(np.percentile(en, 10)), 3), 'soft_share_pct(<0.6*median)': round(100 * float(np.mean(en < 0.6 * np.median(en))), 1)}
    rep['sharpness'] = {'lapvar_native_median': round(float(np.median(sn)), 1), 'lapvar_native_p10': round(float(np.percentile(sn, 10)), 1), 'lapvar_at_1080w_median': round(float(np.median(s1)), 1), 'lapvar_at_1080w_p10': round(float(np.percentile(s1, 10)), 1)}
    rep['color'] = {'palette': palette(pf['pix']), 'mean_saturation': round(float(np.mean(pf['s'])), 3), 'mean_value': round(float(np.mean(pf['v'])), 3), 'luma_contrast_std': round(float(np.mean(pf['lstd'])), 3),
                    'warm_share_of_saturated': round(float(np.mean(pf['warm'])), 2), 'vignette_corner_to_center': round(float(np.mean(pf['vign'])), 2)}
    hd = [h for h in pf['heads'] if h]; sizes = [h[2] for h in hd]
    comp = {'ball_head_detected_pct': round(100 * len(hd) / max(1, len(pf['heads'])), 1)}
    if hd:
        cl = lambda d: 'CU' if d > 0.35 else 'MCU' if d > 0.2 else 'MS' if d > 0.12 else 'FS' if d > 0.05 else 'WS'; c = {}
        for d in sizes: c[cl(d)] = c.get(cl(d), 0) + 1
        near3 = lambda x: min(abs(x - 1 / 3), abs(x - 2 / 3)) < 0.08
        comp.update({'head_diameter_pct_width_median': round(float(np.median(sizes)) * 100, 1), 'shot_size_share': {k: round(100 * n / len(hd), 1) for k, n in sorted(c.items())}, 'head_center_x_pct_median': round(float(np.median([h[3] for h in hd])) * 100, 1),
                     'head_center_y_pct_median': round(float(np.median([h[4] for h in hd])) * 100, 1), 'head_on_third_line_pct': round(100 * np.mean([near3(h[3]) or near3(h[4]) for h in hd]), 1)})
    rep['composition_proxy'] = comp
    rep['captions'] = captions(pf, info, v)
    rep['audio'] = audio(v) if info['has_audio'] else {'present': False}
    os.system(f'ffmpeg -v error -i "{v}" -vf "fps=24/{info["duration_s"]},scale=216:-2,tile=6x4" -frames:v 1 "{out}/overview.png" -y')
    json.dump(rep, open(os.path.join(out, 'deep.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps({k: rep[k] for k in ('video', 'cuts', 'camera')}, ensure_ascii=False)[:900])
if __name__ == '__main__': main()
