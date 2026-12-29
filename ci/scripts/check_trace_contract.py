#!/usr/bin/env python3
"""Validator ORCHA v1.0.0: #06, #08, #11 (x-enum-id & breaking), #15, #16 (1B Fonts/SVG)."""
from __future__ import annotations

import argparse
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

HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
ALLOWED_FONT_HOSTS = ("https://fonts.googleapis.com/", "https://fonts.gstatic.com/")
LEGACY_TERMS = ("AI-Orchestra", "ORCHESTRA_TOKEN", "attempts.json", "ci-record-attempt", "SETUJU PR #", ".ai-orchestra-ci")
DUMMY_RE = re.compile(r"(?i)\b(?:lorem\s+ipsum|john\s+doe|jane\s+doe|08123456789|foo@bar\.com|example\.com)\b")
PLAY_CDN_RE = re.compile(r"(?i)cdn\.tailwindcss\.com|<script[^>]+src=['\"]https?://")
EXT_LINK_RE = re.compile(r"(?i)<link[^>]+href=['\"](https?://[^'\"]+)['\"][^>]*>")
SVG_BAD_RE = re.compile(r"(?i)<script\b|<foreignObject\b|\bon[a-z]+\s*=|javascript:|(?:xlink:)?href=['\"]https?://")
OPEN_ROW_RE = re.compile(r"\|\s*`?(OPEN-\d{2,})`?\s*\|.*\|\s*`?(TERBUKA|OPEN)`?\s*\|", re.I)


def validate_trace(fp: pathlib.Path, errors: list[str], check_files_root: pathlib.Path | None = None) -> dict:
    data = json.loads(fp.read_text(encoding="utf-8"))
    nodes, edges = data.get("nodes"), data.get("edges")
    if not isinstance(nodes, dict) or not isinstance(edges, list):
        errors.append(f"[#06] {fp.name} wajib memuat objek 'nodes' dan daftar 'edges'")
        return {"nodes": {}, "edges": []}
    seen: set[tuple[str, str, str]] = set()
    connected: set[str] = set()
    for idx, edge in enumerate(edges):
        src, dst, rel = (edge.get("from"), edge.get("to"), edge.get("rel")) if isinstance(edge, dict) else (None, None, None)
        if src not in nodes or dst not in nodes or not rel:
            errors.append(f"[#06] Edge yatim/tidak lengkap di {fp.name}[{idx}]: {edge}")
            continue
        sig = (src, dst, rel)
        if sig in seen:
            errors.append(f"[#06] Edge duplikat di {fp.name}[{idx}]: {sig}")
            continue
        seen.add(sig); connected.add(src); connected.add(dst)
    for nid, meta in nodes.items():
        if nid not in connected:
            errors.append(f"[#06] Node yatim (0 relasi) di {fp.name}: '{nid}'")
        if check_files_root is not None and isinstance(meta, dict) and str(meta.get("status", "")).upper() != "PENDING":
            frel = str(meta.get("file", "")).strip()
            if not frel or not (check_files_root / frel).exists():
                errors.append(f"[#08] File sumber '{frel}' untuk node '{nid}' tidak ditemukan")
    return data


def validate_enums(fp: pathlib.Path, errors: list[str]) -> dict[str, set[str]]:
    data = json.loads(fp.read_text(encoding="utf-8"))
    out: dict[str, set[str]] = {}
    if not isinstance(data, dict) or not data:
        errors.append(f"[#11] {fp.name} wajib berupa objek JSON berisi >= 1 ENUM-xx")
        return out
    for ek, spec in data.items():
        if not isinstance(spec, dict):
            errors.append(f"[#11] Format entri ENUM tidak valid: {ek}"); continue
        vals = spec.get("values")
        if not re.match(r"^ENUM-\d{2,}$", ek) or not spec.get("name") or not isinstance(vals, list) or not vals:
            errors.append(f"[#11] Format entri ENUM tidak valid: {ek}"); continue
        codes: set[str] = set()
        for v in vals:
            c, lbl = v.get("code"), v.get("label_id")
            if not c or not lbl or c in codes:
                errors.append(f"[#11] Nilai/label ganda atau kosong pada {ek}: {v}")
            else:
                codes.add(str(c))
        out[ek] = codes
    return out


