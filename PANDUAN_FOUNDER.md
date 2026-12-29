# Panduan Founder — ORCHA v1.0.0 (Mode iPhone / iPad)

> Buku saku operasional untuk mengelola proyek aplikasi multi-agen langsung dari iPhone/iPad tanpa coding manual.
> **Prinsip utama:** Setiap peran dibuka di sesi chat baru, seluruh perubahan masuk lewat Pull Request (PR), **4 workflow CI (`wf-*.yml`) menjadi hakim**, dan Anda memegang tombol **PR Review Approve** + **Merge**.

## 1. Checklist Setup Awal Proyek Baru (Sekali di Awal)
Gunakan **GitHub Mobile** atau **Safari** (mode desktop untuk menu *Settings*):

- [ ] **Langkah 1 — Pastikan repo otak `JanggerID/ORCHA` bertag `@v1.0.0` dan akses workflow aktif:**
  Buka `JanggerID/ORCHA` -> `Settings` -> `Actions` -> `General` -> **Access** -> pilih **`Accessible from repositories owned by the user 'JanggerID'`** -> **Save**. Pastikan rilis/tag **`v1.0.0`** sudah dibuat **setelah** 4 workflow hijau di Repo 1.
- [ ] **Langkah 2 — Buat Fine-Grained Token `ORCHA_TOKEN` (cukup 1x selama token aktif):**
  Buka `https://github.com/settings/tokens?type=beta` -> **Generate new token**:
  - Token name: `ORCHA_TOKEN`
  - Resource owner: `JanggerID`
  - Repository access: **Only select repositories** -> pilih **`JanggerID/ORCHA`**
  - Repository permissions -> **`Contents: Read-only`**
  - Klik **Generate token** dan simpan nilainya.
- [ ] **Langkah 3 — Buat repositori proyek baru (Repo 2)** (mis. `Proyek-Alfa`), centang **Add a README file**, lalu tambahkan secret **`ORCHA_TOKEN`** di `Settings` -> `Secrets and variables` -> `Actions`.
- [ ] **Langkah 4 — Buat 3 label PR baku di Repo 2:**
  Buka tab `Issues` -> `Labels` -> buat persis: `retry:1`, `retry:2`, dan `diagnosis-approved`.
- [ ] **Langkah 5 — Salin cetak biru `templates/` lewat PR bootstrap** (lihat prompt Bagian 3), lalu merge setelah CI hijau.
- [ ] **Langkah 6 — Nyalakan proteksi branch `main` di Repo 2:**
  Buka `Settings` -> `Branches` (atau `Rules` -> `Rulesets`):
  - Aktifkan **Require a pull request before merging** + **Require approvals (1)** + **`Dismiss stale pull request approvals when new commits are pushed`**.
  - Aktifkan **Require status checks to pass before merging** dan pilih nama persis status check yang muncul pada PR bootstrap pertama (biasanya `syntax-scope`, `trace-contract`, `security-quality` / `locale-secret-scan` + `project-quality-isolated`, dan `orcha/approval-gate`).

