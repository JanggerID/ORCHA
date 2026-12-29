#!/usr/bin/env python3
"""Helper bersama untuk seluruh validator ORCHA v1.0.0."""
from __future__ import annotations

import json
import pathlib
import re
import subprocess

SKIP_DIRS = {
    ".git", "node_modules", "dist", "build", ".venv", "__pycache__",
    ".orcha-ci", ".next", "coverage", "target", "vendor",
}
PROD_CODE_ROOTS = ("src/", "app/", "backend/", "frontend/", "server/", "packages/", "lib/", "cmd/")
CODE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".go", ".rs", ".java", ".sql"}
UI_EXTS = {".tsx", ".jsx", ".html", ".htm", ".vue", ".svelte"}

AUD_HEADER_RE = re.compile(
    r"^VERDICT:\s*(?P<verdict>LOLOS|PERLU REVISI)\s*\|\s*GATE:\s*(?P<gate>G1|G1B|G2)\s*\|\s*"
    r"TARGET:\s*(?P<target>\S+)\s*\|\s*SHA:\s*(?P<sha>[0-9a-fA-F]{40})\s*\|\s*"
    r"auditor_model:\s*(?P<model>.+?)(?:\s*\|\s*builder_model:\s*(?P<builder>[^|]+))?$"
)
AUD_NAME_RE = re.compile(r"^AUD-(G1|G1B|G2)-(\d{3,})\.md$")
INV_NAME_RE = re.compile(r"^INV-(\d{3,})\.md$")
CR_RE = re.compile(r"\bCR-\d{3,}\b")
DEC_RE = re.compile(r"\bDEC-\d{3,}\b")
INV_RE = re.compile(r"\bINV-\d{3,}\b")
TASK_RE = re.compile(r"\bT-\d{3,}\b")
TARGET_ID_RE = re.compile(
    r"\b(?:AUD-(?:G1|G1B|G2)-\d{3,}|INV-\d{3,}|FEAT-\d{2,}|SCR-\d{2,}|API-\d{2,}|DB-\d{2,}|CR-\d{3,}|DEC-\d{3,}|T-\d{3,})\b"
)
DOC_ID_RE = re.compile(
    r"\b(?:FR|BR|ERR|AC|T)-\d{3,}\b|\b(?:SEC|DB|API|SCR|ENUM|PERM|STATE|OPEN)-\d{2,}\b"
)
LIVE_COMMON = {".ai/STATE.json", ".ai/LEDGER.md"}


def run_git(root: pathlib.Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout


def detect_mode(root: pathlib.Path, requested: str) -> str:
    if requested != "auto":
        return requested
    if (root / ".ai" / "STATE.json").exists():
        return "project"
    if (root / "ARCHITECTURE_MAP.md").exists() and (root / "core" / "GUARDRAILS-39.md").exists():
        return "brain"
    return "project"


def load_json_file(path_str: str, fallback: object) -> object:
    if not path_str:
        return fallback
    fp = pathlib.Path(path_str)
    if not fp.exists():
        return fallback
    raw = fp.read_text(encoding="utf-8", errors="replace").strip()
    return json.loads(raw) if raw else fallback


def ref_file_exists(root: pathlib.Path, ref: str, rel_path: str) -> bool:
    rc, _ = run_git(root, "cat-file", "-e", f"{ref}:{rel_path}")
    return rc == 0


def parse_kv_header(text: str) -> dict[str, str]:
    meta: dict[str, str] = {}
    for line in text.splitlines()[:25]:
        if "|" in line:
            for part in line.split("|"):
                clean_part = part.strip().lstrip("-* ").strip()
                pm = re.match(r"^\*{0,2}([A-Za-z_]+)\*{0,2}:\s*(.+?)\s*$", clean_part)
                if pm:
                    meta[pm.group(1)] = pm.group(2).strip().strip("`")
        else:
            clean = line.strip().lstrip("-* ").strip()
            m = re.match(r"^\*{0,2}([A-Za-z_]+)\*{0,2}:\s*(.+)$", clean)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip("`")
    return meta


def parse_csv_set(raw: str) -> set[str]:
    return {item.strip() for item in (raw or "").split(",") if item.strip()}


def is_test_or_exempt_path(rel: str) -> bool:
    low = rel.lower()
    return (
        low.startswith(("generated/", "tests/", "db/migrations/", "design/drafts/", "design/stitch/", "docs/"))
        or "/tests/" in low
        or "/generated/" in low
        or "/__tests__/" in low
        or ".spec." in low
        or ".test." in low
    )


def verify_label_actor(
    label_name: str,
    labels_data: list,
    timeline_data: list,
    allowed_approvers: set[str],
) -> tuple[bool, str]:
    has_label = any(
        (isinstance(item, dict) and item.get("name") == label_name) or item == label_name
        for item in (labels_data or [])
    )
    if not has_label:
        return False, f"Label '{label_name}' belum terpasang pada PR"
    if not allowed_approvers:
        return False, "Daftar --allowed-approvers kosong (fail-closed)"
    events = [
        ev for ev in (timeline_data or [])
        if isinstance(ev, dict)
        and ev.get("event") == "labeled"
        and ((ev.get("label") or {}).get("name") == label_name)
    ]
    if not events:
        return False, f"Event timeline pemasangan label '{label_name}' tidak ditemukan (fail-closed)"
    latest = sorted(events, key=lambda e: str(e.get("created_at", "")))[-1]
    actor = str((latest.get("actor") or {}).get("login", ""))
    if actor not in allowed_approvers:
        return False, f"Label '{label_name}' dipasang oleh '{actor}' (bukan allowed_approvers)"
    return True, actor
