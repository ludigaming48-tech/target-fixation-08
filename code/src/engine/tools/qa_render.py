#!/usr/bin/env python3
"""qa_render.py - QUALITY GATE for a finished render. Nothing is 'approved' until this passes.
  python3 qa_render.py <render.mp4> [--look hardcut|mixed|continuous] [--json out.json]
Hard FAILS (exit 1):   not exactly 1080x1920 @30 fps | edge-sharpness too low | too many soft/blurred frames | loudness outside -14 +-1.5 LUFS | captions missing or off their line.
Warnings:              low bitrate (blocking/blur), true peak, duration outside 45-70 s, colour out of the corpus range, hard-cut rhythm out of the look profile, black frames.
Thresholds live in factory/style_profiles.json (_mandatory). Sharpness = strongest-gradient / frame-contrast ratio (edge ratio) at native resolution, sampled at 1 fps (+ Laplacian variance as a warning)."""
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analyze_deep as A
import numpy as np
CODE = os.path.abspath(os.path.join(HERE, '..', '..', '..')); SP = json.load(open(os.path.join(CODE, 'factory', 'style_profiles.json')))

def pix_fmt(v):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=pix_fmt', '-of', 'csv=p=0', v], capture_output=True, text=True); return r.stdout.strip()
def black_seconds(v):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-vf', 'blackdetect=d=0.15:pix_th=0.06', '-an', '-f', 'null', '-'], capture_output=True, text=True)
    return round(sum(float(x) for x in re.findall(r'black_duration:([0-9.]+)', r.stderr)), 2)