## 2. Alur Kerja Harian (Alur Bebas `1C` -> Rilis)
| Jalur / Tahap | File Peran (`roles/`) | Hasil PR / Artefak | Aksi Anda di iPhone / iPad |
| :--- | :--- | :--- | :--- |
| **Desain Dulu (`1C`)** | Upload manual -> `ROLE-04A-SPEC` | Sketsa di `design/drafts/SCR-xx/` -> daftar elemen & celah | Unggah PNG/JPG atau HTML awal (bebas triad & CDN) |
| **Ide / Brief** | `ROLE-00A-BRIEF` | Brief literal, cek dikte, cek celah `#39b`, `STATE.next` | Ceritakan ide / dikte suara; jawab opsi `A`/`B`/`C` |
| **PRD Modular** | `ROLE-01-PRD` | `docs/prd/PRD-<FEAT>.md` (13 bagian) & `INDEX.md` | Cek ringkasan fitur; lanjut **Audit `G1`** |
| **Audit `G1`** | `ROLE-02-AUDITOR` *(chat baru!)* | `.ai/audits/AUD-G1-001.md` + `STATE.gates.G1` | Bila `LOLOS`: **Approve + merge Audit dulu**, lalu Approve + merge PR PRD |
| **Kontrak Teknis** | `ROLE-03A-SPEC` | `TECH_SPEC-<FEAT>`, `openapi.yaml` (`x-enum-id`), `enums.json`, `TASKS` | Tunggu CI hijau; lanjut **Audit `G1B`** |
| **Audit `G1B`** | `ROLE-02-AUDITOR` *(chat baru!)* | `.ai/audits/AUD-G1B-001.md` + `STATE.gates.G1B` | Merge Audit `G1B` dulu -> Approve + merge PR Kontrak |
| **Backend (`T-xxx`)** | `ROLE-03B-IMPL` | Migrasi aditif, API, atomik/`HMAC`, test -> `G2` | Merge Audit `G2` dulu -> Approve + merge PR `T-xxx` |
| **Brief Stitch** | `ROLE-04A-SPEC` (`TAHAP-1`) | `docs/stitch/STITCH_BRIEF-<FEAT>.md` | Salin prompt `SCR-xx` ke Google Stitch |
| **Manual Stitch** | **Anda** | Triad `code.html`, `.png`, `DESIGN.md` | Unggah **lengkap 3 file** ke `design/stitch/SCR-xx/` (`DESIGN_BOUND`) |
| **Ekstrak UI** | `ROLE-04B-EXTRACT` (`TAHAP-2`) | Komponen modular, sanitasi SVG, allowlist `1B` -> `G2` | Merge Audit `G2` dulu -> Approve + merge `ROLE-04B` |
| **Client & Hook** | `ROLE-05A-CLIENT` | `generated/`, `enums.json`, `Rp`/`WIB`, `AbortError`/`409` -> `G2` | Merge Audit `G2` dulu -> Approve + merge `ROLE-05A` |
| **Halaman & Visual** | `ROLE-05B-VIEW` | 4 kondisi, XSS, *diff* piksel (`reducedMotion`) -> `G2` | Merge Audit `G2` dulu -> Approve + merge `ROLE-05B` |
| **Bug / CI Merah** | `ROLE-06-FORENSIK` *(read-only)* | `.ai/investigations/INV-001.md` | Pasang label **`diagnosis-approved`** + merge `INV` -> peran pemilik memperbaiki |
| **Eskalasi / `CR` / `DEC`** | `ROLE-00B-ESKALASI` | `DEC-xxx.md`, `CR-xxx.md`, kutipan *verbatim* konflik | Pilih opsi `A`/`B`/`C`; merge `CR`/`DEC` dulu sebelum edit file terkunci |

