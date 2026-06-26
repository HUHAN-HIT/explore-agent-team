#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


COVERED_STATUSES = {"covered"}
EXPLICIT_GAP_STATUSES = {"skipped", "unknown", "out_of_scope"}
ALL_STATUSES = COVERED_STATUSES | EXPLICIT_GAP_STATUSES
STRONG_EVIDENCE_TYPES = {"file", "function", "class", "route", "schema", "migration", "test", "config", "command-output"}
DEFAULT_MAX_ATTEMPTS = 2


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def iter_json_files(root: Path):
    if not root.exists():
        return []
    return sorted(path for path in root.rglob("*.json") if path.is_file())


def normalize_payload(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict) and "findings" in payload:
        return payload["findings"]
    if isinstance(payload, dict):
        return [payload]
    return []


def collect_findings(run_root: Path):
    findings = []
    for path in iter_json_files(run_root / "findings"):
        for item in normalize_payload(load_json(path)):
            if isinstance(item, dict):
                item = dict(item)
                item.setdefault("_source", str(path.relative_to(run_root)))
                findings.append(item)
    return findings


def load_run_state(run_root: Path):
    state_path = run_root / "run-state.json"
    if not state_path.exists():
        return {}
    return load_json(state_path)


def infer_target_root(run_root: Path, snapshot: dict) -> Path:
    raw_root = snapshot.get("root")
    if raw_root:
        return Path(raw_root)
    return run_root.parents[3] if len(run_root.parents) >= 4 else run_root


def infer_modules(snapshot: dict):
    modules = {}
    for relative in snapshot.get("files", []):
        parts = Path(relative).parts
        if len(parts) >= 2 and parts[0] in {"src", "app", "apps", "services", "packages", "lib"}:
            module = parts[1]
            modules.setdefault(module, set()).add(Path(relative).as_posix())
    return modules


def failed_attempt_count(run_state: dict, module: str):
    count = 0
    for assignment in run_state.get("assignments", []):
        assignment_module = assignment.get("module")
        scope_paths = assignment.get("scope", {}).get("include_paths", [])
        if assignment_module != module and not any(f"/{module}/" in f"/{path}/" for path in scope_paths):
            continue
        attempts = assignment.get("attempts", [])
        if attempts:
            count += sum(1 for attempt in attempts if attempt.get("status") == "failed")
        elif assignment.get("status") == "failed":
            count += 1
    return count


def add_repair(repair_assignments, blocked_assignments, run_state, module, reason, paths, errors, max_attempts):
    paths = sorted(set(paths or []))
    attempts = failed_attempt_count(run_state, module)
    base = {
        "module": module,
        "reason": reason,
        "role": "explore-module-analyst",
        "scope": {"include_paths": paths},
        "prior_failed_attempts": attempts,
    }
    if attempts >= max_attempts:
        blocked = dict(base)
        blocked.update(
            {
                "reason": "retry_budget_exhausted",
                "original_reason": reason,
                "next_action": "manual_review_or_mark_unknown",
            }
        )
        if not any(item["module"] == module and item.get("original_reason") == reason for item in blocked_assignments):
            blocked_assignments.append(blocked)
        return

    assignment = dict(base)
    assignment.update(
        {
            "schema_version": "explore-agent-team.repair-assignment.v1",
            "assignment_id": f"repair-{module}-{reason}-{attempts + 1}",
            "attempt": attempts + 1,
            "expected_outputs": ["findings.json", "module-fragment.json", "module-report.md"],
            "failure_context": errors[-3:],
        }
    )
    if not any(item["assignment_id"] == assignment["assignment_id"] for item in repair_assignments):
        repair_assignments.append(assignment)