def parse_yaml_dict(text: str, label: str, errors: list[str]) -> dict | None:
    if yaml is None:
        errors.append(f"[#11] PyYAML tidak tersedia untuk memvalidasi {label} (fail-closed)")
        return None
    try:
        doc = yaml.safe_load(text) or {}
    except Exception as exc:  # noqa: BLE001
        errors.append(f"[#11] Parse YAML gagal pada {label}: {exc}")
        return None
    if not isinstance(doc, dict):
        errors.append(f"[#11] {label} wajib berupa mapping YAML")
        return None
    return doc


def validate_openapi_and_breaking(
    root: pathlib.Path, base_ref: str, has_cr: bool, cur_enums: dict[str, set[str]], errors: list[str]
) -> None:
    oa_fp = root / "docs" / "openapi.yaml"
    if not oa_fp.exists():
        return
    cur_doc = parse_yaml_dict(oa_fp.read_text(encoding="utf-8"), "docs/openapi.yaml", errors)
    if not cur_doc:
        return
    if "openapi" not in cur_doc or "paths" not in cur_doc:
        errors.append("[#11] docs/openapi.yaml wajib memuat kunci 'openapi' dan 'paths'")

    def walk_enums(node: object, path: str) -> None:
        if isinstance(node, dict):
            ev, xid = node.get("enum"), node.get("x-enum-id")
            if isinstance(ev, list) and ev and all(isinstance(x, str) for x in ev):
                vals = set(ev)
                if not xid:
                    errors.append(f"[#11] Properti enum di '{path}' wajib menyertakan 'x-enum-id'")
                elif xid not in cur_enums:
                    errors.append(f"[#11] 'x-enum-id: {xid}' di '{path}' tidak ditemukan pada .ai/enums.json")
                elif not vals.issubset(cur_enums[xid]):
                    errors.append(f"[#11] Nilai enum di '{path}' ({sorted(vals)}) melampaui {xid} ({sorted(cur_enums[xid])})")
            for k, v in node.items():
                walk_enums(v, f"{path}.{k}" if path else str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk_enums(v, f"{path}[{i}]")

    walk_enums(cur_doc, "")
    rc, old_raw = oc.run_git(root, "show", f"{base_ref}:docs/openapi.yaml")
    if rc != 0 or not old_raw.strip() or has_cr:
        return
    old_doc = parse_yaml_dict(old_raw, f"{base_ref}:docs/openapi.yaml", errors)
    if not old_doc:
        return
    ops = lambda d: {(p, m.lower()) for p, ms in (d.get("paths") or {}).items() if isinstance(ms, dict) for m in ms if m.lower() in HTTP_METHODS}
    rm_ops = sorted(ops(old_doc) - ops(cur_doc))
    if rm_ops:
        errors.append(f"[#11] Endpoint OpenAPI dihapus ({rm_ops}); perubahan BREAKING wajib CR-xxx di {base_ref}")
    old_s = ((old_doc.get("components") or {}).get("schemas")) or {}
    cur_s = ((cur_doc.get("components") or {}).get("schemas")) or {}
    for sname, ospec in old_s.items():
        if sname not in cur_s:
            errors.append(f"[#11] Skema OpenAPI '{sname}' dihapus; wajib CR-xxx di {base_ref}"); continue
        cspec = cur_s[sname] or {}
        oprops, cprops = (ospec or {}).get("properties") or {}, cspec.get("properties") or {}
        for pname, pdef in oprops.items():
            if pname not in cprops:
                errors.append(f"[#11] Properti '{sname}.{pname}' dihapus; wajib CR-xxx di {base_ref}")
            elif (pdef or {}).get("type") != (cprops[pname] or {}).get("type"):
                errors.append(f"[#11] Tipe properti '{sname}.{pname}' berubah ({(pdef or {}).get('type')} -> {(cprops[pname] or {}).get('type')}); wajib CR-xxx")
        new_req = sorted(set(cspec.get("required") or []) - set((ospec or {}).get("required") or []))
        if new_req:
            errors.append(f"[#11] Field required baru di '{sname}' ({new_req}) bersifat BREAKING; wajib CR-xxx di {base_ref}")


def check_ui_and_dummy(root: pathlib.Path, errors: list[str]) -> None:
    stitch_dir = root / "design" / "stitch"
    if stitch_dir.exists():
        for entry in sorted(stitch_dir.iterdir()):
            if not entry.is_dir() or not entry.name.startswith("SCR-"):
                continue
            missing = []
            if not any(entry.glob("*.html")): missing.append("code.html")
            if not any(entry.glob("*.png")): missing.append(".png")
            if not (entry / "DESIGN.md").exists(): missing.append("DESIGN.md")
            if missing:
                errors.append(f"[#16] design/stitch/{entry.name} belum lengkap triad; kurang: {', '.join(missing)}")
    for fp in sorted(root.rglob("*")):
        if not fp.is_file() or any(p in oc.SKIP_DIRS for p in fp.relative_to(root).parts):
            continue
        rel = fp.relative_to(root).as_posix()
        if not rel.startswith(oc.PROD_CODE_ROOTS) or oc.is_test_or_exempt_path(rel):
            continue
        txt = fp.read_text(encoding="utf-8", errors="replace")
        if DUMMY_RE.search(txt):
            errors.append(f"[#15] Indikasi data dummy tertinggal di kode produksi '{rel}'")
        if fp.suffix in oc.UI_EXTS:
            if PLAY_CDN_RE.search(txt):
                errors.append(f"[#16/#39b] Skrip CDN/Play CDN dilarang di kode produksi '{rel}'")
            for href in EXT_LINK_RE.findall(txt):
                if not href.startswith(ALLOWED_FONT_HOSTS):
                    errors.append(f"[#16] Link CDN eksternal di luar allowlist 1B pada '{rel}': {href}")
        if fp.suffix == ".svg" or "<svg" in txt.lower():
            for blk in re.findall(r"(?is)<svg\b.*?</svg>", txt):
                if SVG_BAD_RE.search(blk):
                    errors.append(f"[#39b] Elemen/atribut tidak aman di dalam <svg> pada '{rel}'")


def check_brain(root: pathlib.Path, errors: list[str]) -> None:
    guard = root / "core" / "GUARDRAILS-39.md"
    if guard.exists():
        ids = re.findall(r"\|\s*`?#(\d{2}[ab]?)`?\s*\|", guard.read_text(encoding="utf-8"))
        id_set = {f"#{i}" for i in ids}
        if len(ids) != 40 or "#39a" not in id_set or "#39b" not in id_set:
            errors.append(f"[#11] GUARDRAILS-39.md wajib memuat 40 baris (#01..#39a,#39b); ditemukan {len(ids)}")
    for no_tok in ("templates/AGENTS.md", "PANDUAN_AI_WEB.md"):
        tfp = root / no_tok
        if tfp.exists() and "ORCHA-V1-UNI-01" in tfp.read_text(encoding="utf-8"):
            errors.append(f"[#07] {no_tok} tidak boleh memuat token literal ORCHA-V1-UNI-01")
    tr_tpl = root / "templates" / "ai" / "TRACE.json"
    if tr_tpl.exists():
        validate_trace(tr_tpl, errors, check_files_root=None)
    en_tpl = root / "templates" / "ai" / "enums.json"
    if en_tpl.exists():
        validate_enums(en_tpl, errors)
    roles_dir = root / "roles"
    if roles_dir.exists():
        for rfp in sorted(roles_dir.glob("ROLE-*.md")):
            rtxt = rfp.read_text(encoding="utf-8", errors="replace")
            for tref in sorted(set(re.findall(r"templates/[A-Za-z0-9_./-]+", rtxt))):
                tclean = tref.rstrip("`.,:;)")
                if not (root / tclean).exists():
                    errors.append(f"[#08] Referensi template '{tclean}' di {rfp.name} tidak ditemukan")
    root_docs = {"README.md", "ARCHITECTURE_MAP.md", "PANDUAN_FOUNDER.md", "PANDUAN_AI_WEB.md"}
    for fp in sorted(root.rglob("*")):
        if not fp.is_file() or any(p in oc.SKIP_DIRS for p in fp.relative_to(root).parts):
            continue
        rel = fp.relative_to(root).as_posix()
        if rel in root_docs or rel.startswith(("core/", "roles/", "templates/", ".github/workflows/")):
            txt = fp.read_text(encoding="utf-8", errors="replace")
            for term in LEGACY_TERMS:
                if term in txt:
                    errors.append(f"[RESIDU] Istilah lama '{term}' masih ditemukan di '{rel}'")


def main() -> int:
    ap = argparse.ArgumentParser()
    for arg, dflt in [("--root", "."), ("--base-ref", "origin/main"), ("--head-ref", "HEAD"),
                      ("--pr-title", ""), ("--pr-body", ""), ("--branch", "")]:
        ap.add_argument(arg, default=dflt)
    ap.add_argument("--mode", choices=["auto", "brain", "project"], default="auto")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    mode = oc.detect_mode(root, args.mode)
    errors: list[str] = []
    if mode == "brain":
        check_brain(root, errors)
    else:
        crs = sorted(set(oc.CR_RE.findall(args.pr_title)))
        has_cr = any(oc.ref_file_exists(root, args.base_ref, f".ai/changes/{c}.md") for c in crs)
        trace_fp = root / ".ai" / "TRACE.json"
        if trace_fp.exists():
            trace = validate_trace(trace_fp, errors, check_files_root=root)
            nodes = set(trace.get("nodes", {}).keys())
            scan_docs: list[pathlib.Path] = []
            for pat in ("docs/prd/*.md", "docs/specs/*.md", "docs/tasks/*.md", "docs/stitch/*.md"):
                scan_docs.extend(sorted(root.glob(pat)))
            for dp in scan_docs:
                txt = dp.read_text(encoding="utf-8", errors="replace")
                rel = dp.relative_to(root).as_posix()
                for fid in sorted(set(oc.DOC_ID_RE.findall(txt))):
                    if fid not in nodes:
                        errors.append(f"[#06] ID '{fid}' di {rel} belum terdaftar di .ai/TRACE.json")
                if rel.startswith("docs/prd/PRD-") and "SIAP AUDIT G1" in txt:
                    for m in OPEN_ROW_RE.finditer(txt):
                        errors.append(f"[#12] {m.group(1)} masih TERBUKA di {rel} saat SIAP AUDIT G1")
        enums_fp = root / ".ai" / "enums.json"
        cur_enums: dict[str, set[str]] = {}
        if enums_fp.exists():
            cur_enums = validate_enums(enums_fp, errors)
            rc, old_raw = oc.run_git(root, "show", f"{args.base_ref}:.ai/enums.json")
            if rc == 0 and old_raw.strip() and not has_cr:
                for ek, ospec in json.loads(old_raw).items():
                    old_codes = {str(v["code"]) for v in ospec.get("values", []) if "code" in v}
                    rm = sorted(old_codes - cur_enums.get(ek, set()))
                    if rm:
                        errors.append(f"[#11] Kode ENUM {ek} dihapus ({rm}); wajib CR-xxx di {args.base_ref}")
        validate_openapi_and_breaking(root, args.base_ref, has_cr, cur_enums, errors)
        check_ui_and_dummy(root, errors)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1
    print(f"[PASS] check_trace_contract ({mode}): TRACE, OpenAPI/x-enum-id, dummy, triad Stitch, & CDN 1B lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
