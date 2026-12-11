# VISUALISASI — 07_padi_salibu "Dipotong, Malah Panen Lagi" (v1, 10 Des 2026)

Gerbang sebelum build kode adegan. Semua yang di sini harus terlihat di still/render;
bila still membuktikan lain, ubah VISUALISASI dulu, baru kode.

## 1. Palet (pagi cerah → sore keemasan — beda dari 03 sore-jingga dan 04 pagi-saja)

| peran | warna | kode |
|---|---|---|
| Hijau padi tua (warna utama) | hijau daun | `#3a7a3a` |
| Hijau padi muda (warna pahlawan) | hijau terang | `#7ed321` |
| Biru air sawah | biru air | `#2a7fb8` |
| Langit pagi | biru-cyan bersih | `#7ec8e3` |
| Kuning gabah / padi menguning | kuning jerami | `#d8b83a` |
| Lumpur pematang | coklat lumpur | `#7a5a32` |
| Kayu gubuk / papan | coklat kayu | `#8a5a32` |
| Kuning kata kunci | kuning cerah | `#ffd83a` |

3 warna utama: hijau padi `#3a7a3a` + biru air `#2a7fb8` + kuning gabah `#d8b83a`.
1 aksen: lumpur `#7a5a32`. 1 warna pahlawan: hijau padi muda `#7ed321`.
Waktu: shot 1–7 `day` pagi cerah (cahaya dari kanan/timur, bayangan pendek);
shot 8–9 `golden` sore (cahaya hangat, bayangan panjang) = penanda waktu berlalu.

## 2. Karakter — siluet + kostum (semua id baru `wiryo`/`dina`/`kades`, bukan daur ulang)

Kepala semua: bola putih/krem gaya kit, outline gelap. Pembeda = topi/rambut + warna + bentuk + ukuran.

| id / peran | siluet kepala | penutup kepala / rambut | kostum (≤3 warna) | pembeda vs 03 dan vs 04 |
|---|---|---|---|---|
| `wiryo` Pak Wiryo, petani | lonjong (w1,04 h0,97, jaw 0,10, sq 2,3), kumis | **boater jerami** `#d8b83a` + pita hijau (TANPA caping, TANPA udeng, TANPA peci) | kemeja hijau `#3a7a3a`, second krem `#f4ead6`, celana lumpur `#7a5a32`, sandal | 03 Sarto: caping + kaus bata. 04 Darto: udeng merah + kumis putih. Wiryo: boater jerami, kumis hitam |
| `dina` Dina, cucu | bulat ceria (w1,0 h1,0, sq 2,0), scale 0,64, headK 1,12 | **bob** hitam + pita teal | dress teal `#2a9a8c`, second putih `#fbf7ee`, aksen kuning `#f2c230`, sandal | 03 tidak ada anak. 04 Sari: kepang + dress kuning. Dina: bob + dress teal |
| `kades` Pak Kades, kepala desa | kotak (w1,03 h0,98, jaw 0,08, sq 2,35) | **cap hitam** `#16141a` (bukan peci batik — cap polos kit) | suit marun `#7a2a3a`, second krem `#f4ead6`, celana gelap `#2c3449`, sandal | 03 pemilik: suit coklat tanah tanpa topi. 04 Lurah: peci hitam + batik biru. Kades: cap hitam + suit marun |

Ekspresi: Wiryo smug → worried → neutral → tired → proud → happy; Dina happy → surprised → happy;
Kades worried → cross → surprised → happy → proud.

## 3. Denah set — SawahWorld (satu lokasi; x kanan/timur, z ke kamera)

```
z=-6  ── GUBUK (x -9, atap jerami) · pohon (x +13, dari Ground)
z=-4..3 ── PETAK A (x -14..-4): padi tinggi hijau 0,9 m, air mengkilap
           PETAK B (x -3..+5): tunggul pendek 0,18 m + tunas hijau 0,25 m, air + riak
           PETAK C (x +6..+16): padi menguning 0,8 m, air mengkilap
z=2,4 ── PAPAN PANEN (x +3) · PAPAN ILUSTRASI (x +8) · KARUNG (x +11, z 3,2)
z=3,6 ── PEMATANG depan (jalan tanah, lebar 0,8 m, x -14..+16) — tokoh berdiri/berjalan di z 4,6
z=4,2 ── SABIT di tonggak kayu (x -1)
z=9..12 ── kamera (dolly/pan sepanjang pematang)
```

Papan PANEN: "PANEN 1 — 8 KARUNG" / "PANEN 2 — 5 KARUNG".
Papan ILUSTRASI: "POTONG 20 CM → 7 HARI → POTONG 3 CM".
Air: bidang air biru transparan di tiap petak (material glass kit, opacity 0,35);
saluran air = celah air di antara petak (pematang coklat sebagai pembatas).
Karung: 5 karung krem/kuning di petak C (bukan 10+6 seperti 04 — hanya panen kedua yang
dipajang; panen pertama hanya di papan + bar).

## 4. Visual per-shot (9 shot, ~52 dtk — mixed, bukan continuous 04)

| # | shot | framing | yang terlihat |
|---|---|---|---|
| 1 | hook | WS sawah → MS Wiryo, push 1,06 | Petak A hijau luas, langit biru-cyan, Wiryo di pematang (boater jerami); chip SALIBU |
| 2 | masalah | MS → CU Wiryo, arc | Wiryo + Kades di pematang, tunggul sejengkal di petak B belakang |
| 3 | tokoh | MCU Wiryo, push 1,05 | Wiryo bicara ke kamera, Dina di samping; chip TOKOH FIKTIF |
| 4 | rintangan | MS Wiryo, pull 0,94 | Wiryo di depan gubuk, gestur flex→slump; petak B kosong |
| 5 | terobosan | MS → ECU sabit | Wiryo memotong (gestur point/push), sabit di tonggak; callout 20 CM |
| 6 | terobosan | ECU tunas → MCU Dina | Tunggul + tunas hijau + air; Dina menunjuk tunas; callout TUNAS BARU |
| 7 | dampak | WS petak C, pull-out 0,93 reveal | Padi menguning + 5 karung + Wiryo/Dina/Kades; counter 5 KARUNG; tod golden |
| 8 | dampak | MS papan → CU bar | Papan PANEN 1/2 + bar 100% vs 62%; tod golden |
| 9 | twist | MS → CU Wiryo/Kades, push 1,06, kick | Callback bingkai shot 1 (Wiryo di pematang, proud); karung di belakang |

Caption di semua shot: putih tebal + outline hitam, 1–3 kata, pusat 70,3% tinggi,
kata kunci kuning; area 62–78% kosong untuk caption (wajah di atas 60%).

## 5. Storyboard (deskripsi panel — gambar menyusul dari contact sheet render)
1. WS sawah pagi, 3 petak + gubuk. 2. CU Wiryo khawatir, tunggul di belakang.
3. MCU Wiryo + Dina, chip TOKOH FIKTIF. 4. MS Wiryo lesu di depan gubuk.
5. ECU sabit di tonggak, callout 20 CM. 6. ECU tunas hijau berair, callout TUNAS BARU.
7. WS petak C menguning sore, 5 karung. 8. CU papan + bar 100/62.
9. CU Wiryo tersenyum bangga, kick.
