# ARCHITECTURE_MAP — ORCHA v1.0.0 (Spec-Driven, Alur Bebas, CI sebagai Hakim)

- **Repositori Otak:** `https://github.com/JanggerID/ORCHA` (tag rilis stabil: `@v1.0.0`)
- **Tanggal & Zona Acuan:** `2026-12-29` (`Asia/Jakarta` / `WIB`) — acuan tanggal kerja diambil dari `.ai/STATE.json.ref_date`
- **Acuan Wajib:** `core/UNIVERSAL.md` (dimuat pertama, <= 60 baris) dan `core/GUARDRAILS-39.md` (katalog `#01`–`#39b`, <= 180 baris)
- **Batas File Instruksi:** `ARCHITECTURE_MAP.md` <= 180 baris; `roles/*.md` target 120–150 baris (batas keras <= 180 baris); contoh format panjang ditempatkan di `templates/`
- **Label Penegakan:** `[CI]` = diverifikasi mesin GitHub Actions; `[HYB]` = sebagian dicek CI dan sebagian diverifikasi perilaku/audit; `[PROMPT]` = ditegakkan lewat perilaku agen & audit `ROLE-02`. Hasil CI berlaku penuh bila berbeda dengan klaim agen.
- **Mode Operasi:** Founder bekerja dari iPhone/iPad via GitHub Mobile dan sesi chat baru per peran; agen bekerja lewat branch `role-xx/<TARGET_ID>` dan Pull Request (PR). Merge ke `main` dijalankan manual oleh Founder melalui **PR Review Approve** (opsi *Dismiss stale pull request approvals* aktif).

## 1. Tata Letak Dua Repositori

Repositori otak (`JanggerID/ORCHA`) hanya menyimpan aturan main, template, skrip validator, dan reusable workflow yang dipin dengan tag `@v1.0.0`. Seluruh data proyek aktif tinggal di repositori proyek kedua.

```text
ORCHA/ (Repo 1 — Brain, tag @v1.0.0)         <proyek-aktif>/ (Repo 2 — Project)
├── README.md                                ├── AGENTS.md (penunjuk 11 peran + @v1.0.0)
├── ARCHITECTURE_MAP.md                      ├── .github/workflows/orcha-gate.yml (pin @v1.0.0)
├── PANDUAN_FOUNDER.md                       ├── .ai/
├── PANDUAN_AI_WEB.md                        │   ├── STATE.json (<= 40 baris; sumber status TERKUNCI)
├── core/                                    │   ├── LEDGER.md (append-only murni)
│   ├── UNIVERSAL.md (<= 60 baris)           │   ├── TRACE.json (graf keterlacakan 2 arah)
│   └── GUARDRAILS-39.md (#01–#39b)          │   ├── enums.json (tunggal & terkunci)
├── roles/ (11 file peran <= 180 baris)      │   ├── STACK_CONTRACT.md
│   ├── ROLE-00A-BRIEF.md                    │   ├── decisions/DEC-xxx.md
│   ├── ROLE-00B-ESKALASI.md                 │   ├── changes/CR-xxx.md
│   ├── ROLE-01-PRD.md                       │   ├── audits/AUD-<GATE>-xxx.md (create-only)
│   ├── ROLE-02-AUDITOR.md                   │   └── investigations/INV-xxx.md (create-only)
│   ├── ROLE-03A-SPEC.md                     ├── docs/
│   ├── ROLE-03B-IMPL.md                     │   ├── prd/INDEX.md + PRD-<FEAT>.md
│   ├── ROLE-04A-SPEC.md                     │   ├── specs/TECH_SPEC-<FEAT>.md
│   ├── ROLE-04B-EXTRACT.md                  │   ├── openapi.yaml (tunggal + x-enum-id)
│   ├── ROLE-05A-CLIENT.md                   │   ├── tasks/TASKS-<FEAT>.md
│   ├── ROLE-05B-VIEW.md                     │   └── stitch/STITCH_BRIEF-<FEAT>.md
│   └── ROLE-06-FORENSIK.md                  ├── design/
├── templates/ (AGENTS, ai/, docs/, github/) │   ├── drafts/SCR-xx/ (konsep awal, tanpa triad)
├── ci/scripts/*.py + ci/tests/              │   └── stitch/SCR-xx/ (DESIGN_BOUND: code.html, .png, DESIGN.md)
└── .github/workflows/wf-*.yml (4 workflow)  ├── generated/ (code-gen OpenAPI, kecualikan <= 300 baris)
                                             └── src/ / backend/ / frontend/ / db/ / tests/
```

