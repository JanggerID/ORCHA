#!/usr/bin/env python3
"""Aturan allowlist 11 peran, kunci artefak, kualitas diff, INV-xxx, & pengecualian 2A."""
from __future__ import annotations

import ast
import fnmatch
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import orcha_common as oc  # noqa: E402

TODO_STUB_RE = re.compile(r"\b(?:TODO|FIXME|XXX)\b|\b(?:pass\s*#\s*stub|raise\s+NotImplementedError)\b")
EMPTY_CATCH_JS_RE = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}")
EMPTY_EXCEPT_PY_RE = re.compile(r"^\s*except\b[^:]*:\s*pass\s*(?:#.*)?$")
SUPPRESS_RE = re.compile(r"@ts-ignore|@ts-nocheck|eslint-disable|\bnosec\b|type:\s*ignore")
SENSITIVE_PATH_RE = re.compile(
    r"(?:auth|login|perm|rbac|acl|security|hmac|webhook|crypto|token|session|"
    r"sql|migration|db/|ledger|wallet|saldo|payment|checkout|price|harga|billing|"
    r"error|err[_-]|messages|legal|terms|policy|tos|privacy|syarat|kebijakan|hukum|"
    r"openapi\.yaml|enums\.json|\.github/workflows/|tests/|\.spec\.|\.test\.)",
    re.I,
)
SENSITIVE_CODE_RE = re.compile(
    r"(?:_rp|rupiah|price|amount|nominal|harga|saldo|SELECT|INSERT|UPDATE|DELETE|DROP|ALTER|"
    r"auth|jwt|hmac|password|secret|<=|>=|===|!==|==|!=|ERR-\d+|"
    r"@ts-ignore|@ts-nocheck|eslint-disable|nosec|catch\s*(?:\([^)]*\))?\s*\{\s*\}|except\b[^:]*:\s*pass)",
    re.I,
)
INV_REQ_FIELDS = ("TARGET_PR", "TARGET_TASK", "APPROVED_FILES", "EXECUTOR_ROLE", "RETRY")


def parse_task_scopes(root: pathlib.Path, task_id: str) -> list[str] | None:
    tdir = root / "docs" / "tasks"
    if not tdir.exists():
        return None
    for fp in sorted(tdir.glob("TASKS-*.md")):
        for line in fp.read_text(encoding="utf-8", errors="replace").splitlines():
            if not line.strip().startswith("|"):
                continue
            cols = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cols) >= 3 and cols[0].strip("` ") == task_id:
                pats = re.findall(r"`([^`]+)`", cols[2])
                return pats or [p.strip() for p in cols[2].split(",") if p.strip()]
    return None


def match_scope(path_str: str, patterns: list[str]) -> bool:
    return any(
        fnmatch.fnmatch(path_str, p) or fnmatch.fnmatch(path_str, p.rstrip("/") + "/*") or path_str == p.rstrip("/")
        for p in patterns
    )


