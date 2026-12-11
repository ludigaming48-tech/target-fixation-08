#!/usr/bin/env python3
"""FACTORY: mass-produce animated shorts. One JSON spec per episode (factory/episodes/<id>.json) -> a complete video folder
(src/videos/<id>/: timeline, stage, takes, set, look, solids) -> lint, checks, batch render with versions + contact sheets.

  python3 factory/factory.py new <id> [--theme kampung|spbu] [--lang id|en]   create a spec skeleton
  python3 factory/factory.py lint  <id|all>        story + cast + costume + originality + tempo rules (no node needed)
  python3 factory/factory.py build <id|all> [--force]   lint, then compile the spec into src/videos/<id>/ and update the registry
  python3 factory/factory.py check <id|all>        run the hard gates (npm deps required)
  python3 factory/factory.py render <id|all> [--look lite|full|both] [--size full|preview] [--crf 16] [--dry]   (full = 1080x1920 + QA; preview = 540x960 draft)
  python3 factory/factory.py brief <id|all>        the 19 style dimensions of an episode, computed from its spec
  python3 factory/factory.py qa <render.mp4> [--look hardcut|mixed|continuous]   quality gate for a finished render
  python3 factory/factory.py report                one table: every episode, its numbers and status
Spec format and the agent roles: references/11_FACTORY_PRODUKSI_MASAL.md"""
import json, os, re, sys, glob, shutil, subprocess, math, difflib, datetime, collections

HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.dirname(HERE)
EP = os.path.join(HERE, 'episodes'); VID = os.path.join(CODE, 'src', 'videos'); OUT = os.path.join(CODE, 'out')
J = lambda p: json.load(open(p, encoding='utf-8'))
PROFILES = J(os.path.join(HERE, 'profiles.json')); BLOCK = J(os.path.join(HERE, 'blocklist.json')); STYLES = {k: v for k, v in J(os.path.join(HERE, 'styles.json')).items() if k != 'note'}; SP = J(os.path.join(HERE, 'style_profiles.json')); LOOKS_OK = {'hardcut': 'hard_cut', 'mixed': 'mixed', 'continuous': 'continuous'}
REG_P = os.path.join(HERE, 'registry.json')
REG = J(REG_P) if os.path.exists(REG_P) else {}

# ---------------- engine facts parsed from the code (single source of truth) ----------------
def engine_facts():
    cp = open(os.path.join(CODE, 'src/engine/chars/charparts.ts'), encoding='utf-8').read()
    looks = {}
    blk = cp.split('export const LOOKS', 1)[1].split('export const SHAPES', 1)[0] if 'export const LOOKS' in cp else ''
    for m in re.finditer(r"^\s{2}(\w+):\s*\{(.*)\}", blk, re.M):
        body = m.group(2); g = lambda k: (re.search(k + r":\s*'(#[0-9a-fA-F]{6})'", body) or [None, None])[1]
        looks[m.group(1)] = {'main': g('main'), 'hat': g('hatCol')}
    rig = open(os.path.join(CODE, 'src/engine/chars/rig.tsx'), encoding='utf-8').read()
    acts = re.findall(r"'(\w+)'", re.search(r"export type ActName =([^;]*);", rig, re.S).group(1))
    ex = re.findall(r"'(\w+)'", re.search(r"export type Expr =([^\n]*)", cp).group(1))
    return looks, acts, ex
LOOKS, ACTS, EXPRS = engine_facts()

# ---------------- anchors (named places) + colours + headings ----------------
ANCH = {'warung.L': [-25.4, 3.5], 'warung.C': [-24, 3.4], 'warung.R': [-22.6, 3.5], 'warung.back': [-24, 2.4], 'warung.back2': [-23.2, 3.2],
  'bengkel.back': [21, 2.2], 'bengkel.cust': [22.8, 4.2], 'bengkel.cust2': [20.2, 4.4], 'bengkel.park': [19, 4.9],
  'road.A': [-3, 14.6], 'road.B': [0.8, 14.4], 'road.C': [0, 14.6], 'road.lane2': [0, 18.0], 'road.kerb0': [-0.3, 13.0], 'road.kerbL': [-2.2, 12.9], 'road.kerbR': [1.2, 12.9],
  'spbu.p1': [-3.2, 8.5], 'spbu.p2': [0, 8.5], 'spbu.p3': [3.2, 8.5], 'spbu.booth': [5.8, 2.6], 'spbu.gudangDoor': [-11.9, 8.4], 'spbu.inside': [-31.6, 6.6], 'spbu.insideBox': [-32.2, 5.4]}
PUMP = {'pump.1': [-3.2, 7.2], 'pump.2': [0, 7.2], 'pump.3': [3.2, 7.2]}
COLORS = {'cyan': '#2bb5c9', 'orange': '#e8662a', 'rust': '#b8402a', 'pink': '#e0507a', 'white': '#e9ecf2', 'violet': '#7a3aa8', 'yellow': '#f2c230', 'teal': '#2a9a8c', 'red': '#c8372a', 'blue': '#3a7fd0', 'lime': '#8ac43a'}
HEAD = {'E': 'Math.PI * 0', 'W': 'Math.PI', 'N': 'Math.PI / 2', 'S': '-Math.PI / 2'}
THEMES = ('kampung', 'spbu', 'pasar')
for _i, _x in enumerate([-16, -8, 0, 8, 16], 1):      # market stalls (spbuData.PASAR_X): customers in front (z 4.4), seller behind (z 2.3)
    ANCH.update({'pasar.%d.L' % _i: [_x - 1, 4.4], 'pasar.%d.C' % _i: [_x, 4.4], 'pasar.%d.R' % _i: [_x + 1, 4.4], 'pasar.%d.s' % _i: [_x, 2.3], 'pasar.%d.s2' % _i: [_x + 1.2, 2.3]})
ANCH.update({'pasar.aisle.A': [-4, 6.4], 'pasar.aisle.B': [4, 6.4], 'pasar.aisle.C': [0, 7.5]})
ANCH.update({'sawah.A': [-10, 4.6], 'sawah.B': [1, 4.6], 'sawah.C': [11, 5.4], 'sawah.papan': [3, 3.6], 'sawah.tunas': [1, 3.2], 'sawah.gubuk': [-9, 4.6], 'sawah.air': [6, 3.0]})  # 07_padi_salibu

# ---------------- helpers ----------------
def hexd(a, b):
    f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    return math.dist(f(a), f(b))
clean = lambda t: t.replace('*', '')
def hilite(t): return [re.sub(r"[^a-z0-9']", '', w.lower()) for ph in re.findall(r'\*([^*]+)\*', t) for w in ph.split()]
def words(t): return re.findall(r"\S+", clean(t))
def load(eid):
    p = os.path.join(EP, eid + '.json')
    if not os.path.exists(p): sys.exit('no spec: ' + p)
    return J(p)
def ids(arg):
    if arg == 'all': return sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(EP, '*.json')) if not os.path.basename(p).startswith('_'))
    return [arg]
def P(v):   # anchor name or [x, z] -> [x, z]
    if isinstance(v, str): return ANCH[v] if v in ANCH else PUMP[v]
    return v
