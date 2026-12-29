# STACK_CONTRACT — Kontrak Stack, Modularitas, & Perintah CI (ORCHA v1.0.0)

- **Proyek:** `<Nama Proyek>` | **Versi:** `v0.1` | **Tanggal (WIB):** `<STATE.ref_date>` | **Ref DEC:** `<DEC-xxx atau —>`
- **Status Kunci Tunggal:** Lihat `.ai/STATE.json.docs.STACK_CONTRACT.status` (`DRAFT` | `TERKUNCI`).
- **Pemilik Perubahan:** Founder + `ROLE-03A-SPEC` melalui berkas fisik `.ai/decisions/DEC-xxx.md` atau `.ai/changes/CR-xxx.md` di `origin/main` (`#20`).

## 1. Stack Teknologi Inti (Netral — Tetapkan per Proyek via `DEC-xxx`)
| Lapisan | Pilihan Resmi | Versi Target | Catatan Standar |
| :--- | :--- | :--- | :--- |
| Bahasa & Runtime | `BELUM ADA DATA` | `BELUM ADA DATA` | Ditetapkan lewat `DEC-xxx` |
| Framework Backend | `BELUM ADA DATA` | `BELUM ADA DATA` | Validasi skema + OpenAPI 3.1 (`x-enum-id`) |
| Database & Migrasi | `BELUM ADA DATA` | `BELUM ADA DATA` | Aditif (`expand-contract`), `Rp` integer, `TIMESTAMPTZ` UTC |
| Framework Frontend | `BELUM ADA DATA` | `BELUM ADA DATA` | Impor `.ai/enums.json`, `generated/` dari OpenAPI |
| Code-Gen Tipe OpenAPI | `BELUM ADA DATA` | `BELUM ADA DATA` | Output wajib ke folder `generated/` |
| Styling & Aset Desain (`1B`) | `BELUM ADA DATA` | `BELUM ADA DATA` | Build lokal tanpa Play CDN; allowlist 2 host Google Fonts + fallback |
| Sanitizer Anti-XSS (`#39b`) | `BELUM ADA DATA` | `BELUM ADA DATA` | Wajib untuk konten kaya / HTML dinamis |

## 2. Batas Modularitas Kode (Dibaca `check_syntax_scope.py`, `#01`)
| Aset | Batas Keras | Target Ideal |
| :--- | :--- | :--- |
| File kode sumber produksi | `<= 300` baris fisik dan `<= 30` KB | `120–220` baris per file |
| Fungsi / komponen tunggal | `<= 60` baris logika inti | 1 tanggung jawab tunggal |
| `.ai/STATE.json` | `<= 40` baris fisik | `15–25` baris |
| File instruksi peran (`roles/*.md`) | `<= 180` baris fisik | `45–150` baris |
| Pengecualian batas 300 baris | `generated/**`, `tests/**`, `*.spec.*`, `*.test.*`, `db/migrations/**` | Tetap dijaga rapi saat `MODE-G2` |

## 3. Perintah Otomatis CI (`wf-security-quality.yml`, Job Terisolasi Tanpa `ORCHA_TOKEN`)
> Seluruh perintah berikut wajib diisi begitu direktori kode produksi atau `design/stitch/SCR-*` ada (*fail-closed*).

| Input `orcha-gate.yml` | Nomor | Perintah Resmi | Kebijakan Gagal |
| :--- | :---: | :--- | :--- |
| `test_command` | `#10`, `#11` | `BELUM ADA DATA` | Build, lint, typecheck `generated/`, unit/batas `Rp`/UTC/konkurensi |
| `audit_command` | `#39b` | `BELUM ADA DATA` | Audit CVE dependensi (`HIGH`/`CRITICAL` memblokir) |
| `sast_command` | `#39b` | `BELUM ADA DATA` | Analisis statis SAST & secret scan (`>= 1 KRITIS` memblokir) |
| `visual_command` | `#16` | `BELUM ADA DATA` | Diff piksel screenshot khusus `ROLE-05B` (`reducedMotion: 'reduce'`) |
| Ambang Diff Piksel Visual | `#16` | `BELUM ADA DATA` | Contoh: `<= 0.5%` (ditetapkan via `DEC-xxx`) |
