# 11 · Pabrik video: produksi massal dengan tema dan narasi berbeda

Tujuan: dari satu ide ke video siap render tanpa menulis kode TypeScript tangan, dan mengulanginya puluhan kali tanpa episode yang kembar.
Mesin: `code/factory/factory.py`. Satu **spec JSON** per episode adalah satu-satunya yang Anda (atau Claude) edit; folder `src/videos/<id>/` adalah hasil kompilasi.

## 1. Alur satu episode (aturan sutradara tetap berlaku)

| langkah | siapa | keluaran |
|---|---|---|
| 1 ide | Anda / peran Riset | satu baris tema + gaya (`factory/ideas.json` sebagai bank benih) |
| 2 fakta + duplikat | peran Riset | cerita nyata: `claims` bersumber https; semua: cek YouTube/TikTok untuk short yang sama |
| 3 naskah | peran Penulis | teks tiap shot di spec, dengan `style` dan `beat` per shot; **tampilkan ke Anda dan tunggu OK** |
| 4 cast, set, kamera | peran Sutradara | `people`, `cars`, `pumps`, `cam` di spec |
| 5 lint | mesin | `python3 factory/factory.py lint <id>`: harus tanpa FAIL |
| 6 build | mesin | `python3 factory/factory.py build <id>` > `src/videos/<id>/` |
| 7 cek | mesin | `check <id>` (gates keras) atau `npm run gates` bila mau satu per satu; jangan render sebelum lolos |
| 8 render | mesin | `render <id> --look both`: `out/<id>/v1_lite_*`, `v1_full_*`, contact sheet `v1_*_sheets/` |
| 9 tinjau | Anda + Claude | lihat SELURUH contact sheet, perbaiki spec, build ulang, render v2, dan seterusnya |

Perintah massal: `lint all`, `build all`, `check all`, `render all --look lite`, `report`.

## 2. Format spec (ringkas)
```json
{ "id": "07_judul", "title": "...", "lang": "id", "profile": "id-viral", "style": "komedi", "theme": "pasar",
  "fiction": true, "claims": [], "world": {"stalls": [{"name": "BUAH PAK JONO"}]}, "props": {},
  "shots": [ { "name": "hook", "beat": "hook", "text": "Satu kalimat hook.",
      "people": [ {"who": "penjual", "at": "pasar.1.s", "acts": [[0,"idle","happy"],[40,"wink","happy"]], "gaze": "cam"} ],
      "cars":   [ {"id": "a", "kind": "park|ride|police", "at": "road.A", "ry": "E|W|N|S", "col": "cyan", "box": "orange", "fuel": [0.4, 0.9, 45]} ],
      "pumps":  [ {"n": 2, "at": "pump.2", "rp": [0, 200000, 90], "liter": [0, 20, 90], "eyes": 0, "run": true} ],
      "cam":    [ {"sub": "penjual", "size": "MS", "az": 0, "el": 5, "fov": 42, "push": 1.05},
                  {"sub": "pelanggan", "size": "MCU", "az": -15, "el": 3, "fov": 36, "at": "word:menawar", "move": "arc", "lead": 0.3, "dur": 0.7} ] } ] }
```
- **Orang**: `at` (anchor atau `[x, z]`, plus `dx`/`dz`), `acts` (`[frame, gerakan, ekspresi]`) atau `act`+`expr`, `talk`, `dir`, `gaze` (`cam` atau anchor), `path` (`[frame, x, z]`, jalan mulus), `follow` (`{car, dx, dz}`, mengikuti motor, mis. mendorong), `rider` (id motor).
- **Motor**: `park` (diam), `ride` (`path` frame/x/z, arah mengikuti jalur), `police` (mobil polisi). `ry`: `E` ke kanan, `W` ke kiri, `S` menghadap kamera (wajah pengendara terlihat), `N` membelakangi kamera.
- **Kamera**: `sub` = id karakter, daftar id, `prop:nama` (didefinisikan di `props`), atau `pos:x,y,z,r`. `at`: kosong (awal shot), `"word:kata"` (saat kata itu diucapkan; kata huruf kecil tanpa tanda baca), atau `"+1.2"` (detik setelah awal shot).
- **Anchor**: `warung.L|C|R|back|back2`, `bengkel.back|cust|cust2|park`, `road.A|B|C|lane2|kerb0|kerbL|kerbR`, `spbu.p1|p2|p3|booth|gudangDoor|inside|insideBox`, `pump.1|2|3`, `pasar.<1-5>.L|C|R|s|s2`, `pasar.aisle.A|B|C`.
- Timeline: bila `episodes/<id>/voice.wav` dan `words.json` (waktu per kata dari Whisper, `--language id`) ada, `build` memakai `timeline.py`; bila tidak, waktu diperkirakan dari tempo profil.