def num(x): return ('%.3f' % x).rstrip('0').rstrip('.')
def v3(x, y, z): return '[%s, %s, %s]' % (num(x), num(y), num(z))
def ryx(v): return HEAD[v] if isinstance(v, str) else num(v)
def col(c): return "'%s'" % COLORS.get(c, c) if c else 'undefined'

# ---------------- estimated timeline ----------------
def timeline(spec, prof):
    est = prof['est_wps']; t = 0.0; W = []; caps = []; ss = {}; sr = {}; durs = {}
    for sh in spec['shots']:
        ws = words(sh['text']); dur = float(sh.get('dur') or round(max(len(ws) / est + 0.8, prof['shot_min_s']), 1)); durs[sh['name']] = dur
        ss[sh['name']] = round(t * 30); sr[sh['name']] = round(t, 2); c = t + 0.2; i0 = len(W)
        for w in ws:
            W.append((w, round(c, 2), round(c + 0.28 + 0.05 * len(w) / 6, 2))); c += max(dur - 0.5, 0.5) / len(ws)
        i = i0
        while i < len(W):
            if i + 1 < len(W) and len(W[i][0]) <= 4 and len(W[i + 1][0]) <= 8: caps.append([i, i + 1]); i += 2
            else: caps.append([i, i]); i += 1
        t += dur
    total = round(t + 0.4, 1)
    ts = ("// GENERATED by factory/factory.py from episodes/%s.json - edit the spec, not this file. Timings are ESTIMATED at %.1f words/s;\n"
          "// with a real voice put episodes/%s/voice.wav + words.json and run `build` again (uses src/engine/tools/timeline.py).\n"
          "export const FPS = 30;\nexport const OLD_TOTAL = %d;\nexport const WORDS: [string, number, number][] = [\n%s];\n"
          "export const CAPS: [number, number][] = %s;\nexport const SHOT_START: Record<string, number> = %s;\nexport const SHOT_REAL: Record<string, number> = %s;\n"
          "export const WORDS_REAL = WORDS;\nexport const END_REAL = %s;\nexport const VOICE_END = %s;\nexport const WARP: [number, number][] = [[0, 0], [%s, %s]];\nexport const warp = (t: number) => t;\n") % (
        spec['id'], est, spec['id'], round(total * 30), ''.join("  [%s, %s, %s],\n" % (json.dumps(w, ensure_ascii=False), a, b) for w, a, b in W), json.dumps(caps),
        '{' + ', '.join('%s: %d' % kv for kv in ss.items()) + '}', '{' + ', '.join('%s: %s' % kv for kv in sr.items()) + '}', total, total, total, total)
    return ts, {'dur': total, 'words': len(W), 'wps': round(len(W) / total, 2), 'shots': len(ss), 'durs': durs}

# ---------------- rhythm / camera metrics computed from the spec (same quantities that analyze_deep.py measures on a finished video) ----------------
def metrics(spec, st):
    shots = spec['shots']; hard = soft = 0; keys = []
    for i, sh in enumerate(shots):
        if i:
            if sh.get('transition', 'cut') == 'cut': hard += 1
            else: soft += 1
        sd = st['durs'][sh['name']]; n = max(1, len(sh.get('cam', [])))
        for j, k in enumerate(sh.get('cam', [])):
            if j > 0:
                if k.get('move'): soft += 1
                else: hard += 1
            keys.append({'size': k['size'], 'move': k.get('move'), 'push': k.get('push', 1.0) > 1.0, 'pull': k.get('push', 1.0) < 1.0, 'dur': sd / n})
    tot = max(1e-6, sum(k['dur'] for k in keys)); dur = st['dur']; cnt = collections.Counter(k['size'] for k in keys); N = max(1, len(keys))
    pat = [(k['size'], 'move' if k['move'] else 'push' if k['push'] else 'pull' if k['pull'] else 'still') for k in keys]; run = best = 1
    for a, b in zip(pat, pat[1:]): run = run + 1 if a == b else 1; best = max(best, run)
    return {'hard_per_10s': round(hard / dur * 10, 2), 'soft_per_10s': round(soft / dur * 10, 2), 'push_share': round(sum(k['dur'] for k in keys if k['push']) / tot, 2),
            'pull_share': round(sum(k['dur'] for k in keys if k['pull']) / tot, 2), 'moving_share': round(sum(k['dur'] for k in keys if k['push'] or k['pull'] or k['move']) / tot, 2), 'cu_ecu_share': round((cnt['CU'] + cnt['ECU']) / N, 2), 'fs_ws_share': round((cnt['FS'] + cnt['WS'] + cnt['EWS']) / N, 2),
            'keys': len(keys), 'max_identical_run': best, 'sizes': dict(cnt)}
SFX_DIR = os.path.join(CODE, 'public', 'sfx')

