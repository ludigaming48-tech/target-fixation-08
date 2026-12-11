# 11 · Lembar Adaptasi Tema — 07_padi_salibu "Dipotong, Malah Panen Lagi"

**Judul:** Dipotong, Malah Panen Lagi **Versi:** v1 **Bahasa:** ID
**Fakta / Fiksi:** Mekanisme salibu FAKTA (claims bersumber, gaya `sejarah`, `fiction:false`).
Tokoh Pak Wiryo / Dina / Pak Kades adalah tokoh FIKTIF pembawa cerita (ditandai chip
"TOKOH FIKTIF" di shot tokoh); angka karung 8 → 5 adalah ilustrasi dari rasio sumber
62,5% (Batang Piaman gen-2, IOP 2021), bukan hasil panen nyata seseorang.
**Keluarga potongan:** mixed **Target durasi:** ~52 dtk (107 kata, 2,05 kata/dtk estimasi)
**Suara:** TTS Indonesia perempuan gratis (`/opt/hatch/bin/tts`, suara `vg_id_f32`
Considerate Bell — hangat/ceria), bed suling sintetis lembut, SFX paket kit.

## A. Naskah ringkas
- Hook (1 kalimat): "Sawah ini dipanen, lalu dipotong lagi — dan panennya datang dua kali."
- Mekanisme yang diperlihatkan (ILUSTRASI): potong panen 20 cm → 7 hari kemudian
  pangkas sampai 3 cm → tunas dari ruas bawah + akar baru, tanpa benih baru.
- Twist / penutup: "Jadi satu kali tanam, bisa panen dua kali, tanpa olah tanah lagi."

## B. 19 aspek untuk cerita ini
| # | Aspek | Keputusan untuk cerita ini | Di kit? |
|---|---|---|---|
| 1 | Resolusi | 1080×1920, 30 fps, h264 yuv420p, CRF 16 (tetap) | ada |
| 2 | Gerak kamera | mixed: push-in ~33%, pull-out 2× (reveal petak C + callback), travel/dolly di pematang, pan kecil; kamera bergerak ~72% | ada |
| 3 | Pola kamera | mixed, 9 shot: WS sawah → MS Wiryo → ECU sabit → ECU tunas → MS papan → WS petak C → bar PANEN → MS callback | ada |
| 4 | Suara | Narator perempuan ID (TTS gratis vg_id_f32), −14 LUFS, bed suling sintetis vol 0,18, SFX ≥8/menit (whoosh transisi, pop overlay, hit, ding penutup) | ubah (TTS + bed sintetis baru; SFX dari public/sfx) |
| 5 | Caption/teks | Putih tebal + outline hitam, y 70,3%, 1–3 kata; kata kunci kuning: *dipotong*, *dua*, *tunas*, *tiga*, *enam*, *sekali* | ada (HILITE) |
| 6 | Warna | Palet dominan SATU: hijau padi `#3a7a3a`/`#7ed321` + biru air/langit `#2a7fb8`/`#7ec8e3` + kuning gabah `#d8b83a`; lumpur `#7a5a32`; pahlawan hijau padi muda `#7ed321`; tod: day pagi → golden sore di shot penutup | ada |
| 7 | Karakter (maks 6) | wiryo (petani), dina (cucu), kades (kepala desa) — 3 bernama, semua BARU di kit ini | bangun |
| 8 | Kostum | Wiryo: topi boater jerami `#d8b83a` + kemeja hijau `#3a7a3a` + kumis, tanpa caping/udeng/peci. Dina: bob + dress teal `#2a9a8c`, scale 0,64. Kades: cap hitam `#16141a` + suit marun `#7a2a3a` + kumis | bangun |
| 9 | Aksi | point, present, walk, talk, think, cheer, shrug, flex, bounce, cross — ≥10 jenis, idle ≤50% | ada |
| 10 | Latar | SawahWorld BARU: 3 petak (A hijau tinggi, B tunggul+tunas, C menguning) + pematang + saluran air + gubuk + 2 papan + karung + sabit | bangun |
| 11 | Efek | kick HANYA di punchline (twist), flash 1× masuk shot dampak, pop tunas (via overlay, bukan partikel) | ada |
| 12 | Ekspresi | wiryo smug→neutral→proud; dina worried→surprised→happy; kades worried→surprised→happy; ≥5 jenis | ada |
| 13 | Penambahan karakter | wiryo, dina, kades (LOOKS+SHAPES Lite + Full) + SawahWorld + sawahSolids + anchor sawah.* | bangun |
| 14 | Adegan per shot | 9 shot, 1 gagasan/shot, benda disebut = benda tampil (sabit/tunas/papan/karung di ECU) | ada |
| 15 | Properti pahlawan | sabit, batang 20 cm, tunas baru, papan PANEN 1/2, karung (8 vs 5), papan ILUSTRASI 20 CM → 3 CM | bangun |
| 16 | Komposisi | WS/FS ≥8%, CU/ECU ≥15%, subjek tengah-atas, wajah di atas 60%, area caption 66–73% kosong | ada |
| 17 | HD tanpa blur | HD_STRICT true, tanpa DOF/blur whip/grain; QA edge ratio median ≥0,30, ≤5% frame lembut | ada |
| 18 | Ritme cut | mixed: hard cut ~1,7/10 dtk, transisi halus ~1,5/10 dtk; whip 2×, flash 1×, sisanya cut | ada |
| 19 | Grafik HD | Overlay vektor: chip SALIBU, chip TOKOH FIKTIF, callout 20 CM, callout TUNAS BARU, bar PANEN 1: 100% / PANEN 2: 62%, counter 5 KARUNG | ada |

