# STITCH_BRIEF — Spesifikasi Layar & Prompt Google Stitch (<FEAT-01>)

- **Versi:** `v1.0` | **Tanggal (WIB):** `<STATE.ref_date>` | **Pemilik:** `ROLE-04A-SPEC`
- **Acuan Default:** `docs/prd/INDEX.md` (format `Rp`, lebar mobile, *dark mode*). Variasi wajib mencantumkan alasan.

## 1. Catatan `MODE-REVERSE` (Khusus Alur Desain Dulu `1C` dari `design/drafts/SCR-xx/`)
| Aspek Tak Tampak di Gambar | Temuan / Celah | Tindak Lanjut (`ROLE-00A` / `ROLE-01`) |
| :--- | :--- | :--- |
| Hak akses (`PERM-xx`) & anti-IDOR | `BELUM ADA DATA` | Tetapkan di `PRD-<FEAT>.md` §2 & §13 |
| 4 kondisi (`loading`/`empty`/`error`/`409`) | `BELUM ADA DATA` | Tetapkan di `PRD-<FEAT>.md` §8 & §9 |
| Format `Rp`, `WIB`, *dark mode*, tautan navigasi | `BELUM ADA DATA` | Konfirmasi di `INDEX.md` / `PRD` |

## 2. Spesifikasi `TAHAP-1` — `SCR-01` (`FLOW-01` | `PERM-01` | `API-01` | `T-002`)
| Elemen UI | Field JSON (`openapi.yaml`) | Sumber ENUM / Format | Label Bahasa Indonesia Alami |
| :--- | :--- | :--- | :--- |
| Total Bayar | `items[].total_rp` | Integer -> `Rp` (`INDEX.md`) | Total Pembayaran |
| Lencana Status | `items[].status` | `ENUM-01.label_id` (`enums.json`) | Draf / Menunggu Persetujuan / Selesai |

- **4 Kondisi Layar Wajib:** `loading` (skeleton + kunci tombol) · `empty` (pesan alami + aksi utama) · `error` (`ERR-001` + tombol "Muat Ulang") · `success` (data utama; tangani `409` dengan refresh).

## 3. Prompt Siap Tempel ke Google Stitch — `SCR-01`
```text
Buat layar <Nama Layar> (mobile-first <lebar dari INDEX.md>) berbahasa Indonesia alami.
Tampilkan 4 kondisi: loading, empty, error (dengan tombol "Muat Ulang"), dan success.
Gunakan contoh data netral Indonesia (bukan data produksi) dan format nominal <default Rp INDEX.md> serta waktu WIB.
Sertakan elemen: <daftar komponen, tombol, dan filter ENUM-01>.
```

## 4. Checklist 3 Langkah Manual Touchpoint Founder (`DESIGN_BOUND`)
1. Tempel prompt di atas ke **Google Stitch**.
2. Ekspor **ketiga file lengkap (*triad*)**: `code.html`, `.png`, dan `DESIGN.md`.
3. Unggah ketiganya ke `design/stitch/SCR-01/` (status `DESIGN_BOUND`), lalu jalankan **`ROLE-04B-EXTRACT`** (`T-002`).
