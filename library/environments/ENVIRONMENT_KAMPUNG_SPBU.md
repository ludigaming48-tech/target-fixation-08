# Lingkungan kampung dan SPBU · `code/src/engine/kits/spbu/spbu.tsx` (+ `spbuData.ts`)

Satu set panjang yang dipotong per zona (x ke kanan, z ke arah kamera):
warung kopi (x -24) · gudang (x -12) · pelataran SPBU (x -9..9) · kios pengawas (x 6) · bengkel (x 21) · jalan (z 12..21, lajur z 14,6) · ruang dalam gudang (x -32, gelap).

| komponen | isi |
|---|---|
| `KampungWorld {warung, bengkel, bengkelBg}` | langit, tanah, jalan, pohon, tiang listrik, warung, bengkel; nama dan warna papan bisa diganti |
| `SpbuWorld` | semua di atas + kanopi, 3 pulau pompa, ruko bakso, kios pengawas, gudang, papan harga |
| `Pump {n, rp, liter, eyes, spin, pulse, lit}` | layar angka (Rp / LITER), mata googly, roda meter, selang berdenyut |
| `Scooter` (di `st.cars`, `kind:'scooter'`) | motor sian/warna bebas, boks antar, jarum bensin `fuel` 0..1 |
| `PoliceCar` (`kind:'police'`) | mobil + lightbar berkedip (`lights`) |
| `Can {level}` | kaleng ukur 20 L bertabung kaca |
| `Doc {stamp}` | berita acara dengan stempel "PAS" yang menghantam |
| `Cable {pulse}` | kabel di tanah dengan cahaya berlari |
| `GudangInside {f}` | ruang gelap, kotak sambungan dengan LED, HP berlayar |

Aturan: tambah prop baru dengan gaya sama (material `lookToon`, tekstur kanvas, bentuk primitif), dan daftarkan kotak tabrakan di `spbuSolids()` agar pemeriksa melihatnya.

## Tema ketiga: pasar (v2.2)
`PasarWorld {stalls}` = tanah + jalan + 5 lapak berderet (x -16, -8, 0, 8, 16): meja, dinding belakang, kanopi belang, tumpukan dagangan (`buah`, `sayur`, `ikan`, `bumbu`, `kelontong`), papan nama.
Pembeli berdiri di depan (z 4,4), penjual di belakang meja (z 2,3). Anchor pabrik: `pasar.1.L|C|R|s|s2` sampai `pasar.5...`, lorong `pasar.aisle.A|B|C`.
Tema dipilih di spec (`"theme": "kampung" | "spbu" | "pasar"`); tema baru = satu komponen dunia + satu fungsi solid + anchor (lihat `references/11_FACTORY_PRODUKSI_MASAL.md`, bagian "Menambah tema").
