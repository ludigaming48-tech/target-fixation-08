#!/usr/bin/env python3
"""profile_from_reference.py - turn analysed references (deep.json files) into a style profile with numeric ranges (p10 / median / p90).
  python3 profile_from_reference.py <name> <deep.json> [<deep.json> ...] [--into factory/style_profiles.json]
Run analyze_deep.py on each reference first. The profile is what factory.py lints an episode against; edit the numbers by hand if you disagree.
Few references = wide, unreliable ranges: the output says n (number of references) so you know."""
import json, sys, os, statistics as S

def pct(v, p):
    v = sorted(v); 
    if not v: return None
    k = (len(v) - 1) * p / 100; a = int(k); b = min(a + 1, len(v) - 1); return round(v[a] + (v[b] - v[a]) * (k - a), 3)
def rng(v): return {'p10': pct(v, 10), 'median': pct(v, 50), 'p90': pct(v, 90)} if v else None

def profile(name, files):
    R = [json.load(open(f)) for f in files]; g = lambda f: [x for x in (f(r) for r in R) if x is not None]
    dur = lambda r: r['video']['duration_s']; share = lambda r, k: r['camera'].get('window_share_pct', {}).get(k, 0.0)
    cap = lambda r: r['captions'] if r['captions'].get('present') else None; au = lambda r: r['audio'] if r['audio'].get('present') else None
    P = {'n_references': len(R), 'edit_style': sorted(set(r['cuts']['edit_style'] for r in R)),
      'duration_s': rng(g(dur)),
      'hard_cuts_per_10s': rng(g(lambda r: r['cuts']['count'] / dur(r) * 10)), 'soft_transitions_per_10s': rng(g(lambda r: r['cuts']['visual_change_events_per_10s'])),
      'shot_len_median_s': rng(g(lambda r: r['cuts']['median_s'])), 'shot_len_mean_s': rng(g(lambda r: r['cuts']['shot_len_mean_s'])),
      'camera_window_share_pct': {k: rng(g(lambda r, k=k: share(r, k))) for k in ('push-in', 'pull-out', 'pan-L', 'pan-R', 'tilt-up', 'tilt-down', 'static', 'object-motion', 'shake', 'whip', 'cut')},
      'camera_moving_windows_pct': rng(g(lambda r: r['camera'].get('moving_windows_pct'))),
      'caption': {'line_center_y_pct': rng(g(lambda r: cap(r) and cap(r)['line_center_y_pct'])), 'letter_height_pct_of_frame': rng(g(lambda r: cap(r) and cap(r)['letter_height_pct_of_frame'])), 'changes_per_s': rng(g(lambda r: cap(r) and cap(r)['changes_per_s_when_on']))},
      'audio': {'lufs': rng(g(lambda r: au(r) and au(r)['lufs'])), 'onsets_per_min': rng(g(lambda r: au(r) and au(r)['onsets_per_min'])), 'floor_db_p10': rng(g(lambda r: au(r) and au(r)['floor_db_p10']))},
      'color': {'mean_saturation': rng(g(lambda r: r['color']['mean_saturation'])), 'mean_value': rng(g(lambda r: r['color']['mean_value'])), 'warm_share': rng(g(lambda r: r['color']['warm_share_of_saturated'])), 'luma_contrast_std': rng(g(lambda r: r['color']['luma_contrast_std']))},
      'references': [r['file'] for r in R], 'note': 'ranges are measured on downloaded copies (480p/720p); resolution/sharpness targets for OUR render are fixed by the 1080x1920 rule, not by these copies'}
    return P

if __name__ == '__main__':
    argv = sys.argv[1:]; into = argv[argv.index('--into') + 1] if '--into' in argv else None
    a = [x for x in argv if not x.startswith('--') and x != into]
    if len(a) < 2: print(__doc__); sys.exit(1)
    P = profile(a[0], a[1:])
    if into:
        f = into; D = json.load(open(f)) if os.path.exists(f) else {}; D[a[0]] = {**D.get(a[0], {}), 'measured': P}; json.dump(D, open(f, 'w'), indent=1, ensure_ascii=False); print('updated', f, '[', a[0], ']')
    else: print(json.dumps(P, indent=1, ensure_ascii=False))
