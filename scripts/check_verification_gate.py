#!/usr/bin/env python3
"""Fail closed on incomplete, contradictory or stale Gate 4/5 evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


class GateError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise GateError(message)


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


NO_HASH = object()


def artifact(root, relative, expected=NO_HASH):
    require(isinstance(relative, str) and relative.strip(), "empty evidence path")
    path = (root / relative).resolve()
    require(not Path(relative).is_absolute() and root in path.parents,
            f"artifact is outside project: {relative}")
    require(path.is_file() and path.stat().st_size > 0, f"missing or empty artifact: {relative}")
    if expected is not NO_HASH:
        require(digest(path) == expected, f"artifact hash mismatch: {relative}")
    return path


def index(rows, key, label):
    require(isinstance(rows, list), f"{label} must be an array")
    result = {}
    for row in rows:
        value = row[key]
        require(isinstance(value, str) and value.strip() and value not in result,
                f"{label} has empty or repeated {key}: {value!r}")
        result[value] = row
    return result


def strings(values, label):
    require(isinstance(values, list) and all(isinstance(x, str) and x.strip() for x in values),
            f"{label} must be a list of nonempty strings")
    require(len(set(values)) == len(values), f"{label} contains duplicates")
    return set(values)


def baseline_hash(plan):
    baseline = {k: v for k, v in plan.items() if k not in ("metadata", "coverage_closure")}
    baseline["spec_path"] = plan["metadata"]["spec_path"]
    return json_hash(baseline)


def json_hash(value):
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def plan_checks(root, rows):
    cases = index(rows, "tc_id", "test plan")
    for tc, row in cases.items():
        artifact(root, row["file"], row["source_sha256"])
        require(strings(row["req_ids"], tc + " requirements"), f"{tc}: no requirements")
        checks = index(row["checks"], "check_id", tc + " planned checks")
        require(len(checks) >= 5, f"{tc}: fewer than five distinct checks")
        predicates = set()
        for check in checks.values():
            for field in ("requirement", "trigger", "expected", "checker", "deadline", "failure"):
                require(isinstance(check[field], str) and check[field].strip(),
                        f"{tc}: missing check {field}")
            predicate = (check["trigger"].strip(), check["expected"].strip())
            require(predicate not in predicates, f"{tc}: duplicate planned check predicate")
            predicates.add(predicate)
            require(check["requirement"] in row["req_ids"], f"{tc}: check requirement is not mapped")
            funcs = strings(check["functions"], tc + " check functions")
            require(funcs <= strings(row["functions"], tc + " functions"),
                    f"{tc}: check refers to an undeclared function")
    return cases


def load_plan(root, approved):
    plan = read(artifact(root, "schemas/selected_testplan.json"))
    meta = plan["metadata"]
    require(meta.get("quality_policy_version") == 2, "Gate 4 plan has no quality_policy_version=2; regenerate from the approved verification contract")
    if approved:
        require(meta["gate_4_approved"] is True, "Gate 4 is not approved")
    inputs = plan["baseline_inputs"]
    require({"schemas/final_config.json", "schemas/verification_contract.json", meta["spec_path"]}
            <= set(inputs), "plan does not bind spec, configuration and contract")
    for path, sha in inputs.items():
        artifact(root, path, sha)

    rows = list(index(plan["test_cases"], "tc_id", "base test list").values())
    require(all(type(row.get("selected")) is bool for row in rows), "missing explicit testcase selection")
    cases = plan_checks(root, [row for row in rows if row["selected"]])
    primary = strings(plan["primary_functions"], "primary functions")
    contract = read(artifact(root, "schemas/verification_contract.json"))
    require(contract["approval"]["status"] == "approved", "verification contract is not approved")
    require(primary and primary == strings(contract["primary_functions"], "contract primary functions"),
            "plan primary functions differ from the approved contract")
    coverage = set()
    integrated = 0
    for tc, row in cases.items():
        checks = index(row["checks"], "check_id", tc + " planned checks")
        for check in checks.values():
            coverage.update(check["functions"])
        if row["test_type"] == "combined":
            interaction = checks[row["interaction_check_id"]]
            require(len(set(interaction["functions"])) >= 2,
                    f"{tc}: interaction check maps to fewer than two functions")
            integrated += 1
    require(integrated >= 10, "fewer than ten selected integrated testcases")
    require(primary <= coverage, f"primary function gaps: {sorted(primary - coverage)}")

    shell = plan["compile_check"]
    require(shell["status"] == "pass" and type(shell["exit_code"]) is int and shell["exit_code"] == 0,
            "contract-shell compile is not successful")
    artifact(root, shell["log_file"], shell["log_sha256"])
    require(shell["sources"] == {tc: row["source_sha256"] for tc, row in cases.items()},
            "contract-shell evidence has a different testcase baseline")
    require(shell["baseline_inputs"] == inputs, "contract-shell evidence has different input hashes")

    extra = plan_checks(root, plan.get("coverage_closure", {}).get("test_cases", [])) if approved else {}
    require(not cases.keys() & extra.keys(), "coverage closure reuses a base testcase ID")
    if approved:
        require(meta["approved_baseline_sha256"] == baseline_hash(plan),
                "approved test plan changed after Gate 4")
    return plan, cases | extra


def receipt(root, row):
    return read(artifact(root, row["receipt"], row["receipt_sha256"]))


def check_gate5(root, final):
    plan, cases = load_plan(root, approved=True)
    report = read(artifact(root, "schemas/verification_report.json"))
    meta = report["metadata"]
    require(meta.get("quality_policy_version") == 2, "legacy report cannot authorize Gate 5; quality_policy_version=2 is required")
    require(meta["approved_baseline_sha256"] == plan["metadata"]["approved_baseline_sha256"],
            "report has a different Gate 4 baseline")
    quality = report["testcase_quality"]
    require(quality["status"] == "ready", "testcase quality is pending or on integrity hold")
    for incident in quality["incidents"]:
        require(incident["status"] == "resolved" and incident["fresh_run_ids"],
                "integrity incident is open or lacks a fresh run")
        for path in incident["preserved_evidence"]:
            artifact(root, path)
    reviewed_report = {**report, "metadata": {key: value for key, value in meta.items()
                       if key not in ("gate_5_approved", "approved_at", "approved_evidence_sha256")}}
    approval_hash = json_hash(reviewed_report)
    if final:
        rtm = read(artifact(root, "schemas/rtm.json"))
        require(meta["gate_5_approved"] is True and meta["approved_at"]
                and rtm["metadata"]["gate_5_approved"] is True,
                "explicit Gate 5 sign-off is missing")
        require(meta["approved_evidence_sha256"] == approval_hash, "Gate 5 evidence changed after sign-off")
    sim = report["sim_summary"]
    checked = index(quality["cases"], "tc_id", "quality evidence")
    results = index(sim["tc_results"], "tc_id", "simulation results")
    require(cases.keys() == checked.keys() == results.keys(),
            "planned, executed and reviewed testcase IDs differ")
    require(sim["total_tc"] == sim["pass"] == len(cases) and all(
        sim[field] == 0 for field in ("fail", "timeout", "sva_violations")),
        "simulation totals disagree with a clean full run")
    used_waveforms = set()
    used_runs = set()
    received_waveforms = set()
    dut_sha = digest(artifact(root, meta["dut_manifest"]))
    require(meta["dut_sha256"] == dut_sha, "DUT manifest hash mismatch")
    dut_files = read(artifact(root, meta["dut_manifest"]))
    require(isinstance(dut_files, dict) and dut_files, "empty DUT build manifest")
    for path, sha in dut_files.items():
        artifact(root, path, sha)
    for tc, planned in cases.items():
        row = checked[tc]
        result = results[tc]
        require(result["status"] == "pass" and result["sva_violations"] == 0
                and row["status"] == "effective", f"{tc}: test is failing or unqualified")
        baseline = receipt(root, result)
        run = baseline["run_id"]
        require(run and run not in used_runs, f"{tc}: duplicate or empty baseline run ID")
        used_runs.add(run)
        require(baseline["tc_id"] == tc and type(baseline["exit_code"]) is int
                and baseline["exit_code"] == 0 and baseline["source_sha256"] == planned["source_sha256"]
                and baseline["dut_sha256"] == dut_sha,
                f"{tc}: baseline receipt identity, source, DUT or exit status is wrong")
        artifact(root, baseline["log_file"], baseline["log_sha256"])
        recorded = index(baseline["checks"], "check_id", tc + " runtime receipt")
        summary = index(row["checks"], "check_id", tc + " check summary")
        expected = index(planned["checks"], "check_id", tc + " planned checks")
        require(recorded.keys() == summary.keys() == expected.keys(),
                f"{tc}: planned and executed checks differ")
        for ck, runtime in recorded.items():
            require(runtime["status"] == summary[ck]["status"] == "pass"
                    and type(runtime["observations"]) is int and runtime["observations"] > 0
                    and runtime["observations"] == summary[ck]["observations"],
                    f"{tc}/{ck}: required check did not pass with actual activity")
        waves = set()
        waveform_manifest = {}
        for wave in row["waveforms"]:
            path = artifact(root, wave["path"], wave["sha256"])
            require(path not in used_waveforms and wave["run_id"] == run
                    and wave["source_sha256"] == planned["source_sha256"]
                    and wave["build_sha256"] == baseline["build_sha256"]
                    and wave["configuration"] == baseline["configuration"]
                    and wave["seed"] == baseline["seed"], f"{tc}: shared or misbound waveform")
            used_waveforms.add(path)
            require(wave["sha256"] not in received_waveforms, f"{tc}: waveform content was reused")
            received_waveforms.add(wave["sha256"])
            waves.add(wave["sha256"])
            waveform_manifest[wave["path"]] = wave["sha256"]
        require(waveform_manifest == baseline["waveforms"], f"{tc}: waveform receipt differs from report")
        review = row["engineer_review"]
        require(waves and review and review["status"] == "approved"
                and review["reviewer_role"] == "hardware_verification_engineer"
                and review["reviewer"].strip() and review["date"].strip()
                and review["test_sha256"] == planned["source_sha256"]
                and strings(review["waveform_sha256"], tc + " reviewed waveforms") == waves,
                f"{tc}: missing or stale engineer review")
        fault = row["fault_evidence"]
        negative = receipt(root, fault)
        ck = fault["check_id"]
        require(fault["status"] == "detected" and fault["baseline_run_id"] == run
                and fault["negative_run_id"] == negative["run_id"]
                and negative["run_id"] and negative["run_id"] not in used_runs
                and negative["baseline_run_id"] == run and negative["baseline_dut_sha256"] == dut_sha
                and negative["tc_id"] == tc and negative["source_sha256"] == planned["source_sha256"]
                and type(negative["exit_code"]) is int and negative["exit_code"] != 0
                and negative["termination"] == "check_failure"
                and ck in expected and negative["failed_check_id"] == ck,
                f"{tc}: negative run does not demonstrate the planned checker")
        require(fault["method"] == "fault_injection" or
                (fault["method"] == "known_bad_observation" and fault["injection_limitation"].strip()),
                f"{tc}: invalid fault qualification method")
        used_runs.add(negative["run_id"])
        artifact(root, negative["log_file"], negative["log_sha256"])
    return approval_hash


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("gate4", "gate4-approved", "gate5", "delivery"))
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        if args.stage in ("gate4", "gate4-approved"):
            plan, _ = load_plan(root, approved=args.stage == "gate4-approved")
            print("approved_baseline_sha256=" + baseline_hash(plan))
        else:
            print("approved_evidence_sha256=" + check_gate5(root, final=args.stage == "delivery"))
    except (KeyError, OSError, TypeError, ValueError, AttributeError) as error:
        print(f"{args.stage}: BLOCKED: {error}", file=sys.stderr)
        return 1
    print(f"{args.stage}: evidence checks satisfied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
