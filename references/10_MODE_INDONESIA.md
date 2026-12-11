# 10 · Mode Indonesia (short gaya viral Indonesia, bahasa Indonesia)

Pakai ini bila ceritanya berbahasa Indonesia atau bergaya referensi di `09_ANALISIS_REFERENSI_SPBU.md`.

## Alur
1. **Ukur referensi** (jika ada): `npm run analyze -- path/video.mp4` > contact sheet, cut, loudness, caption (butuh ffmpeg; OCR butuh tesseract + `pip install pytesseract opencv-python numpy`; bahasa: tambahkan `--lang ind` bila paket bahasa Indonesia tesseract terpasang). Lihat SEMUA contact sheet sebelum menulis aturan.
2. **Cerita**: fiksi boleh, tapi hook tetap satu kalimat tanpa pembuka, dan fakta di dalam cerita nyata harus dicek. Cek juga bahwa short yang sama belum ada.
3. **Naskah** (rumus di `02_STORY_FORMULA.md`, variasi Indonesia di bawah). Tulis dengan penanda `[shot]` di `script.txt` (contoh: `src/videos/02_ojol_telat/script.txt`).
4. **Suara**: rekam atau buat suara, normalkan -14 LUFS, lalu minta Whisper memberi waktu per kata dengan bahasa Indonesia (mis. `--language id`), simpan `words.json`, lalu `python3 src/engine/tools/timeline.py script.txt words.json voice.wav src/videos/<id>/timeline.ts`. `timeline.py` tidak peduli bahasa.
5. **Bangun**: salin `src/videos/02_ojol_telat` (atau `01_example`), ubah `timeline`, `stage`, `takes`, `set`, `look`. Set: `KampungWorld` (warung, bengkel, jalan) atau `SpbuWorld` (pelataran SPBU lengkap).
6. **Cek dengan kode**: `npm run gates:ojol` (ubah nama video di `package.json` untuk video Anda). Jangan render sebelum PASS.
7. **Render di komputer sendiri** (`npm run preview`, `npm run preview:full`), lihat SELURUH video lewat contact sheet, simpan setiap versi.

## Variasi rumus cerita Indonesia
- Panjang 45–65 detik, **2,0–2,6 kata/detik**, jadi sekitar 90–150 kata (bukan 145–250). Beri napas; gambar yang menjaga energi.
- Hook: klaim yang terdengar mustahil atau lucu dalam satu kalimat ("Rating ojol ini jeblok tiap hari, tapi tidak ada yang tega memecatnya.").
- Kalimat 4–12 kata, kata kerja lisan ("nemu", "ngikutin"), tanda titik dua untuk dialog yang dikutip narator.
- Struktur: klaim > tokoh > korban/keluhan berantai > "bukti" yang meleset > penyelidik/pembalik > benda/fakta penyebab > penjelasan dengan gambar bergerak > callback.
- Tiap benda yang disebut narasi harus tampil di layar saat kata itu diucapkan (insert, `prop:` di `takes.ts`).

## Tempo kamera
- Target rata-rata 1,8–2,5 detik per setup. Satu "shot" di `timeline.ts` boleh berisi beberapa key kamera (`K(...)` dengan `move: 'arc'`), jadi tambahkan key sebelum menambah shot.
- Insert benda ekstrem (jarum, layar, dokumen) 1–1,5 detik, `ecu: true`.

## Checklist orisinalitas
- Cerita, kalimat, dan twist milik Anda; hanya struktur dan tempo yang dipelajari.
- Kostum dan warna karakter tidak sama dengan referensi (cek tabel di bagian 8 dokumen 09).
- Nama dan warna papan toko berbeda; jangan memakai merek asli.
- Fakta nyata (tanggal, angka, nama) dicek dengan sumber; cerita fiksi diberi tanda jelas bila perlu.

## Alat dan konvensi baru
- Format angka Indonesia: `fmtRp(121347)` = `121.347`, `fmtL(12.13)` = `12,13`.
- Motor di `st.cars` dengan `kind: 'scooter'`, `hl/hw` dari `SCOOTER`, rider lewat `seatOnScooter`. Contoh di `src/videos/02_ojol_telat/stage.ts`.
- Pompa (`Pump`), kaleng 20 L (`Can`), dokumen + stempel (`Doc`), mobil polisi (`PoliceCar`), kabel (`Cable`), ruang gudang gelap (`GudangInside`) sudah tersedia di `kits/spbu/spbu.tsx` untuk cerita SPBU.
