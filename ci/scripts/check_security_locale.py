#!/usr/bin/env python3
"""Validator ORCHA v1.0.0: #13 (UTC), #14 (Rp Integer), #39b (Secret Scan)."""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import orcha_common as oc  # noqa: E402

BINARY_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip",
    ".tar", ".gz", ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mov", ".so", ".pyc",
}
CODE_SQL_EXTS = {".sql", ".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".prisma"}

MONEY_SQL_COL_RE = re.compile(
    r"\b[a-zA-Z0-9_]*(?:_rp|rupiah|price|amount|nominal|harga|saldo)[a-zA-Z0-9_]*\s+"
    r"(?:FLOAT|DOUBLE(?:\s+PRECISION)?|DECIMAL|NUMERIC|REAL)\b",
    re.I,
)
MONEY_TYPE_PROP_RE = re.compile(
    r"\b[a-zA-Z0-9_]*(?:_rp|rupiah|price|amount|nominal|harga|saldo)[a-zA-Z0-9_]*\s*:\s*"
    r"(?:float32|float64|Decimal|float)\b",
)
NON_UTC_SQL_RE = re.compile(
    r"\bTIMESTAMP\s+WITHOUT\s+TIME\s+ZONE\b"
    r"|\bTIMESTAMP\b(?!\s*(?:\(\d+\)\s*)?(?:WITH\s+TIME\s+ZONE|TZ\b))"
    r"|\bDATETIME\b"
    r"|\bAsia/Jakarta\b"
    r"|\+07:00",
    re.I,
)
SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("AWS Access Key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Classic Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("GitHub Fine-Grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("Generic API Key (sk-)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("JWT Token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("Database DSN with Credentials", re.compile(r"\b(?:postgres|postgresql|mysql|mongodb(?:\+srv)?|redis)://[^:\s/'\"]+:[^@\s/'\"]+@[^\s'\"]+")),
    ("Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    (
        "Hardcoded Secret Assignment",
        re.compile(
            r"(?i)\b(?:api_key|secret_key|private_key|access_token|db_password|jwt_secret|webhook_secret)\s*[:=]\s*['\"]([^'\"]{12,})['\"]"
        ),
    ),
]
SAFE_PLACEHOLDER_RE = re.compile(r"(?i)(example|dummy|sample|placeholder|belum ada data|your_|changeme|xxxx|\*{4,}|<[^>]+>)")


def strip_comment(line: str, suffix: str) -> str:
    st = line.lstrip()
    if st.startswith(("--", "//", "#", "/*", "*")):
        return ""
    if suffix == ".sql":
        return line.split("--", 1)[0]
    if suffix in {".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".prisma"}:
        return re.sub(r"(?<!:)//.*$", "", line)
    if suffix == ".py":
        return line.split("#", 1)[0]
    return line


def collect_added(root: pathlib.Path, base_ref: str, head_ref: str, mode: str, errors: list[str]) -> list[tuple[str, int, str]]:
    rc, diff_out = oc.run_git(root, "diff", "-U0", f"{base_ref}...{head_ref}")
    entries: list[tuple[str, int, str]] = []
    if rc != 0:
        if mode == "project":
            errors.append(f"[#14/#39b] git diff gagal (rc={rc}) untuk {base_ref}...{head_ref} (fail-closed)")
        return entries
    cur_file, cur_line = "", 0
    for raw in diff_out.splitlines():
        if raw.startswith("+++ b/"):
            cur_file = raw[6:]
        elif raw.startswith("@@ "):
            m = re.search(r"\+(\d+)", raw)
            cur_line = int(m.group(1)) if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            entries.append((cur_file, cur_line, raw[1:]))
            cur_line += 1
    return entries


def check_entries(entries: list[tuple[str, int, str]], errors: list[str]) -> None:
    for rel, lineno, line in entries:
        if rel == "ci/scripts/check_security_locale.py" or rel.startswith("ci/tests/"):
            continue
        suffix = pathlib.Path(rel).suffix.lower()
        if suffix in BINARY_EXTS:
            continue
        code = strip_comment(line, suffix)
        if code and suffix in CODE_SQL_EXTS:
            if suffix == ".sql":
                for seg in code.split(","):
                    if MONEY_SQL_COL_RE.search(seg):
                        errors.append(f"[#14] Kolom uang desimal/float di {rel}:{lineno}: {seg.strip()[:80]}")
                if NON_UTC_SQL_RE.search(code):
                    errors.append(f"[#13] Kolom/zona waktu non-UTC di {rel}:{lineno}: {code.strip()[:80]}")
            elif MONEY_TYPE_PROP_RE.search(code):
                errors.append(f"[#14] Tipe uang desimal/float di {rel}:{lineno}: {code.strip()[:80]}")
        for label, pat in SECRET_PATTERNS:
            m = pat.search(line)
            if m and not SAFE_PLACEHOLDER_RE.search(m.group(0)):
                errors.append(f"[#39b] Indikasi kebocoran {label} di {rel}:{lineno}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--mode", choices=["auto", "brain", "project"], default="auto")
    ap.add_argument("--base-ref", default="origin/main")
    ap.add_argument("--head-ref", default="HEAD")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    mode = oc.detect_mode(root, args.mode)
    errors: list[str] = []
    entries = collect_added(root, args.base_ref, args.head_ref, mode, errors) if mode == "project" else []
    if mode == "brain":
        for fp in sorted(root.rglob("*")):
            if not fp.is_file() or any(p in oc.SKIP_DIRS for p in fp.relative_to(root).parts):
                continue
            if fp.suffix.lower() in BINARY_EXTS:
                continue
            rel = fp.relative_to(root).as_posix()
            for idx, ln in enumerate(fp.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                entries.append((rel, idx, ln))
    check_entries(entries, errors)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1
    print(f"[PASS] check_security_locale ({mode}): validasi UTC (#13), Rp integer (#14), dan secret scan (#39b) lulus ({len(entries)} baris).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
