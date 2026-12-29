#!/usr/bin/env python3
"""Validator ORCHA v1.0.0: #21, #25, #32 (AUD origin/main + PR Review Approve), #33."""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import orcha_common as oc  # noqa: E402

EXEMPT_AUD_PREFIXES = ("role-00/", "role-02/", "role-06/")
CONCRETE_EVIDENCE_RE = re.compile(
    r"(?:run:\s*\d+\s*@\s*[0-9a-fA-F]{7,40}|"
    r"[A-Za-z0-9_./-]+\.[A-Za-z0-9]+:\d+|"
    r"\b(?:FR|BR|ERR|AC|T|CR|DEC|INV)-\d{3,}\b|"
    r"\b(?:SEC|DB|API|SCR|ENUM|PERM|STATE|OPEN)-\d{2,}\b)"
)
CI_RUN_RE = re.compile(r"ci_run:\s*(?:run:\s*)?(\d+)\s*@\s*([0-9a-fA-F]{40})")


def count_concrete_cek_kilat(lines: list[str]) -> int:
    passed: set[int] = set()
    for line in lines:
        st = line.strip()
        if not st.startswith("|"):
            continue
        cols = [c.strip() for c in st.strip("|").split("|")]
        if len(cols) < 3:
            continue
        m = re.match(r"^([1-5])\.\s+", cols[0])
        if not m:
            continue
        status = cols[1].strip("`*_ ").upper()
        ev = cols[2].strip("` ").strip()
        if status == "LULUS" and not (ev.startswith("<") and ev.endswith(">")) and CONCRETE_EVIDENCE_RE.search(ev):
            passed.add(int(m.group(1)))
    return len(passed)


def expected_gate_and_target(branch: str, pr_title: str) -> tuple[str | None, str | None]:
    low = branch.lower()
    m_task = oc.TASK_RE.search(f"{branch} {pr_title}")
    if low.startswith("role-01/"):
        m_feat = re.search(r"\b(FEAT-\d{2,}|PRD-[A-Z0-9_-]+)\b", f"{branch} {pr_title}")
        return "G1", (m_feat.group(1) if m_feat else None)
    if low.startswith("role-03/") and not m_task:
        return "G1B", None
    if low.startswith(("role-03/", "role-04/", "role-05/")) and m_task:
        return "G2", m_task.group(0)
    return None, None


def check_audit_from_main(
    root: pathlib.Path, audit_ref: str, branch: str, pr_title: str, sha: str, errors: list[str]
) -> None:
    rc, listing = oc.run_git(root, "ls-tree", "--name-only", audit_ref, ".ai/audits/")
    if rc != 0:
        errors.append(f"[#32] Direktori .ai/audits/ belum tersedia di {audit_ref}; merge PR role-02/ lebih dulu")
        return
    exp_gate, exp_target = expected_gate_and_target(branch, pr_title)
    candidates: list[tuple[int, str, str, re.Match[str]]] = []
    for rel in (line.strip() for line in listing.splitlines() if line.strip()):
        name = pathlib.Path(rel).name
        mn = oc.AUD_NAME_RE.match(name)
        if not mn:
            continue
        rc_s, txt = oc.run_git(root, "show", f"{audit_ref}:{rel}")
        if rc_s != 0 or not txt.splitlines():
            continue
        mh = oc.AUD_HEADER_RE.match(txt.splitlines()[0].strip())
        if not mh or mh.group("sha").lower() != sha.lower():
            continue
        if exp_gate and mh.group("gate") != exp_gate:
            continue
        if exp_target and exp_target not in mh.group("target"):
            continue
        candidates.append((int(mn.group(2)), name, txt, mh))
    if not candidates:
        errors.append(f"[#32] Belum ditemukan AUD-*.md di {audit_ref} untuk SHA {sha} (gate={exp_gate}, target={exp_target})")
        return
    _, name, txt, mh = sorted(candidates, key=lambda c: c[0])[-1]
    if mh.group("verdict") != "LOLOS":
        errors.append(f"[#32] Laporan {name} ({audit_ref}) berstatus {mh.group('verdict')}")
        return
    lines = txt.splitlines()
    meta = oc.parse_kv_header(txt)
    aud_m = (mh.group("model") or "").strip().lower()
    bld_m = (meta.get("builder_model") or "").strip().lower()
    if aud_m and bld_m and aud_m == bld_m and not meta.get("same_model_reason"):
        errors.append(f"[#32] auditor_model == builder_model di {name} tanpa field 'same_model_reason'")
    cek_ok = count_concrete_cek_kilat(lines)
    if cek_ok < 5:
        errors.append(f"[#33] Laporan {name} hanya memiliki {cek_ok}/5 Cek Kilat LULUS berbukti konkret")
        return
    m_run = CI_RUN_RE.search("\n".join(lines[:6]))
    if not m_run or m_run.group(2).lower() != sha.lower():
        errors.append(f"[#25/#32] Laporan {name} wajib mencantumkan ci_run: <ID> @ {sha}")


