# TASKS — Rencana Eksekusi Atomik (<FEAT-01>)

- **Versi:** `v1.0` | **Status:** `<DRAFT|SIAP AUDIT G1B>` | **Tanggal (WIB):** `<STATE.ref_date>`
- **Penyusun:** `ROLE-03A-SPEC` | **Gerbang Kunci:** `ROLE-02-AUDITOR (MODE-G1B)`
- **Aturan `wf-syntax-scope` (`#04`, `#30`):** 1 tugas `T-xxx` = 1 branch `role-xx/<T-xxx>` = 1 PR; seluruh `Scope Path` antar-tugas non-tumpang-tindih dan graf `Depends On` asiklik. Status `TERKUNCI` disimpan di `.ai/STATE.json.docs.TASKS.status`.

## Daftar Tugas Atomik (`T-xxx`)
> *(Urutan dapat menyesuaikan alur bebas `1C`: bila berasal dari `design/drafts/`, cantumkan referensi draf pada deskripsi dan tetap kunci `ROLE-04B` pasca-`G1B` & `DESIGN_BOUND`.)*

| T-ID | Role | Scope Path | AC Terkait | Depends On | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `T-001` | `ROLE-03B` | `db/migrations/001_*`, `src/api/<m>/*`, `src/services/<m>/*`, `src/repositories/<m>/*`, `tests/<m>/*` | `AC-001`, `AC-002` | `—` | `READY` |
| `T-002` | `ROLE-04B` | `src/components/<m>/*`, `src/styles/*` | `AC-001` | `T-001` | `PENDING` |
| `T-003` | `ROLE-05A` | `generated/*`, `src/client/*`, `src/hooks/<m>/*`, `tests/client/<m>/*` | `AC-001`, `AC-002` | `T-001` | `PENDING` |
| `T-004` | `ROLE-05B` | `src/pages/<m>/*`, `tests/ui/<m>/*` | `AC-001`, `AC-002` | `T-002`, `T-003` | `PENDING` |

## Keterangan Status
- `READY`: Prasyarat `Depends On` terpenuhi; siap diambil peran pemilik.
- `IN_PROGRESS`: Branch `role-xx/<T-xxx>` aktif dan PR terbuka (`DIAJUKAN`).
- `DONE`: `MODE-G2 = LOLOS` (di `origin/main`), 4 workflow hijau @ `HEAD SHA`, dan PR sudah di-merge Founder.
- `BLOCKED`: Menunggu `BLOCKED-BY: PERMINTAAN-KE-ROLE-xx`, `CR-xxx`, atau `DEC-xxx`.
