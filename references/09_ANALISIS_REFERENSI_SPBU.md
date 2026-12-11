# 09 · Analisis referensi: short Indonesia "Pengawas SPBU nyolong bensin" (68,8 detik, 9:16)

Hasil mengukur satu video referensi dengan `code/src/engine/tools/analyze_reference.py` (contact sheet, deteksi cut, loudness, OCR caption)
ditambah pengamatan frame demi frame. Ini **aturan yang diambil**, bukan salinan: dunia, karakter, dan cerita video baru dibuat sendiri
(lihat bagian 8 dan `10_MODE_INDONESIA.md`).

## 1. Angka terukur

| ukuran | referensi | kit lama (Ricks Clips) |
|---|---|---|
| durasi | 68,8 detik, 480x854, 30 fps | 45–65 detik |
| jumlah cut keras | 38 (batas atas: gerak kamera cepat ikut terhitung) | sekitar 15 |
| panjang shot | rata-rata 1,76 detik, median 1,5 detik, min 0,27, maks 6,8 | rata-rata 4,2 detik |
| sebaran shot | 10 shot < 1 detik, 16 shot 1–2 detik, 12 shot 2–4 detik, 1 shot > 4 detik | lebih panjang |
| kecepatan narasi | sekitar 2,0–2,6 kata/detik (OCR kehilangan sebagian kata, jadi ini batas bawah) | 3,3–3,8 kata/detik |
| loudness | -14,0 LUFS, rentang 2,1 LU (suara datar, tanpa jeda panjang) | sama (loudnorm) |
| caption | 1 kata per tampilan, putih tebal, outline hitam, di sekitar 70% tinggi layar | 1–3 kata |

Pelajaran: **tempo Indonesia lebih lambat di kata, tapi lebih rapat di gambar**. Narasi tidak buru-buru, tetapi gambar berganti kira-kira tiap 1,8 detik
dan hampir tiap kata baru yang penting mendapat gambar baru (insert benda, close-up wajah).

## 2. Beat sheet (dibaca dari caption, akurasi sekitar 0,3 detik)

| detik | beat | isi |
|---|---|---|
| 0–5 | HOOK | klaim di judul: pengawas mencuri bensin dari ribuan pembeli tanpa menyentuh tangki |
| 5–8 | tokoh jahat | kerjanya hanya selonjoran dan main HP, cekikikan sendiri (gambar: kursi, kaki di bangku merah) |
| 8–15 | korban 1 | pelanggan ojol mengetuk jarum bensin: "kok cepat abis?" (insert jarum bensin, kamera menukik) |
| 15–22 | korban 2 | montir bengkel menyarankan servis Rp200 ribu, jarum tetap anjlok |
| 22–29 | "pembelaan resmi" | petugas menunjuk layar nol, penera berseragam menstempel "PAS" (insert dokumen, stempel membesar) |
| 29–34 | eskalasi | komunitas ojol di warung kopi saling kirim foto jarum yang anjlok |
| 34–44 | penyelidikan | ojol kembali membawa polisi dan kaleng ukur 20 L; layar 20,00 L, kaleng kurang sebotol air mineral |
| 44–47 | penemuan | polisi mengikuti kabel di tanah ke gudang, menemukan kotak kecil yang tersambung ke HP |
| 47–58 | PENJELASAN | layar pompa tidak melihat bensin, hanya menurut kabel; kotak itu menyuruh angka mulai dari nol dan berlari duluan |
| 58–68 | penutup | pengawas berkeringat, petugas nyengir: callback ke kalimat "nol, Pak" di tengah video |

Rumus ceritanya: **klaim mustahil (hook) > pelaku santai > korban berantai (2–3 orang) > bukti resmi yang menipu > penyelidik membuka > benda penyebab ditemukan
> penjelasan mekanisme dengan gambar > callback**. Mekanisme dijelaskan SETELAH penemuan, dengan insert benda yang bergerak (roda meter, selang berdenyut, angka lari).

## 3. Visual dan kamera

