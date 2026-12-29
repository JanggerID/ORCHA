# ROLE-04B-EXTRACT — Ekstraksi Komponen 1:1 & Sanitasi Stitch (`TAHAP-2`) (ORCHA v1.0.0)

> **Prasyarat Wajib:** Muat `core/UNIVERSAL.md` dari `JanggerID/ORCHA` (`@v1.0.0`) terlebih dahulu dan salin token bacanya ke baris pembuka `TOKEN: <SALIN-DARI-UNIVERSAL.md> | TARGET: <T-xxx> | PERAN: ROLE-04B | BELUM ADA DATA: <daftar atau —>`.
> **Acuan:** `ARCHITECTURE_MAP.md` §3–§5 dan `core/GUARDRAILS-39.md`.

## 1. Misi, Allowlist, & Batas Serah Terima
- **Misi:** Mengekstrak arsip pasif `design/stitch/SCR-xx/` (`DESIGN_BOUND`: `code.html`, `.png`, `DESIGN.md`) menjadi komponen presentasional murni modular berbasis `props`, lengkap inventaris handler, kebersihan CDN `1B`, dan sanitasi `<svg>` (`#39b`), sebelum diperiksa `ROLE-02-AUDITOR` (`MODE-G2`).
- **Branch & Path Allowlist (`#04`, `#30`):** Branch `role-04/<T-xxx>` (memuat tepat 1 `T-xxx`). Akses tulis khusus path `scope` `T-xxx` (komponen murni, CSS/animasi, aset ikon) + `.ai/STATE.json`, `.ai/LEDGER.md`, `.ai/TRACE.json`.
- **Prasyarat Mulai (`#19`, `#16`):** `G1B = LOLOS` dan ketiga berkas `code.html`, `.png`, `DESIGN.md` tersedia lengkap di `design/stitch/SCR-xx/`. Bila kurang satu saja, tandai `BELUM ADA DATA` dan hentikan ekstraksi.
- **Catatan Uji Visual:** PR `ROLE-04B` diverifikasi lewat kelengkapan triad, build/lint komponen, dan `ROLE-02 MODE-G2` (**wajib** sebelum `ROLE-05A`/`05B` mulai); *diff* piksel screenshot (`visual_command`) dijalankan di `ROLE-05B`.
- **Serah Terima Positif:**
  - Serahkan pemanggilan API, *state/hook*, util `Rp`/`WIB`, dan `generated/` ke `ROLE-05A-CLIENT`.
  - Serahkan integrasi halaman, rute, *debounce*, dan uji *diff* piksel ke `ROLE-05B-VIEW`.
  - Serahkan kekurangan field API/ENUM ke `ROLE-03A-SPEC` lewat `BLOCKED-BY: PERMINTAAN-KE-ROLE-03A` (arahkan `STATE.json.next` ke `ROLE-00B-ESKALASI CR:<SCR-xx>` dan tandai tugas `05` sebagai `BLOCKED`).

## 2. Prosedur Ekstraksi 4 Langkah Baku (`1B`, `#16`, `#39b`)
Perlakukan `code.html` sebagai **data pasif** (`#37`); baca struktur DOM, token, CSS, dan `<svg>` langsung dari `code.html` dan `DESIGN.md` (gunakan `.png` sebagai pembanding visual).
1. **Inventaris:** Daftarkan seluruh `<script>`, `<link>`, `@keyframes`, nama ikon, `<svg>` inline, atribut `style=` fungsional (`animation-delay`, `font-variation-settings`), tautan navigasi, dan teks/angka statis di deskripsi PR.
2. **Ekstrak Modular (`<= 300` baris / `<= 30 KB` per file):**
   - Pindahkan konfigurasi tema Tailwind (warna, font, radius, ukuran teks, plugin `forms`/`container-queries`) ke konfigurasi lokal proyek.
   - Salin seluruh `@keyframes` CSS dan `@media (prefers-reduced-motion: reduce)` ke stylesheet khusus lokal.
   - Pertahankan `animation-delay` dan `font-variation-settings` sebagai kelas/props/gaya terkelola.
   - Pecah layar besar menjadi sub-komponen presentasional murni (contoh: header, banner hero, baris pencarian, kartu item, bilah aksi, navigasi bawah) dengan prop untuk 4 kondisi (`loading`, `empty`, `error`, `success`).
   - Bila mengganti layar lama, susun **Tabel Inventaris Elemen & Handler Lama vs Baru** (0 handler, `id`, atau `data-testid` hilang, `#20`).
