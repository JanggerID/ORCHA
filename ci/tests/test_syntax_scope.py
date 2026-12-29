#!/usr/bin/env python3
"""Unit test ORCHA v1.0.0: check_syntax_scope & scope_guards."""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT_REPO = pathlib.Path(__file__).resolve().parents[2]
SCRIPTS = ROOT_REPO / "ci" / "scripts"


def run_cli(script: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True, check=False)


def git(cwd: pathlib.Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True).strip()


def init_project(root: pathlib.Path) -> str:
    (root / ".ai/decisions").mkdir(parents=True)
    (root / ".ai/changes").mkdir(parents=True)
    (root / ".ai/audits").mkdir(parents=True)
    (root / ".ai/investigations").mkdir(parents=True)
    (root / "docs/prd").mkdir(parents=True)
    (root / "docs/specs").mkdir(parents=True)
    (root / "docs/tasks").mkdir(parents=True)
    (root / ".ai/STATE.json").write_text(json.dumps({
        "ref_date": "2026-12-29", "target": "T-001", "next": "ROLE-03B T-001",
        "docs": {"PRD": {"status": "TERKUNCI"}, "TECH_SPEC": {"status": "TERKUNCI"}, "TASKS": {"status": "TERKUNCI"}, "STACK_CONTRACT": {"status": "TERKUNCI"}},
        "gates": {"G1": {"verdict": "LOLOS"}, "G1B": {"verdict": "LOLOS"}, "G2": {"verdict": "PENDING"}},
        "open": [],
    }, indent=2) + "\n")
    (root / ".ai/LEDGER.md").write_text("| Waktu | Role |\n| 2026-12-29 | ROLE-00A |\n")
    (root / ".ai/enums.json").write_text('{"ENUM-01":{"name":"st","values":[{"code":"OK","label_id":"Ok"}]}}\n')
    (root / "docs/prd/PRD-HOME.md").write_text("# PRD\n")
    (root / "docs/tasks/TASKS-HOME.md").write_text(
        "| T-ID | Role | Scope Path | AC | Depends | Status |\n"
        "| T-001 | ROLE-03B | `src/api/*`, `tests/*` | AC-001 | - | READY |\n"
    )
    (root / "src/api").mkdir(parents=True)
    (root / "src/api/ui_label.ts").write_text('export const TITLE = "Beranda";\n')
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "t@orcha.local")
    git(root, "config", "user.name", "ORCHA Test")
    git(root, "add", ".")
    git(root, "commit", "-q", "-m", "init")
    return git(root, "rev-parse", "HEAD")