def qa(video, look=None):
    M = SP['_mandatory']; O = M['output']; fails, warns = [], []; info = A.probe(video); rep = {'file': os.path.basename(video), 'video': info}
    # --- 1 resolution / format (rule 1)
    if (info['width'], info['height']) != (O['width'], O['height']): fails.append('resolusi %dx%d: WAJIB %dx%d (9:16, 1080p)' % (info['width'], info['height'], O['width'], O['height']))
    if abs(info['fps'] - O['fps']) > 0.01: fails.append('fps %.2f: wajib %d' % (info['fps'], O['fps']))
    if info['codec'] != O['codec']: warns.append('codec %s (disarankan %s)' % (info['codec'], O['codec']))
    pf_ = pix_fmt(video); rep['pix_fmt'] = pf_
    if pf_ and pf_ != O['pix_fmt']: warns.append('pix_fmt %s (disarankan %s; sebagian aplikasi menolak yang lain)' % (pf_, O['pix_fmt']))
    if info['bitrate_kbps'] < O['min_bitrate_kbps']: warns.append('bitrate %d kbps < %d: risiko blok/blur setelah diunggah (render dengan --crf 14..16)' % (info['bitrate_kbps'], O['min_bitrate_kbps']))
    if not (M['duration_s'][0] <= info['duration_s'] <= M['duration_s'][1]): warns.append('durasi %.1f s di luar %s' % (info['duration_s'], M['duration_s']))
    # --- one decode pass: sharpness at native resolution, colour, captions
    pf = A.pass_frames(video, info); sn = np.array(pf['sh_native']); en = np.array(pf['edge_native']); S = M['sharpness']; med_e = float(np.median(en))
    soft = [i for i, v in enumerate(en) if v < S['soft_frame_ratio'] * med_e]; share = len(soft) / max(1, len(en))
    rep['sharpness'] = {'edge_ratio_median': round(med_e, 3), 'edge_ratio_p10': round(float(np.percentile(en, 10)), 3), 'soft_frames_s': soft[:20], 'soft_share_pct': round(100 * share, 1), 'lapvar_median': round(float(np.median(sn)), 1)}
    if med_e < S['edge_fail_below']: fails.append('ketajaman tepi median %.2f < %.2f: gambar terlalu lembut/blur (cek DOF, grain, resolusi render)' % (med_e, S['edge_fail_below']))
    elif med_e < S['edge_warn_below']: warns.append('ketajaman tepi median %.2f < %.2f' % (med_e, S['edge_warn_below']))
    if share * 100 > S['soft_share_fail_pct']: fails.append('%.0f%% frame lebih lembut dari %.0f%% median (detik %s): ada blur/transisi buram' % (100 * share, 100 * S['soft_frame_ratio'], soft[:8]))
    if float(np.median(sn)) < S['lapvar_warn_below']: warns.append('Laplacian variance median %.0f < %d (adegan sangat polos atau render lembut)' % (float(np.median(sn)), S['lapvar_warn_below']))
    # --- caption line (rule 5)
    cap = A.captions(pf, info, video); rep['captions'] = cap; C = M['caption']
    if not cap.get('present'): fails.append('caption tidak terdeteksi')
    else:
        y = cap['line_center_y_pct']; h = cap['letter_height_pct_of_frame']
        if not (C['line_center_y_pct'][0] <= y <= C['line_center_y_pct'][1]): fails.append('caption di %.1f%% tinggi layar (wajib %s)' % (y, C['line_center_y_pct']))
        if not (C['letter_height_pct'][0] <= h <= C['letter_height_pct'][1]): warns.append('tinggi huruf caption %.2f%% di luar %s' % (h, C['letter_height_pct']))
    # --- colour (rule 6)
    col = pf; ms = float(np.mean(col['s'])); mv = float(np.mean(col['v'])); rep['color'] = {'palette': A.palette(pf['pix']), 'mean_saturation': round(ms, 3), 'mean_value': round(mv, 3)}
    if not (M['colour']['mean_saturation'][0] <= ms <= M['colour']['mean_saturation'][1]): warns.append('saturasi rata-rata %.2f di luar %s' % (ms, M['colour']['mean_saturation']))
    if not (M['colour']['mean_value'][0] <= mv <= M['colour']['mean_value'][1]): warns.append('kecerahan rata-rata %.2f di luar %s' % (mv, M['colour']['mean_value']))
    # --- sound (rule 4)
    au = A.audio(video) if info['has_audio'] else {'present': False}; rep['audio'] = au; L = M['loudness']
    if not au.get('present'): fails.append('tidak ada audio')
    else:
        if au['lufs'] is None or abs(au['lufs'] - L['lufs']) > L['tolerance']: fails.append('loudness %s LUFS (wajib %.0f +-%.1f)' % (au['lufs'], L['lufs'], L['tolerance']))
        if au.get('true_peak_dbfs') is not None and au['true_peak_dbfs'] > L['true_peak_max_dbfs']: warns.append('true peak %.1f dBFS > %.1f' % (au['true_peak_dbfs'], L['true_peak_max_dbfs']))
    # --- rhythm (rule 18)
    ct = A.cuts(video); hard10 = len(ct) / info['duration_s'] * 10; rep['rhythm'] = {'hard_cuts': len(ct), 'hard_cuts_per_10s': round(hard10, 2), 'soft_transitions': len(A.soft_events(video))}
    if look:
        T = SP[{'hardcut': 'hard_cut', 'mixed': 'mixed', 'continuous': 'continuous'}[look]]['targets']['hard_cuts_per_10s']
        if not (T[0] <= hard10 <= T[1]): warns.append('hard cut %.1f per 10 s di luar %s untuk look %s' % (hard10, T, look))
    bs = black_seconds(video); rep['black_seconds'] = bs
    if bs > 0.5: warns.append('%.1f s frame hitam' % bs)
    rep['fails'] = fails; rep['warnings'] = warns; rep['pass'] = not fails
    return rep

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; look = sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None; out = sys.argv[sys.argv.index('--json') + 1] if '--json' in sys.argv else None
    a = [x for x in a if x not in (look, out)]
    if not a: print(__doc__); sys.exit(1)
    r = qa(a[0], look); print('QA %s: %s' % (r['file'], 'PASS' if r['pass'] else 'FAIL'))
    for f in r['fails']: print('  FAIL', f)
    for w in r['warnings']: print('  warn', w)
    print('  edge ratio %s | lufs %s | hard cuts/10s %s | caption y %s%%' % (r['sharpness']['edge_ratio_median'], r['audio'].get('lufs'), r['rhythm']['hard_cuts_per_10s'], r['captions'].get('line_center_y_pct')))
    if out: json.dump(r, open(out, 'w'), indent=1, ensure_ascii=False)
    sys.exit(0 if r['pass'] else 1)