### 4 Aturan Emas Founder
1. **1 chat baru = 1 peran = 1 target ID.** Untuk `ROLE-02-AUDITOR`, selalu buka chat baru bersih (utamakan model berbeda bila tersedia).
2. **Urutan merge wajib:** Untuk PR spesialis (`01`/`03`/`04`/`05`), selalu **merge PR `role-02/AUD-*.md` ke `main` lebih dulu**, baru tekan **Approve -> Merge** pada PR spesialis.
3. **Pengecualian bug ringan `<= 5` baris:** Perbaikan tanpa `INV-xxx` hanya berlaku untuk *lint*/format/*typo* label non-kontrak `<= 5` baris (di luar auth, SQL, uang `Rp`, pesan galat, teks hukum/kebijakan/syarat pembayaran, logika, `tests/`, kontrak, workflow, dan supresi). Dorong commit baru (tanpa *force-push*) ke PR lama bila belum di-merge; buka PR baru bila kode sudah di `main`.
4. **Hanya 1 langkah desain manual:** Unggah lengkap 3 file Stitch (`code.html`, `.png`, `DESIGN.md`) ke `design/stitch/SCR-xx/`.

## 3. Contekan Prompt Siap Salin (1–2 Baris)
**Bootstrap Repo 2:**
```text
Muat templates/AGENTS.md dari JanggerID/ORCHA@v1.0.0. Bootstrap repo ini dari templates/: salin AGENTS.md, templates/ai/ ke .ai/, templates/docs/INDEX.md ke docs/prd/INDEX.md, PRD-FEAT.md ke docs/prd/PRD-FEAT-01.md, TECH_SPEC-FEAT.md ke docs/specs/TECH_SPEC-FEAT-01.md, TASKS-FEAT.md ke docs/tasks/TASKS-FEAT-01.md, STITCH_BRIEF-FEAT.md ke docs/stitch/STITCH_BRIEF-FEAT-01.md, dan orcha-gate.yml ke .github/workflows/. Buka PR bootstrap ke main.
```
- **`ROLE-00A-BRIEF`:** `Muat core/UNIVERSAL.md & roles/ROLE-00A-BRIEF.md dari JanggerID/ORCHA@v1.0.0. Rapikan ide/dikte/draft ini jadi brief literal + cek risiko #39b, lalu buka PR pembaruan STATE.json & LEDGER.md: "<tempel>"`
- **`ROLE-00B-ESKALASI`:** `Muat core/UNIVERSAL.md & roles/ROLE-00B-ESKALASI.md dari JanggerID/ORCHA@v1.0.0. Baca STATE.json & <AUD/INV/konflik>, kutip verbatim, beri maks 3 opsi <= 40 char, lalu buka PR <DEC/CR>.`
- **`ROLE-01-PRD`:** `Muat core/UNIVERSAL.md & roles/ROLE-01-PRD.md dari JanggerID/ORCHA@v1.0.0. Susun/revisi docs/prd/PRD-<FEAT>.md & INDEX.md, sinkronkan TRACE.json, lalu buka PR branch role-01/<FEAT>.`
- **`ROLE-02-AUDITOR` (Chat Baru!):** `Muat core/UNIVERSAL.md & roles/ROLE-02-AUDITOR.md dari JanggerID/ORCHA@v1.0.0. Jalankan <MODE-G1|MODE-G1B|MODE-G2> pada PR #<n> (SHA <40-hex>) lengkap 5 Cek Kilat bukti konkret, terbitkan AUD-<GATE>-<NNN>.md lewat PR role-02/.`
- **`ROLE-03A-SPEC`:** `Muat core/UNIVERSAL.md & roles/ROLE-03A-SPEC.md dari JanggerID/ORCHA@v1.0.0. Susun TECH_SPEC-<FEAT>.md, openapi.yaml (x-enum-id), enums.json, TASKS-<FEAT>.md, dan TRACE.json lewat PR role-03/<FEAT>.`
- **`ROLE-03B-IMPL`:** `Muat core/UNIVERSAL.md & roles/ROLE-03B-IMPL.md dari JanggerID/ORCHA@v1.0.0. Kerjakan tepat 1 tugas <T-xxx> sesuai scope (migrasi aditif, atomik/HMAC, test batas/konkurensi) via PR role-03/<T-xxx>.`
- **`ROLE-04A-SPEC` (`MODE-REVERSE` / `TAHAP-1`):** `Muat core/UNIVERSAL.md & roles/ROLE-04A-SPEC.md dari JanggerID/ORCHA@v1.0.0. Jalankan <MODE-REVERSE design/drafts/<SCR> | TAHAP-1 STITCH_BRIEF-<FEAT>.md> via PR role-04/<ID>.`
- **`ROLE-04B-EXTRACT`:** `Muat core/UNIVERSAL.md & roles/ROLE-04B-EXTRACT.md dari JanggerID/ORCHA@v1.0.0. Jalankan TAHAP-2 4 langkah dari design/stitch/<SCR>/ (CDN 1B, sanitasi SVG, inventaris handler) untuk <T-xxx> via PR role-04/<T-xxx>.`
- **`ROLE-05A-CLIENT`:** `Muat core/UNIVERSAL.md & roles/ROLE-05A-CLIENT.md dari JanggerID/ORCHA@v1.0.0. Kerjakan <T-xxx>: code-gen OpenAPI ke generated/, impor enums.json, formatRupiah/formatWib ketat, AbortError/409 via PR role-05/<T-xxx>.`
- **`ROLE-05B-VIEW`:** `Muat core/UNIVERSAL.md & roles/ROLE-05B-VIEW.md dari JanggerID/ORCHA@v1.0.0. Kerjakan <T-xxx>: rakit halaman <SCR>, 4 kondisi + 409, XSS, debounce, dan visual_command reducedMotion via PR role-05/<T-xxx>.`
- **`ROLE-06-FORENSIK`:** `Muat core/UNIVERSAL.md & roles/ROLE-06-FORENSIK.md dari JanggerID/ORCHA@v1.0.0. Diagnosis read-only kegagalan <AUD-G2-xxx / run ID @ SHA>, terbitkan INV-<NNN>.md lewat PR role-06/INV-<NNN>.`

## 4. Uji Pra-Produksi Wajib di GitHub Privat (Sebelum Dipakai Produksi)
1. **9 tes `git` + `PyYAML`:** Unggah repo `JanggerID/ORCHA`, buka 1 PR uji, pastikan `wf-security-quality.yml` menjalankan seluruh unit test `ci/tests/` hijau dengan `PyYAML==6.0.2`.
2. **Aktor label `diagnosis-approved`:** Pasang label dari akun non-Founder (atau token bot) dan pastikan `wf-syntax-scope` / `wf-approval-gate` menolaknya lewat *Issue Timeline Events*.
3. **Nama persis status check:** Buka *Settings -> Branches -> Status checks* di Repo 2 setelah PR bootstrap pertama berjalan, lalu cocokkan dengan `excluded_check_names` di `orcha-gate.yml`.
4. **Stale approval di GitHub Mobile & baca gambar konektor:** Tekan *Approve* di GitHub Mobile -> dorong 1 commit baru -> pastikan *Approve* gugur; lalu uji unggah 1 PNG ke `design/drafts/` untuk mengecek apakah konektor AI membaca piksel gambar.