def validate_coverage(snapshot, coverage, run_state, errors, warnings, repair_assignments, blocked_assignments, max_attempts):
    module_rows = coverage.get("modules", []) if isinstance(coverage, dict) else []
    inferred = infer_modules(snapshot)
    if coverage.get("schema_version") != "explore-agent-team.coverage-matrix.v1":
        errors.append("coverage-matrix.json must use schema_version explore-agent-team.coverage-matrix.v1")
    if not isinstance(module_rows, list) or not module_rows:
        errors.append("coverage-matrix.json must include non-empty modules list")
        for module, paths in sorted(inferred.items()):
            add_repair(repair_assignments, blocked_assignments, run_state, module, "missing_coverage_matrix", paths, errors, max_attempts)
        return {}

    coverage_by_module = {}
    for row in module_rows:
        module = row.get("module")
        status = row.get("status")
        if not module:
            errors.append("coverage module row missing module")
            continue
        coverage_by_module[module] = row
        if status not in ALL_STATUSES:
            errors.append(f"module {module} has invalid coverage status: {status}")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "invalid_coverage_status", row.get("paths", []), errors, max_attempts)
        if status in EXPLICIT_GAP_STATUSES and not row.get("reason"):
            errors.append(f"module {module} is {status} but missing reason")
        if status == "covered" and not row.get("findings"):
            errors.append(f"module {module} is covered but has no linked findings")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "missing_finding_link", row.get("paths", []), errors, max_attempts)

    for module, paths in sorted(inferred.items()):
        if module not in coverage_by_module:
            errors.append(f"snapshot module {module} is not represented in coverage-matrix.json")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "coverage_gap", paths, errors, max_attempts)

    for module, row in sorted(coverage_by_module.items()):
        if row.get("status") in EXPLICIT_GAP_STATUSES:
            warnings.append(f"module {module} marked {row.get('status')}: {row.get('reason')}")
    return coverage_by_module


def evidence_path_exists(target_root: Path, relative_path: str) -> bool:
    if not relative_path:
        return False
    candidate = Path(relative_path)
    if candidate.is_absolute():
        return candidate.exists()
    return (target_root / relative_path).exists()


def module_paths(module, coverage_by_module, inferred_modules):
    row = coverage_by_module.get(module, {})
    paths = row.get("paths") or list(inferred_modules.get(module, []))
    return paths


def validate_findings(target_root, snapshot, coverage_by_module, run_state, findings, errors, warnings, repair_assignments, blocked_assignments, max_attempts):
    by_id = {}
    inferred = infer_modules(snapshot)
    for finding in findings:
        artifact_id = finding.get("artifact_id")
        if not artifact_id:
            errors.append(f"finding from {finding.get('_source')} missing artifact_id")
            continue
        if artifact_id in by_id:
            errors.append(f"duplicate finding artifact_id: {artifact_id}")
        by_id[artifact_id] = finding

        module = finding.get("module") or "unknown"
        if module != "unknown" and module not in coverage_by_module:
            errors.append(f"finding {artifact_id} references module {module} missing from coverage matrix")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "coverage_gap", module_paths(module, coverage_by_module, inferred), errors, max_attempts)

        evidence = finding.get("evidence") or []
        if not evidence:
            errors.append(f"finding {artifact_id} has no evidence")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "missing_evidence", module_paths(module, coverage_by_module, inferred), errors, max_attempts)
            continue

        strong_count = 0
        missing_paths = []
        evidence_types = set()
        for item in evidence:
            evidence_type = item.get("type")
            evidence_types.add(evidence_type)
            path = item.get("path")
            if evidence_type in STRONG_EVIDENCE_TYPES:
                strong_count += 1
            if not evidence_path_exists(target_root, path):
                missing_paths.append(path or "<missing path>")
        if missing_paths:
            errors.append(f"finding {artifact_id} evidence path not found: {', '.join(missing_paths)}")
            add_repair(repair_assignments, blocked_assignments, run_state, module, "invalid_evidence_path", module_paths(module, coverage_by_module, inferred), errors, max_attempts)

        if finding.get("confidence") == "high":
            shallow = False
            if strong_count < 2:
                errors.append(f"finding {artifact_id} is high confidence but has fewer than 2 strong evidence items")
                shallow = True
            if evidence_types <= {"documentation", "inference"}:
                errors.append(f"finding {artifact_id} is high confidence but only uses weak evidence")
                shallow = True
            if shallow:
                add_repair(repair_assignments, blocked_assignments, run_state, module, "shallow_analysis", module_paths(module, coverage_by_module, inferred), errors, max_attempts)

    for module, row in sorted(coverage_by_module.items()):
        if row.get("status") != "covered":
            continue
        for finding_id in row.get("findings", []):
            if finding_id not in by_id:
                errors.append(f"module {module} links missing finding {finding_id}")
                add_repair(repair_assignments, blocked_assignments, run_state, module, "missing_linked_finding", row.get("paths", []), errors, max_attempts)

    if not findings:
        errors.append("run has no findings artifacts")
        for module, row in sorted(coverage_by_module.items()):
            if row.get("status") == "covered":
                add_repair(repair_assignments, blocked_assignments, run_state, module, "missing_findings_artifact", row.get("paths", []), errors, max_attempts)


