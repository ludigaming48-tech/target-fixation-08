# 13 · Workflow: video baru bergaya acuan dengan tema dan narasi berbeda

Prinsip: gaya dipelajari dari acuan (aturan, bukan salinan), tema dan narasi selalu baru, dan 19 dimensi dikontrol oleh data (spec + profil), bukan oleh ingatan. Hasil akhir selalu 1080×1920.

## A. Intake (tanyakan atau tetapkan dulu)
| keputusan | pilihan | dampak |
|---|---|---|
| tema dunia | `kampung`, `spbu`, `pasar` (atau tema baru) | latar, prop, anchor |
| narasi | ide + bahasa; cerita fiktif boleh; cerita nyata wajib bersumber | `fiction`, `claims` |
| gaya cerita | `bongkar`, `hangat`, `sejarah`, `komedi`, `misteri` | rangka beat |
| look (ritme kamera) | `hardcut` (cepat), `mixed`, `continuous` (kamera menembus dunia) | target cut, push-in, transisi |
| cast dan kostum | dari `library/characters`; tambah bila perlu | kostum tidak boleh mirip acuan |
| grafik | angka/label yang akan muncul (overlay) | `overlays` |
| suara | voice (rekam/TTS), musik latar, daftar sfx | `episodes/<id>/voice.wav`, `sfx` |

## B. Langkah-langkah (satu episode)
1. **Ide + cek duplikat + fakta**: cari di YouTube/TikTok; cerita nyata: isi `claims` dengan sumber https.
2. **Naskah**: tulis `shots[].text` (45–65 detik; 2,0–2,8 kata/detik untuk Indonesia), beri `beat` sesuai gaya, tandai kata kunci dengan `*kata*`. **Tampilkan ke pengguna dan tunggu OK.**
3. **Spec 19 dimensi**: `python3 factory/factory.py new <id> --theme <tema>` lalu isi: `look`, `style`, `world`, `tod` per shot, `people` (aksi + ekspresi bervariasi), `cars/pumps/cans/docs`, `props` (untuk insert benda), `cam` (ukuran + gerak + `at`), `transition`, `fx`, `overlays`, `sfx`.
4. **Lint**: `python3 factory/factory.py lint <id>` harus tanpa FAIL; peringatan = pekerjaan sutradara (ritme, komposisi, aksi, suara).
5. **Laporan dimensi**: `python3 factory/factory.py brief <id>` menampilkan 19 dimensi episode itu dan statusnya.
6. **Build**: `python3 factory/factory.py build <id>` (membuat `src/videos/<id>/`; jangan edit file hasil kompilasi).
7. **Suara nyata**: simpan `episodes/<id>/voice.wav` (-14 LUFS) dan `words.json` (waktu per kata, Whisper `--language id`), lalu `build` lagi.
8. **Cek keras**: `python3 factory/factory.py check <id>` (gates logika + framing). Jangan render sebelum lolos.
9. **Render akhir**: `python3 factory/factory.py render <id> --look both` (default 1080×1920, CRF 16) menghasilkan `out/<id>/v<N>_lite_full.mp4`, `v<N>_full_full.mp4`, contact sheet, dan `v<N>_*_qa.json`.
10. **QA mesin**: `qa_render.py` otomatis menolak: bukan 1080×1920@30, ketajaman tepi rendah, >5% frame lembut, loudness di luar -14 ±1,5 LUFS, caption bukan di 66–73%.
11. **Tinjauan manusia**: buka SELURUH contact sheet dan periksa daftar di bagian C. Perbaiki di spec, `build`, render `v<N+1>`. Simpan semua versi.
12. **Setujui**: hanya render yang QA-nya PASS dan sudah ditinjau.

## C. Checklist tinjauan contact sheet (19 dimensi)
Resolusi dan ukuran file benar · kamera tidak hanya push-in terus · pola: hook, establishing, insert benda, pengungkapan · suara: voice jelas, sfx di transisi · caption di sepertiga bawah, kata kunci kuning terbaca · warna: satu palet dominan per tema · karakter terbaca (kepala tidak tertutup) · kostum beda dari acuan · aksi bervariasi · latar tidak kosong · efek (kick/flash) pada punchline saja · ekspresi kontras · figuran bila perlu · satu gagasan per shot · prop bertulisan terbaca penuh · subjek tidak menabrak caption · tidak ada blur atau tepi lembut · ritme cut sesuai look · grafik 2D tajam.

## D. Produksi massal
`factory.py lint all` > `build all` > `check all` > `render all --look lite` > `report` (satu tabel semua episode). Bank ide: `factory/ideas.json`. Daftar episode dan status: `factory.py report`.

## E. Mengembangkan workflow ke depan
Tambah referensi baru ke korpus (`analyze_deep.py` + `profile_from_reference.py`), tambah dimensi (pengukuran + aturan + render), tambah tema/karakter/gaya narasi. Semua perubahan ditulis di `12_STYLE_BIBLE_19.md` dan diuji dengan `lint all` serta `check all`.