# ---------------- LINT ----------------
def lint(eid, spec=None):
    spec = spec or load(eid); E, Wn = [], []; prof = PROFILES.get(spec.get('profile', 'id-viral'))
    if not prof: return ['profile tidak dikenal: %s' % spec.get('profile')], [], {}
    if spec.get('id') != eid: E.append('id di dalam file (%s) harus sama dengan nama file (%s)' % (spec.get('id'), eid))
    if spec.get('theme') not in THEMES: E.append('theme harus salah satu dari %s' % (THEMES,))
    shots = spec.get('shots', []); names = [s['name'] for s in shots]
    if len(set(names)) != len(names): E.append('nama shot ada yang ganda')
    _, st = timeline(spec, prof)
    if not shots: return ['tidak ada shot'], [], {}
    # --- story rules
    hook = words(shots[0]['text'])
    if len(hook) > prof['hook_max_words']: E.append('hook %d kata (maks %d): jadikan SATU kalimat pendek' % (len(hook), prof['hook_max_words']))
    if len(re.findall(r'[.!?](\s|$)', clean(shots[0]['text']))) > 1: Wn.append('hook sebaiknya satu kalimat')
    low = ' '.join(clean(s['text']) for s in shots).lower()
    for b in prof['banned_openers']:
        if clean(shots[0]['text']).lower().startswith(b): E.append('hook tidak boleh diawali "%s"' % b.strip())
    if st['dur'] < prof['min_s']: Wn.append('durasi %.1f s < %d s (tambah beat/shot, bukan memperpanjang kalimat)' % (st['dur'], prof['min_s']))
    if st['dur'] > prof['max_s']: E.append('durasi %.1f s > %d s' % (st['dur'], prof['max_s']))
    lo, hi = prof['wps']
    if not (lo - 0.3 <= st['wps'] <= hi + 0.3): Wn.append('%.2f kata/detik di luar target %.1f-%.1f' % (st['wps'], lo, hi))
    # --- narration style skeleton: every shot labelled with a beat of the chosen style, in order, all required beats present
    sty = spec.get('style')
    if sty:
        if sty not in STYLES: E.append('style tidak dikenal: %s (%s)' % (sty, ', '.join(STYLES)))
        else:
            S = STYLES[sty]; order = S['beats']; last = -1; seen = set()
            for sh in shots:
                b = sh.get('beat')
                if b not in order: E.append('shot %s: beat "%s" bukan bagian gaya %s (%s)' % (sh['name'], b, sty, ', '.join(order))); continue
                i = order.index(b)
                if i < last: E.append('shot %s: beat "%s" muncul setelah beat yang seharusnya datang belakangan' % (sh['name'], b))
                last = max(last, i); seen.add(b)
            for b in order:
                if b not in seen and b not in S.get('optional', []): E.append('gaya %s wajib punya beat "%s"' % (sty, b))
            if S.get('needs_facts') and spec.get('fiction'): E.append('gaya %s wajib fakta nyata: set "fiction": false dan isi "claims" bersumber' % sty)
    else: Wn.append('spec belum memilih "style" (%s)' % ', '.join(STYLES))
    # --- fact rule
    if not spec.get('fiction'):
        if not spec.get('claims'): E.append('cerita nyata wajib punya "claims" (klaim + sumber https)')
        for c in spec.get('claims', []):
            if not str(c.get('source', '')).startswith('http'): E.append('klaim tanpa sumber https: %s' % c.get('text', '?')[:50])
    # --- cast + costumes
    cast = set()
    for sh in shots:
        for p in sh.get('people', []): cast.add(p['who'])
    for w in sorted(cast):
        if w not in LOOKS: E.append('karakter tidak ada di charparts.ts: %s' % w); continue
        for b in BLOCK['costumes']:
            lk = LOOKS[w]
            if lk['main'] and hexd(lk['main'], b['main']) < 40 and ((b['hat'] is None and lk['hat'] is None) or (b['hat'] and lk['hat'] and hexd(lk['hat'], b['hat']) < 40)):
                Wn.append('kostum %s mirip referensi "%s" (ganti warna agar tidak plagiat)' % (w, b['name']))
    # --- shots
    keys = 0
    for sh in shots:
        n = sh['name']
        if not sh.get('cam'): E.append('shot %s tanpa kamera' % n)
        keys += len(sh.get('cam', []))
        if not sh.get('people') and not sh.get('cars') and not sh.get('pumps'): E.append('shot %s kosong (tidak ada orang/motor/pompa)' % n)
        for p in sh.get('people', []):
            if not ('at' in p or 'rider' in p or 'path' in p or 'follow' in p): E.append('shot %s: %s tanpa posisi (at/rider/path/follow)' % (n, p.get('who')))
            for a in ([p['act']] if 'act' in p else []) + [x[1] for x in p.get('acts', [])]:
                if a not in ACTS: E.append('shot %s: gerakan "%s" tidak ada (%s)' % (n, a, ', '.join(ACTS)))
            for x in ([p['expr']] if 'expr' in p else []) + [x[2] for x in p.get('acts', []) if len(x) > 2]:
                if x not in EXPRS: E.append('shot %s: ekspresi "%s" tidak ada' % (n, x))
            for a in [p.get('at')] + ([p['gaze']] if isinstance(p.get('gaze'), str) and p.get('gaze') != 'cam' else []):
                if isinstance(a, str) and a not in ANCH and a not in PUMP: E.append('shot %s: anchor "%s" tidak dikenal' % (n, a))
            if 'rider' in p and p['rider'] not in [c['id'] for c in sh.get('cars', [])]: E.append('shot %s: rider "%s" bukan motor di shot ini' % (n, p['rider']))
            if 'follow' in p and p['follow']['car'] not in [c['id'] for c in sh.get('cars', [])]: E.append('shot %s: follow ke motor yang tidak ada' % n)
        for c in sh.get('cars', []):
            if isinstance(c.get('at'), str) and c['at'] not in ANCH: E.append('shot %s: anchor motor "%s" tidak dikenal' % (n, c['at']))
            if c.get('kind', 'park') not in ('park', 'ride', 'police'): E.append('shot %s: kind motor "%s" salah' % (n, c.get('kind')))
        for k in sh.get('cam', []):
            a = k.get('at')
            if isinstance(a, str) and a.startswith('word:') and a[5:].lower() not in [re.sub(r"[^a-z0-9']", '', w.lower()) for w in words(sh['text'])]:
                E.append('shot %s: kamera menunggu kata "%s" yang tidak ada di teks shot' % (n, a[5:]))
            for s_ in ([k['sub']] if isinstance(k['sub'], str) else k['sub']):
                if not s_.startswith(('prop:', 'pos:', 'arms:', 'hand:', 'cart:')) and s_ not in cast: E.append('shot %s: subjek kamera "%s" bukan karakter di cast' % (n, s_))
                if s_.startswith('prop:') and s_[5:] not in spec.get('props', {}): E.append('shot %s: prop "%s" belum didefinisikan di "props"' % (n, s_[5:]))
    if keys and st['dur'] / keys > prof['avg_setup_max_s']: Wn.append('rata-rata %.1f s per setup kamera (target <= %.1f): tambah key kamera' % (st['dur'] / keys, prof['avg_setup_max_s']))
    # --- 19-dimension rules: output, HD, rhythm vs the chosen look profile, effects, sound, caption
    if spec.get('hd', {}).get('strict', True) is False: E.append('hd.strict wajib true (aturan 17 dan 19: visual dan grafis jelas HD, tanpa blur)')
    o = spec.get('output')
    if o and (o.get('width'), o.get('height'), o.get('fps', 30)) != (1080, 1920, 30): E.append('output wajib 1080x1920 @30 fps (9:16), bukan %s' % o)
    lk = spec.get('look')
    if lk not in LOOKS_OK: Wn.append('spec belum memilih "look" (%s): gaya ritme/kamera dari referensi' % ', '.join(LOOKS_OK))
    else:
        T = SP[LOOKS_OK[lk]]['targets']; m = metrics(spec, st); chk = lambda name, v, r: (Wn.append('ritme: %s %.2f di luar %s untuk look "%s"' % (name, v, r, lk)) if not (r[0] <= v <= r[1]) else None)
        chk('hard cut per 10 s', m['hard_per_10s'], T['hard_cuts_per_10s']); chk('transisi halus per 10 s', m['soft_per_10s'], T['soft_per_10s']); chk('porsi push-in', m['push_share'], T['push_share']); chk('porsi kamera bergerak', m['moving_share'], T['moving_share'])
        if m['cu_ecu_share'] < T['cu_ecu_share_min']: Wn.append('komposisi: insert CU/ECU %.0f%% < %.0f%% (tambah insert benda/wajah)' % (100 * m['cu_ecu_share'], 100 * T['cu_ecu_share_min']))
        if m['fs_ws_share'] < T['fs_ws_share_min']: Wn.append('komposisi: shot lebar FS/WS %.0f%% < %.0f%% (tambah establishing)' % (100 * m['fs_ws_share'], 100 * T['fs_ws_share_min']))
        if m['pull_share'] < 0.04: Wn.append('pola kamera: belum ada pull-out/pengungkapan (push < 1, mis. 0.94); acuan: 4-27%% waktu, median 15%%')
        if m['max_identical_run'] > 3: Wn.append('pola kamera: %d setup identik berturut-turut (variasikan ukuran/gerak)' % m['max_identical_run'])
    tods = {'day', 'golden', 'workshop', 'indoor'}; sfx_n = 0; ov_n = 0
    for sh in shots:
        n = sh['name']; ws_ = [re.sub(r"[^a-z0-9']", '', w.lower()) for w in words(sh['text'])]
        if sh.get('transition', 'cut') not in ('cut', 'whip', 'flash'): E.append('shot %s: transition harus cut/whip/flash' % n)
        if sh.get('tod') and sh['tod'] not in tods: E.append('shot %s: tod "%s" tidak ada (%s)' % (n, sh['tod'], ', '.join(sorted(tods))))
        for grp, kinds in (('fx', ('kick', 'whip', 'flash')), ('overlays', ('chip', 'callout', 'counter', 'bar')), ('sfx', None)):
            for it in sh.get(grp, []):
                if kinds and it.get('kind') not in kinds: E.append('shot %s: %s kind "%s" salah (%s)' % (n, grp, it.get('kind'), ', '.join(kinds)))
                a = it.get('at')
                if isinstance(a, str) and a.startswith('word:') and a[5:] not in ws_: E.append('shot %s: %s menunggu kata "%s" yang tidak ada di teks shot' % (n, grp, a[5:]))
                if grp == 'overlays' and not it.get('text'): E.append('shot %s: overlay tanpa teks' % n)
                if grp == 'sfx':
                    sfx_n += 1; f_ = it.get('src', ''); path = f_ if '/' in f_ or f_.endswith('.wav') else os.path.join('sfx', f_ + '.wav')
                    if not os.path.exists(os.path.join(CODE, 'public', path)): E.append('shot %s: file sfx tidak ada: public/%s' % (n, path))
                if grp == 'overlays': ov_n += 1
    if sfx_n == 0: Wn.append('suara: belum ada efek suara (sfx); referensi memakai whoosh/hit/pop di tiap transisi dan insert')
    elif sfx_n / st['dur'] * 60 < 8: Wn.append('suara: hanya %.0f sfx/menit (saran >= 8)' % (sfx_n / st['dur'] * 60))
    # --- action / prop-insert variety (references: lively acting + close macro inserts of the objects the narration names)
    al = [a for sh in shots for pp in sh.get('people', []) for a in ([pp['act']] if 'act' in pp else []) + [x[1] for x in pp.get('acts', [])]]
    if al and al.count('idle') / len(al) > 0.5: Wn.append('aksi: %.0f%% gerakan = idle (variasikan: point, shrug, cheer, flex, think, bounce)' % (100 * al.count('idle') / len(al)))
    if not any(str(k['sub']).startswith('prop:') for sh in shots for k in sh.get('cam', [])): Wn.append('properti: belum ada insert benda (kamera "prop:..."): referensi menyorot benda yang disebut narasi (jarum, tiket, layar, papan)')
    # --- originality: reference phrases + other episodes
    for ph in BLOCK['phrases']:
        if ph in low: E.append('mengandung frasa dari referensi: "%s"' % ph)
    sh3 = lambda t: set(zip(*[re.sub(r'[^a-z0-9 ]', '', t.lower()).split()[i:] for i in range(3)]))
    mine = sh3(low)
    for oid, r in REG.items():
        if oid == eid: continue
        o = sh3(r.get('text', ''))
        if mine and o and len(mine & o) / len(mine | o) > 0.3: E.append('naskah terlalu mirip episode %s (Jaccard %.2f)' % (oid, len(mine & o) / len(mine | o)))
        if r.get('hook', '').lower() == clean(shots[0]['text']).lower(): E.append('hook sama persis dengan %s' % oid)
    return E, Wn, st

