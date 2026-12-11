# Suara narasi 08_target_fixation — "Makin Ditatap, Makin Nabrak"

- Voice: `/opt/hatch/bin/tts`, `avocado_v2:vg_id_m41` (Pria muda Indonesia,
  nada menengah-rendah — varian H dari panduan suara; BUKAN voice D padi
  `qvd_04170` perempuan hangat).
- Speed: **102** (kalibrasi: 108 -> 78,42 dtk; 103 -> 81,02 dtk;
  101 -> 85,75 dtk; 102 -> 83,42 dtk, terpilih, paling dekat target 82,5 dtk).
- Proses: `acompressor(threshold=-24dB:ratio=4:attack=5:release=150)` +
  loudnorm 2-pass ke -14 LUFS (pass 1 ukur: I -30,27 / TP -14,69 / LRA 1,80 /
  thresh -40,45 / offset 0,32; pass 2 linear=false).
- Hasil terukur (ffprobe + loudnorm): **83,42 dtk, 48 kHz mono pcm_s16le,
  -14,08 LUFS / TP -1,49 / LRA 1,60**. F0 median 133,3 Hz (pria).
- words.json: faster-whisper `small` (cache lokal), `language=id`,
  word_timestamps=True; 205 token mentah diselaraskan ke 204 kata naskah
  (difflib + split proporsional per panjang kata pada blok non-1:1).
  22 token non-1:1 (pecahan hyphen, "24 km" untuk "Dua puluh empat kilometer",
  "Dharma"/"brook"/"setang" — kekhasan transkripsi Whisper; timestamp tetap
  span Whisper asli). File mentah: words-whisper-raw.json.
- Jalur yang GAGAL (terbukti, bukan teori):
  - Edge TTS `id-ID-ArdiNeural` (3x): TLS lolos setelah patch SSL_CTX ke
    CA bundle egress, tapi WebSocket upgrade gagal konsisten —
    `WSServerHandshakeError: 101, Invalid connection header` (proxy egress
    MITM menghilangkan header Connection: upgrade pada respons 101).
  - Piper offline `id_ID-news_tts-medium`: sintesis BERHASIL (89,51 dtk
    @length_scale 1,0) tapi suara PEREMPUAN (F0 median 250 Hz, bulk 210-280 Hz;
    pembanding voice D perempuan: 190,5 Hz) — tidak memenuhi "pria muda",
    jadi tidak dipakai. File mentah: voice-raw-piper.wav.
- Salinan identik (md5 sama): `code/public/08_target_fixation/voice.wav`.
