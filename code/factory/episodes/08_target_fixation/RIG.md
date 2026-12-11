# RIG — 08_target_fixation (11 Des 2026)

Rig stickman 3D chunky episode ini. Prinsip: JANGAN tulis ulang kit — pakai rig
yang sudah ada (`src/engine/chars/charparts.ts` + `rig.tsx`), tambah hanya yang
hilang, dan catat di sini + LEMBAR §E.

## Yang SUDAH ADA di kit (tidak dibangun ulang)

- Kepala bola putih: `FACE #fdf9f6`, `SK.RX 0.258 / RY 0.252`, superellipse
  `SHAPES` (w/h/jaw/sq/sk/lean/tilt) — kepala 25–30% tinggi badan adalah
  karakter desain rig ini (kepala besar gaya acuan).
- Lengan/kaki garis hitam tebal: `LIMB #3a2a2c`, outline `LIMB_INK 0.0105`,
  sendi = garis patah tanpa sendi bundar (IK 2-bone `rig.tsx`).
- Badan = kostum: `LOOKS.outfit` (vest/suit/dress/overalls/kid) + `main`/
  `second`/`accent`/`pants`; `sackFor`/`bodyTex` menggambar badan sebagai
  karung kostum ber-volume.
- Tanpa jari: `handTex` hanya `fist`/`open`/`point`/`thumb` — lingkaran/
  elips, tidak ada jari.
- Aksi/ekspresi: `ActName` (21) + `Expr` (16) di `rig.tsx`/`charparts.ts`.
- Motor: `Scooter`/`seatOnScooter` + `rider()` di `spbuData`/`factory.py`.

## Yang DIBANGUN untuk episode ini (minimal, di kit — pola sama seperti 07 wiryo/dina/kades)

`src/engine/chars/charparts.ts`:
1. `Who` + `LOOKS` + `SHAPES` untuk `bimo` / `darma` / `sari` (3 entri × 3
   tempat; wajib — lint FAIL bila karakter tidak ada di `LOOKS`).
2. `HatKind` baru: `'helmet'` + satu cabang di `hatTex` (dome putih +
   peak pendek + tali dagu) — untuk helm putih Bimo. Kit sebelumnya hanya
   punya fedora/cloche/cap/boater.
3. `HairStyle` baru: `'ponytail'` + cabang di `hairFront` (depan) dan
   `hairSideBack` (samping/belakang) — ekor + pita biru `#2a6fb8` untuk
   kuncir Sari. Kit sebelumnya tidak punya kuncir.

## Parameter karakter (dari VISUALISASI §2)

| id | LOOKS | SHAPES |
|---|---|---|
| bimo | skin `#f0d2b6`, hair `#1e1612`, hairStyle `slick`, hat `helmet` `#f4f4f4`, outfit `vest`, main `#c0392b` (jaket merah), second `#222222`, accent `#f2c230`, pants `#2c3449`, headK 1.04 | w 1.03, h 0.98, jaw 0.09, sq 2.2 (lonjong, kepala 27%) |
| darma | skin `#eac8a8`, hair `#2a1f1a`, hairStyle `part`, hat `cap` `#f2c230` (topi baseball kuning), outfit `vest`, main `#f2c230` (rompi kuning), second `#fbf7ee`, accent `#c0392b`, pants `#2c3449`, mustache, headK 1.06 | w 1.04, h 0.97, jaw 0.08, sq 2.35 (kotak, kepala 28%) |
| sari | skin `#f8e6d6`, hair `#1e1612`, hairStyle `ponytail`, outfit `vest`, main `#2a6fb8` (hoodie biru), second `#fbf7ee`, accent `#2a6fb8`, pants `#2c3449`, scale 0.92, headK 1.10 | w 1.0, h 1.0, jaw -0.02, sq 2.0 (bulat ceria, kepala 26%) |

Catatan:
- `headK`/`scale` adalah satu-satunya tuas ukuran kepala di kit (geometri
  dasar `SK` tetap); urutan relatif dipertahankan: darma > bimo, sari
  terbesar relatif karena scale 0.92 + headK 1.10 (sesuai VISUALISASI).
- Garis lengan/kaki 1:18 (bimo/sari) / 1:16 (darma) adalah target desain
  LEMBAR §B #20; tebal garis aktual mengikuti konstanta kit (`LIMB_INK`),
  bukan per-karakter — dicatat sebagai celah kecil, bukan blokir.
- Peluit Darma tidak punya komponen kit (accTex hanya kumis/kacamata/blush):
  tidak digambar; dicatat sebagai celah visual, bukan blokir.
- Helm Bimo dipakai di SEMUA shot (termasuk saat berdiri bicara) — beda
  dari VISUALISASI yang menyebut helm "dipegang saat berdiri"; kit tidak
  punya pose "pegang helm", jadi helm selalu terpasang. Dicatat, bukan blokir.

## Pemetaan aksi LEMBAR -> rig (aksi yang tidak ada di `ActName`)

| LEMBAR | dipakai di spec |
|---|---|
| ride | `rider` + motor `kind: ride` (pose duduk otomatis dari `rider()`) |
| crash | `slump` (jatuh) di akhir `acts` |
| count | `point` -> `think` |
| saw | `push` (gergaji maju-mundur) |
| nod | `proud` |
| cheer/shrug/think/present/point/talk/walk | langsung (ada di rig) |

## Yang BELUM dibangun (di luar tugas ini)

- TikunganWorld + tikunganSolids + anchor `tikungan.*` (LEMBAR §E #2):
  `set.tsx` hasil build me-render `KampungWorld` (warung `POS LATIHAN`,
  bengkel `BENGKEL KECIL` bg `#474542`) sebagai placeholder; koordinat
  `[x, z]` orang/motor/prop di spec SUDAH mengikuti denah VISUALISASI §3.
- Rambu/papan/tiang/tunggul/diagram sebagai mesh 3D: di spec hanya `props`
  (titik + radius) untuk framing kamera; mesh-nya bagian dari TikunganWorld.