# ---------------- COMPILE: stage / takes / set / look / solids ----------------
def c_num(v, default='0'):
    if isinstance(v, list): return '(%s + (%s) * ease(lf / %s))' % (num(v[0]), num(v[1] - v[0]), num(v[2] if len(v) > 2 else 45))
    return num(v) if v is not None else default
def gen_stage(spec):
    L = []; a = L.append
    a("// GENERATED by factory/factory.py from episodes/%s.json - edit the spec, not this file." % spec['id'])
    a("import {TOTAL, shotAt, ease, type V3} from '../../engine/core/clock';\nimport {autoGaze, carOn, type Key} from '../../engine/core/staging';\nimport {PersonP, seq} from '../../engine/chars/rig';")
    a("import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';\nimport type {CartP} from '../../engine/kits/grocery/store';\nimport {SCOOTER, POLICE_CAR, seatOnScooter} from '../../engine/kits/spbu/spbuData';\nimport type {PumpP, CanP, DocP} from '../../engine/kits/spbu/spbu';\nexport {TOTAL, shotAt};")
    a("export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number; pumps: PumpP[]; cans: CanP[]; docs: DocP[]};")
    a("const park = (p: V3, ry: number, col: string | undefined, box?: string, fuel = 0.7): CarP => ({p, ry, col, box, fuel, kind: 'scooter', hl: SCOOTER.hl, hw: SCOOTER.hw});")
    a("const ride = (keys: Key[], lf: number, col: string | undefined, box?: string, fuel = 0.7): CarP => ({...carOn(keys, lf, col ?? '#2bb5c9', 0), box, fuel, kind: 'scooter', hl: SCOOTER.hl, hw: SCOOTER.hw});")
    a("const police = (c: CarP, lf: number): CarP => ({...c, kind: 'police', box: undefined, hl: POLICE_CAR.hl, hw: POLICE_CAR.hw, lights: lf % 10 < 5 ? 1 : 0});")
    a("/** the rider sees where the scooter points: sideways = profile, toward the camera = front (face visible), away = back */\nconst rider = (who: PersonP['who'], c: CarP, o: Partial<PersonP> = {}): PersonP => { const r = c.ry ?? 0, fx = Math.cos(r), fz = -Math.sin(r); return {who, p: seatOnScooter(c), sit: true, inCar: true, view: Math.abs(fx) > 0.6 ? 'side' : fz < 0 ? 'back' : 'front', dir: fx >= 0 ? 1 : -1, act: 'idle', ...o}; };")
    a("/** eased walk along [frame, x, z] keys */\nconst pth = (k: [number, number, number][], lf: number): V3 => { if (lf <= k[0][0]) return [k[0][1], 0, k[0][2]]; for (let i = 1; i < k.length; i++) if (lf <= k[i][0]) { const u = ease((lf - k[i - 1][0]) / (k[i][0] - k[i - 1][0])); return [k[i - 1][1] + (k[i][1] - k[i - 1][1]) * u, 0, k[i - 1][2] + (k[i][2] - k[i - 1][2]) * u]; } const e = k[k.length - 1]; return [e[1], 0, e[2]]; };")
    a("export function stage(f: number): Stage {\n  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], K: CarP[] = [], Mt: MeterP[] = [], PU: PumpP[] = [], CA: CanP[] = [], DO: DocP[] = [];\n  switch (s.name) {")
    for sh in spec['shots']:
        a("    case '%s': {" % sh['name'])
        for c in sh.get('cars', []):
            kind = c.get('kind', 'park'); fuel = c_num(c.get('fuel'), '0.7'); box = "'%s'" % COLORS.get(c['box'], c['box']) if c.get('box') else 'undefined'
            if kind == 'ride': base = "ride([%s], lf, %s, %s, %s)" % (', '.join(v3(*k) if False else '[%s, %s, %s]' % (k[0], num(k[1]), num(k[2])) for k in c['path']), col(c.get('col')), box, fuel)
            else: x, z = P(c['at']); base = "park(%s, %s, %s, %s, %s)" % (v3(x, 0, z), ryx(c.get('ry', 'E')), col(c.get('col')), box, fuel)
            if kind == 'police': base = 'police(%s, lf)' % base
            a("      const c_%s = %s; K.push(c_%s);" % (c['id'], base, c['id']))
        for p in sh.get('people', []):
            o = []
            if 'acts' in p: o.append("...seq(lf, [%s])" % ', '.join("[%d, '%s'%s]" % (x[0], x[1], (", '%s'" % x[2]) if len(x) > 2 else '') for x in p['acts']))
            elif 'act' in p: o.append("act: '%s'" % p['act'])
            if 'expr' in p: o.append("expr: '%s'" % p['expr'])
            if p.get('talk'): o.append('talk: true')
            if 'dir' in p: o.append('dir: %d' % p['dir'])
            if 'view' in p: o.append("view: '%s'" % p['view'])
            g = p.get('gaze')
            if g == 'cam': o.append("gaze: 'cam'")
            elif g: gx, gz = P(g); o.append('gaze: %s' % v3(gx, 1, gz))
            if 'rider' in p: a("      P.push(rider('%s', c_%s, {%s}));" % (p['who'], p['rider'], ', '.join(o)))
            else:
                if 'path' in p: pos = "pth([%s], lf)" % ', '.join('[%s, %s, %s]' % (k[0], num(k[1]), num(k[2])) for k in p['path'])
                elif 'follow' in p: fo = p['follow']; pos = "[c_%s.p[0] + (%s), 0, c_%s.p[2] + (%s)]" % (fo['car'], num(fo.get('dx', 0)), fo['car'], num(fo.get('dz', 0)))
                else: x, z = P(p['at']); pos = v3(x + p.get('dx', 0), 0, z + p.get('dz', 0))
                a("      P.push({who: '%s', p: %s%s});" % (p['who'], pos, (', ' + ', '.join(o)) if o else ''))
        for pu in sh.get('pumps', []):
            x, z = P(pu['at']); D = pu.get('dur', 90)
            a("      { const u = ease(lf / %s); PU.push({p: %s, n: %d, rp: %s, liter: %s, eyes: %s, spin: u * 24, pulse: %s}); }" % (D, v3(x, 0, z), pu.get('n', 2),
              c_num([pu['rp'][0], pu['rp'][1], D]) if isinstance(pu.get('rp'), list) else num(pu.get('rp', 0)), c_num([pu['liter'][0], pu['liter'][1], D]) if isinstance(pu.get('liter'), list) else num(pu.get('liter', 0)),
              c_num([pu['eyes'][0], pu['eyes'][1], 20]) if isinstance(pu.get('eyes'), list) else num(pu.get('eyes', 0)), '(lf * 0.03) % 1' if pu.get('run') else 'undefined'))
        if spec['theme'] == 'spbu':      # pumps nobody mentioned stand there idle (display 0), so the forecourt is never empty
            for n_ in (1, 2, 3):
                if n_ not in [pu.get('n', 2) for pu in sh.get('pumps', [])]: a("      PU.push({p: %s, n: %d, rp: 0, liter: 0, eyes: 0, spin: 0, pulse: undefined});" % (v3(*PUMP['pump.%d' % n_][:1], 0, PUMP['pump.%d' % n_][1]), n_))
        for ca in sh.get('cans', []):
            x, z = P(ca['at']); a("      CA.push({p: %s, level: %s});" % (v3(x, 0, z), c_num(ca.get('level', 0), '0')))
        for d in sh.get('docs', []):
            a("      DO.push({p: %s, ry: %s, stamp: %s, s: %s});" % (v3(*d['at']), ryx(d.get('ry', 'E')), c_num(d.get('stamp', 0), '0'), num(d.get('s', 1))))
        a("      break; }")
    a("  }\n  autoGaze(P, Mt);\n  return {people: P, carts: [], extra: [], cars: K, meters: Mt, things: {}, clock: 9 + f / 30 / 120, nStoryCars: K.length, pumps: PU, cans: CA, docs: DO};\n}")
    return '\n'.join(L) + '\n'