## 2. File Hidup & Artefak Keputusan (`.ai/` & `docs/`)

| File / Folder | Isi Utama | Penulis Sah | Status & Penegak |
| :--- | :--- | :--- | :--- |
| `.ai/STATE.json` | `ref_date`, `target`, `next`, `docs.*.status` (satu-satunya sumber `TERKUNCI`), `gates`, `open` | Peran aktif via PR; `gates` khusus `role-02/` | `<= 40` baris (`wf-syntax-scope`) |
| `.ai/LEDGER.md` | 1 baris per kejadian: `<ISO+07:00> \| ROLE \| EVENT \| ID \| PR/run` | Semua peran, tambah di akhir | Append-only (`#20`, `wf-syntax-scope`) |
| `.ai/TRACE.json` | Node ID + edge keterlacakan 2 arah (`FR↔BR↔ERR↔AC↔API/DB↔SCR↔T↔TEST↔SEC`) | Pemilik ID | 0 node yatim (`#06`, `wf-trace-contract`) |
| `.ai/enums.json` | Daftar tunggal `ENUM-xx` (kode teknis + label Indonesia) | `ROLE-03A` | Terkunci (`#11`, `#20`) |
| `.ai/STACK_CONTRACT.md` | Stack, perintah `test`/`audit`/`sast`/`visual`, toleransi diff visual, format default | Founder + `ROLE-03A` via `DEC-xxx` | Fail-closed saat kode ada (`#39b`) |
| `.ai/decisions/DEC-xxx.md` | Keputusan resmi Founder (pilihan eskalasi, stack, resolusi konflik) | `ROLE-00B` | Wajib fisik di `origin/main` (`#20`) |
| `.ai/changes/CR-xxx.md` | Permintaan perubahan pasca-kunci (`DELTA` / `BREAKING`) | `ROLE-00B` | Wajib fisik di `origin/main` (`#20`) |
| `.ai/audits/AUD-<GATE>-xxx.md` | Laporan audit padding 3 digit (`G1`/`G1B`/`G2`), 5 Cek Kilat, `Impact List` | `ROLE-02` | Create-only; dibaca dari `origin/main` (`#32`) |
| `.ai/investigations/INV-xxx.md` | Diagnosis forensik (`TARGET_PR`, `TARGET_TASK`, `APPROVED_FILES`, `EXECUTOR_ROLE`, `RETRY`) | `ROLE-06` (read-only kode) | Create-only; wajib label `diagnosis-approved` |

## 3. Alur Dua Arah Bebas & Gerbang Keras (*Flexible Entry, Hard Commit Gates*)

