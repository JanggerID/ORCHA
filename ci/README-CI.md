# Referensi Mesin CI & Paket Penuh — ORCHA v1.0.0

Arsip **`ORCHA-v1.0.0-FULL.zip`** berisi seluruh isi repositori otak **`JanggerID/ORCHA`** (`48` berkas siap ekstrak ke GitHub, termasuk `.gitignore`).

## Ringkasan Komposisi (48 Berkas)
| Kelompok | Jumlah | Berkas Utama |
| :--- | :---: | :--- |
| Root & Panduan | 5 | `README.md`, `ARCHITECTURE_MAP.md`, `PANDUAN_FOUNDER.md`, `PANDUAN_AI_WEB.md`, `.gitignore` |
| Core (`core/`) | 2 | `UNIVERSAL.md` (<= 60 baris), `GUARDRAILS-39.md` (`#01`–`#39b`, 40 baris) |
| Peran (`roles/`) | 11 | `ROLE-00A`, `00B`, `01`, `02`, `03A`, `03B`, `04A`, `04B`, `05A`, `05B`, `06` (masing-masing <= 180 baris) |
| Template (`templates/`) | 16 | `AGENTS.md`, `ai/` (9 berkas), `docs/` (5 berkas), `github/workflows/orcha-gate.yml` |
| Workflows (`.github/workflows/`) | 4 | `wf-syntax-scope.yml`, `wf-trace-contract.yml`, `wf-security-quality.yml`, `wf-approval-gate.yml` |
| Validator & Tests (`ci/`) | 10 | 6 skrip `ci/scripts/*.py`, 3 suite `ci/tests/test_*.py` (16 skenario), `ci/README-CI.md` |

## Perbaikan & Penguatan Tercakup
- `orcha_common.py`: `parse_kv_header()` membuang awalan `- ` pada baris bullet berpemisah pipa (`- builder_model: ... | ci_run: ...`).
- `check_trace_contract.py`: guard `isinstance(spec, dict)` pada `validate_enums()`, ditambah self-check `check_brain()` untuk `templates/ai/TRACE.json`, `templates/ai/enums.json`, referensi `templates/...` di `roles/*.md`, anti-bocor token `#07` di `templates/AGENTS.md` & `PANDUAN_AI_WEB.md`, serta anti-residu istilah lama di root docs.
- `check_approval_gate.py`: menggunakan `m_task.group(0)` (bukan `group(1)`).
- `scope_guards.py`: `check_py_empty_excepts_ast()` (`1B`) mendeteksi blok `except` kosong multi-baris pada file `.py` produksi.

## Uji Otomatis (Repo Otak)
```bash
python3 -m pip install "PyYAML==6.0.2"
python3 -m unittest discover -s ci/tests -p "test_*.py" -v
for s in ci/scripts/check_*.py; do python3 "$s" --root . --mode brain; done
```

## Batasan yang Diketahui & Verifikasi Wajib di GitHub
- 9 dari 16 tes `unittest` dan parsing YAML penuh (`PyYAML==6.0.2`) tidak berjalan di sandbox tanpa binary `git` dan `PyYAML`; wajib diverifikasi lewat GitHub Actions di `JanggerID/ORCHA` sebelum memasang tag `@v1.0.0`.
- Blok `catch {}` kosong multi-baris pada **JavaScript/TypeScript** tetap mengandalkan audit `ROLE-02` (`MODE-G2`) dan `sast_command` proyek.
- Perubahan teks hukum/kebijakan di dalam file UI umum tanpa kata kunci path sensitif tetap mengandalkan pemeriksaan manusia/`ROLE-02`.