def texpr(shot, at, shot_name=None):
    n = shot_name or shot['name']
    if at is None: return 'R.%s' % n
    if isinstance(at, str) and at.startswith('word:'): return "T('%s', '%s')" % (n, at[5:])
    if isinstance(at, str) and at.startswith('+'): return 'R.%s + %s' % (n, at[1:])
    return num(at)

def gen_takes(spec):
    L = ["// GENERATED by factory/factory.py from episodes/%s.json - edit the spec, not this file." % spec['id'],
         "import {K, type Take, type Kick, type Whip, type Flash, type Props, type Overlay} from '../../engine/camera/takes_api';\nimport {T} from '../../engine/core/clock';\nimport {SHOT_REAL as R} from './timeline';"]
    pr = spec.get('props', {})
    L.append("export const PROPS: Props = {%s};" % ', '.join("%s: [%s, %s]" % (k, v3(*v['at']), json.dumps(v['r'])) for k, v in pr.items()))
    L.append("export const TAKES: Take[] = [")
    for sh in spec['shots']:
        ks = []
        for i, k in enumerate(sh['cam']):
            a = k.get('at'); n = sh['name']
            at = texpr(sh, a)
            sub = json.dumps(k['sub']).replace('"', "'")
            k = dict(k); (k.update(blur=0) if k.get('move') == 'whip' and spec.get('hd', {}).get('strict', True) else None); o = [x for x in ('push', 'ecu', 'move', 'lead', 'dur', 'occOK', 'blur') if x in k]
            opts = '{%s}' % ', '.join("%s: %s" % (x, ("'%s'" % k[x]) if isinstance(k[x], str) else str(k[x]).lower() if isinstance(k[x], bool) else num(k[x])) for x in o)
            ks.append("K(%s, %s, '%s', %s, %s, %s, %s)" % (at, sub, k['size'], num(k['az']), num(k['el']), num(k['fov']), opts))
        L.append("  {name: '%s', why: %s, keys: [%s]}," % (sh['name'], json.dumps(sh.get('why', sh['name']), ensure_ascii=False), ', '.join(ks)))
    L.append("];")
    KI, WH, FL, OV, SF = [], [], [], [], []; sign = 1
    for i, sh in enumerate(spec['shots']):
        tr = sh.get('transition', 'cut')
        if i and tr == 'whip': WH.append("{t: R.%s, s: %d}" % (sh['name'], sign)); sign = -sign
        if i and tr == 'flash': FL.append("{t: R.%s, a: 0.7}" % sh['name'])
        for f in sh.get('fx', []):
            t = texpr(sh, f.get('at'))
            if f['kind'] == 'kick': KI.append("{t: %s, a: %s, z: %s}" % (t, num(f.get('a', 1)), num(f.get('z', 0.06))))
            elif f['kind'] == 'whip': WH.append("{t: %s, s: %s}" % (t, num(f.get('s', 1))))
            elif f['kind'] == 'flash': FL.append("{t: %s, a: %s}" % (t, num(f.get('a', 0.7))))
        for o in sh.get('overlays', []):
            ex = ''.join(', %s: %s' % (k_, json.dumps(o[k_], ensure_ascii=False) if isinstance(o[k_], str) else num(o[k_])) for k_ in ('sub', 'pos', 'from', 'to') if k_ in o)
            OV.append("{t: %s, dur: %s, kind: '%s', text: %s%s}" % (texpr(sh, o.get('at')), num(o.get('dur', 2)), o['kind'], json.dumps(o['text'], ensure_ascii=False), ex))
        for x in sh.get('sfx', []):
            SF.append("{t: %s, src: %s, vol: %s}" % (texpr(sh, x.get('at')), json.dumps(x['src'] if '/' in x['src'] or x['src'].endswith('.wav') else 'sfx/%s.wav' % x['src']), num(x.get('vol', 0.6))))
    L.append("export const KICKS: Kick[] = [%s];\nexport const WHIPS: Whip[] = [%s];\nexport const FLASHES: Flash[] = [%s];" % (', '.join(KI), ', '.join(WH), ', '.join(FL)))
    L.append("export const OVERLAYS: Overlay[] = [%s];\n/** sound effects (files under public/): t = real seconds */\nexport const SFX: {t: number; src: string; vol?: number}[] = [%s];" % (',\n  '.join(OV), ',\n  '.join(SF)))
    return '\n'.join(L) + '\n'