class TestSyntaxScope(unittest.TestCase):
    def test_role_allowlists_and_create_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            init_project(r)
            git(r, "checkout", "-qb", "role-00/DEC-001")
            (r / "src/api/hack.ts").write_text("export const x = 1;\n")
            git(r, "add", "."); git(r, "commit", "-q", "-m", "role00 touch src")
            res = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main", "--branch", "role-00/DEC-001", "--pr-title", "DEC-001")
            self.assertEqual(res.returncode, 1)
            self.assertIn("role-00/", res.stdout)

            git(r, "checkout", "-q", "main")
            git(r, "checkout", "-qb", "role-06/INV-001")
            (r / "src/api/ui_label.ts").write_text('export const TITLE = "Hack";\n')
            git(r, "add", "."); git(r, "commit", "-q", "-m", "role06 touch code")
            res6 = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main", "--branch", "role-06/INV-001", "--pr-title", "INV-001")
            self.assertEqual(res6.returncode, 1)
            self.assertIn("read-only kode", res6.stdout)

    def test_locked_enums_and_physical_cr(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            init_project(r)
            git(r, "checkout", "-qb", "role-03/SPEC-01")
            (r / ".ai/enums.json").write_text('{"ENUM-01":{"name":"st","values":[{"code":"NEW","label_id":"Baru"}]}}\n')
            git(r, "add", "."); git(r, "commit", "-q", "-m", "edit enum")
            # Mentioning CR-001 only in title WITHOUT file in origin/main must fail
            res_fail = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main", "--branch", "role-03/SPEC-01", "--pr-title", "CR-001: ubah enum")
            self.assertEqual(res_fail.returncode, 1)
            self.assertIn("CR-xxx.md", res_fail.stdout)
            # Now commit .ai/changes/CR-001.md into main, rebase branch -> pass
            git(r, "checkout", "-q", "main")
            (r / ".ai/changes/CR-001.md").write_text("# CR-001\n")
            git(r, "add", "."); git(r, "commit", "-q", "-m", "merge CR-001")
            git(r, "checkout", "-q", "role-03/SPEC-01")
            res_ok = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main", "--branch", "role-03/SPEC-01", "--pr-title", "CR-001: ubah enum")
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout)

    def test_stub_silent_catch_and_exemptions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            init_project(r)
            (r / "generated").mkdir(); (r / "tests").mkdir()
            (r / "generated/api.ts").write_text("\n".join(f"export type A{i} = string;" for i in range(350)))
            (r / "tests/big.spec.ts").write_text("// TODO: ok in test\n" + "\n".join(f"const t{i} = {i};" for i in range(350)))
            git(r, "add", "."); git(r, "commit", "-q", "-m", "add exempt baseline files")
            git(r, "checkout", "-qb", "role-03/T-001")
            (r / "src/api/bad.ts").write_text("export function f(){ try { return 1; } catch (e) {} }\n// FIXME fix\n")
            git(r, "add", "."); git(r, "commit", "-q", "-m", "bad code")
            res = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main", "--branch", "role-03/T-001", "--pr-title", "T-001")
            self.assertEqual(res.returncode, 1)
            self.assertIn("[#22]", res.stdout)
            self.assertIn("[#26]", res.stdout)
            self.assertNotIn("generated/api.ts", res.stdout)
            self.assertNotIn("tests/big.spec.ts", res.stdout)

    def test_2a_five_line_exception_and_inv_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            init_project(r)
            (r / ".ai/investigations/INV-001.md").write_text(
                "TARGET_PR: #10\nTARGET_TASK: T-001\nAPPROVED_FILES: src/api/ui_label.ts\nEXECUTOR_ROLE: ROLE-03B\nRETRY: 1/2\n"
            )
            (r / "src/api/legal_terms.ts").write_text('export const TOS = "V1";\n')
            git(r, "add", "."); git(r, "commit", "-q", "-m", "add inv & legal")

            meta_tmp = tempfile.TemporaryDirectory()
            self.addCleanup(meta_tmp.cleanup)
            labels = pathlib.Path(meta_tmp.name) / "labels.json"; labels.write_text(json.dumps([{"name": "retry:1"}]))
            timeline = pathlib.Path(meta_tmp.name) / "tl.json"; timeline.write_text("[]")

            # Case 1: 1-line typo on non-sensitive file passes WITHOUT INV-xxx
            git(r, "checkout", "-qb", "role-03/T-001", "main")
            (r / "src/api/ui_label.ts").write_text('export const TITLE = "Beranda Utama";\n')
            git(r, "add", "."); git(r, "commit", "-q", "-m", "typo fix")
            r_ok = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main",
                           "--branch", "role-03/T-001", "--pr-title", "T-001", "--labels-json", str(labels), "--timeline-json", str(timeline))
            self.assertEqual(r_ok.returncode, 0, r_ok.stdout)

            # Case 2: 1-line change on legal_terms.ts MUST require INV-xxx (3A!)
            git(r, "checkout", "-qb", "role-03/T-001-legal", "main")
            (r / "src/api/legal_terms.ts").write_text('export const TOS = "V2";\n')
            git(r, "add", "."); git(r, "commit", "-q", "-m", "legal tweak")
            r_leg = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main",
                            "--branch", "role-03/T-001-legal", "--pr-title", "T-001", "--labels-json", str(labels), "--timeline-json", str(timeline))
            self.assertEqual(r_leg.returncode, 1)
            self.assertIn("INV-xxx.md", r_leg.stdout)

            # Case 3: INV-001 referenced on ui_label.ts passes; outside APPROVED_FILES fails
            r_inv = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "project", "--base-ref", "main",
                            "--branch", "role-03/T-001-legal", "--pr-title", "T-001 INV-001", "--labels-json", str(labels), "--timeline-json", str(timeline))
            self.assertEqual(r_inv.returncode, 1)
            self.assertIn("APPROVED_FILES", r_inv.stdout)

    def test_jsonc_trailing_comma_inside_string_preserved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / "tsconfig.json").write_text('{\n // comment\n "note": "a, ] b",\n "ok": true,\n}\n')
            res = run_cli("check_syntax_scope.py", "--root", str(r), "--mode", "brain")
            self.assertEqual(res.returncode, 0, res.stdout)


    def test_1b_python_multiline_empty_except_ast(self) -> None:
        sys.path.insert(0, str(SCRIPTS))
        import scope_guards as sg  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as td:
            r = pathlib.Path(td)
            (r / "src/api").mkdir(parents=True)
            (r / "tests").mkdir(parents=True)
            (r / "src/api/bad_py.py").write_text(
                "def simpan():\n"
                "    try:\n"
                "        return 1\n"
                "    except Exception:\n"
                "        # sengaja kosong\n"
                "        pass\n"
                "def ellipsis_py():\n"
                "    try:\n"
                "        return 2\n"
                "    except ValueError:\n"
                "        ...\n"
            )
            (r / "src/api/good_py.py").write_text(
                "def simpan(log):\n"
                "    try:\n"
                "        return 1\n"
                "    except ValueError as exc:\n"
                "        log.append(str(exc))\n"
                "        raise\n"
            )
            (r / "tests/test_skip.py").write_text(
                "def t():\n"
                "    try:\n"
                "        return 1\n"
                "    except Exception:\n"
                "        pass\n"
            )
            errs: list[str] = []
            sg.check_py_empty_excepts_ast(
                r, ["src/api/bad_py.py", "src/api/good_py.py", "tests/test_skip.py"], errs
            )
            joined = "\n".join(errs)
            self.assertEqual(len(errs), 2, joined)
            self.assertIn("bad_py.py:4", joined)
            self.assertIn("bad_py.py:10", joined)
            self.assertNotIn("good_py.py", joined)
            self.assertNotIn("test_skip.py", joined)

if __name__ == "__main__":
    unittest.main()