1. **Pintu Masuk A — Desain Dulu:** Unggah sketsa `PNG/JPG` atau ekspor awal Stitch ke `design/drafts/SCR-xx/` (bebas syarat triad & bebas blok CDN). `ROLE-04A` (`MODE-REVERSE`) membedah elemen dan kebutuhan data; `ROLE-00A` memvalidasi celah keamanan/state kosong/error/`Rp`/WIB yang belum tampak di gambar, lalu masuk ke `ROLE-01` (`PRD-<FEAT>.md`).
2. **Pintu Masuk B — Ide / Backend Dulu:** Diskusi/dikte suara ke `ROLE-00A` -> `ROLE-01` (`PRD-<FEAT>.md` + `INDEX.md`) -> Audit `G1` -> `ROLE-03A` (`TECH_SPEC-<FEAT>.md`, `openapi.yaml`, `enums.json`, `TASKS-<FEAT>.md`) -> Audit `G1B` -> `ROLE-03B` (DB/API) -> `ROLE-04A` (`TAHAP-1`: `STITCH_BRIEF-<FEAT>.md`) -> Manual Google Stitch -> unggah `code.html`, `.png`, `DESIGN.md` ke `design/stitch/SCR-xx/` (`DESIGN_BOUND`).
3. **Titik Temu Eksekusi UI & Klien:** `ROLE-04B` (`TAHAP-2`: ekstraksi modular 4 langkah *Inventaris -> Ekstrak -> Bersihkan -> Sanitasi*, wajib triad + lint/build + Audit `G2`) -> `ROLE-05A` (*code-gen* OpenAPI ke `generated/`, `apiClient`, util `Rp`/`WIB`, `AbortError`/`409`) -> `ROLE-05B` (integrasi layar, 4 kondisi, anti-XSS, *diff* piksel screenshot `reducedMotion`) -> Audit `G2` akhir -> PR Review Approve Founder -> Merge.
4. **Kebijakan Aset Stitch & CDN Produksi (Hybrid):** Arsip `design/stitch/SCR-xx/code.html` diperlakukan sebagai referensi pasif. Pada kode produksi (`src/`, `app/`, `components/`): cabut `<script>` Tailwind Play CDN; pertahankan `@keyframes` CSS, SVG inline tersanitasi, dan atribut `style` fungsional (`animation-delay`, `font-variation-settings`); izinkan tepat 2 domain stylesheet Google Fonts (`fonts.googleapis.com` untuk `Plus Jakarta Sans` & `Material Symbols Outlined`, dan `fonts.gstatic.com`) lengkap fallback bila jaringan offline. Risiko terkelola: endpoint CSS font dinamis tidak mendukung SRI stabil dan tetap mengirim metadata koneksi ke penyedia font.
5. **Alur Perbaikan Bug & Pengecualian Ringan:**
   - Gagal `G2` atau CI merah diarahkan ke `ROLE-06-FORENSIK` (read-only kode) -> PR `.ai/investigations/INV-xxx.md` -> Founder memasang label `diagnosis-approved` dan me-merge `INV-xxx.md` -> eksekusi perbaikan oleh peran pemilik asli (`03B`/`04B`/`05A`/`05B`) -> Audit `G2` baru.
   - **Pengecualian Ringan Ketat (tanpa `INV-xxx`):** berlaku eksklusif untuk perbaikan *lint*, *formatting*, atau *typo* label teks non-kontrak maksimal `<= 5` baris. Perubahan apa pun yang menyentuh autentikasi/otorisasi, SQL/DB, perhitungan uang (`Rp`), pesan galat (`ERR-xxx` / error copy), teks hukum/kebijakan/syarat pembayaran, operator logika/batas kondisi, `tests/`, `docs/openapi.yaml`, `.ai/enums.json`, `.github/workflows/`, atau direktif supresi (`@ts-ignore`, `@ts-nocheck`, `eslint-disable`, `nosec`, `catch {}`, `except: pass`) wajib melalui `INV-xxx.md`.
   - **Target Branch Perbaikan:** Dorong commit baru (bukan force-push) ke PR lama bila belum di-merge; setiap event `synchronize` menganggap usang label `diagnosis-approved` putaran sebelumnya. Buka PR baru bila bug berasal dari kode yang sudah di-merge ke `main`.
   - **Batas Retry Manual Terstruktur:** Gunakan label PR `retry:1` dan `retry:2` + pencatatan di `.ai/LEDGER.md`. Bila gagal pada `retry:2`, eskalasikan ke `ROLE-00B` untuk menerbitkan `DEC-xxx` (opsi <= 3, label <= 40 karakter).

## 4. Peta 11 Peran Spesialis & *Path Allowlist*