## 3. Gaya narasi (`factory/styles.json`)
Tiap gaya punya rangka beat yang WAJIB: lint menolak episode yang melewati beat atau urutannya terbalik.

| gaya | beat | fakta nyata? | kapan dipakai |
|---|---|---|---|
| `bongkar` | klaim, tokoh, korban, (bukti), penyelidik, penyebab, penjelasan, callback | boleh fiksi | kecurangan/kebenaran tersembunyi (hati-hati meniru referensi SPBU) |
| `hangat` | hook, tokoh, keluhan, usaha, kejutan, penjelasan, penutup | fiksi | tampak buruk tapi alasannya baik |
| `sejarah` | hook, masalah, (tokoh), rintangan, terobosan, dampak, twist | **wajib** (`fiction:false` + `claims` bersumber) | penjelas fakta singkat |
| `komedi` | hook, setup, eskalasi1, eskalasi2, (eskalasi3), ledakan, tag | fiksi | premis absurd yang membesar (aturan tiga) |
| `misteri` | hook, keanehan, (saksi), penyelidikan, petunjuk, jawaban, penutup | fiksi | fenomena sehari-hari yang janggal; petunjuk harus terlihat di gambar sebelum jawaban |

## 4. Yang diperiksa lint (tanpa node)
Hook (satu kalimat, <= 16 kata, bukan "pada suatu hari"), durasi 45–65 detik, kata/detik sesuai profil (id: 2,0–2,8; en: 2,8–3,9), rangka beat gaya, fakta bersumber untuk cerita nyata, karakter/gerakan/ekspresi/anchor/prop yang ada, kamera di setiap shot, kata pemicu kamera ada di teks shot,
rata-rata setup kamera <= 3,6 detik, frasa dan kostum referensi (`blocklist.json`) tidak terulang, dan naskah tidak mirip episode lain (`registry.json`, Jaccard trigram > 0,3 = gagal).

## 5. Menambah sesuatu (tanpa merusak yang lama)
- **Karakter**: tambah id di `Who`, `LOOKS`, `SHAPES` pada `engine/chars/charparts.ts` DAN `engine/chars_full/charparts.ts`; ganti warna agar tidak mirip kostum di `blocklist.json`.
- **Tema** (dunia baru): (1) komponen `XWorld` di `kits/spbu/spbu.tsx` (pakai `Ground` bila perlu), (2) fungsi solid di `spbuData.ts` (kotak `[x0,x1,y0,y1,z0,z1,nama]`), (3) anchor di `factory.py` (`ANCH`) dan nama tema di `THEMES`, (4) cabang di `gen_set`/`gen_look`/`gen_solids`. Lalu buat satu spec contoh dan jalankan `build` + `check`.
- **Gaya narasi**: tambah blok di `styles.json` (beats, optional, needs_facts, hook, avoid). Tidak perlu kode.
- **Profil bahasa**: tambah di `profiles.json` (tempo, batas hook, pembuka terlarang).
- **Referensi baru**: ukur dengan `npm run analyze -- video.mp4`, tulis aturan di dokumen baru seperti `09_...`, dan masukkan frasa/kostumnya ke `blocklist.json`.

## 6. Batasan yang jujur
- Render 3D dan gates penuh belum bisa diuji di lingkungan pembuat kit; yang sudah diuji: kompilasi spec, pengecekan tipe terhadap mesin, pemeriksa logika (tabrakan) pada setiap episode contoh. Setelah `npm install`, jalankan `factory.py check all`, lalu lihat contact sheet.
- Waktu kata di timeline adalah perkiraan sampai Anda memberi suara + `words.json`.
- Gerakan/pose khusus (mis. `push`, duduk di motor) perlu dilihat di layar; sesuaikan `dx/dz`, `view`, atau `ry` di spec, jangan di folder hasil kompilasi (akan tertimpa).