def validate_run(run_root: Path, max_attempts: int = DEFAULT_MAX_ATTEMPTS):
    errors = []
    warnings = []
    repair_assignments = []
    blocked_assignments = []
    snapshot_path = run_root / "snapshot" / "project-snapshot.json"
    coverage_path = run_root / "coverage" / "coverage-matrix.json"

    if not run_root.is_dir():
        return {
            "errors": [f"run root is not a directory: {run_root}"],
            "warnings": [],
            "repair_assignments": [],
            "blocked_assignments": [],
            "metrics": {},
        }
    run_state = load_run_state(run_root)
    if not snapshot_path.exists():
        errors.append("missing snapshot/project-snapshot.json")
        snapshot = {}
    else:
        snapshot = load_json(snapshot_path)
    if not coverage_path.exists():
        errors.append("missing coverage/coverage-matrix.json")
        coverage = {}
    else:
        coverage = load_json(coverage_path)

    target_root = infer_target_root(run_root, snapshot)
    coverage_by_module = validate_coverage(
        snapshot,
        coverage,
        run_state,
        errors,
        warnings,
        repair_assignments,
        blocked_assignments,
        max_attempts,
    )
    findings = collect_findings(run_root)
    validate_findings(
        target_root,
        snapshot,
        coverage_by_module,
        run_state,
        findings,
        errors,
        warnings,
        repair_assignments,
        blocked_assignments,
        max_attempts,
    )

    metrics = {
        "snapshot_file_count": len(snapshot.get("files", [])),
        "snapshot_module_count": len(infer_modules(snapshot)),
        "coverage_module_count": len(coverage_by_module),
        "finding_count": len(findings),
        "repair_assignment_count": len(repair_assignments),
        "blocked_assignment_count": len(blocked_assignments),
    }
    return {
        "errors": errors,
        "warnings": warnings,
        "repair_assignments": repair_assignments,
        "blocked_assignments": blocked_assignments,
        "metrics": metrics,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate explore-agent-team run artifacts for coverage and evidence depth.")
    parser.add_argument("--run-root", type=Path, required=True)
    parser.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS)
    args = parser.parse_args()

    result = validate_run(args.run_root.resolve(), max_attempts=args.max_attempts)
    payload = {
        "schema_version": "explore-agent-team.run-validation.v1",
        "status": "error" if result["errors"] else "ok",
        "errors": result["errors"],
        "warnings": result["warnings"],
        "repair_assignments": result["repair_assignments"],
        "blocked_assignments": result["blocked_assignments"],
        "metrics": result["metrics"],
    }
    print(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False))
    raise SystemExit(1 if result["errors"] else 0)


if __name__ == "__main__":
    main()
