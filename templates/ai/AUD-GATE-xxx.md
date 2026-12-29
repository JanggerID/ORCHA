VERDICT: <LOLOS|PERLU REVISI> | GATE: <G1|G1B|G2> | TARGET: <ID> | SHA: <40-hex> | auditor_model: <model>
- builder_model: <model> | ci_run: <ID angka Actions> @ <40-hex> | retry: <0|1/2|2/2>
- Tanggal Audit (WIB): `<YYYY-MM-DD>` | PR Ref: `#<n>` | Head Branch: `<branch>`

> *(Bila `auditor_model == builder_model`, wajib tambahkan `| same_model_reason: <alasan spesifik>` pada baris 2 di atas. Nama file wajib padding 3 digit: `AUD-G1-001.md`, `AUD-G1B-001.md`, atau `AUD-G2-001.md` — selalu create-only.)*

## 1. Lima Cek Kilat (`#33` — Wajib `5/5 LULUS` Berbukti Konkret untuk `LOLOS`)
| Cek | Status | Bukti Konkret (`file:baris`, ID, atau `run: <id> @ <sha>`) |
| :--- | :---: | :--- |
| 1. Bukti, Referensi, & Trace (`#06`, `#08`) | `<LULUS|GAGAL>` | `<contoh: .ai/TRACE.json:12 FR-001>` |
| 2. Fokus Satu Target & Ukuran (`#01`, `#04`, `#30`) | `<LULUS|GAGAL>` | `<contoh: run: 12345 @ <sha>>` |
| 3. Uji Premis, Kontrak, & Keamanan (`#10`, `#11`, `#27`, `#39b`) | `<LULUS|GAGAL>` | `<contoh: docs/openapi.yaml:24 API-01>` |
| 4. Nol Asumsi & Kode Utuh (`#12`, `#15`, `#22`, `#26`) | `<LULUS|GAGAL>` | `<contoh: src/api/orders.ts:48>` |
| 5. Instruksi Positif & Bukti CI Sah (`#03`, `#21`, `#25`, `#32`) | `<LULUS|GAGAL>` | `<contoh: run: 12345 @ <sha>>` |

## 2. Daftar Temuan (`KRITIS: <n> | SEDANG: <n> | RINGAN: <n>`)
> Narasi di luar header dan tabel maksimal 15 baris (`#34`). Wajib cantumkan >= 1 risiko atau skenario gagal nyata (`#27`).

| ID | Keparahan | Lokasi (`File:Baris` / ID) | Akar Masalah & Bukti | Pemilik Sah | Tindakan Perbaikan Positif |
| :--- | :---: | :--- | :--- | :---: | :--- |
| `F-01` | `KRITIS` | `<path:baris atau ID>` | `<bukti konkret kegagalan>` | `ROLE-xx` | `<tindakan positif terukur>` |

## 3. Impact List Lintas Modul (Khusus `CR-xxx [BREAKING]`, Tulis `—` Jika Non-Breaking)
| Urutan | Modul / Artefak Terdampak | ID Terdampak | Pemilik Sah | Gerbang Ulang |
| :---: | :--- | :--- | :---: | :---: |
| `1` | `docs/specs/TECH_SPEC-<FEAT>.md`, `openapi.yaml`, `enums.json` | `<API-xx, ENUM-xx>` | `ROLE-03A` | `MODE-G1B` |
| `2` | `src/` / `generated/` / `SCR-xx` | `<SCR-xx, T-xxx>` | `ROLE-04B/05A/05B` | `MODE-G2` |

## 4. Pembaruan Status & Tindak Lanjut
- **`.ai/STATE.json.gates.<GATE>`:** `{"verdict":"<LOLOS|PERLU REVISI>","sha":"<40-hex>","aud":"AUD-<GATE>-<NNN>"}`
- **Target Berikutnya (`STATE.json.next`):** `<ROLE-xx ID atau ROLE-06-FORENSIK atau ROLE-00B-ESKALASI>`
- **Urutan Merge (`#32`):** Merge PR `role-02/` ini ke `main` lebih dulu sebelum Founder melakukan **PR Review Approve** pada PR spesialis.