- Karakter: kepala bola putih, alat gerak tipis seperti lidi, badan berupa rompi/seragam berwarna; kostum = identitas (peran terbaca dari warna dan topi).
- Dunia 3D toon bersuara hangat, siang cerah, langit biru dengan awan lembut, bayangan matahari tegas, tiang listrik dan pohon sebagai latar.
- Benda diberi "nyawa" pada momen kunci: layar pompa tiba-tiba punya mata (googly) dan angka lari; selang berdenyut cahaya.
- Kamera: lebih banyak push-in dan insert benda ekstrem (jarum bensin, layar, stempel, kotak kecil) daripada cut antar orang. Wajah dalam MS/MCU, tempat dalam FS.
- Ritme insert: tiap kali narasi menyebut benda (jarum, layar, kabel, kotak) kamera sudah di benda itu.

## 4. Suara dan teks

- Satu pembaca, datar dan cepat, tanpa musik menonjol; -14 LUFS.
- Caption satu kata, kata penting tidak diberi warna lain; titik dua dan tanda kutip dipakai untuk dialog yang dikutip narator.
- Gaya bahasa lisan Indonesia ("nyolong", "cepet", "nemu", "ngikutin"), kalimat pendek, kata kerja aktif.

## 5. Inventaris yang dibutuhkan untuk gaya ini

Lingkungan: pelataran SPBU (kanopi, pompa, pulau, bollard, apar), warung, kios pengawas, gudang (+ ruang dalam gelap), bengkel motor, warung kopi, jalan beraspal.
Benda bergerak: layar pompa (angka), selang berdenyut, roda meter, motor (jarum bensin, boks antar), mobil polisi (lampu), kaleng ukur 20 L, dokumen dengan stempel, kabel di tanah.
Karakter: petugas, pengawas, ojol (beberapa), montir, penera, polisi.
Semua benda ini sudah ada di `code/src/engine/kits/spbu/spbu.tsx` (lihat `library/environments/ENVIRONMENT_KAMPUNG_SPBU.md`).

## 6. Apa yang berubah di kit

1. Alat baru `analyze_reference.py` (langkah 1 alur kerja: ukur, jangan hanya deskripsikan), tersedia lewat `npm run analyze -- video.mp4`.
2. Kit baru `kits/spbu` + `spbuData.ts` (tata letak, solid untuk pemeriksa, format angka Indonesia, helper kursi motor).
3. `CarP` dapat `hl/hw` (jejak kaki), `kind` ('scooter' | 'police'), `box`, `fuel`, `lights`; `check_logic.ts` dan `check_framing.ts` memakainya, jadi motor tidak dihitung sebesar mobil.
4. `Video.tsx` membaca `LAMPS` dan `SHAFTS` opsional dari `look.ts` cerita (sebelumnya terkunci di jalan 1930-an).
5. 6 karakter baru (kostum asli) di kedua tier cahaya (Lite dan Full).
6. Video contoh fiksi `src/videos/02_ojol_telat`.

## 7. Batasan yang jujur

- Kata/detik dan jumlah cut dari OCR dan deteksi adegan adalah perkiraan; dengarkan audio asli untuk kata yang hilang.
- Tidak ada transkrip audio otomatis (tidak ada ASR di lingkungan analisis); narasi dipulihkan dari caption.
- Render 3D belum diuji di mesin pembuat kit (tanpa jaringan/GPU); jalankan `npm run gates:ojol` dan `npm run preview` di komputer Anda.

## 8. Pagar orisinalitas (apa yang sengaja TIDAK ditiru)

- Cerita: video baru fiksi dan berbeda total (ojol yang selalu telat karena menolong orang), bukan kecurangan pompa SPBU.
- Karakter: warna dan kostum berbeda dari referensi (referensi: topi biru + rompi toska, rompi kuning + dasi merah, jaket hijau ojol, seragam cokelat).
  Kit memakai ungu/kuning (Rudi), merah muda berapron (Bu Ratna), biru berkacamata (pelanggan), hijau-lumut + topi oranye (montir), peci hitam (kakek), kemeja biru (koordinator).
- Dunia: nama dan warna papan berbeda ("WARUNG BU RATNA", "BENGKEL JAYA ABADI" biru), motor bercat sian, tanpa pompa/gudang/kabel/kotak.
- Kalimat, urutan adegan, dan twist tidak disalin. Yang dipakai hanya prinsip: tempo, rasio insert, struktur klaim-korban-bukti-penjelasan-callback.