def gen_set(spec, voice):
    w = spec.get('world', {}); th = spec['theme']; tik = w.get('tikungan')
    kits = 'KampungWorld, SpbuWorld, PasarWorld, SawahWorld, TikunganWorld, Cable, GudangInside, Scooter, PoliceCar, Pump, Can, Doc' if tik else 'KampungWorld, SpbuWorld, PasarWorld, SawahWorld, Cable, GudangInside, Scooter, PoliceCar, Pump, Can, Doc'
    clock = "import {S, W} from '../../engine/core/clock';\n" if tik else ''
    if tik:
        world = '<TikunganWorld f={f} fellAt={S(\'tunggul\') + W(\'tunggul\', \'tunggul\')} flipAt={S(\'montase\') + W(\'montase\', \'nol\')} bengkel=%s />' % json.dumps(w.get('bengkel', 'BENGKEL KECIL'))
    elif w.get('sawah'):
        world = '<SawahWorld />'
    elif th == 'spbu':
        world = '<SpbuWorld /><Cable /><GudangInside f={f} />'
    elif th == 'pasar':
        world = '<PasarWorld stalls=%s />' % json.dumps(w.get('stalls', []))
    else:
        world = '<KampungWorld warung=%s bengkel=%s bengkelBg=%s />' % (json.dumps(w.get('warung', 'WARUNG KOPI')), json.dumps(w.get('bengkel', 'BENGKEL MOTOR')), json.dumps(w.get('bengkelBg', '#c8372a')))
    return ("// GENERATED by factory/factory.py from episodes/%s.json - edit the spec, not this file.\nimport React from 'react';\nimport * as THREE from 'three';\nimport type {Tod} from '../../engine/look/look';\n"
      "import {%s} from '../../engine/kits/spbu/spbu';\n%simport {Car} from '../../engine/kits/downtown/street';\nimport type {Stage} from './stage';\n"
      "export const AUDIO: {voice: string | null; bed: string | null} = {voice: %s, bed: null};\nexport const useSetData = () => null;\n"
      "type P = {d: null; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};\n"
      "export const SetBefore: React.FC<P> = ({f, st}) => (<>\n  %s\n  {st.cars.map((c, i) => c.kind === 'scooter' ? <Scooter key={i} c={c} /> : c.kind === 'police' ? <PoliceCar key={i} c={c} /> : <Car key={i} c={c} />)}\n"
      "  {st.pumps.map((c, i) => <Pump key={'p' + i} c={c} />)}{st.cans.map((c, i) => <Can key={'c' + i} c={c} />)}{st.docs.map((c, i) => <Doc key={'d' + i} c={c} />)}\n</>);\nexport const SetAfter: React.FC<P> = () => null;\n") % (spec['id'], kits, clock, json.dumps(voice) if voice else 'null', world)
def gen_look(spec, prof):
    spbu = spec['theme'] == 'spbu'
    hl = {sh['name']: sorted(set(hilite(sh['text']))) for sh in spec['shots'] if hilite(sh['text'])}
    _, st = timeline(spec, prof); t = 0.0; tod = []
    for sh in spec['shots']:
        if sh.get('tod'): tod.append([round(t * 30), sh['tod']])
        t += st['durs'][sh['name']]
    if not tod or tod[0][0] != 0: tod.insert(0, [0, 'day'])
    return ("// GENERATED by factory/factory.py from episodes/%s.json\nimport type {Tod} from '../../engine/look/look';\nimport {LAMPS as KIT_LAMPS, ZONES} from '../../engine/kits/spbu/spbuData';\nexport const TOD: [number, Tod][] = %s;\n"
      "const [gx, gz] = ZONES.gudangIn;\nexport const INTERIOR = {shots: %s as string[], centre: [gx, gz] as [number, number], pool: [gx, 0, gz - 1.5] as [number, number, number], lamp: [gx, 3.0, gz - 1] as [number, number, number], lampPt: [gx, 2.9, gz - 1] as [number, number, number], cool: [gx + 2, 2.4, gz + 1] as [number, number, number], warm: [gx, 2.7, gz] as [number, number, number]};\n"
      "export const MOOD = (_f: number) => 0;\nexport const LAMPS = %s;\nexport const SHAFTS: [number, number][] = [[-2, 5.5], [2.5, 9]];\n"
      "/** HD strict: no depth-of-field blur, no whip blur, no film grain (rule 17/19: every pixel sharp) */\nexport const HD_STRICT = %s;\n/** caption words shown in yellow, per shot */\nexport const HILITE: Record<string, string[]> = %s;\n") % (
        spec['id'], json.dumps(tod).replace('"', "'"), json.dumps(spec.get('world', {}).get('interiorShots', [])), ('[] as [number, number, number][]' if spec.get('world', {}).get('tikungan') else 'KIT_LAMPS' if spbu else ('[] as [number, number, number][]' if spec['theme'] == 'pasar' else 'KIT_LAMPS.slice(3)')),
        'true' if spec.get('hd', {}).get('strict', True) else 'false', json.dumps(hl, ensure_ascii=False))
def gen_solids(spec):
    keep = '' if spec['theme'] != 'kampung' else "const KEEP = ['bldg warung', 'bldg bengkel', 'counter', 'tyres'];\n"
    if spec.get('world', {}).get('tikungan'):
        flt = 'tikunganSolids()'
    elif spec.get('world', {}).get('sawah'):
        flt = 'sawahSolids()'
    else:
        flt = {'spbu': 'spbuSolids()', 'pasar': 'pasarSolids()', 'kampung': 'spbuSolids().filter((b) => KEEP.includes(b[6]))'}[spec['theme']]
    return "// GENERATED by factory/factory.py. Every waiver needs a reason the user accepted.\nimport {spbuSolids, pasarSolids, sawahSolids, tikunganSolids} from '../../engine/kits/spbu/spbuData';\ntype Box = [number, number, number, number, number, number, string];\n%sexport const SOLIDS: Box[] = %s;\nexport const LOGIC_SOLIDS: Box[] = SOLIDS.filter((b) => b[2] < 1.0);\nexport const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];\n" % (keep, flt)

