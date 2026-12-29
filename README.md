# ORCHA (v1.0.0)

Repositori otak (*brain repository*) untuk ekosistem pengembangan aplikasi multi-agen AI dengan spesifikasi modular, alur masuk bebas (`Desain Dulu` atau `Backend Dulu`), kontrol keamanan berlapis, dan **CI sebagai hakim**.

> **Mulai Cepat (Founder iPhone/iPad):** Baca [PANDUAN_FOUNDER.md](PANDUAN_FOUNDER.md) untuk setup & alur harian GitHub Mobile, dan [PANDUAN_AI_WEB.md](PANDUAN_AI_WEB.md) untuk *Project Instructions* jembatan ChatGPT/Claude/AI Studio.

## Struktur Repositori
| Path | Isi |
| :--- | :--- |
| `README.md` | Ikhtisar repositori otak `ORCHA v1.0.0`, bootstrap, & uji lokal |
| `ARCHITECTURE_MAP.md` | Peta arsitektur 2 repo, alur bebas `1C`, allowlist 11 peran, dan kontrak 4 workflow |
| `PANDUAN_FOUNDER.md` | Buku saku operasional Founder di iPhone/iPad (setup, alur, contekan prompt, merge) |
| `PANDUAN_AI_WEB.md` | Teks *Project Instructions* siap salin + panduan Jalur A (konektor) & Jalur B (manual) |
| `core/UNIVERSAL.md` | Lapisan aturan universal `U1`–`U6` (<= 60 baris) + token baca `#07` |
| `core/GUARDRAILS-39.md` | Katalog perlindungan `#01`–`#39b` (6 lapisan, kalimat aksi positif `#03`) |
| `roles/ROLE-*.md` | 11 file peran modular (`00A`, `00B`, `01`, `02`, `03A`, `03B`, `04A`, `04B`, `05A`, `05B`, `06`) |
| `templates/` | Cetak biru repo proyek baru (`AGENTS.md`, `ai/`, `docs/`, `github/workflows/orcha-gate.yml`) |
| `ci/scripts/*.py` | 6 skrip validator Python (`orcha_common`, `scope_guards`, 4 `check_*.py`) |
| `ci/tests/test_*.py` | 3 suite unit test (15+ skenario otomatis) |
| `.github/workflows/wf-*.yml` | 4 *reusable workflow* inti yang dipanggil repo proyek pada tag **`@v1.0.0`** |

## Inisialisasi Repositori Proyek Kerja Baru (Repo 2)
1. Salin `templates/AGENTS.md` ke root Repo 2.
2. Salin isi `templates/ai/` ke `.ai/`.
3. Salin `templates/docs/INDEX.md` ke `docs/prd/INDEX.md`, `PRD-FEAT.md` ke `docs/prd/PRD-FEAT-01.md`, `TECH_SPEC-FEAT.md` ke `docs/specs/TECH_SPEC-FEAT-01.md`, `TASKS-FEAT.md` ke `docs/tasks/TASKS-FEAT-01.md`, dan `STITCH_BRIEF-FEAT.md` ke `docs/stitch/STITCH_BRIEF-FEAT-01.md`.
4. Salin `templates/github/workflows/orcha-gate.yml` ke `.github/workflows/orcha-gate.yml`.
5. Bila `JanggerID/ORCHA` bersifat privat, tambahkan secret **`ORCHA_TOKEN`** (Fine-Grained PAT *read-only*) di Repo 2.
6. Isi `test_command`, `audit_command`, `sast_command`, dan `visual_command` di `orcha-gate.yml` sesuai `.ai/STACK_CONTRACT.md` (seluruh perintah bersifat *fail-closed* saat kode/desain resmi ada).

## Uji Otomatis Lokal / GitHub Actions (Repo Otak)
```bash
python3 -m pip install "PyYAML==6.0.2"
python3 -m unittest discover -s ci/tests -p "test_*.py" -v
for s in ci/scripts/check_*.py; do python3 "$s" --root . --mode brain; done
```

## Tata Kelola Merge
- 1 target ID = 1 branch `role-xx/<ID>` = 1 PR.
- PR spesialis (`01`/`03`/`04`/`05`) wajib menunggu `AUD-<GATE>-<NNN>.md` (`LOLOS`) dari `role-02/` **di-merge ke `main` lebih dulu**, lalu seluruh workflow `wf-*.yml` hijau pada `HEAD SHA`, dan ditutup dengan **PR Review Approve** oleh Founder (*Dismiss stale pull request approvals* aktif) sebelum menekan **Merge**.

<!-- ci smoke test -->