def check_role_allowlist(branch: str, changed: list[str], task_ids: list[str], root: pathlib.Path, errors: list[str]) -> None:
    low = branch.lower()
    if low.startswith("role-00/"):
        for f in changed:
            if not (f in oc.LIVE_COMMON or f.startswith((".ai/decisions/", ".ai/changes/"))):
                errors.append(f"[#30] Branch role-00/ dilarang mengubah '{f}'")
    elif low.startswith("role-01/"):
        for f in changed:
            if not (f in oc.LIVE_COMMON or f == ".ai/TRACE.json" or f.startswith("docs/prd/")):
                errors.append(f"[#30] Branch role-01/ dilarang mengubah '{f}'")
    elif low.startswith("role-02/"):
        for f in changed:
            if not (f in oc.LIVE_COMMON or f.startswith(".ai/audits/")):
                errors.append(f"[#30] Branch role-02/ dilarang mengubah '{f}'")
    elif low.startswith("role-03/") and not task_ids:
        spec_ok = {"docs/openapi.yaml", ".ai/enums.json", ".ai/TRACE.json"} | oc.LIVE_COMMON
        for f in changed:
            if not (f in spec_ok or f.startswith(("docs/specs/", "docs/tasks/"))):
                errors.append(f"[#30] Branch role-03/ (MODE-SPEC tanpa T-xxx) dilarang mengubah '{f}'")
    elif low.startswith("role-04/") and not task_ids:
        for f in changed:
            if not (f in oc.LIVE_COMMON or f == ".ai/TRACE.json" or f.startswith(("design/drafts/", "design/stitch/", "docs/stitch/"))):
                errors.append(f"[#30] Branch role-04/ (MODE-SPEC tanpa T-xxx) dilarang mengubah '{f}'")
    elif low.startswith("role-06/"):
        for f in changed:
            if not (f in oc.LIVE_COMMON or f.startswith(".ai/investigations/")):
                errors.append(f"[#30] Branch role-06/ (read-only kode) dilarang mengubah '{f}'")
    elif task_ids and low.startswith(("role-03/", "role-04/", "role-05/")):
        scopes = parse_task_scopes(root, task_ids[0])
        if scopes is None:
            errors.append(f"[#04] Target {task_ids[0]} belum terdaftar di docs/tasks/TASKS-*.md")
            return
        for f in changed:
            if f in oc.LIVE_COMMON or f == ".ai/TRACE.json":
                continue
            if not match_scope(f, scopes):
                errors.append(f"[#04] File '{f}' berada di luar scope {task_ids[0]}: {scopes}")
    elif low.startswith("role-05/"):
        errors.append("[#04] Branch role-05/ wajib menyertakan tepat 1 target T-xxx")


def check_protect_locks(root: pathlib.Path, base_ref: str, pr_title: str, branch: str, changed: list[str], errors: list[str]) -> None:
    if ".ai/LEDGER.md" in changed:
        rc_l, old_led = oc.run_git(root, "show", f"{base_ref}:.ai/LEDGER.md")
        lfp = root / ".ai" / "LEDGER.md"
        if rc_l == 0:
            if not lfp.exists():
                errors.append("[#20] .ai/LEDGER.md wajib append-only")
            else:
                ol, nl = old_led.splitlines(), lfp.read_text(encoding="utf-8", errors="replace").splitlines()
                if len(nl) < len(ol) or nl[: len(ol)] != ol:
                    errors.append("[#20] .ai/LEDGER.md wajib append-only murni (baris lama berubah)")
    for folder, lbl in ((".ai/audits/", "AUD"), (".ai/investigations/", "INV")):
        for f in changed:
            if f.startswith(folder) and oc.ref_file_exists(root, base_ref, f):
                errors.append(f"[#20] Berkas {lbl} lama '{f}' bersifat create-only")
    has_cr = any(oc.ref_file_exists(root, base_ref, f".ai/changes/{c}.md") for c in oc.CR_RE.findall(pr_title))
    has_dec = any(oc.ref_file_exists(root, base_ref, f".ai/decisions/{d}.md") for d in oc.DEC_RE.findall(pr_title))
    rc_s, old_st = oc.run_git(root, "show", f"{base_ref}:.ai/STATE.json")
    base_docs = (json.loads(old_st).get("docs") or {}) if rc_s == 0 and old_st.strip() else {}

    def locked(rel: str) -> bool:
        if rel.startswith("docs/prd/"):
            return (base_docs.get("PRD") or {}).get("status") == "TERKUNCI"
        if rel.startswith("docs/specs/") or rel in {"docs/openapi.yaml", ".ai/enums.json"}:
            return (base_docs.get("TECH_SPEC") or {}).get("status") == "TERKUNCI"
        if rel.startswith("docs/tasks/"):
            return (base_docs.get("TASKS") or {}).get("status") == "TERKUNCI"
        if rel == ".ai/STACK_CONTRACT.md":
            return (base_docs.get("STACK_CONTRACT") or {}).get("status") == "TERKUNCI"
        return False

    for f in changed:
        if f.startswith(".github/workflows/") and not has_cr:
            errors.append(f"[#20/#37] Perubahan workflow '{f}' wajib .ai/changes/CR-xxx.md di {base_ref}")
        if locked(f) and not (has_cr or (f == ".ai/STACK_CONTRACT.md" and has_dec)):
            errors.append(f"[#20] Dokumen TERKUNCI '{f}' wajib CR-xxx.md/DEC-xxx.md fisik di {base_ref}")
    cur_st = root / ".ai" / "STATE.json"
    if rc_s == 0 and old_st.strip() and cur_st.exists():
        if (json.loads(old_st).get("gates") or {}) != (json.loads(cur_st.read_text(encoding="utf-8")).get("gates") or {}):
            if not branch.lower().startswith("role-02/"):
                errors.append(f"[#30] STATE.json.gates hanya boleh diubah branch role-02/ (aktif: '{branch}')")


