# INV-xxx — Laporan Diagnosis Forensik *Read-Only* (ORCHA v1.0.0)

TARGET_PR: #<n>
TARGET_TASK: <T-xxx>
APPROVED_FILES: <path/file1>, <path/file2>
EXECUTOR_ROLE: <ROLE-03B|ROLE-04B|ROLE-05A|ROLE-05B>
RETRY: <1/2|2/2>

- **Tanggal (WIB):** `<YYYY-MM-DD>` | **Penulis:** `ROLE-06-FORENSIK` *(read-only kode)*
- **Ref Kegagalan:** `<AUD-G2-xxx atau run: <ID Actions> @ <40-hex>>`
- **Target Branch (`2C`):** `<Dorong commit baru tanpa force-push ke PR #<n> | Buka PR baru (kode sudah di main)>`

## 1. Akar Masalah (`file:baris` — Narasi <= 15 Baris, Tanpa Permintaan Maaf)
- **Lokasi & Pemicu:** `<path/file>:<baris>` — `<kondisi pemicu dan mekanisme teknis kegagalan>`
- **Dampak Lintas Modul:** `<daftar pemanggil, kontrak, migrasi, atau test terdampak>`

## 2. Riwayat Hipotesis (`H1` Wajib Diisi Saat `RETRY: 2/2`, `#26`)
| Hipotesis | Commit / PR | Pendekatan Struktural | Hasil & Alasan Gagal |
| :---: | :--- | :--- | :--- |
| `H1` | `<SHA/PR atau —>` | `<mekanisme percobaan 1>` | `<bukti gagal atau N/A>` |
| `H2` | `<usulan baru>` | `<lapisan/mekanisme berbeda dari H1>` | `<MENUNGGU EKSEKUSI>` |

## 3. Opsi Rencana Perbaikan (Maksimal 3 Opsi, Label <= 40 Karakter, `#27`, `#35`)
| Opsi | Label Singkat | Tindakan Perbaikan | Risiko Utama |
| :--- | :--- | :--- | :--- |
| **A (Rekomendasi)** | `<label <= 40 char>` | `<diff/langkah spesifik di APPROVED_FILES>` | `<1 risiko nyata>` |
| **B** | `<label <= 40 char>` | `<alternatif>` | `<1 risiko nyata>` |

## 4. Syarat Eksekusi Pemilik Asli (`2A`)
1. Founder memasang label **`diagnosis-approved`** pada PR `role-06/` ini dan me-merge ke `main`.
2. Peran `EXECUTOR_ROLE` mengeksekusi perbaikan **hanya pada `APPROVED_FILES`** (bebas `catch {}`/`except: pass` kosong, stub, `@ts-ignore`, `eslint-disable`, `nosec`, dan pelemahan `tests/`).
