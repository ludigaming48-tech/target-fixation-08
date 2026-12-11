# 12 · Style Bible 19 dimensi (dari analisis 16 video acuan)

Sumber: 16 video acuan unik (17 file; satu duplikat) yang diukur dengan `code/src/engine/tools/analyze_deep.py` dan dilihat frame demi frame (contact sheet).
Data mentah: `references/analisis_acuan/<video>/deep.json` + `overview.jpg`; tabel gabungan: `references/analisis_acuan/RINGKASAN.md`; profil numerik: `code/factory/style_profiles.json`.
Semua acuan adalah salinan unduhan 480p/720p (bitrate 0,6–1,8 Mbps), jadi **angka resolusi dan ketajaman bukan target kita**: target kita ditetapkan aturan 1080p di bawah.

Cara membaca: tiap dimensi punya (A) apa yang ditemukan di acuan, (B) aturan yang dipakai pabrik (WAJIB = ditolak mesin bila dilanggar; STANDAR = peringatan lint), (C) di mana diatur.

## Tiga keluarga gaya potong (dipilih lewat `"look"` di spec)
Acuan terbelah tiga menurut cara adegan berganti (n kecil, jadi rentang bersifat petunjuk):

| look | ciri | hard cut /10 s (p10–p90) | transisi halus /10 s | median shot | push-in % waktu | kamera bergerak % | acuan |
|---|---|---|---|---|---|---|---|
| `hardcut` | cut keras tiap 1,5–3 detik, kamera sebagian besar tenang di antara cut | 2,8–4,8 | 3,7–6,3 | 1,6–3,0 s | 17–30 | 34–54 | Pengawas SPBU, Parkir, Dig-up, Warships, videoplayback 1 & 4 |
| `mixed` | cut dan gerak kamera seimbang | 1,1–2,3 | 2,0–3,2 | 2,3–5,0 s | 23–41 | 53–61 | Pink Cell, Mine Salting, Sudah Panen, videoplayback 2 |
| `continuous` | hampir tanpa cut: kamera menembus dunia, adegan berganti lewat gerak/whip/morph | 0,1–0,6 | 1,0–6,2 | 9–48 s | 16–40 | 42–76 | Pirate, Ancient Jar, Big Ships, Nepa hut, videoplayback 1(1) & 3 |

Hasil penting: pendeteksi cut biasa menghitung 0–3 cut pada gaya `continuous` padahal adegan berganti puluhan kali. Karena itu pabrik menghitung **dua hal**: hard cut dan transisi halus (whip, flash, gerak kamera).

## Dimensi 1–19

**1 · Resolusi 1080p, rasio 9:16 (WAJIB).**
A: acuan 480×854 atau 720×1280 @30 fps, h264; tidak ada yang 1080p. B: hasil akhir WAJIB 1080×1920 @30, h264, yuv420p, bitrate >= 8 Mbps (CRF 16); `factory render` default memakai komposisi `Video` (1080×1920); `--size preview` (540×960) hanya draf dan diberi label DRAFT. `qa_render.py` GAGAL bila ukuran/fps lain. C: `Root.tsx`, `factory.py render`, `qa_render.py`, `style_profiles.json` > `_mandatory.output`.

**2 · Gerak kamera.**
A (porsi waktu, tiap 1 detik diklasifikasi): push-in 12–43% (median 23%), pull-out 4–27% (median 15%), pan 0–25% (median 7%), tilt 0–21% (median 4%), kamera hampir diam dengan benda yang bergerak 12–50% (median 22%), guncangan genggam 0–15%; hampir tidak ada detik yang benar-benar statis. Kamera bergerak 32–76% waktu. Pull-out bukan jarang: dipakai untuk pengungkapan. B: porsi push-in dan kamera bergerak dicek lint terhadap profil `look`; lint juga meminta minimal ada pull-out (`push` < 1, mis. 0.93) untuk pengungkapan. C: `cam` di spec: `push` (>1 mendorong, <1 menarik), `move` (`arc`, `pullpush`, `pan`, `dolly`, `whip`).

**3 · Pola kamera.**
A (pola yang berulang): (a) hook = wajah/tokoh MS lalu push pelan; (b) establishing FS lalu masuk ke MS/MCU; (c) saat narasi menyebut benda, insert CU/ECU benda itu (jarum, tiket, layar, papan, stempel, kertas); (d) pengungkapan = pull-out atau FS; (e) gaya continuous: whip atau dolly menyambung adegan; (f) siklus siang > senja > malam dipakai untuk menandai waktu. B: lint memperingatkan >3 setup identik berturut-turut, FS/WS terlalu sedikit, insert CU/ECU terlalu sedikit. C: `size`, `move`, `at: "word:..."`, `prop:`.