def _is_noop_stmt(stmt: ast.stmt) -> bool:
    if isinstance(stmt, ast.Pass):
        return True
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant):
        return stmt.value.value is Ellipsis or isinstance(stmt.value.value, str)
    return False


def check_py_empty_excepts_ast(root: pathlib.Path, changed: list[str], errors: list[str], seen: set[str] | None = None) -> None:
    """Poin 1B (#26): deteksi blok except kosong multi-baris via AST khusus file .py produksi."""
    flagged = seen if seen is not None else set()
    for rel in changed:
        if not rel.endswith(".py") or rel.startswith(".ai/") or oc.is_test_or_exempt_path(rel):
            continue
        fp = root / rel
        if not fp.is_file():
            continue
        try:
            tree = ast.parse(fp.read_text(encoding="utf-8", errors="replace"), filename=rel)
        except SyntaxError:
            # Kegagalan sintaks Python sudah dilaporkan oleh check_syntax_scope.py (#18).
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.body and all(_is_noop_stmt(s) for s in node.body):
                key = f"{rel}:{node.lineno}"
                if key not in flagged:
                    flagged.add(key)
                    errors.append(
                        f"[#26] Blok except kosong (AST) di '{rel}:{node.lineno}' (tulis logging/penanganan galat eksplisit)"
                    )


