#!/usr/bin/env python3
"""Validator ORCHA v1.0.0: #01 (ukuran), #18 (sintaks), & orkestrasi scope_guards."""
from __future__ import annotations

import argparse
import ast
import json
import pathlib
import re
import sys

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import orcha_common as oc  # noqa: E402
import scope_guards as sg  # noqa: E402


def read_stack_limits(root: pathlib.Path) -> tuple[int, int]:
    max_lines, max_kb = 300, 30
    fp = root / ".ai" / "STACK_CONTRACT.md"
    if fp.exists():
        txt = fp.read_text(encoding="utf-8", errors="replace")
        ml = re.search(r"`?<=\s*(\d+)`?\s*baris\s*fisik", txt)
        mk = re.search(r"`?<=\s*(\d+)`?\s*KB`?", txt)
        if ml:
            max_lines = int(ml.group(1))
        if mk:
            max_kb = int(mk.group(1))
    return max_lines, max_kb


def strip_jsonc(text: str) -> str:
    out: list[str] = []
    i, n, in_str = 0, len(text), False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if ch == '"':
                in_str = False
            i += 1
        elif ch == '"':
            in_str = True; out.append(ch); i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                if text[i] == "\n":
                    out.append("\n")
                i += 1
            i += 2
        else:
            out.append(ch); i += 1
    cleaned = "".join(out)
    res: list[str] = []
    i, n, in_str = 0, len(cleaned), False
    while i < n:
        ch = cleaned[i]
        if in_str:
            res.append(ch)
            if ch == "\\" and i + 1 < n:
                res.append(cleaned[i + 1]); i += 2; continue
            if ch == '"':
                in_str = False
            i += 1
        elif ch == '"':
            in_str = True; res.append(ch); i += 1
        elif ch == "," and re.match(r"^\s*[}\]]", cleaned[i + 1 :]):
            i += 1
        else:
            res.append(ch); i += 1
    return "".join(res)


def check_syntax_and_size(root: pathlib.Path, mode: str, errors: list[str]) -> None:
    max_lines, max_kb = read_stack_limits(root)
    fixed = [("core/UNIVERSAL.md", 60), ("ARCHITECTURE_MAP.md", 180), ("core/GUARDRAILS-39.md", 180),
             (".ai/STATE.json", 40), ("templates/ai/STATE.json", 40)]
    for rel, limit in fixed:
        fp = root / rel
        if fp.exists():
            cnt = len(fp.read_text(encoding="utf-8", errors="replace").splitlines())
            if cnt > limit:
                errors.append(f"[#01] {rel} memiliki {cnt} baris (batas <= {limit})")
    for fp in sorted(root.rglob("*")):
        if not fp.is_file() or any(p in oc.SKIP_DIRS for p in fp.relative_to(root).parts):
            continue
        rel = fp.relative_to(root).as_posix()
        txt = fp.read_text(encoding="utf-8", errors="replace")
        lines = txt.splitlines()
        if rel.startswith("roles/") and fp.suffix == ".md" and len(lines) > 180:
            errors.append(f"[#01] {rel} memiliki {len(lines)} baris (batas <= 180)")
        if fp.suffix == ".md":
            fence: tuple[str, int] | None = None
            for line in lines:
                m = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
                if not m:
                    continue
                mk, rest = m.group(1), m.group(2).strip()
                if fence is None:
                    fence = (mk[0], len(mk))
                elif mk[0] == fence[0] and len(mk) >= fence[1] and not rest:
                    fence = None
            if fence is not None:
                errors.append(f"[#18] Fence Markdown tidak tertutup pada {rel}")
        elif fp.suffix == ".json":
            is_jsonc = fp.name.startswith("tsconfig") or fp.name == "jsconfig.json" or rel.startswith(".vscode/")
            try:
                json.loads(strip_jsonc(txt) if is_jsonc else txt)
            except json.JSONDecodeError as exc:
                errors.append(f"[#18] JSON tidak valid pada {rel}: {exc}")
        elif fp.suffix in {".yml", ".yaml"}:
            if yaml is None:
                if mode == "project":
                    errors.append(f"[#18] PyYAML tidak tersedia untuk {rel} (fail-closed)")
            else:
                try:
                    yaml.safe_load(txt)
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"[#18] YAML tidak valid pada {rel}: {exc}")
        elif fp.suffix in oc.CODE_EXTS:
            if fp.suffix == ".py":
                try:
                    ast.parse(txt, filename=rel)
                except SyntaxError as exc:
                    errors.append(f"[#18] Sintaks Python gagal pada {rel}:{exc.lineno}: {exc.msg}")
            if not oc.is_test_or_exempt_path(rel):
                size_kb = fp.stat().st_size / 1024.0
                if len(lines) > max_lines or size_kb > max_kb:
                    errors.append(f"[#01] {rel}: {len(lines)} baris / {size_kb:.1f} KB (batas <= {max_lines} baris & {max_kb} KB)")


def main() -> int:
    ap = argparse.ArgumentParser()
    for arg, dflt in [("--root", "."), ("--base-ref", "origin/main"), ("--head-ref", "HEAD"),
                      ("--pr-number", ""), ("--pr-title", ""), ("--pr-body", ""), ("--branch", ""),
                      ("--labels-json", ""), ("--timeline-json", ""), ("--allowed-approvers", "")]:
        ap.add_argument(arg, default=dflt)
    ap.add_argument("--mode", choices=["auto", "brain", "project"], default="auto")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    mode = oc.detect_mode(root, args.mode)
    errors: list[str] = []
    warnings: list[str] = []
    check_syntax_and_size(root, mode, errors)
    if mode == "project":
        rc, ch_raw = oc.run_git(root, "diff", "--name-only", f"{args.base_ref}...{args.head_ref}")
        if rc != 0:
            errors.append(f"[#04] git diff gagal (rc={rc}) (fail-closed)")
        else:
            changed = [c.strip() for c in ch_raw.splitlines() if c.strip()]
            tids = sorted({i for i in oc.TARGET_ID_RE.findall(f"{args.pr_title} {args.branch}") if i.startswith("T-")})
            if len(tids) > 1:
                errors.append(f"[#04] PR hanya boleh memuat 1 target T-xxx: {tids}")
            sg.check_role_allowlist(args.branch, changed, tids, root, errors)
            sg.check_protect_locks(root, args.base_ref, args.pr_title, args.branch, changed, errors)
            sg.check_diff_and_inv(
                root, args.base_ref, args.head_ref, args.branch, args.pr_title, args.pr_body,
                oc.load_json_file(args.labels_json, []), oc.load_json_file(args.timeline_json, []),
                oc.parse_csv_set(args.allowed_approvers), changed, tids, errors, warnings,
            )
    for wm in warnings:
        print(f"[WARN] {wm}")
    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        return 1
    print(f"[PASS] check_syntax_scope ({mode}): ukuran, sintaks, allowlist, kunci, dan aturan 2A lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