| File Peran (`roles/`) | Prefix Branch | Path Allowlist Tulis | Tanggung Jawab Utama |
| :--- | :--- | :--- | :--- |
| `ROLE-00A-BRIEF.md` | `role-00/` | `.ai/STATE.json`, `.ai/LEDGER.md` | Brief dari ide/dikte/draf desain + cek celah keamanan awal |
| `ROLE-00B-ESKALASI.md` | `role-00/` | `.ai/decisions/**`, `.ai/changes/**`, `.ai/STATE.json`, `.ai/LEDGER.md` | `DEC-xxx`, `CR-xxx`, ringkasan konflik verbatim, eskalasi `retry:2` |
| `ROLE-01-PRD.md` | `role-01/` | `docs/prd/**`, `.ai/TRACE.json`, `.ai/STATE.json`, `.ai/LEDGER.md` | `PRD-<FEAT>.md` (13 bagian + `SEC`) & `INDEX.md` (default proyek) |
| `ROLE-02-AUDITOR.md` | `role-02/` | `.ai/audits/AUD-*.md` (create-only), `.ai/STATE.json` (`gates`/`next`), `.ai/LEDGER.md` | Audit independen `G1`/`G1B`/`G2` (diutamakan beda model; sesi baru bersih wajib), `Impact List` |
| `ROLE-03A-SPEC.md` | `role-03/` (tanpa `T-xxx`) | `docs/specs/**`, `docs/openapi.yaml`, `.ai/enums.json`, `docs/tasks/**`, `.ai/TRACE.json`, `.ai/STATE.json`, `.ai/LEDGER.md` | Kontrak teknis, `x-enum-id`, `PERM×API`, `expand-contract`, revisi `G1B`/`CR-xxx` |
| `ROLE-03B-IMPL.md` | `role-03/` (dengan `T-xxx`) | `scope` `T-xxx` (server/DB/tests) + `.ai/STATE.json`, `.ai/LEDGER.md`, `.ai/TRACE.json` | Migrasi aditif, layanan DB/API, atomik/konkurensi, `HMAC` webhook, test |
| `ROLE-04A-SPEC.md` | `role-04/` (tanpa `T-xxx`) | `design/drafts/**`, `docs/stitch/**`, `.ai/TRACE.json`, `.ai/STATE.json`, `.ai/LEDGER.md` | `MODE-REVERSE` (bedah draf desain) & `TAHAP-1` (`STITCH_BRIEF-<FEAT>.md`) |
| `ROLE-04B-EXTRACT.md` | `role-04/` (dengan `T-xxx`) | `scope` `T-xxx` (komponen murni/CSS/ikon) + `.ai/STATE.json`, `.ai/LEDGER.md`, `.ai/TRACE.json` | `TAHAP-2` ekstraksi 4 langkah, sanitasi SVG, inventaris handler; wajib `G2` |
| `ROLE-05A-CLIENT.md` | `role-05/` (dengan `T-xxx`) | `scope` `T-xxx` (`generated/`, API client, util/hook/test) + `.ai/STATE.json`, `.ai/LEDGER.md`, `.ai/TRACE.json` | Code-gen OpenAPI, import `enums.json`, util `Rp`/`WIB` ketat, `AbortError`/`409` |
| `ROLE-05B-VIEW.md` | `role-05/` (dengan `T-xxx`) | `scope` `T-xxx` (halaman, rute, test UI/visual) + `.ai/STATE.json`, `.ai/LEDGER.md`, `.ai/TRACE.json` | Integrasi layar, 4 kondisi, *debounce*, penjagaan rute, XSS, diff piksel |
| `ROLE-06-FORENSIK.md` | `role-06/` | `.ai/investigations/INV-xxx.md` (create-only), `.ai/STATE.json`, `.ai/LEDGER.md` | Diagnosis forensik read-only kode, hipotesis `H1`/`H2`, `APPROVED_FILES` |

## 5. Kontrak 4 Workflow CI Inti (`.github/workflows/wf-*.yml`, Tag `@v1.0.0`)

Seluruh workflow menerapkan `persist-credentials: false`, `concurrency:` per PR, `timeout-minutes: 15`, dan memanggil `ORCHA_TOKEN` hanya pada job validator yang terpisah dari eksekusi kode proyek.