def check_runs(runs_data: object, excluded_exact: set[str], errors: list[str]) -> None:
    runs = runs_data.get("check_runs", []) if isinstance(runs_data, dict) else runs_data
    if not isinstance(runs, list):
        errors.append("[#21] Format check-runs wajib list"); return
    latest: dict[str, dict] = {}
    for run in runs:
        if not isinstance(run, dict):
            continue
        rname = str(run.get("name", "")).strip()
        if rname in excluded_exact or rname.lower() in excluded_exact:
            continue
        prev = latest.get(rname)
        if prev is None or int(run.get("id", 0)) >= int(prev.get("id", 0)):
            latest[rname] = run
    if not latest:
        errors.append("[#21] Belum ada check-run non-approval pada HEAD SHA"); return
    for rname, run in sorted(latest.items()):
        if run.get("status") != "completed" or run.get("conclusion") not in {"success", "neutral"}:
            errors.append(f"[#21] Check-run '{rname}' belum hijau (status={run.get('status')}, conclusion={run.get('conclusion')})")


def check_review_approval(reviews_data: object, sha: str, allowed_approvers: set[str], errors: list[str]) -> None:
    if not allowed_approvers:
        errors.append("[#32] Daftar --allowed-approvers wajib diisi (fail-closed)"); return
    if not isinstance(reviews_data, list):
        errors.append("[#32] Format reviews wajib list"); return
    latest_by_user: dict[str, dict] = {}
    ordered = sorted((r for r in reviews_data if isinstance(r, dict)), key=lambda r: (str(r.get("submitted_at", "")), int(r.get("id", 0))))
    for rv in ordered:
        if not isinstance(rv, dict):
            continue
        user = str((rv.get("user") or {}).get("login", ""))
        state = str(rv.get("state", "")).upper()
        if user in allowed_approvers and state in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
            latest_by_user[user] = rv
    for rv in latest_by_user.values():
        if str(rv.get("state", "")).upper() == "APPROVED" and str(rv.get("commit_id", "")).lower() == sha.lower():
            return
    errors.append(f"[#32] Belum ada PR Review APPROVED aktif dari allowed_approvers pada commit {sha[:12]}")


def main() -> int:
    ap = argparse.ArgumentParser()
    for arg, dflt in [("--root", "."), ("--audit-ref", "origin/main"), ("--sha", ""), ("--pr-number", ""),
                      ("--branch", ""), ("--pr-title", ""), ("--check-runs-json", ""), ("--reviews-json", ""),
                      ("--labels-json", ""), ("--timeline-json", ""), ("--allowed-approvers", ""),
                      ("--excluded-checks", "approval-gate,approval-gate / approval-gate,orcha/approval-gate")]:
        ap.add_argument(arg, default=dflt)
    ap.add_argument("--mode", choices=["auto", "brain", "project"], default="auto")
    ap.add_argument("--require-review", action="store_true")
    args = ap.parse_args()
    root = pathlib.Path(args.root).resolve()
    mode = oc.detect_mode(root, args.mode)
    errors: list[str] = []
    if mode == "brain":
        print("[PASS] check_approval_gate (brain): mode repo otak lulus.")
        return 0
    low_br = args.branch.lower()
    allowed = oc.parse_csv_set(args.allowed_approvers)
    if args.sha:
        if low_br.startswith("role-06/"):
            ok, info = oc.verify_label_actor(
                "diagnosis-approved", oc.load_json_file(args.labels_json, []),
                oc.load_json_file(args.timeline_json, []), allowed,
            )
            if not ok:
                errors.append(f"[2A/#32] PR role-06/ wajib label diagnosis-approved sah dari Founder: {info}")
        elif low_br.startswith(EXEMPT_AUD_PREFIXES):
            print(f"[INFO] Branch {args.branch} dikecualikan dari AUD rekursif; wajib CI hijau + Review Approve.")
        else:
            check_audit_from_main(root, args.audit_ref, args.branch, args.pr_title, args.sha, errors)
    if args.check_runs_json:
        excl = {x.strip().lower() for x in oc.parse_csv_set(args.excluded_checks)} | oc.parse_csv_set(args.excluded_checks)
        check_runs(oc.load_json_file(args.check_runs_json, []), excl, errors)
    if args.require_review:
        check_review_approval(oc.load_json_file(args.reviews_json, []), args.sha, allowed, errors)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1
    print(f"[PASS] check_approval_gate ({mode}): AUD origin/main, CI hijau, & Review Approve lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