## C. Tambahan khusus tema
| Aspek tambahan | Keputusan | Di kit? |
|---|---|---|
| 20. Siklus air sawah | Air menggenang di petak B setelah potong pertama (visual: bidang air biru + riak via SFX whoosh); petak A/C air mengkilap | bangun (bidang air SawahWorld) |
| 21. Tunas baru / anakan | ECU tunas hijau dari ruas bawah + akar baru (narasi); tunas digambar sebagai rumpun hijau pendek di petak B | bangun |
| 22. Perbandingan panen 1 vs panen 2 | Papan PANEN 1: 8 karung / PANEN 2: 5 karung + bar 100% vs 62% + narasi "sekitar enam puluh dua persen" | bangun |
| 23. Suara alam sawah | SFX: whoosh angin di travel, tick di hitung tunas, pop di overlay; bed suling sintetis (bukan rekaman) | ubah |
| 24. Jadwal cahaya pagi→sore | Shot 1–7 `day` pagi cerah; shot 8–9 `golden` sore (panen kedua = waktu berlalu, bukan ganti lokasi) | ada (tod per shot) |
| 25. Aturan salibu / fakta | Potong panen 20 cm; potong ulang 7 hari kemudian sampai 3 cm (rentang sumber 3–5 cm); panen ke-2 ~2 bulan (±60 hari, rentang ratoon 40–90 hari); hasil ~62% (rentang 55–70,5%); tanpa tanam ulang/benih/olah tanah | ada (claims) |

## D. Beat sheet
| # | Beat | Kalimat | Lokasi | Tokoh | Aksi | Ekspresi | Properti | Kamera | Transisi | Efek | Grafik |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | hook | Sawah ini dipanen, lalu dipotong lagi — dan panennya datang dua kali. | Petak A, WS | Wiryo | present | smug | padi tinggi | WS → MS, push 1,06 | — | — | chip SALIBU |
| 2 | masalah | Tetangga Wiryo mengira sawahnya mati, karena tunggulnya tinggal sejengkal. | Pematang | Wiryo, Kades | shrug, cross | worried | tunggul | MS → CU Wiryo, arc | cut | — | — |
| 3 | tokoh | Namanya Pak Wiryo, petani di Tanah Datar, yang tidak mau menanam ulang. | Pematang | Wiryo, Dina | talk, point | neutral, happy | — | MCU Wiryo, push 1,05 | cut | — | chip TOKOH FIKTIF |
| 4 | rintangan | Menanam ulang butuh benih baru, olah tanah, dan menunggu berbulan-bulan. | Gubuk | Wiryo | flex → slump | tired | cangkul* | MS, pull 0,94 | whip | — | — |
| 5 | terobosan | Wiryo memotong tunggulnya dua puluh senti, lalu tujuh hari kemudian memangkasnya sampai tiga senti. | Petak B | Wiryo | point → push | proud | sabit | MS → ECU sabit di "sabitnya"→"tiga" | cut | — | callout 20 CM |
| 6 | terobosan | Dari ruas bawah, tunas hijau tumbuh dan berakar baru, tanpa benih baru. | Petak B | Wiryo, Dina | point, think | surprised, happy | tunas | ECU tunas → MCU Dina | whip | — | callout TUNAS BARU |
| 7 | dampak | Dua bulan kemudian, padi itu menguning lagi, dan karungnya terisi lima dari delapan. | Petak C | Wiryo, Dina, Kades | walk, cheer | happy | 5 karung | WS pull-out 0,93 reveal | flash | — | counter 5 KARUNG |
| 8 | dampak | Panen kedua ini sekitar enam puluh dua persen dari panen pertama. | Papan PANEN | Wiryo | point | proud | papan PANEN | MS papan → CU bar | cut | — | bar PANEN 1 100% / PANEN 2 62% |
| 9 | twist | Jadi satu kali tanam, bisa panen dua kali, tanpa olah tanah lagi. | Pematang timur | Wiryo, Kades | present, cheer | proud, happy | karung | MS → CU, push 1,06 | cut | kick | — |