**4 · Suara.**
A: semua yang beraudio dinormalkan -14 LUFS (rentang -13,9 sampai -14,6; dua pengecualian -15,7 dan -18,5), LRA rendah; satu suara narator datar, tanpa jeda panjang; 68–139 onset/menit (suku kata + efek suara); musik latar ada tapi rendah. Lima file `videoplayback` tidak punya audio (hanya video). B: WAJIB -14 ±1,5 LUFS, true peak <= -1 dBFS (QA). STANDAR: efek suara >= 8 per menit (whoosh di transisi, pop/hit di overlay dan twist, ding di penutup). C: `sfx` per shot di spec (`public/sfx/*.wav`: paket sintetis whoosh, hit, pop, tick, riser, ding, stamp; ganti dengan SFX berlisensi untuk rilis), `episodes/<id>/voice.wav` + `words.json`, bed musik di `AUDIO.bed` (volume 0,18).

**5 · Caption / teks.**
A: caption selalu di garis y = 66,6–72,3% tinggi layar (median 70,4%), tinggi huruf 2,0–2,5% layar, putih tebal berkontur hitam, 1–3 kata per tampilan, ganti keras tanpa animasi, 0,07–3,1 kali ganti per detik (umumnya 0,7–2,4; yang rendah = caption panjang). Dua keluarga: caption putih biasa dan caption dengan **kata kunci kuning** (seri Jadi Begini). Teks info di luar caption: label "ILUSTRASI", papan nama, angka. B: WAJIB y 66–73%; kata kunci disorot dengan `*kata*` di teks spec (warna #ffd83a). C: `Caption` di `Video.tsx` (Archivo Black 74 px @1080), `HILITE` di `look.ts`.

**6 · Warna.**
A: saturasi rata-rata 0,31–0,61 (median 0,49), kecerahan 0,41–0,64; porsi warna hangat 0,14–0,95. Palet per video bertema kuat: penjara = jingga + merah muda bata; tambang = amber/emas hangat (warm 0,95); bajak laut = pastel cerah lalu senja ungu; Ancient Jar = merah-emas istana, senja, malam biru bulan; kapal = biru + emas; padi = hijau + langit biru + kuning. Satu tema = satu palet dominan, bukan pelangi. B: STANDAR (QA): saturasi 0,25–0,70, kecerahan 0,35–0,78. C: `tod` per shot (`day`, `golden`, `workshop`, `indoor`), warna kostum/set, grade di `look.ts`.

**7 · Karakter.**
A: kepala bola putih berkontur, tangan-kaki seperti lidi; bentuk badan (kotak, lonjong, dumpling) membedakan tokoh; protagonis kecil, tokoh sekunder variatif; hewan/benda berkepribadian muncul sesekali (ular, katak, pompa bermata). B: karakter baru dari `library/characters` + `charparts.ts`; id wajib valid. C: `people[].who`.

**8 · Kostum karakter.**
A: kostum = identitas peran dan warna = peran: napi jingga bernomor, sipir biru bertopi, penambang beanie kuning, penipu jas putih + topi tinggi + kumis, tukang parkir rompi jingga + topi biru, bajak laut kaos garis merah-putih + bandana, petani peci + batik, tukang cukur apron. B: kostum baru tidak boleh meniru kostum acuan (`blocklist.json`); lint memeriksa kemiripan warna. C: `LOOKS` di `charparts.ts` (kedua tier).

**9 · Aksi karakter.**
A: aksi ekspresif dan besar (menunjuk, mengangkat bahu, melompat, memukul, mendorong, berlari, jatuh), dipotong pendek; tokoh jarang diam lebih dari sebuah beat. B: STANDAR: <= 50% aksi `idle`, >= 5 jenis aksi. C: `act`, `acts: [[frame, aksi, ekspresi]]`, `path`, `follow`.

**10 · Latar tempat.**
A: satu dunia per cerita, padat prop dan terbaca dalam satu frame (sel penjara, tambang, geladak kapal, loket parkir, sawah, kastil, barber). Tempat berubah mengikuti cerita; ada insert potongan/penampang (isi mekanisme). B: tema dunia di spec (`kampung`, `spbu`, `pasar`); dunia baru = komponen + solid + anchor. C: `theme`, `world`, `kits/spbu/spbu.tsx`.

**11 · Efek.**
A: kick/guncangan kamera pada punchline, flash putih pada pengungkapan, partikel (hujan, salju, percikan, asap, ledakan), cahaya (glow jendela, sinar matahari terbenam, kunang-kunang), kepala berubah merah/ungu saat marah, distorsi lensa pada transisi. B: tersedia: `fx` (`kick`, `whip`, `flash`), transisi `whip`/`flash`, overlay. Belum ada: partikel hujan/asap dan efek kepala marah (lihat "Penambahan ke depan"). C: `fx`, `transition`.

**12 · Ekspresi wajah.**
A: ekspresi sangat kontras per beat (datar-curiga, tertawa lebar, kaget mata bulat, marah gigi rapat, licik setengah mata, sedih). B: STANDAR: >= 5 ekspresi berbeda per episode. C: `expr` (`neutral happy fake sad smirk worried surprised closed wink angry smug tired proud`).

**13 · Penambahan karakter bila perlu.**
A: hampir tiap acuan menambah tokoh figuran saat cerita membutuhkan (kerumunan, antrean, pasukan, hewan). B: tambah karakter baru (look + shape di kedua tier), cek tidak mirip acuan, daftarkan di `library/characters`. C: lihat `11_FACTORY_PRODUKSI_MASAL.md` bagian "Menambah sesuatu".

**14 · Adegan per shot.**
A: satu shot = satu gagasan visual = 1–3 kalimat; narasi dan gambar sinkron kata per kata (benda disebut = benda tampil). B: tiap shot punya `text`, `beat`, orang/motor/prop, dan >= 1 kamera. C: `shots[]` di spec.

**15 · Property.**
A: prop yang terbaca: papan bertulisan, angka (tiket, timbangan, layar pompa), kertas, stempel, peta, tongkat, alat; prop tulisan selalu terbaca penuh saat disorot (makro). B: STANDAR: minimal satu insert benda (`prop:`) per episode; teks prop dibuat tajam (kanvas bertekstur di resolusi render). C: `props`, `cars`, `pumps`, `cans`, `docs`, `overlays`.

**16 · Komposisi.**
A: subjek di tengah-atas dengan caption di sepertiga bawah; kepala bulat sebagai jangkar; ukuran shot bervariasi (CU sangat sering pada acuan hard-cut); foreground dipakai sebagai bingkai (jeruji, tiang, daun). B: STANDAR: CU/ECU >= 10–20% setup dan FS/WS >= 5–10% sesuai look. C: `size`, `az`, `el`, `fov`.

**17 · Visual dan grafik HD jelas, tanpa blur (WAJIB).**
A: acuan memakai DOF/blur gerak pada whip dan latar; 2 dari 16 punya >5% frame lembut (Pink Cell 6,5%, Big Ships 9,4%). Ukuran pembanding: rasio tepi (gradien terkuat dibanding kontras frame) median 0,33–0,52; 0–9,4% frame lebih lembut dari 60% median. B: mode `HD_STRICT` (default, tidak bisa dimatikan lewat lint): tanpa DOF, tanpa blur whip, tanpa grain; QA GAGAL bila rasio tepi median < 0,30 atau >5% frame lembut. C: `look.ts` `HD_STRICT`, `qa_render.py`.

**18 · Ritme cut.**
A: lihat tabel keluarga gaya; durasi acuan 48–117 detik (median 64 s). Hook: tempo tinggi di 5 detik pertama pada hard-cut. B: durasi target 45–70 detik; hard cut dan transisi per 10 detik dicek terhadap profil `look`. C: `look`, `transition`, jumlah key kamera.

**19 · Grafik HD tanpa blur.**
A: grafik 2D acuan: label "ILUSTRASI", papan angka ("7 DAYS", "84% FEWER", "20,00"), bar HUD (ANNA/BELLA), diagram peta, cincin infografik, hitung mundur flip. B: grafik 2D digambar sebagai teks vektor di resolusi render (tidak pernah diperbesar dari gambar), jadi tajam di 1080p; jenis: `chip`, `callout`, `counter`, `bar`. C: `overlays` di spec, `Overlays` di `Video.tsx`.

## Penambahan ke depan (cara menambah dimensi atau gaya)
1. **Referensi baru**: `python3 src/engine/tools/analyze_deep.py video.mp4 out/` > lihat `overview.png` > masukkan ke kelompok look yang cocok > `python3 src/engine/tools/profile_from_reference.py <nama> <deep.json ...> --into factory/style_profiles.json`.
2. **Dimensi baru** (mis. partikel hujan, efek marah): tambah kolom pengukuran di `analyze_deep.py`, tambah aturan di `factory.py` (`lint`, `brief`), tambah rendernya di `Video.tsx`, catat di dokumen ini.
3. **Tema baru**: komponen dunia + solid + anchor (lihat 11).
4. Setiap perubahan: jalankan `factory.py lint all`, `build all`, dan `check all`.
