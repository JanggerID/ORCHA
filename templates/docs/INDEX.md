# PRD INDEX — Daftar Fitur & Default Global Proyek (ORCHA v1.0.0)

- **Proyek:** `<Nama Proyek>` | **Tanggal (WIB):** `<STATE.ref_date>` | **Pemilik:** `ROLE-01-PRD`
- **Status Kunci Tunggal:** Lihat `.ai/STATE.json.docs.PRD.status` (perubahan pasca-kunci wajib `.ai/changes/CR-xxx.md` di `origin/main`).

## 1. Default Global Proyek (Netral — Tetapkan per Proyek)
> Bila fitur tertentu membutuhkan nilai berbeda dari default proyek di bawah, tulis alasan eksplisit di file `PRD-<FEAT>.md` fitur tersebut.

| Aspek | Default Proyek | Sumber Ketetapan |
| :--- | :--- | :--- |
| Format tampilan `Rp` (spasi vs tanpa spasi) | `BELUM ADA DATA` | Ditetapkan lewat `DEC-xxx` (penyimpanan DB tetap integer penuh) |
| Lebar target mobile (`px`) | `BELUM ADA DATA` | Ditetapkan lewat `DEC-xxx` / `DESIGN.md` |
| Cakupan tema gelap (*dark mode*) | `BELUM ADA DATA` | Ditetapkan lewat `DEC-xxx` |
| Bahasa label UI & pesan `ERR-xxx` | Bahasa Indonesia alami (`#17`) | Standar `ORCHA v1.0.0` |
| Zona waktu tampilan | `WIB` (`Asia/Jakarta`, simpan `UTC`) | Standar `ORCHA v1.0.0` (`#13`) |

## 2. Daftar Dokumen PRD Modular (`docs/prd/PRD-<FEAT>.md`)
| FEAT-ID | Nama Fitur / Layar | Berkas PRD | Sumber Masuk (`1C`) | Versi | Status G1 |
| :--- | :--- | :--- | :--- | :---: | :---: |
| `FEAT-01` | `<Nama Fitur>` | `docs/prd/PRD-FEAT-01.md` | `<Ide/Dikte | design/drafts/SCR-01>` | `v1.0` | `DRAFT` |
