# TECH_SPEC — Kontrak Teknis Server & Database (<FEAT-01>)

- **Versi:** `v1.0` | **Status:** `<DRAFT|SIAP AUDIT G1B>` | **Tanggal (WIB):** `<STATE.ref_date>` | **PRD Ref:** `<v1.0>`
- **Pemilik:** `ROLE-03A-SPEC` | **Gerbang:** `ROLE-02-AUDITOR (MODE-G1B)`
- **Kontrak Mesin Tunggal:** `docs/openapi.yaml` (dengan `x-enum-id`) dan `.ai/enums.json`. Status `TERKUNCI` disimpan di `.ai/STATE.json.docs.TECH_SPEC.status`.

## 1. Struktur Modul (Selaras `.ai/STACK_CONTRACT.md`, `<= 300` Baris)
```text
src/
├── api/<modul>/          # handler & validasi skema batas server
├── services/<modul>/     # aturan BR-xxx, cek anti-IDOR, transaksi atomik
├── repositories/<modul>/ # parameterized query & akses DB
db/migrations/            # migrasi SQL aditif (expand-contract, forward-only)
tests/<modul>/            # unit/integration test batas Rp, UTC, konkurensi, SEC
```

## 2. Skema Database & Migrasi Aditif (`DB-xx`, `#13`, `#14`, `#39b`)
- Simpan nominal `Rp` sebagai `BIGINT`/`INTEGER` penuh dan waktu sebagai `TIMESTAMPTZ` (UTC).

| DB-ID | Tabel | Kolom Kunci & Tipe | Konstrain & Indeks | Migrasi Aditif (`expand-contract`) |
| :--- | :--- | :--- | :--- | :--- |
| `DB-01` | `<nama_tabel>` | `id UUID PK`, `owner_id UUID`, `total_rp BIGINT`, `status VARCHAR`, `created_at TIMESTAMPTZ` | `CHECK (total_rp >= 0)`, `IDX(owner_id, created_at)` | `001_expand_<tabel>.sql` |

## 3. Referensi `ENUM-xx` (Sumber Tunggal `.ai/enums.json`, `#11`)
| ENUM-ID | Nama Teknis | Lokasi Definisi | Dipakai Oleh (`DB-xx` / `API-xx` / `x-enum-id`) |
| :--- | :--- | :--- | :--- |
| `ENUM-01` | `example_status` | `.ai/enums.json#/ENUM-01` | `DB-01.status`, `API-01` |

## 4. Katalog Kontrak API (`API-xx` — Sinkron `docs/openapi.yaml`)
| API-ID | Method & Path | `FR-xxx` / `AC-xxx` | Skema OpenAPI | Galat `ERR-xxx` & HTTP |
| :--- | :--- | :--- | :--- | :--- |
| `API-01` | `POST /v1/<resource>` | `FR-001`, `AC-001` | `openapi.yaml#/paths/~1v1~1<resource>` | `ERR-001` (`422`), `403`, `409` |

- **Amplop Galat (`ErrorResponse`):** `{ "code": "ERR-xxx", "message_id": "<bahasa Indonesia alami>", "request_id": "<uuid>", "details": {} }`.
- **Kode HTTP Baku:** `400`/`422` validasi, `401`/`403` authZ, `404` tidak ada, `409` konflik/stok habis, `429` *rate limit*, `5xx` server.

## 5. Matriks Otorisasi `PERM-xx × API-xx` & Transaksi (`#10`, `#39b`)
| API-ID | Method & Path | `PERM-xx` Sah | Cek Anti-IDOR | Rate Limit | Timeout |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `API-01` | `POST /v1/<resource>` | `PERM-01` | `actor.id === record.owner_id` | `<BELUM ADA DATA>` | `<BELUM ADA DATA>` |

- **Transaksi Atomik / Locking (`#10`):** `<strategi locking DB untuk stok/saldo, atau N/A + alasan>`.
- **Webhook & Idempotency (`#39b`):** `<idempotency key + verifikasi HMAC constant-time, atau N/A + alasan>`.
- **Kontrol Dasar:** Validasi input ketat, *parameterized query*, secret dari secret manager, log bebas PII.

## 6. Pelacakan Dampak Lintas Modul (`#20` — Diisi Saat `CR-xxx`)
| Simbol / Kontrak | Migrasi DB | Role DB | OpenAPI / `enums.json` / `generated/` | Test Terdampak |
| :--- | :--- | :--- | :--- | :--- |
| `<API-xx / DB-xx>` | `<berkas>` | `<role>` | `<path:baris>` | `<berkas test>` |
