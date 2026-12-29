#!/usr/bin/env python3
"""Unit test ORCHA v1.0.0: check_trace_contract (TRACE, x-enum-id, breaking, CDN 1B, SVG, brain)."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT_REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = ROOT_REPO / "ci" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_trace_contract as ctc  # noqa: E402


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / "check_trace_contract.py"), *args], capture_output=True, text=True, check=False)


def git(cwd: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


class TestTraceContract(unittest.TestCase):
    def test_ui_cdn_1b_allowlist_svg_and_dummy(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / "design/drafts/SCR-01").mkdir(parents=True)
            (r / "design/drafts/SCR-01/sketch.png").write_bytes(b"\x89PNG\r\n\x1a\n")  # drafts exempt from triad!
            (r / "design/stitch/SCR-02").mkdir(parents=True)
            (r / "design/stitch/SCR-02/code.html").write_text("<div/>")  # missing .png + DESIGN.md
            (r / "src/pages").mkdir(parents=True)
            (r / "src/pages/ok.html").write_text(
                '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans" rel="stylesheet">'
                '<svg viewBox="0 0 24 24"><path d="M0 0"/></svg>'
            )
            (r / "src/pages/bad.html").write_text(
                '<script src="https://cdn.tailwindcss.com"></script>'
                '<link href="https://cdn.evil.example/a.css" rel="stylesheet">'
                '<svg><script>alert(1)</script></svg>'
                '<p>lorem ipsum</p>'
            )
            errs: list[str] = []
            ctc.check_ui_and_dummy(r, errs)
            joined = "\n".join(errs)
            self.assertIn("SCR-02", joined)
            self.assertNotIn("SCR-01", joined)
            self.assertNotIn("src/pages/ok.html", joined)
            self.assertIn("Play CDN", joined)
            self.assertIn("cdn.evil.example", joined)
            self.assertIn("<svg>", joined)
            self.assertIn("dummy", joined)

    def test_openapi_x_enum_id_and_breaking_type_and_required(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / ".ai/changes").mkdir(parents=True)
            (r / "docs").mkdir(parents=True)
            (r / ".ai/enums.json").write_text(json.dumps({
                "ENUM-01": {"name": "status", "values": [{"code": "DRAFT", "label_id": "Draf"}]},
            }))
            (r / "docs/openapi.yaml").write_text("openapi: 3.1.0\npaths: {}\n")
            git(r, "init", "-q", "-b", "main")
            git(r, "config", "user.email", "t@orcha.local")
            git(r, "config", "user.name", "ORCHA Test")
            git(r, "add", "."); git(r, "commit", "-q", "-m", "init")

            old_doc = {
                "openapi": "3.1.0",
                "paths": {"/v1/orders": {"post": {}}},
                "components": {"schemas": {"Order": {"type": "object", "required": ["id"], "properties": {"id": {"type": "string"}, "total_rp": {"type": "integer"}}}}},
            }
            new_doc = {
                "openapi": "3.1.0",
                "paths": {"/v1/orders": {"post": {}}},
                "components": {"schemas": {"Order": {"type": "object", "required": ["id", "note"], "properties": {"id": {"type": "string"}, "total_rp": {"type": "string"}, "status": {"type": "string", "enum": ["DRAFT"]}}}}},
            }
            def fake_parse(text: str, label: str, errors: list[str]) -> dict:
                return old_doc if "origin/main" in label else new_doc
            errs: list[str] = []
            with mock.patch.object(ctc, "parse_yaml_dict", side_effect=fake_parse), \
                 mock.patch.object(ctc.oc, "run_git", return_value=(0, "dummy")):
                ctc.validate_openapi_and_breaking(r, "origin/main", False, {"ENUM-01": {"DRAFT"}}, errs)
            joined = "\n".join(errs)
            self.assertIn("x-enum-id", joined)
            self.assertIn("total_rp", joined)
            self.assertIn("note", joined)

    def test_open_xx_blocked_at_siap_audit_g1(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / ".ai").mkdir()
            (r / "docs/prd").mkdir(parents=True)
            (r / ".ai/STATE.json").write_text("{}\n")
            (r / ".ai/TRACE.json").write_text(json.dumps({
                "nodes": {"FR-001": {"type": "FR", "file": "docs/prd/PRD-HOME.md", "status": "DRAFT"},
                          "OPEN-01": {"type": "OPEN", "file": "docs/prd/PRD-HOME.md", "status": "DRAFT"}},
                "edges": [{"from": "FR-001", "to": "OPEN-01", "rel": "BLOCKED_BY"}],
            }))
            (r / "docs/prd/PRD-HOME.md").write_text(
                "# PRD-HOME — SIAP AUDIT G1\n| OPEN-01 | Pembulatan? | A/B | TERBUKA |\nRef: FR-001\n"
            )
            git(r, "init", "-q", "-b", "main")
            git(r, "config", "user.email", "t@orcha.local")
            git(r, "config", "user.name", "ORCHA Test")
            git(r, "add", "."); git(r, "commit", "-q", "-m", "init")
            res = run_cli("--root", str(r), "--mode", "project", "--base-ref", "main")
            self.assertEqual(res.returncode, 1)
            self.assertIn("OPEN-01", res.stdout)

    def test_brain_repo_anti_residu_and_token_leak(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / "core").mkdir(); (r / "templates").mkdir()
            (r / "templates/AGENTS.md").write_text("TOKEN: ORCHA-V1-UNI-01\n")
            (r / "core/x.md").write_text("pakai attempts.json\n")
            errs: list[str] = []
            ctc.check_brain(r, errs)
            joined = "\n".join(errs)
            self.assertIn("#07", joined)
            self.assertIn("attempts.json", joined)


    def test_brain_missing_template_ref_and_panduan_token_leak(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / "roles").mkdir()
            (r / "roles/ROLE-01-PRD.md").write_text("Lihat templates/docs/GHOST.md\n")
            (r / "PANDUAN_AI_WEB.md").write_text("TOKEN: ORCHA-V1-UNI-01\n")
            errs: list[str] = []
            ctc.check_brain(r, errs)
            joined = "\n".join(errs)
            self.assertIn("GHOST.md", joined)
            self.assertIn("PANDUAN_AI_WEB.md", joined)

if __name__ == "__main__":
    unittest.main()
