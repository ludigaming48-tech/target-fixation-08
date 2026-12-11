# factory/ : produksi video massal

Satu **spec JSON** per episode (`episodes/<id>.json`) > `factory.py` > folder video lengkap (`src/videos/<id>/`) > cek > render batch dengan versi dan contact sheet.

```
python3 factory/factory.py new 07_judul --theme pasar --lang id    # kerangka spec
python3 factory/factory.py lint all                                  # aturan cerita, kostum, orisinalitas, tempo
python3 factory/factory.py build all                                 # kompilasi spec > src/videos/<id>
python3 factory/factory.py check all                                 # gates (butuh npm install)
python3 factory/factory.py render all --look both --size preview     # v1, v2, ... + contact sheet
python3 factory/factory.py report                                    # tabel semua episode
```
Isi: `profiles.json` (tempo per bahasa), `styles.json` (5 gaya narasi + rangka beat), `blocklist.json` (frasa dan kostum referensi yang tidak boleh diulang),
`ideas.json` (benih ide), `registry.json` (episode yang sudah dibuat, untuk deteksi naskah mirip). Panduan lengkap: `references/11_FACTORY_PRODUKSI_MASAL.md`.

## v2.3 (19 dimensi)
```
python3 factory/factory.py brief <id|all>                 # 19 dimensi episode: nilai + status (dihitung dari spec)
python3 factory/factory.py render <id> --look both        # default 1080x1920 CRF 16 + contact sheet + QA otomatis; --size preview = draf 540x960
python3 factory/factory.py qa out/<id>/v1_lite_full.mp4   # gerbang kualitas satu render (resolusi, ketajaman, loudness, caption, ritme)
```
Tambahan spec: `look` (hardcut|mixed|continuous), `hd.strict`, `output`, per shot: `tod`, `transition` (cut|whip|flash), `fx`, `overlays`, `sfx`, dan penanda `*kata*` untuk kata kunci kuning. `style_profiles.json` = profil terukur dari 16 acuan.
Panduan: `references/12_STYLE_BIBLE_19.md` dan `references/13_WORKFLOW_VIDEO_BARU.md`.
