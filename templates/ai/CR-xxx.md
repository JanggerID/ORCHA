# CR-xxx [<DELTA|BREAKING>] — <Judul Permintaan Perubahan>

- **Tanggal (WIB):** `<YYYY-MM-DD>` | **Penulis:** `ROLE-00B-ESKALASI` | **Klasifikasi:** `<DELTA | BREAKING>`
- **Artefak Terkunci Terdampak:** `<docs/prd/PRD-... | docs/specs/... | docs/openapi.yaml | .ai/enums.json | .github/workflows/...>`
- **Rujukan:** `<DEC-xxx / PERMINTAAN-KE-ROLE-xx / PR#n>`
- **Syarat CI (`#20`):** File ini wajib sudah **di-merge ke `main`** (`origin/main`) sebelum PR perubahan artefak terkunci dapat lolos `wf-syntax-scope`.

## 1. Alasan Perubahan & Risiko (`#27`)
- **Kebutuhan Bisnis / Teknis:** `<deskripsi literal terukur>`
- **Risiko & Mitigasi:** `<minimal 1 risiko nyata + mitigasi>`

## 2. Rincian Perubahan
- **Untuk `DELTA` (`v1.0 -> v1.1`):** `<daftar blok ID baru yang ditambahkan; kontrak lama tetap utuh>`
- **Untuk `BREAKING` (`v1.x -> v2.0`):** `<daftar ID lama yang diberi penanda [SUPERSEDED BY CR-xxx] + ID pengganti baru>`

## 3. Dampak & Tindak Lanjut
- **Audit Ulang Wajib:** `<MODE-G1 / MODE-G1B / Impact List ROLE-02>`
- **Target Berikutnya (`STATE.json.next`):** `<ROLE-xx> <ID>`