def check_diff_and_inv(
    root: pathlib.Path, base_ref: str, head_ref: str, branch: str, pr_title: str, pr_body: str,
    labels_data: list, timeline_data: list, allowed: set[str], changed: list[str],
    task_ids: list[str], errors: list[str], warnings: list[str],
) -> None:
    rc_d, diff_txt = oc.run_git(root, "diff", "-U0", f"{base_ref}...{head_ref}")
    if rc_d != 0:
        errors.append(f"[#20] git diff gagal (rc={rc_d}) (fail-closed)")
        return
    cur_file, added_c, del_c, sensitive = "", 0, 0, False
    for line in diff_txt.splitlines():
        if line.startswith("+++ b/"):
            cur_file = line[6:]
            if cur_file and not cur_file.startswith(".ai/") and SENSITIVE_PATH_RE.search(cur_file):
                sensitive = True
            continue
        if line.startswith(("---", "@@")) or not line.startswith(("+", "-")):
            continue
        is_add, body = line.startswith("+"), line[1:]
        if cur_file and not cur_file.startswith(".ai/"):
            if pathlib.Path(cur_file).suffix in oc.CODE_EXTS:
                added_c += int(is_add)
                del_c += int(not is_add)
            if SENSITIVE_CODE_RE.search(body):
                sensitive = True
        if is_add and cur_file and not oc.is_test_or_exempt_path(cur_file) and pathlib.Path(cur_file).suffix in oc.CODE_EXTS:
            if TODO_STUB_RE.search(body):
                errors.append(f"[#22] TODO/FIXME/stub di produksi '{cur_file}': {body.strip()[:70]}")
            if EMPTY_CATCH_JS_RE.search(body):
                errors.append(f"[#26] Penangkap galat kosong di '{cur_file}': {body.strip()[:70]}")
            elif pathlib.Path(cur_file).suffix == ".py" and not (root / cur_file).is_file() and EMPTY_EXCEPT_PY_RE.match(body):
                errors.append(f"[#26] Penangkap galat kosong di '{cur_file}': {body.strip()[:70]}")
            if SUPPRESS_RE.search(body):
                warnings.append(f"[#26] Direktif supresi di '{cur_file}': {body.strip()[:70]}")

    check_py_empty_excepts_ast(root, changed, errors)

    low = branch.lower()
    if low.startswith("role-06/"):
        invs = [f for f in changed if f.startswith(".ai/investigations/") and f.endswith(".md")]
        if not invs:
            errors.append("[#30] Branch role-06/ wajib membuat 1 berkas .ai/investigations/INV-xxx.md")
        for f in invs:
            if not oc.INV_NAME_RE.match(pathlib.Path(f).name):
                errors.append(f"[#30] Nama file wajib INV-001.md dst.: {f}")
                continue
            meta = oc.parse_kv_header((root / f).read_text(encoding="utf-8", errors="replace"))
            miss = [k for k in INV_REQ_FIELDS if not meta.get(k)]
            if miss:
                errors.append(f"[#30] Header {f} kurang field wajib: {miss}")

    label_names = {(i.get("name") if isinstance(i, dict) else str(i)).lower() for i in (labels_data or [])}
    is_retry = "retry:1" in label_names or "retry:2" in label_names
    invs_ref = sorted(set(oc.INV_RE.findall(f"{pr_title}\n{pr_body}")))
    if (is_retry or invs_ref) and low.startswith(("role-03/", "role-04/", "role-05/")):
        total = added_c + del_c
        if not invs_ref and not sensitive and total <= 5:
            print(f"[INFO] Pengecualian ringan 2A diterapkan ({total} baris non-sensitif tanpa INV-xxx).")
            return
        if not invs_ref:
            errors.append(f"[2A/#30] Perbaikan retry wajib INV-xxx.md (delta={total} baris, sensitif={sensitive})")
            return
        inv_id = invs_ref[0]
        rc_i, inv_txt = oc.run_git(root, "show", f"{base_ref}:.ai/investigations/{inv_id}.md")
        if rc_i != 0:
            errors.append(f"[2A/#20] .ai/investigations/{inv_id}.md belum ada di {base_ref} (wajib merge dulu)")
            return
        meta = oc.parse_kv_header(inv_txt)
        m_ex = re.match(r"^(role-\d{2})", meta.get("EXECUTOR_ROLE", "").strip().lower())
        if m_ex and not low.startswith(m_ex.group(1) + "/"):
            errors.append(f"[#30] EXECUTOR_ROLE {inv_id} ({meta['EXECUTOR_ROLE']}) beda dari branch '{branch}'")
        if task_ids and meta.get("TARGET_TASK") and meta["TARGET_TASK"] != task_ids[0]:
            errors.append(f"[#04] TARGET_TASK {inv_id} ({meta['TARGET_TASK']}) beda dari {task_ids[0]}")
        approved = [p.strip().strip("`") for p in meta.get("APPROVED_FILES", "").split(",") if p.strip()]
        if approved:
            for f in (x for x in changed if not x.startswith(".ai/")):
                if not match_scope(f, approved):
                    errors.append(f"[2A/#30] File '{f}' di luar APPROVED_FILES {inv_id}: {approved}")
        if "retry:2" in label_names and "H1" not in inv_txt:
            errors.append(f"[#26] retry:2 wajib memuat analisis H1 & H2 di {inv_id}")
        if "diagnosis-approved" in label_names:
            ok, info = oc.verify_label_actor("diagnosis-approved", labels_data, timeline_data, allowed)
            if not ok:
                errors.append(f"[2A/#30] {info}")
