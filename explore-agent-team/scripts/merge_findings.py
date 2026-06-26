#!/usr/bin/env python3
import argparse
import json
from collections import defaultdict
from pathlib import Path


def load_findings(paths):
    findings = []
    for path in paths:
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if isinstance(payload, list):
            findings.extend(payload)
        elif isinstance(payload, dict) and "findings" in payload:
            findings.extend(payload["findings"])
        elif isinstance(payload, dict):
            findings.append(payload)
        else:
            raise SystemExit(f"unsupported findings payload: {path}")
    return findings


def evidence_text(evidence):
    if not evidence:
        return "None"
    parts = []
    for item in evidence:
        path = item.get("path", "")
        kind = item.get("type", "evidence")
        note = item.get("note", "")
        parts.append(f"{kind}: {path}" + (f" ({note})" if note else ""))
    return "; ".join(parts)


def render(findings, warnings):
    by_module = defaultdict(list)
    for finding in findings:
        by_module[finding.get("module") or "unknown"].append(finding)

    lines = [
        "# Project Business Logic Report",
        "",
        "## Executive Summary",
        "",
        "This draft was generated from structured explore-agent-team findings. Review low-confidence claims and unknowns before treating it as final.",
        "",
        "## Module Details",
        "",
        "| Module | Business Responsibility | Key Entry Points | Depends On | Evidence | Confidence |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for module in sorted(by_module):
        module_findings = by_module[module]
        claims = "<br>".join(item.get("claim", "") for item in module_findings)
        evidence = "<br>".join(evidence_text(item.get("evidence", [])) for item in module_findings)
        confidence = ", ".join(sorted({item.get("confidence", "unknown") for item in module_findings}))
        lines.append(f"| {module} | {claims} | TBD | TBD | {evidence} | {confidence} |")

    lines.extend(["", "## Core Business Flows", ""])
    flows = [item for item in findings if item.get("artifact_type") == "business_flow"]
    if not flows:
        lines.append("No structured business flow artifacts were provided.")
    for flow in flows:
        lines.extend(
            [
                f"### {flow.get('name', flow.get('artifact_id', 'Unnamed Flow'))}",
                "",
                f"- Entry point: {flow.get('entry_point', 'Unknown')}",
                f"- Evidence: {evidence_text(flow.get('evidence', []))}",
                "",
            ]
        )

    lines.extend(["", "## Risks, Unknowns, And Follow-Up Questions", ""])
    unknowns = []
    for item in findings:
        unknowns.extend(item.get("unknowns", []))
    if warnings["missing_evidence"]:
        lines.append("- Some claims do not include evidence and require review.")
    for unknown in unknowns:
        lines.append(f"- {unknown}")
    if not unknowns and not warnings["missing_evidence"]:
        lines.append("- No unknowns were provided by findings.")

    lines.extend(["", "## Evidence Appendix", ""])
    for item in findings:
        lines.append(f"### {item.get('artifact_id', 'unnamed-artifact')}")
        lines.append("")
        lines.append(f"- Claim: {item.get('claim', item.get('name', ''))}")
        lines.append(f"- Confidence: {item.get('confidence', 'unknown')}")
        lines.append(f"- Evidence: {evidence_text(item.get('evidence', []))}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser(description="Merge structured explore-agent-team findings.")
    parser.add_argument("--input", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--warnings-output", type=Path)
    args = parser.parse_args()

    findings = load_findings(args.input)
    seen = set()
    duplicates = []
    missing_evidence = []
    for item in findings:
        artifact_id = item.get("artifact_id")
        if artifact_id in seen:
            duplicates.append(artifact_id)
        if artifact_id:
            seen.add(artifact_id)
        if not item.get("evidence"):
            missing_evidence.append(artifact_id or item.get("claim", "unnamed-artifact"))
    warnings = {
        "schema_version": "explore-agent-team.merge-warnings.v1",
        "duplicate_artifact_ids": duplicates,
        "missing_evidence": missing_evidence,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(findings, warnings), encoding="utf-8")
    if args.warnings_output:
        args.warnings_output.parent.mkdir(parents=True, exist_ok=True)
        args.warnings_output.write_text(json.dumps(warnings, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

