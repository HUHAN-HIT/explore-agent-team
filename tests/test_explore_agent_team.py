import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "explore-agent-team"
PYTHON = sys.executable


def run_script(script_name, *args, check=True):
    script = SKILL_ROOT / "scripts" / script_name
    return subprocess.run(
        [PYTHON, str(script), *map(str, args)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=check,
    )


class SnapshotScriptTests(unittest.TestCase):
    def test_collect_project_snapshot_preserves_chinese_paths_readably(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "中文项目"
            source = root / "src"
            source.mkdir(parents=True)
            (root / "README.md").write_text("# 中文项目\n", encoding="utf-8")
            (source / "入口.py").write_text(
                'if __name__ == "__main__":\n    print("你好")\n',
                encoding="utf-8",
            )
            output = Path(tmp) / "snapshot.json"

            run_script(
                "collect_project_snapshot.py",
                root,
                "--output",
                output,
                "--max-depth",
                "3",
            )

            raw = output.read_text(encoding="utf-8")
            snapshot = json.loads(raw)
            self.assertIn("src/入口.py", raw)
            self.assertIn("中文项目", raw)
            self.assertIn("src/入口.py", snapshot["files"])

    def test_collect_project_snapshot_detects_cli_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "snapshot.json"

            run_script(
                "collect_project_snapshot.py",
                ROOT / "tests" / "fixtures" / "small_cli",
                "--output",
                output,
                "--max-depth",
                "3",
            )

            snapshot = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(snapshot["schema_version"], "explore-agent-team.snapshot.v1")
            self.assertIn("python", snapshot["classification"]["languages"])
            self.assertEqual(snapshot["classification"]["application_type"], "cli")
            self.assertIn("pyproject.toml", snapshot["build_files"])
            self.assertIn("README.md", snapshot["docs"])
            self.assertIn("tests/test_app.py", snapshot["tests"])
            self.assertTrue(
                any(item["path"] == "src/app.py" for item in snapshot["entry_points"])
            )

    def test_collect_project_snapshot_handles_empty_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "snapshot.json"

            run_script(
                "collect_project_snapshot.py",
                ROOT / "tests" / "fixtures" / "empty_dir",
                "--output",
                output,
            )

            snapshot = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(snapshot["files"], [])
            self.assertEqual(snapshot["classification"]["application_type"], "unknown")
            self.assertEqual(snapshot["classification"]["evidence_quality"], "sparse")


class RuntimeAgentTests(unittest.TestCase):
    def test_skill_metadata_is_bilingual_but_contract_names_stay_ascii(self):
        skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        openai_yaml = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")

        self.assertIn("name: explore-agent-team", skill_text)
        self.assertIn("业务逻辑", skill_text)
        self.assertIn("codebase", skill_text)
        self.assertIn("新人", openai_yaml)

    def test_validate_artifacts_accepts_packaged_runtime_agents(self):
        result = run_script("validate_artifacts.py", "--skill-root", SKILL_ROOT)
        payload = json.loads(result.stdout)

        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["checked_roles"], 7)
        self.assertEqual(payload["errors"], [])

    def test_validate_artifacts_rejects_opencode_agent_without_subagent_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            temp_skill = Path(tmp) / "skill"
            shutil.copytree(SKILL_ROOT, temp_skill)
            bad_agent = temp_skill / "assets" / "opencode" / "agents" / "explore-module-analyst.md"
            text = bad_agent.read_text(encoding="utf-8")
            bad_agent.write_text(text.replace("mode: subagent\n", ""), encoding="utf-8")

            result = run_script(
                "validate_artifacts.py",
                "--skill-root",
                temp_skill,
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertTrue(
                any("mode: subagent" in error for error in payload["errors"]),
                payload["errors"],
            )

    def test_install_runtime_agents_copies_repo_scoped_agents_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "target-repo"
            target.mkdir()

            result = run_script(
                "install_runtime_agents.py",
                "--runtime",
                "claude-code",
                "--target",
                "repo",
                "--repo",
                target,
            )

            installed = target / ".claude" / "agents" / "explore-module-analyst.md"
            self.assertTrue(installed.exists())
            self.assertIn(str(installed), result.stdout)

            second = run_script(
                "install_runtime_agents.py",
                "--runtime",
                "claude-code",
                "--target",
                "repo",
                "--repo",
                target,
                check=False,
            )
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("already exists", second.stderr)


class MergeFindingsTests(unittest.TestCase):
    def test_merge_findings_groups_modules_and_warns_on_missing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            findings = tmp_path / "findings.json"
            report = tmp_path / "report.md"
            warnings = tmp_path / "warnings.json"
            findings.write_text(
                json.dumps(
                    [
                        {
                            "schema_version": "explore-agent-team.artifact.v1",
                            "artifact_type": "finding",
                            "artifact_id": "finding-orders-cli",
                            "claim": "The orders module exposes a CLI entry point.",
                            "business_area": "Orders",
                            "module": "orders",
                            "confidence": "high",
                            "evidence": [
                                {
                                    "type": "file",
                                    "path": "src/orders/cli.py",
                                    "note": "Defines the command entry point.",
                                }
                            ],
                            "unknowns": [],
                        },
                        {
                            "schema_version": "explore-agent-team.artifact.v1",
                            "artifact_type": "finding",
                            "artifact_id": "finding-unsupported",
                            "claim": "Payments settle automatically.",
                            "business_area": "Payments",
                            "module": "payments",
                            "confidence": "low",
                            "evidence": [],
                            "unknowns": ["No payment code was found."],
                        },
                    ],
                    indent=2,
                ),
                encoding="utf-8",
            )

            run_script(
                "merge_findings.py",
                "--input",
                findings,
                "--output",
                report,
                "--warnings-output",
                warnings,
            )

            report_text = report.read_text(encoding="utf-8")
            warning_payload = json.loads(warnings.read_text(encoding="utf-8"))
            self.assertIn("## Module Details", report_text)
            self.assertIn("| orders |", report_text)
            self.assertIn("## Evidence Appendix", report_text)
            self.assertTrue(warning_payload["missing_evidence"])

    def test_merge_findings_preserves_chinese_text_in_markdown_and_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            findings = tmp_path / "findings.json"
            report = tmp_path / "report.md"
            warnings = tmp_path / "warnings.json"
            findings.write_text(
                json.dumps(
                    [
                        {
                            "schema_version": "explore-agent-team.artifact.v1",
                            "artifact_type": "finding",
                            "artifact_id": "finding-订单",
                            "claim": "订单模块负责创建中文订单。",
                            "business_area": "订单",
                            "module": "订单",
                            "confidence": "high",
                            "evidence": [
                                {
                                    "type": "file",
                                    "path": "src/订单.py",
                                    "note": "中文文件名证据。",
                                }
                            ],
                            "unknowns": [],
                        },
                        {
                            "schema_version": "explore-agent-team.artifact.v1",
                            "artifact_type": "finding",
                            "artifact_id": "finding-缺证据",
                            "claim": "缺少证据的中文声明。",
                            "business_area": "订单",
                            "module": "订单",
                            "confidence": "low",
                            "evidence": [],
                            "unknowns": ["还没有找到对应实现。"],
                        },
                    ],
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

            run_script(
                "merge_findings.py",
                "--input",
                findings,
                "--output",
                report,
                "--warnings-output",
                warnings,
            )

            report_text = report.read_text(encoding="utf-8")
            warnings_text = warnings.read_text(encoding="utf-8")
            self.assertIn("| 订单 |", report_text)
            self.assertIn("src/订单.py", report_text)
            self.assertIn("finding-缺证据", warnings_text)


class RunArtifactValidationTests(unittest.TestCase):
    def write_json(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def make_run(self, root):
        run = root / "docs" / "explore-agent-team" / "runs" / "run-1"
        self.write_json(
            run / "snapshot" / "project-snapshot.json",
            {
                "schema_version": "explore-agent-team.snapshot.v1",
                "root": str(root),
                "files": [
                    "src/orders/service.py",
                    "src/payments/service.py",
                    "tests/test_orders.py",
                ],
                "entry_points": [
                    {"path": "src/orders/service.py", "type": "python-main-candidate"}
                ],
                "tests": ["tests/test_orders.py"],
                "build_files": ["pyproject.toml"],
                "docs": ["README.md"],
                "classification": {"languages": ["python"], "application_type": "cli"},
            },
        )
        return run

    def test_validate_run_artifacts_fails_when_snapshot_module_is_not_covered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "src" / "orders").mkdir(parents=True)
            (root / "src" / "payments").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "README.md").write_text("# demo\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "orders" / "service.py").write_text("def approve(): pass\n", encoding="utf-8")
            (root / "src" / "payments" / "service.py").write_text("def settle(): pass\n", encoding="utf-8")
            (root / "tests" / "test_orders.py").write_text("def test_orders(): pass\n", encoding="utf-8")
            run = self.make_run(root)
            self.write_json(
                run / "coverage" / "coverage-matrix.json",
                {
                    "schema_version": "explore-agent-team.coverage-matrix.v1",
                    "modules": [
                        {
                            "module": "orders",
                            "paths": ["src/orders/service.py"],
                            "status": "covered",
                            "findings": ["finding-orders-approval"],
                        }
                    ],
                },
            )
            self.write_json(
                run / "findings" / "orders.findings.json",
                [
                    {
                        "schema_version": "explore-agent-team.artifact.v1",
                        "artifact_type": "finding",
                        "artifact_id": "finding-orders-approval",
                        "claim": "Orders can be approved.",
                        "module": "orders",
                        "confidence": "high",
                        "evidence": [
                            {"type": "file", "path": "src/orders/service.py", "note": "Contains approve."},
                            {"type": "test", "path": "tests/test_orders.py", "note": "Order behavior test."},
                        ],
                        "unknowns": [],
                    }
                ],
            )

            result = run_script("validate_run_artifacts.py", "--run-root", run, check=False)

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["status"], "error")
            self.assertTrue(any("payments" in error for error in payload["errors"]), payload)

    def test_validate_run_artifacts_rejects_shallow_high_confidence_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "src" / "orders").mkdir(parents=True)
            (root / "src" / "payments").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "README.md").write_text("# demo\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "orders" / "service.py").write_text("def approve(): pass\n", encoding="utf-8")
            (root / "src" / "payments" / "service.py").write_text("def settle(): pass\n", encoding="utf-8")
            (root / "tests" / "test_orders.py").write_text("def test_orders(): pass\n", encoding="utf-8")
            run = self.make_run(root)
            self.write_json(
                run / "coverage" / "coverage-matrix.json",
                {
                    "schema_version": "explore-agent-team.coverage-matrix.v1",
                    "modules": [
                        {
                            "module": "orders",
                            "paths": ["src/orders/service.py"],
                            "status": "covered",
                            "findings": ["finding-orders-shallow"],
                        },
                        {
                            "module": "payments",
                            "paths": ["src/payments/service.py"],
                            "status": "out_of_scope",
                            "reason": "Fixture validates one module only.",
                            "findings": [],
                        },
                    ],
                },
            )
            self.write_json(
                run / "findings" / "orders.findings.json",
                [
                    {
                        "schema_version": "explore-agent-team.artifact.v1",
                        "artifact_type": "finding",
                        "artifact_id": "finding-orders-shallow",
                        "claim": "Orders are fully understood.",
                        "module": "orders",
                        "confidence": "high",
                        "evidence": [
                            {"type": "documentation", "path": "README.md", "note": "Mentions orders."}
                        ],
                        "unknowns": [],
                    }
                ],
            )

            result = run_script("validate_run_artifacts.py", "--run-root", run, check=False)

            self.assertNotEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertTrue(any("high confidence" in error for error in payload["errors"]), payload)

    def test_validate_run_artifacts_accepts_reviewed_run_with_explicit_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            (root / "src" / "orders").mkdir(parents=True)
            (root / "src" / "payments").mkdir(parents=True)
            (root / "tests").mkdir()
            (root / "README.md").write_text("# demo\n", encoding="utf-8")
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (root / "src" / "orders" / "service.py").write_text("def approve(): pass\n", encoding="utf-8")
            (root / "src" / "payments" / "service.py").write_text("def settle(): pass\n", encoding="utf-8")
            (root / "tests" / "test_orders.py").write_text("def test_orders(): pass\n", encoding="utf-8")
            run = self.make_run(root)
            self.write_json(
                run / "coverage" / "coverage-matrix.json",
                {
                    "schema_version": "explore-agent-team.coverage-matrix.v1",
                    "modules": [
                        {
                            "module": "orders",
                            "paths": ["src/orders/service.py"],
                            "status": "covered",
                            "entry_points": ["src/orders/service.py"],
                            "findings": ["finding-orders-approval"],
                        },
                        {
                            "module": "payments",
                            "paths": ["src/payments/service.py"],
                            "status": "unknown",
                            "reason": "No payment flow entry point was confirmed in this pass.",
                            "findings": [],
                        },
                    ],
                },
            )
            self.write_json(
                run / "findings" / "orders.findings.json",
                [
                    {
                        "schema_version": "explore-agent-team.artifact.v1",
                        "artifact_type": "finding",
                        "artifact_id": "finding-orders-approval",
                        "claim": "Orders can be approved.",
                        "module": "orders",
                        "confidence": "high",
                        "evidence": [
                            {"type": "file", "path": "src/orders/service.py", "note": "Contains approve."},
                            {"type": "test", "path": "tests/test_orders.py", "note": "Order behavior test."},
                        ],
                        "unknowns": [],
                    }
                ],
            )

            result = run_script("validate_run_artifacts.py", "--run-root", run)
            payload = json.loads(result.stdout)

            self.assertEqual(payload["status"], "ok")
            self.assertTrue(any("payments" in warning for warning in payload["warnings"]), payload)
class RunArtifactRedispatchTests(unittest.TestCase):
    def write_json(self, path, payload):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def make_repo_run(self):
        tmp = tempfile.TemporaryDirectory()
        root = Path(tmp.name) / "repo"
        (root / "src" / "orders").mkdir(parents=True)
        (root / "src" / "payments").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "README.md").write_text("# demo\n", encoding="utf-8")
        (root / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
        (root / "src" / "orders" / "service.py").write_text("def approve(): pass\n", encoding="utf-8")
        (root / "src" / "payments" / "service.py").write_text("def settle(): pass\n", encoding="utf-8")
        (root / "tests" / "test_orders.py").write_text("def test_orders(): pass\n", encoding="utf-8")
        run = root / "docs" / "explore-agent-team" / "runs" / "run-1"
        self.write_json(
            run / "snapshot" / "project-snapshot.json",
            {
                "schema_version": "explore-agent-team.snapshot.v1",
                "root": str(root),
                "files": ["src/orders/service.py", "src/payments/service.py", "tests/test_orders.py"],
                "entry_points": [{"path": "src/orders/service.py", "type": "python-main-candidate"}],
                "tests": ["tests/test_orders.py"],
                "build_files": ["pyproject.toml"],
                "docs": ["README.md"],
                "classification": {"languages": ["python"], "application_type": "cli"},
            },
        )
        return tmp, root, run

    def write_valid_orders_finding(self, run):
        self.write_json(
            run / "findings" / "orders.findings.json",
            [
                {
                    "schema_version": "explore-agent-team.artifact.v1",
                    "artifact_type": "finding",
                    "artifact_id": "finding-orders-approval",
                    "claim": "Orders can be approved.",
                    "module": "orders",
                    "confidence": "high",
                    "evidence": [
                        {"type": "file", "path": "src/orders/service.py", "note": "Contains approve."},
                        {"type": "test", "path": "tests/test_orders.py", "note": "Order behavior test."},
                    ],
                    "unknowns": [],
                }
            ],
        )

    def test_validate_run_artifacts_proposes_repair_assignment_for_coverage_gap(self):
        tmp, root, run = self.make_repo_run()
        self.addCleanup(tmp.cleanup)
        self.write_json(
            run / "coverage" / "coverage-matrix.json",
            {
                "schema_version": "explore-agent-team.coverage-matrix.v1",
                "modules": [
                    {
                        "module": "orders",
                        "paths": ["src/orders/service.py"],
                        "status": "covered",
                        "findings": ["finding-orders-approval"],
                    }
                ],
            },
        )
        self.write_valid_orders_finding(run)

        result = run_script("validate_run_artifacts.py", "--run-root", run, check=False)
        payload = json.loads(result.stdout)

        self.assertEqual(payload["status"], "error")
        self.assertTrue(any(item["module"] == "payments" for item in payload["repair_assignments"]), payload)
        repair = next(item for item in payload["repair_assignments"] if item["module"] == "payments")
        self.assertEqual(repair["reason"], "coverage_gap")
        self.assertEqual(repair["role"], "explore-module-analyst")
        self.assertIn("src/payments/service.py", repair["scope"]["include_paths"])

    def test_validate_run_artifacts_proposes_rework_for_shallow_finding(self):
        tmp, root, run = self.make_repo_run()
        self.addCleanup(tmp.cleanup)
        self.write_json(
            run / "coverage" / "coverage-matrix.json",
            {
                "schema_version": "explore-agent-team.coverage-matrix.v1",
                "modules": [
                    {"module": "orders", "paths": ["src/orders/service.py"], "status": "covered", "findings": ["finding-orders-shallow"]},
                    {"module": "payments", "paths": ["src/payments/service.py"], "status": "unknown", "reason": "No entry point confirmed.", "findings": []},
                ],
            },
        )
        self.write_json(
            run / "findings" / "orders.findings.json",
            [
                {
                    "schema_version": "explore-agent-team.artifact.v1",
                    "artifact_type": "finding",
                    "artifact_id": "finding-orders-shallow",
                    "claim": "Orders are fully understood.",
                    "module": "orders",
                    "confidence": "high",
                    "evidence": [{"type": "documentation", "path": "README.md", "note": "Mentions orders."}],
                    "unknowns": [],
                }
            ],
        )

        result = run_script("validate_run_artifacts.py", "--run-root", run, check=False)
        payload = json.loads(result.stdout)

        self.assertTrue(any(item["module"] == "orders" and item["reason"] == "shallow_analysis" for item in payload["repair_assignments"]), payload)

    def test_validate_run_artifacts_blocks_repair_after_retry_budget_is_exhausted(self):
        tmp, root, run = self.make_repo_run()
        self.addCleanup(tmp.cleanup)
        self.write_json(
            run / "run-state.json",
            {
                "schema_version": "explore-agent-team.run-state.v1",
                "assignments": [
                    {
                        "assignment_id": "module-orders",
                        "module": "orders",
                        "role": "explore-module-analyst",
                        "status": "failed",
                        "attempts": [
                            {"attempt": 1, "status": "failed", "failure_type": "shallow_analysis"},
                            {"attempt": 2, "status": "failed", "failure_type": "shallow_analysis"},
                        ],
                    }
                ],
            },
        )
        self.write_json(
            run / "coverage" / "coverage-matrix.json",
            {
                "schema_version": "explore-agent-team.coverage-matrix.v1",
                "modules": [
                    {"module": "orders", "paths": ["src/orders/service.py"], "status": "covered", "findings": ["finding-orders-shallow"]},
                    {"module": "payments", "paths": ["src/payments/service.py"], "status": "unknown", "reason": "No entry point confirmed.", "findings": []},
                ],
            },
        )
        self.write_json(
            run / "findings" / "orders.findings.json",
            [
                {
                    "schema_version": "explore-agent-team.artifact.v1",
                    "artifact_type": "finding",
                    "artifact_id": "finding-orders-shallow",
                    "claim": "Orders are fully understood.",
                    "module": "orders",
                    "confidence": "high",
                    "evidence": [{"type": "documentation", "path": "README.md", "note": "Mentions orders."}],
                    "unknowns": [],
                }
            ],
        )

        result = run_script("validate_run_artifacts.py", "--run-root", run, check=False)
        payload = json.loads(result.stdout)

        self.assertFalse(any(item["module"] == "orders" for item in payload["repair_assignments"]), payload)
        self.assertTrue(any(item["module"] == "orders" for item in payload["blocked_assignments"]), payload)
        blocked = next(item for item in payload["blocked_assignments"] if item["module"] == "orders")
        self.assertEqual(blocked["reason"], "retry_budget_exhausted")
if __name__ == "__main__":
    unittest.main()