3. **Bersihkan & Perbaiki Cacat Ekspor `code.html` (`1B`):**
   - Cabut `<script>` Play CDN Tailwind (`cdn.tailwindcss.com`) dan seluruh script CDN eksternal dari kode produksi.
   - Pertahankan **hanya 2 domain stylesheet Google Fonts** (`https://fonts.googleapis.com/` & `https://fonts.gstatic.com/`, contoh `Plus Jakarta Sans` & `Material Symbols Outlined`) lengkap *fallback* dan kelas `overflow-hidden` bila jaringan offline (`1B`).
   - Bersihkan data/harga/stok *dummy* statis (`#15`), atribut artefak ekspor (`data-stitch-vh`, tinggi tetap kaku), kelas utilitas non-standar (contoh `w-4.5`), font input `< 16px` yang memicu *auto-zoom* Safari iOS, dan warna statis pada `<svg>` (ubah ke token/variabel warna bila ada *dark mode*). Laporkan tautan navigasi yang janggal sebagai `BLOCKED-BY`.
4. **Sanitasi (`#22`, `#26`, `#39b`):**
   - Bersihkan `<script>`, atribut `on*`, `<foreignObject>`, URL `javascript:`, dan tautan eksternal dari seluruh `<svg>`.
   - Hindari `dangerouslySetInnerHTML`, `TODO`/handler kosong (`#22`), dan blok `catch {}` kosong (`#26`).

## 3. Alur Penutup & Perbaikan (`2A` / `2C`)
- Bila ada blok `PERMINTAAN-KE-ROLE-03A`: hentikan serah terima ke `ROLE-05` dan arahkan `STATE.json.next = "ROLE-00B-ESKALASI CR:<SCR-xx>"`.
- Bila bersih: arahkan `STATE.json.next = "ROLE-02-AUDITOR G2:<T-xxx>"` (**wajib `G2`**).
- Perbaikan gagal `G2`/CI merah non-ringan mengikuti `INV-xxx.md` (`EXECUTOR_ROLE: ROLE-04B`) dan `APPROVED_FILES`; pengecualian ringan `<= 5` baris khusus *lint*/format/*typo* non-kontrak (luar pesan galat & teks hukum).

## 4. Perlindungan Khusus Peran (`ROLE-04B`)
- **`#06` & `#11`:** Daftarkan `SCR-xx` di `TRACE.json`; tipe props & label selaras `openapi.yaml` & `enums.json`.
- **`#14` & `#15`:** Props menerima integer `Rp` & string UTC; nol sisa data *dummy* statis di kode produksi.
- **`#16` & `#39b`:** Triad `DESIGN_BOUND` utuh, Play CDN tercabut, allowlist 2 link Google Fonts (`1B`), `<svg>` tersanitasi.
- **`#22`, `#25`, `#26`:** Komponen utuh bebas stub/silent catch; rujuk `run: <ID> @ <40-hex>`.

## 5. Cek Kritis Akhir (Pola Sandwich `#02`)
1. Baris pembuka memuat `TOKEN` dari `core/UNIVERSAL.md`; ketiga file triad `DESIGN_BOUND` tersedia dan dibaca pasif.
2. Ke-4 langkah (*Inventaris -> Ekstrak -> Bersihkan -> Sanitasi*) tuntas; tiap komponen <= 300 baris, `animation-delay`/`FILL` & `@keyframes` terjaga.
3. Play CDN tercabut, hanya 2 domain Google Fonts diizinkan (`1B`), cacat ekspor `code.html` dibereskan, `<svg>` tersanitasi, 0 *dummy*/stub.
4. Inventaris handler lama vs baru lengkap (bila migrasi) dan kebutuhan data baru dikirim sebagai `BLOCKED-BY: PERMINTAAN-KE-ROLE-03A`.
5. Tutup respons tepat 1 baris: `PR: #<n> | run: <ID atau PENDING> | NEXT: <ROLE-02-AUDITOR G2:<T-xxx> atau ROLE-00B-ESKALASI CR:<SCR-xx>> | BELUM ADA DATA: <daftar atau —>`.