\*cangkul tidak ada sebagai prop engine — shot 4 memakai gestur + gubuk; kata "benih/olah tanah" dibayar visual petak B kosong + papan. (Jujur: tidak ada prop cangkul di dunia; tidak diklaim ada.)

## E. Daftar bangun (celah) dan prioritas
1. Karakter wiryo/dina/kades di charparts Lite + Full (LOOKS + SHAPES) — P1
2. SawahWorld + sawahSolids + anchor sawah.* + cabang factory gen_set/gen_solids — P1
3. Spec 07_padi_salibu.json (sejarah, mixed, 9 shot) → lint → brief → build → check — P1
4. Suara TTS ID perempuan + words.json (alignment silabel, dilabeli estimasi) + bed suling sintetis — P1
5. Push repo public baru → render GH Actions Lite + Full → unduh artifact → QA + contact sheet — P1

## F. Perbandingan (audit variasi)
| Dimensi | Acuan Sudah Panen (deep.json) | 03_tukang_parkir (workflow-1, read-only) | 04_padi_salibu (lane Workflow-2, read-only) | 07 ini |
|---|---|---|---|---|
| Look / ritme | mixed, hard 1,4/10 dtk, soft 2,3/10 dtk, push-in 32%, gerak 61%, median shot 2,07 dtk | hardcut, 24 shot, narator pria + gitar, sore keemasan, PosParkir | continuous, 3 shot, 2,2 cut/mnt, narator perempuan + suling (rencana), Darto/Sari/Lurah, 10→6 karung | mixed, 9 shot, hard ~1,7/10 dtk, narator perempuan TTS ID + suling sintetis, Wiryo/Dina/Kades, 8→5 karung (62%) |
| Tokoh | tanpa tokoh bernama | Sarto caping + kaus bata; pemilik suit coklat | Darto udeng merah + kumis putih; Sari kepang kuning; Lurah peci + batik biru | Wiryo boater jerami + kemeja hijau + kumis; Dina bob + dress teal kecil; Kades cap hitam + suit marun |
| Palet | hijau #788738/#90ba43 + abu-biru, sat 0,45 | jingga sore #e8662a + ungu-biru | hijau muda #7ed321 + biru air, pagi cerah sepanjang video | hijau padi #3a7a3a + biru air + kuning gabah #d8b83a; day → golden (waktu berlalu) |
| Mekanisme | potong ulang (narasi acuan) | — (bukan pertanian) | 1× potong 20 cm, "sebulan" (pemadatan dramatis, dicatat di BRIEF 04) | 2× potong: 20 cm lalu 7 hari kemudian 3 cm; "dua bulan" (sesuai rentang sumber 40–90 hari) |
| Grafik | papan infografis dalam dunia | dinding gambar 3D, caption putih saja | overlay 2D skin sawah, bars 10 vs 6 | overlay vektor kit: chip + callout + bar 100% vs 62% + counter 5 KARUNG |
| Dunia | 1 petak sawah | KampungWorld + PosParkir | SawahWorld v4 (3 petak, dari kit swamp) | SawahWorld v2.3 BARU (3 petak + pematang + saluran air + gubuk, dari Ground kit ini) |

## G. Persetujuan
☑ Naskah dipakai atas perintah L (buat video, lane isolasi; render GH public saja)
☐ Gates lolos ☐ v1 diperiksa (contact sheet 2 fps) ☐ QA PASS