| Workflow | Cakupan Pemeriksaan & Syarat Utama |
| :--- | :--- |
| `wf-syntax-scope.yml` | Trigger `opened`, `synchronize`, `reopened`, `edited`, `labeled`, `unlabeled`. Cek batas baris (`#01`; kecualikan `generated/**`, `tests/**`, `*.spec.*`, `db/migrations/**`), path allowlist 11 peran (`#04`/`#30`), sintaks JSON/JSONC/YAML/MD/AST (`#18`), prasyarat per artefak (`#19`), `LEDGER.md` append-only + `AUD`/`INV` create-only + `enums.json` terkunci + file fisik `DEC`/`CR` di `origin/main` (`#20`), scan `TODO`/`FIXME`/stub (`#22`), blokir `catch {}`/`except: pass` kosong & peringatan direktif supresi/edit `tests/` (`#26`), serta verifikasi `INV-xxx.md` + label `diagnosis-approved` (`actor.login == allowed_approvers` via Issue Timeline Events) dan pengecualian ringan `<= 5` baris non-sensitif (termasuk pesan galat & teks hukum wajib `INV-xxx`). |
| `wf-trace-contract.yml` | Graf 2 arah `TRACE.json` termasuk `OPEN-xx = 0`, `PERM-xx`, `STATE-xx`, keberadaan file (`#06`/`#08`); kesetaraan OpenAPI 3.1 + `enums.json` via `x-enum-id` + deteksi breaking (`#11`); scan dummy kode produksi (`#15`, kecualikan `tests/`, `docs/`, `design/drafts/`); triad `design/stitch/SCR-xx/` + blokir Play CDN + allowlist 2 link Google Fonts + sanitasi SVG (`#16`); serta uji anti-residu istilah usang saat berjalan di repo otak `ORCHA`. |
| `wf-security-quality.yml` | Job terisolasi tanpa `ORCHA_TOKEN` dan tanpa `secrets: inherit`. Menjalankan `test_command` (batas `Rp`/UTC/konkurensi + typecheck `generated/`, `#10`), cek SQL `TIMESTAMPTZ` UTC & integer `Rp` per deklarasi tipe (`#13`/`#14`), `audit_command` CVE + `sast_command` + secret scan (`#39b`), serta `visual_command` diff piksel screenshot khusus `ROLE-05B` (`reducedMotion`). Seluruh perintah fail-closed begitu direktori kode/desain resmi ada. |
| `wf-approval-gate.yml` | Pastikan seluruh check-run non-approval pada `HEAD SHA` hijau dengan pencocokan nama job persis (`#21`/`#25`); baca `.ai/audits/AUD-*.md` eksklusif dari `origin/main` dengan kecocokan `GATE`+`TARGET`+`SHA` dan padding 3 digit (`#32`); wajibkan `5/5` baris Cek Kilat berformat bukti nyata (`#33`); dan verifikasi PR Review Approve Founder (dengan Dismiss stale pull request approvals aktif). PR `role-00/`, `role-02/`, dan `role-06/` dikecualikan dari `AUD` rekursif namun tetap wajib CI hijau dan Approve Founder. |

## 6. Standar Evolusi & Verifikasi Platform (`BELUM ADA DATA` / Perlu Uji)

1. **Perubahan Pasca-Kunci:** `CR-xxx [DELTA]` (`v1.0 -> v1.1`) menambah blok ID baru tanpa mengubah kontrak lama. `CR-xxx [BREAKING]` (`v1.x -> v2.0`) menandai aturan lama `[SUPERSEDED BY CR-xxx]`, mewajibkan `Impact List` dari `ROLE-02`, dan menyertakan file fisik `.ai/changes/CR-xxx.md` di `origin/main`.
2. **Uji Pra-Produksi Wajib (belum tervalidasi di repo privat):** (a) verifikasi `actor.login` pemasang label `diagnosis-approved` via API Issue Timeline Events; (b) verifikasi nama status check gabungan dari reusable workflow pada Branch Protection GitHub; (c) perilaku Dismiss stale pull request approvals di GitHub Mobile; (d) keterbacaan visual gambar `PNG/JPG` pada konektor AI untuk `ROLE-04A MODE-REVERSE`.
3. **Konfigurasi per Proyek (`BELUM ADA DATA`):** Stack teknologi, alat SAST/CVE, code-gen OpenAPI, alat visual diff + ambang toleransi piksel, dan default proyek (`Rp` dengan/tanpa spasi, lebar layar) ditetapkan per proyek di `.ai/STACK_CONTRACT.md` dan `docs/prd/INDEX.md`.
