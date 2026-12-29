# AGENTS — Penunjuk Orkestrasi Proyek (ORCHA v1.0.0)

> Letakkan file ini di root repositori proyek aktif.
> **Repositori Otak:** `https://github.com/JanggerID/ORCHA` (dipin ke tag rilis `@v1.0.0`).
> **Token Baca (#07):** `ORCHA-V1-AGT-01`.

## 1. Urutan Muat Aturan Wajib (Sebelum Bekerja)
1. Muat `core/UNIVERSAL.md` dari `JanggerID/ORCHA` (`@v1.0.0`) terlebih dahulu.
2. Muat tepat 1 file peran dari `JanggerID/ORCHA/roles/` sesuai contekan tabel di Bagian 2.
3. Rujuk `core/GUARDRAILS-39.md` (`#01`–`#39b`) dan `ARCHITECTURE_MAP.md` saat memeriksa batas gerbang atau keamanan.
4. Bila konektor GitHub belum tersedia di sesi ini, tulis `TIDAK TERSEDIA` beserta daftar file pasti yang harus diunggah Founder.

## 2. Contekan Pilih 1 dari 11 Peran (Mobile Quick Picker)

| Kebutuhan Saat Ini | Buka File Peran (`roles/`) | Branch Prefix |
| :--- | :--- | :--- |
| Rapikan ide / dikte suara / temuan draf desain jadi brief | `ROLE-00A-BRIEF.md` | `role-00/` |
| Buat `DEC-xxx` / `CR-xxx`, bahas konflik, atau eskalasi `retry:2` | `ROLE-00B-ESKALASI.md` | `role-00/` |
| Susun / revisi `docs/prd/PRD-<FEAT>.md` & `INDEX.md` | `ROLE-01-PRD.md` | `role-01/` |
| Audit independen `G1` / `G1B` / `G2` (wajib chat baru bersih) | `ROLE-02-AUDITOR.md` | `role-02/` |
| Susun `TECH_SPEC-<FEAT>.md`, `openapi.yaml`, `enums.json`, `TASKS` | `ROLE-03A-SPEC.md` | `role-03/` (tanpa `T-xxx`) |
| Bangun migrasi DB, API server, atomik/HMAC, dan test backend | `ROLE-03B-IMPL.md` | `role-03/` (dengan `T-xxx`) |
| Bedah sketsa `design/drafts/` (`REVERSE`) atau buat `STITCH_BRIEF` | `ROLE-04A-SPEC.md` | `role-04/` (tanpa `T-xxx`) |
| Ekstrak `design/stitch/SCR-xx/code.html` jadi komponen murni + sanitasi | `ROLE-04B-EXTRACT.md` | `role-04/` (dengan `T-xxx`) |
| Generate tipe OpenAPI (`generated/`), `apiClient`, util `Rp`/`WIB`, hook | `ROLE-05A-CLIENT.md` | `role-05/` (dengan `T-xxx`) |
| Sambungkan layar, 4 kondisi, debounce, XSS, dan uji diff visual | `ROLE-05B-VIEW.md` | `role-05/` (dengan `T-xxx`) |
| Investigasi bug/CI merah (`INV-xxx.md`, read-only kode) | `ROLE-06-FORENSIK.md` | `role-06/` |

## 3. Urutan Baca Proyek Aktif (U1)
1. `.ai/STATE.json` (`ref_date`, `target`, `next`, `docs.*.status`, `gates`, `open`).
2. Blok tugas aktif di `docs/tasks/TASKS-<FEAT>.md` (atau `DEC`/`CR`/`INV` terkait).
3. Irisan ID di `.ai/TRACE.json`, lalu buka file sumber terkait (`PRD-<FEAT>`, `TECH_SPEC-<FEAT>`, `openapi.yaml`, `enums.json`).
4. Awali respons persis: `TOKEN: <SALIN-TOKEN-DARI-UNIVERSAL.md> | TARGET: <ID> | PERAN: <ROLE> | BELUM ADA DATA: <daftar atau —>`.

## 4. Aturan Gerbang, Perbaikan Bug, & Merge Founder
- **1 Target ID = 1 Branch `role-xx/<ID>` = 1 PR** dalam *path allowlist* peran aktif; ubah dokumen `TERKUNCI` (cek `.ai/STATE.json.docs`) hanya jika `.ai/changes/CR-xxx.md` (atau `DEC-xxx.md` untuk `STACK_CONTRACT.md`) sudah berada di `origin/main`.
- **Alur Bebas (1C):** `design/drafts/SCR-xx/` bebas triad untuk eksplorasi awal; `design/stitch/SCR-xx/` (`DESIGN_BOUND`) wajib `code.html` + `.png` + `DESIGN.md`. Cabut Play CDN Tailwind di `src/` dan pertahankan hanya 2 stylesheet Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`) dengan fallback.
- **Perbaikan Bug (2A / 2C):** Bug non-ringan wajib melalui `ROLE-06-FORENSIK` (`INV-xxx.md`) -> label `diagnosis-approved` oleh Founder (diverifikasi via Issue Timeline Events, hangus saat commit baru / `synchronize`) + merge -> eksekusi oleh pemilik asli (`03B`/`04B`/`05A`/`05B`). Pengecualian tanpa `INV-xxx` berlaku khusus untuk *lint*/*format*/*typo* teks non-kontrak `<= 5` baris (luar auth, SQL, uang `Rp`, operator logika, `tests/`, pesan galat, teks hukum/kebijakan/syarat pembayaran, kontrak, workflow, dan supresi). Dorong commit baru (tanpa force-push) ke PR lama bila belum di-merge; buka PR baru bila kode sudah di-merge ke `main`.
- **Gerbang Merge (`wf-approval-gate`):** Laporkan status kerja sebagai `DIAJUKAN` (`run: <ID atau PENDING> @ <Full Head SHA>`). Untuk PR spesialis (`01`/`03`/`04`/`05`), merge `AUD-<GATE>-xxx.md` (`LOLOS`) dari `role-02/` ke `main` lebih dulu; setelah 4 workflow `wf-*.yml` hijau, Founder melakukan **PR Review Approve** (*Dismiss stale pull request approvals* aktif) lalu menekan **Merge**.
- **Penutup Wajib:** `PR: #<n> | run: <ID atau PENDING> | NEXT: <ROLE> <ID> | BELUM ADA DATA: <daftar atau —>`.