def build(eid, force=False):
    spec = load(eid); E, Wn, st = lint(eid, spec)
    for w in Wn: print('  warn ', w)
    if E and not force:
        for e in E: print('  FAIL ', e)
        print('[%s] lint gagal (%d). Perbaiki spec atau pakai --force.' % (eid, len(E))); return False
    prof = PROFILES[spec.get('profile', 'id-viral')]; d = os.path.join(VID, eid); os.makedirs(d, exist_ok=True)
    epd = os.path.join(EP, eid); voice = None; tl, st = timeline(spec, prof)
    script = '\n'.join('[%s] %s' % (s['name'], clean(s['text'])) for s in spec['shots']) + '\n'
    open(os.path.join(d, 'script.txt'), 'w', encoding='utf-8').write(script)
    wj, wav = os.path.join(epd, 'words.json'), os.path.join(epd, 'voice.wav')
    if os.path.exists(wj) and os.path.exists(wav):
        pub = os.path.join(CODE, 'public', eid); os.makedirs(pub, exist_ok=True); shutil.copy(wav, os.path.join(pub, 'voice.wav')); voice = eid + '/voice.wav'
        r = subprocess.run([sys.executable, os.path.join(CODE, 'src/engine/tools/timeline.py'), os.path.join(d, 'script.txt'), wj, wav, os.path.join(d, 'timeline.ts')])
        if r.returncode: print('  timeline.py gagal, memakai timeline perkiraan'); open(os.path.join(d, 'timeline.ts'), 'w', encoding='utf-8').write(tl)
    else: open(os.path.join(d, 'timeline.ts'), 'w', encoding='utf-8').write(tl)
    for n, fn in (('stage.ts', gen_stage), ('takes.ts', gen_takes), ('look.ts', lambda sp: gen_look(sp, prof)), ('solids.ts', gen_solids)): open(os.path.join(d, n), 'w', encoding='utf-8').write(fn(spec))
    open(os.path.join(d, 'set.tsx'), 'w', encoding='utf-8').write(gen_set(spec, voice))
    for n in ('ENGINE', 'VERSION', 'tsconfig.json'): shutil.copy(os.path.join(VID, '01_example', n), os.path.join(d, n))
    REG[eid] = {'title': spec.get('title'), 'hook': clean(spec['shots'][0]['text']), 'text': ' '.join(clean(s['text']) for s in spec['shots']), 'theme': spec['theme'], 'built': datetime.date.today().isoformat(), 'dur': st['dur'], 'wps': st['wps']}
    json.dump(REG, open(REG_P, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('[%s] build OK: %.1f s, %d kata (%.2f/s), %d shot -> src/videos/%s' % (eid, st['dur'], st['words'], st['wps'], st['shots'], eid)); return True

# ---------------- run node tools ----------------
def have_deps(): return os.path.isdir(os.path.join(CODE, 'node_modules', 'remotion'))
def sh(cmd, env=None, dry=False):
    print('  $', ' '.join(cmd)); 
    if dry: return 0
    return subprocess.run(cmd, cwd=CODE, env={**os.environ, **(env or {})}, shell=(os.name == 'nt')).returncode
def check(eid, dry=False):
    if not dry and not have_deps(): print('[%s] npm install belum dijalankan (node_modules kosong)' % eid); return False
    return sh(['npx', 'tsx', '--tsconfig', 'src/videos/%s/tsconfig.json' % eid, 'src/engine/check/gates.ts'], dry=dry) == 0
def render(eid, look='lite', size='full', dry=False, crf=16):
    """size full = the Video composition, EXACTLY 1080x1920 (the only size that can be approved); preview = 540x960 draft for quick looks"""
    if not os.path.isdir(os.path.join(VID, eid)): print('[%s] belum di-build' % eid); return False
    if not check(eid, dry): print('[%s] GATES GAGAL: tidak dirender' % eid); return False
    od = os.path.join(OUT, eid); os.makedirs(od, exist_ok=True); n = 1 + max([int(m.group(1)) for f in os.listdir(od) for m in [re.match(r'v(\d+)_', f)] if m] + [0])
    spec = load(eid); lk = spec.get('look'); ok = True
    for L in (['lite', 'full'] if look == 'both' else [look]):
        f = os.path.join('out', eid, 'v%d_%s_%s.mp4' % (n, L, size))
        cmd = ['npx', 'remotion', 'render', 'src/index.ts', 'Preview' if size == 'preview' else 'Video', f, '--codec', 'h264', '--crf', str(crf), '--pixel-format', 'yuv420p', '--concurrency=2']
        if sh(cmd, env={'VIDEO': eid, 'REMOTION_LOOK': L}, dry=dry): print('render gagal'); return False
        sh([sys.executable, 'src/engine/tools/sheet.py', f, os.path.join('out', eid, 'v%d_%s_sheets' % (n, L))], dry=dry)
        if size == 'full':
            q = [sys.executable, 'src/engine/tools/qa_render.py', f, '--json', os.path.join('out', eid, 'v%d_%s_qa.json' % (n, L))] + (['--look', lk] if lk in LOOKS_OK else [])
            if sh(q, dry=dry): print('[%s] QA GAGAL (v%d %s): perbaiki sebelum disetujui' % (eid, n, L)); ok = False
        else: print('[%s] v%d %s = DRAFT 540x960, bukan hasil akhir (render --size full untuk 1080x1920 + QA)' % (eid, n, L))
    print('[%s] versi v%d selesai -> out/%s (lihat SELURUH contact sheet sebelum menyetujui)' % (eid, n, eid)); return ok

DIMS = ['Resolusi 1080p 9:16', 'Gerak kamera', 'Pola kamera', 'Suara', 'Caption / teks', 'Warna', 'Karakter', 'Kostum karakter', 'Aksi karakter', 'Latar tempat', 'Efek', 'Ekspresi wajah', 'Penambahan karakter',
        'Adegan per shot', 'Property', 'Komposisi', 'Visual HD tanpa blur', 'Ritme cut', 'Grafik HD tanpa blur']
def brief(eid):
    spec = load(eid); E, Wn, st = lint(eid, spec); prof = PROFILES.get(spec.get('profile', 'id-viral')); m = metrics(spec, st) if spec.get('shots') else {}; shots = spec['shots']
    ppl = [p for sh in shots for p in sh.get('people', [])]; acts = collections.Counter(a for p in ppl for a in ([p['act']] if 'act' in p else []) + [x[1] for x in p.get('acts', [])]); exps = collections.Counter(e for p in ppl for e in ([p['expr']] if 'expr' in p else []) + [x[2] for x in p.get('acts', []) if len(x) > 2])
    cast = sorted(set(p['who'] for p in ppl)); ov = [o for sh in shots for o in sh.get('overlays', [])]; fxl = [f for sh in shots for f in sh.get('fx', [])]; sfx = [x for sh in shots for x in sh.get('sfx', [])]
    tr = collections.Counter(sh.get('transition', 'cut') for sh in shots[1:]); hl = sum(len(hilite(sh['text'])) for sh in shots); props = sum(len(sh.get(k, [])) for sh in shots for k in ('cars', 'pumps', 'cans', 'docs')); macro = sum(1 for sh in shots for k in sh['cam'] if str(k['sub']).startswith('prop:'))
    tods = sorted(set(sh.get('tod', 'day') for sh in shots)); lk = spec.get('look'); T = SP[LOOKS_OK[lk]]['targets'] if lk in LOOKS_OK else None
    rows = [
      (1, 'selalu 1080x1920 @30 (komposisi "Video"); QA menolak selain itu', 'OK'),
      (2, 'push-in %.0f%% waktu, kamera bergerak %.0f%% (referensi: %s)' % (100 * m['push_share'], 100 * m['moving_share'], '%s-%s%% push' % (int(100 * T['push_share'][0]), int(100 * T['push_share'][1])) if T else '-'), 'OK' if not any('push' in w or 'kamera bergerak' in w for w in Wn) else 'periksa'),
      (3, '%d setup, ukuran %s, run identik maks %d' % (m['keys'], dict(m['sizes']), m['max_identical_run']), 'OK' if m['max_identical_run'] <= 3 else 'periksa'),
      (4, 'suara: %d sfx (%.0f/menit), voice+bed dari episodes/%s/' % (len(sfx), len(sfx) / st['dur'] * 60, eid), 'OK' if sfx else 'tambah sfx'),
      (5, 'caption 1-3 kata, y 70%%, %d kata disorot kuning, %.2f kata/s' % (hl, st['wps']), 'OK'),
      (6, 'look %s, tod %s, palet dari kostum %s' % (lk, ','.join(tods), ','.join(cast[:4])), 'OK' if lk in LOOKS_OK else 'pilih look'),
      (7, 'cast %d: %s' % (len(cast), ', '.join(cast)), 'OK'), (8, 'kostum dicek vs blocklist referensi', 'OK' if not any('kostum' in w for w in Wn) else 'periksa'),
      (9, '%d jenis gerakan: %s' % (len(acts), ', '.join('%s %d' % kv for kv in acts.most_common(6))), 'OK' if len(acts) >= 5 else 'variasikan'),
      (10, 'tema %s, dunia %s' % (spec['theme'], spec.get('world', {})), 'OK'),
      (11, 'fx %d (kick/whip/flash), transisi %s, overlay %d' % (len(fxl), dict(tr), len(ov)), 'OK'),
      (12, '%d ekspresi: %s' % (len(exps), ', '.join('%s %d' % kv for kv in exps.most_common(6))), 'OK' if len(exps) >= 5 else 'variasikan'),
      (13, 'karakter baru? cek library/characters; semua id valid' if not any('karakter tidak ada' in e for e in E) else 'ADA ID TIDAK VALID', 'OK' if not any('karakter tidak ada' in e for e in E) else 'GAGAL'),
      (14, '%d shot, rata-rata %.1f s per shot' % (len(shots), st['dur'] / len(shots)), 'OK'), (15, '%d prop berstatus (motor/pompa/kaleng/dokumen), %d insert makro (prop:), %d overlay' % (props, macro, len(ov)), 'OK'),
      (16, 'CU/ECU %.0f%%, FS/WS %.0f%%' % (100 * m['cu_ecu_share'], 100 * m['fs_ws_share']), 'OK' if not any('komposisi' in w for w in Wn) else 'periksa'),
      (17, 'HD strict %s: tanpa DOF, tanpa blur whip, tanpa grain; QA ketajaman tepi' % spec.get('hd', {}).get('strict', True), 'OK' if spec.get('hd', {}).get('strict', True) else 'GAGAL'),
      (18, 'hard cut %.1f/10 s, transisi halus %.1f/10 s%s' % (m['hard_per_10s'], m['soft_per_10s'], (' (target %s)' % T['hard_cuts_per_10s']) if T else ''), 'OK' if not any('ritme' in w for w in Wn) else 'periksa'),
      (19, '%d overlay vektor (teks tajam di resolusi render), caption vektor' % len(ov), 'OK')]
    print('[%s] 19 dimensi  (look=%s, gaya=%s, tema=%s)' % (eid, lk, spec.get('style'), spec['theme']))
    for n, v, ok in rows: print('  %2d %-26s %-8s %s' % (n, DIMS[n - 1], ok, v))
    for w in Wn: print('  warn ', w)
    for e in E: print('  FAIL ', e)

def report():
    rows = []
    for eid in ids('all'):
        spec = load(eid); E, Wn, st = lint(eid, spec); d = os.path.join(VID, eid); od = os.path.join(OUT, eid)
        vers = sorted(set(re.match(r'(v\d+)_', f).group(1) for f in os.listdir(od) if re.match(r'v\d+_', f))) if os.path.isdir(od) else []
        stat = 'rendered %s' % vers[-1] if vers else ('built' if os.path.isdir(d) else ('lint-ok' if not E else 'lint-FAIL'))
        rows.append((eid, spec.get('theme'), '%.0f s' % st['dur'], st['words'], st['wps'], st['shots'], len(E), len(Wn), stat))
    print('%-22s %-8s %-7s %-6s %-5s %-5s %-4s %-5s %s' % ('episode', 'theme', 'dur', 'words', 'w/s', 'shots', 'err', 'warn', 'status'))
    for r in rows: print('%-22s %-8s %-7s %-6s %-5s %-5s %-4s %-5s %s' % r)

def new(eid, theme='kampung', lang='id'):
    s = J(os.path.join(EP, '_new.json')); s['id'] = eid; s['theme'] = theme; s['lang'] = lang; s['profile'] = 'id-viral' if lang == 'id' else 'en-viral'
    p = os.path.join(EP, eid + '.json'); 
    if os.path.exists(p): sys.exit('sudah ada: ' + p)
    json.dump(s, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False); print('dibuat', p)

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; fl = lambda k, d=None: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d)
    if not a: print(__doc__); sys.exit(0)
    cmd = a[0]; ok = True
    if cmd == 'report': report()
    elif cmd == 'brief':
        for eid in ids(a[1]): brief(eid)
    elif cmd == 'qa':
        r = subprocess.run([sys.executable, os.path.join(CODE, 'src/engine/tools/qa_render.py')] + a[1:] + (['--look', fl('--look')] if fl('--look') else [])); ok = r.returncode == 0
    elif cmd == 'new': new(a[1], fl('--theme', 'kampung'), fl('--lang', 'id'))
    elif cmd == 'lint':
        for eid in ids(a[1]):
            E, Wn, st = lint(eid); [print('  FAIL ', e) for e in E]; [print('  warn ', w) for w in Wn]
            print('[%s] %s  (%.1f s, %d kata, %.2f kata/s, %d shot)' % (eid, 'LINT OK' if not E else 'LINT GAGAL', st.get('dur', 0), st.get('words', 0), st.get('wps', 0), st.get('shots', 0))); ok &= not E
    elif cmd == 'build':
        for eid in ids(a[1]): ok &= build(eid, '--force' in sys.argv)
    elif cmd == 'check':
        for eid in ids(a[1]): ok &= check(eid, '--dry' in sys.argv)
    elif cmd == 'render':
        for eid in ids(a[1]): ok &= render(eid, fl('--look', 'lite'), fl('--size', 'full'), '--dry' in sys.argv, int(fl('--crf', '16')))
    else: print(__doc__)
    sys.exit(0 if ok else 1)
