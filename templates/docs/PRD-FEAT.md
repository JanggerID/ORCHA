# PRD — <Nama Fitur / FEAT-01>

- **Versi:** `v1.0` | **Status:** `<DRAFT|SIAP AUDIT G1>` | **Tanggal (WIB):** `<STATE.ref_date>` | **CR:** `—`
- **Sumber Masuk (`1C`):** `<Brief ROLE-00A | design/drafts/SCR-xx>` | **Pemilik:** `ROLE-01-PRD`
- **Catatan Kunci:** Status `TERKUNCI` disimpan eksklusif di `.ai/STATE.json.docs.PRD.status`. Tandai aturan lama `[SUPERSEDED BY CR-xxx]` saat `CR-xxx [BREAKING]`.

## 1. Ringkasan & Lingkup (`FEAT-xx` & `OUT-OF-SCOPE`)
- **Tujuan (`FEAT-01`):** `<pernyataan terukur 1–2 kalimat>`
- **Masuk Lingkup:** `<daftar kapabilitas aktif>`
- **Di Luar Lingkup (`OUT-OF-SCOPE`):** `<daftar eksplisit fitur di luar rilis ini>`
- **Variasi Default `INDEX.md`:** `<Sesuai INDEX.md | Berbeda: alasan eksplisit>`

## 2. Matriks Peran & Izin (`PERM-xx`)
| PERM-ID | Peran Pengguna | Baca | Tambah | Ubah | Hapus | Persetujuan |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `PERM-01` | `<Peran>` | `<cakupan>` | `<Ya/—>` | `<cakupan>` | `<—>` | `<—>` |

## 3. Entitas & Atribut Bisnis (`ENT-xx`)
| ENT-ID | Nama Entitas | Atribut Kunci | Tipe & Aturan (`Rp` Integer / `WIB`) | Keunikan |
| :--- | :--- | :--- | :--- | :--- |
| `ENT-01` | `<Entitas>` | `<atribut>` | `Rp` bilangan bulat penuh (`>= 0`); waktu `WIB` | `<kunci unik>` |

## 4. Mesin Status (`STATE-xx` — 6 Kolom)
| STATE-ID | Status Awal | Pemicu | Syarat Penjaga | Status Baru | Aksi Sampingan |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `STATE-01` | `DRAFT` | `<PEMICU>` | `<syarat eksak & PERM-xx>` | `MENUNGGU` | `<audit log / notifikasi>` |

## 5. Alur Pengguna (`FLOW-xx`)
- **`FLOW-01` (`PERM-01`):** `<Langkah 1> -> <Langkah 2> -> <Hasil akhir>` | Galat: `ERR-001`.

## 6. Kebutuhan Fungsional (`FR-xxx`)
- **`FR-001`** (`PERM-01`, `ENT-01`, `FLOW-01`): `<1 kalimat perilaku terukur>`.

## 7. Aturan Bisnis, Keuangan, & Konkurensi (`BR-xxx`, `#10`)
- **`BR-001`** (`FR-001`): `<rumus eksak, pembulatan Rp integer eksplisit, batas angka/operator, dan tenggat WIB>`.
- **Aturan Konkurensi Atomik:** `<transaksi atomik untuk stok/saldo terbatas, atau tulis N/A + alasan>`.

## 8. Katalog Galat (`ERR-xxx`, `#17`)
| ERR-ID | Kondisi Pemicu | Kode Bisnis | Pesan Pengguna (Bahasa Indonesia Alami) | Langkah Pemulihan |
| :--- | :--- | :--- | :--- | :--- |
| `ERR-001` | `<kondisi gagal eksak>` | `<KODE>` | `<pesan alami siap baca pengguna>` | `<aksi pemulihan>` |

## 9. Kriteria Selesai Biner (`AC-xxx`)
- **`AC-001`** (`FR-001`, `BR-001`, `ERR-001`): **Diberikan** `<kondisi>`, **Ketika** `<aksi>`, **Maka** `<hasil eksak>`.
- **`AC-002`** (`SEC-01`, `PERM-01`): **Diberikan** `<aktor lintas akun>`, **Ketika** `<mengakses data lain>`, **Maka** `<ditolak 403 & tercatat audit log>`.

## 10. Kebutuhan Non-Fungsional (`NFR-xxx`)
- **`NFR-001`:** `<target latensi/retensi/aksesibilitas mobile dalam angka eksak; input >= 16px di Safari iOS bila relevan>`.

## 11. Pertanyaan Terbuka (`OPEN-xx` — Wajib `0` `TERBUKA` Saat `SIAP AUDIT G1`)
| OPEN-ID | Detail `BELUM ADA DATA` | Opsi Keputusan | Status |
| :--- | :--- | :--- | :--- |
| `OPEN-01` | `<pertanyaan>` | `A: ... \| B: ...` | `<TERBUKA | SELESAI DEC-xxx>` |

## 12. Matriks Keterlacakan 5 Kolom (Sinkron `.ai/TRACE.json`, `#06`)
| `FR-xxx` | `BR-xxx` | `ERR-xxx` | `AC-xxx` | `SEC-xxx` |
| :--- | :--- | :--- | :--- | :--- |
| `FR-001` | `BR-001` | `ERR-001` | `AC-001` | `SEC-01` |

## 13. Keamanan & Privasi Produk (`SEC-xxx`, `#39b`)
| SEC-ID | Aset / Data Sensitif | Klasifikasi | Akses Sah (`PERM-xx`) | Penyamaran Log | `AC-xxx` Abuse Case |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SEC-01` | `<PII / kredensial / transaksi Rp>` | `<PII / Finansial>` | `<PERM-xx (pemilik)>` | `<aturan masking>` | `AC-002` |

- **Webhook & Idempotency:** `<wajib idempotency key + verifikasi HMAC bila ada webhook pembayaran, atau tulis N/A + alasan>`.
