#!/usr/bin/env python3
"""Unit test ORCHA v1.0.0: check_security_locale & check_approval_gate."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT_REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = ROOT_REPO / "ci" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import check_security_locale as csl  # noqa: E402


def run_cli(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, check=False)


def git(cwd: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def make_aud(sha: str, verdict: str = "LOLOS", gate: str = "G2", target: str = "T-001",
             aud_m: str = "model-b", bld_m: str = "model-a", reason: str = "", ev: str = "src/a.ts:10") -> str:
    rows = "\n".join(f"| {i}. Cek {i} | `LULUS` | `{ev}` |" for i in range(1, 6))
    extra = f"| same_model_reason: {reason}" if reason else ""
    return (
        f"VERDICT: {verdict} | GATE: {gate} | TARGET: {target} | SHA: {sha} | auditor_model: {aud_m}\n"
        f"- builder_model: {bld_m} | ci_run: 100 @ {sha} {extra}\n\n"
        f"| Cek | Status | Bukti |\n| :--- | :---: | :--- |\n{rows}\n"
    )


class TestSecurityLocale(unittest.TestCase):
    def test_column_scoped_sql_no_fp_and_new_secret_patterns(self) -> None:
        errs: list[str] = []
        # Adjacent REAL column must NOT trigger false positive on total_rp BIGINT
        csl.check_entries([("db/001.sql", 1, "CREATE TABLE t (total_rp BIGINT, weight_kg REAL, created_at TIMESTAMPTZ);")], errs)
        self.assertEqual(errs, [])
        # Bad DECIMAL with comma in precision must still trigger #14
        bad_pat = "github_" + "pat_" + "A" * 24
        bad_dsn = "postgres://" + "admin:supersecret@db.internal:5432/app"
        csl.check_entries([
            ("db/002.sql", 2, "CREATE TABLE b (harga_rp DECIMAL(12,2), paid_at DATETIME);"),
            ("src/cfg.ts", 3, f'const t = "{bad_pat}";'),
            ("src/db.ts", 4, f'const url = "{bad_dsn}";'),
        ], errs)
        joined = "\n".join(errs)
        self.assertIn("[#14]", joined)
        self.assertIn("[#13]", joined)
        self.assertIn("GitHub Fine-Grained PAT", joined)
        self.assertIn("Database DSN", joined)


    def test_parse_kv_header_pipe_bullet(self) -> None:
        import orcha_common as oc  # noqa: PLC0415
        sha = "a" * 40
        aud = (
            f"VERDICT: LOLOS | GATE: G2 | TARGET: T-001 | SHA: {sha} | auditor_model: model-b\n"
            f"- builder_model: model-b | ci_run: 12345 @ {sha} | retry: 0 | same_model_reason: gangguan\n"
        )
        meta = oc.parse_kv_header(aud)
        self.assertEqual(meta.get("builder_model"), "model-b")
        self.assertEqual(meta.get("auditor_model"), "model-b")
        self.assertEqual(meta.get("same_model_reason"), "gangguan")
        self.assertEqual(meta.get("retry"), "0")


class TestApprovalGate(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.r = pathlib.Path(self.tmp.name)
        (self.r / ".ai/audits").mkdir(parents=True)
        (self.r / ".ai/STATE.json").write_text('{"ref_date":"2026-12-29"}\n')
        git(self.r, "init", "-q", "-b", "main")
        git(self.r, "config", "user.email", "t@orcha.local")
        git(self.r, "config", "user.name", "ORCHA Test")
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "main init")
        self.main_sha = git(self.r, "rev-parse", "HEAD")

        git(self.r, "checkout", "-qb", "role-03/T-001")
        (self.r / "src").mkdir(); (self.r / "src/a.ts").write_text("export const a = 1;\n")
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "feat T-001")
        self.head_sha = git(self.r, "rev-parse", "HEAD")

        self.checks = self.r / "checks.json"
        self.reviews = self.r / "reviews.json"
        self.labels = self.r / "labels.json"
        self.tl = self.r / "tl.json"
        self.checks.write_text(json.dumps([
            {"id": 1, "name": "syntax-scope / syntax-scope", "status": "completed", "conclusion": "success"},
            {"id": 2, "name": "approval-gate / approval-gate", "status": "in_progress", "conclusion": None},
        ]))
        self.reviews.write_text(json.dumps([
            {"id": 1, "user": {"login": "JanggerID"}, "state": "APPROVED", "commit_id": self.head_sha, "submitted_at": "2026-12-29T01:00:00Z"}
        ]))
        self.labels.write_text("[]"); self.tl.write_text("[]")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_spoofed_aud_in_pr_branch_blocked(self) -> None:
        (self.r / ".ai/audits/AUD-G2-999.md").write_text(make_aud(self.head_sha))
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "spoof aud")
        spoof_sha = git(self.r, "rev-parse", "HEAD")
        res = run_cli("check_approval_gate.py", "--root", str(self.r), "--mode", "project", "--audit-ref", "main",
                      "--sha", spoof_sha, "--branch", "role-03/T-001", "--check-runs-json", str(self.checks),
                      "--reviews-json", str(self.reviews), "--require-review", "--allowed-approvers", "JanggerID")
        self.assertEqual(res.returncode, 1)
        self.assertIn("main", res.stdout)

    def test_main_aud_numeric_order_weak_evidence_and_same_model(self) -> None:
        git(self.r, "checkout", "-q", "main")
        # Weak evidence "ok" rejected
        (self.r / ".ai/audits/AUD-G2-009.md").write_text(make_aud(self.head_sha, ev="sudah dicek"))
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "aud 009")
        r_weak = run_cli("check_approval_gate.py", "--root", str(self.r), "--mode", "project", "--audit-ref", "main",
                         "--sha", self.head_sha, "--branch", "role-03/T-001", "--check-runs-json", str(self.checks),
                         "--reviews-json", str(self.reviews), "--require-review", "--allowed-approvers", "JanggerID")
        self.assertEqual(r_weak.returncode, 1)
        self.assertIn("0/5", r_weak.stdout)

        # Same model without reason rejected in higher numeric AUD-G2-010
        (self.r / ".ai/audits/AUD-G2-010.md").write_text(make_aud(self.head_sha, aud_m="m1", bld_m="m1"))
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "aud 010")
        r_sm = run_cli("check_approval_gate.py", "--root", str(self.r), "--mode", "project", "--audit-ref", "main",
                       "--sha", self.head_sha, "--branch", "role-03/T-001", "--check-runs-json", str(self.checks),
                       "--reviews-json", str(self.reviews), "--require-review", "--allowed-approvers", "JanggerID")
        self.assertEqual(r_sm.returncode, 1)
        self.assertIn("same_model_reason", r_sm.stdout)

        # Valid AUD-G2-011 with reason passes!
        (self.r / ".ai/audits/AUD-G2-011.md").write_text(make_aud(self.head_sha, aud_m="m1", bld_m="m1", reason="Provider B gangguan"))
        git(self.r, "add", "."); git(self.r, "commit", "-q", "-m", "aud 011")
        r_ok = run_cli("check_approval_gate.py", "--root", str(self.r), "--mode", "project", "--audit-ref", "main",
                       "--sha", self.head_sha, "--branch", "role-03/T-001", "--check-runs-json", str(self.checks),
                       "--reviews-json", str(self.reviews), "--require-review", "--allowed-approvers", "JanggerID")
        self.assertEqual(r_ok.returncode, 0, r_ok.stdout)

    def test_exact_check_exclusion_and_stale_review_and_role06_label_actor(self) -> None:
        # test-approval-flow MUST NOT be ignored!
        self.checks.write_text(json.dumps([
            {"id": 1, "name": "test-approval-flow", "status": "completed", "conclusion": "failure"},
        ]))
        self.labels.write_text(json.dumps([{"name": "diagnosis-approved"}]))
        self.tl.write_text(json.dumps([
            {"event": "labeled", "label": {"name": "diagnosis-approved"}, "actor": {"login": "bot-user"}, "created_at": "2026-12-29T01:00:00Z"}
        ]))
        # Stale review on old commit_id
        self.reviews.write_text(json.dumps([
            {"id": 1, "user": {"login": "JanggerID"}, "state": "APPROVED", "commit_id": self.main_sha, "submitted_at": "2026-12-29T01:00:00Z"}
        ]))
        res = run_cli("check_approval_gate.py", "--root", str(self.r), "--mode", "project", "--audit-ref", "main",
                      "--sha", self.head_sha, "--branch", "role-06/INV-001", "--check-runs-json", str(self.checks),
                      "--reviews-json", str(self.reviews), "--labels-json", str(self.labels),
                      "--timeline-json", str(self.tl), "--require-review", "--allowed-approvers", "JanggerID")
        self.assertEqual(res.returncode, 1)
        self.assertIn("bot-user", res.stdout)
        self.assertIn("test-approval-flow", res.stdout)
        self.assertIn("APPROVED", res.stdout)


if __name__ == "__main__":
    unittest.main()
