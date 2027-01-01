#!/usr/bin/env python3
"""Fail closed on incomplete, contradictory or stale Gate 4/5 evidence."""

import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess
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


def capability_source(root, spec_path):
    spec = artifact(root, spec_path)
    if spec.suffix.lower() != ".md":
        return None
    text = spec.read_text(encoding="utf-8-sig")
    label = "**Capability contract:**"
    declarations = [line.strip() for line in text.splitlines() if line.strip().startswith(label)]
    if not declarations:
        return None
    require(len(declarations) == 1, "R-093: expected one Capability contract link")
    match = re.fullmatch(r"\*\*Capability contract:\*\*\s*\[[^\]]+\]\(([^)]+)\)", declarations[0])
    require(match is not None, "R-093: invalid Capability contract link")
    relative = Path(spec_path).parent / match[1].strip()
    require(not relative.is_absolute() and relative.suffix.lower() == ".json", "R-093: expected project CSR JSON")
    return artifact(root, relative.as_posix())


def check_capability_signoff(root, spec_path, checker=None):
    source = capability_source(root, spec_path)
    if source is None:
        return None
    if checker is None:
        location = Path("vlsit-rtl-generator/scripts/vlsit_capability_check.py")
        candidates = [Path.home() / folder / "skills" / location for folder in (".agents", ".claude", ".codex")]
        checker = next((path for path in candidates if path.is_file()), None)
    require(checker is not None and checker.is_file(), "R-110: install the companion vlsit-rtl-generator skill")
    command = [sys.executable, "-B", str(checker), str(source)]
    evidence = None
    if read(source)["capabilities"]["mode"] != "none":
        evidence = artifact(root, "schemas/capability_results.json")
        command.extend(["--results", str(evidence)])
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    require(result.returncode == 0, "R-093/R-110: " + (result.stderr or result.stdout).strip())
    return digest(evidence) if evidence is not None else None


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
    source = capability_source(root, meta["spec_path"])
    if source is not None:
        require(source.relative_to(root).as_posix() in inputs, "R-093: capability contract is missing from the Gate 4 baseline")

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


def utc(value, label):
    require(isinstance(value, str) and value.strip(), f"{label} has no UTC time")
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as error:
        raise GateError(f"{label} time {value!r} is not ISO-8601") from error


def check_formal_signoff(root, formal):
    """R-053 diagnostic results cannot be used as proof or activation evidence."""
    require(formal.get("signoff_eligible", True) is True, "R-053: formal summary is diagnostic only")
    diagnostic_ids = strings(formal.get("diagnostic_run_ids", []), "formal diagnostic run IDs")
    properties = formal.get("properties") or []
    for prop in properties:
        pid = prop["property_id"]
        require(prop.get("signoff_eligible", True) is True and str(prop.get("status", "")).lower() != "diagnostic"
                and prop.get("run_id") not in diagnostic_ids, f"R-053: formal property {pid} uses a diagnostic run")
        if "result_artifact" in prop:
            ref = prop["result_artifact"]
            data = read(artifact(root, ref["path"], ref["sha256"]))
            require(data.get("signoff_eligible", True) is True and "constraint_exception" not in data
                    and all(str(row.get("status", "")).upper() != "DIAGNOSTIC" for row in data["results"]),
                    f"R-053: raw formal evidence for {pid} is diagnostic only")


def check_regression(report, planned_tcs):
    """Quality policy 3 (VER-26 to VER-29): Gate 5 evidence comes from the last full regression round,
    which starts after the last bug fix and passes completely; every bug has a passing retest.
    Returns (tc_run_ids, property_run_ids, round) of the last round."""
    rounds = report["regression_rounds"]
    require(isinstance(rounds, list) and rounds, "no full regression round is recorded (VER-28)")
    numbers = [r["round"] for r in rounds]
    require(len(set(numbers)) == len(numbers), "regression round numbers repeat")
    last = max(rounds, key=lambda r: r["round"])
    require(last["result"] == "pass" and not last.get("failures"),
            f"last regression round {last['round']} did not pass completely (VER-29)")
    started = utc(last["started_utc"], f"regression round {last['round']}")
    require(utc(last["finished_utc"], f"regression round {last['round']}") >= started,
            f"regression round {last['round']} finishes before it starts")
    tc_runs = last["tc_run_ids"]
    require(isinstance(tc_runs, dict) and set(tc_runs) == set(planned_tcs),
            f"regression round {last['round']} does not run exactly the planned testcases")
    prop_runs = last["property_run_ids"]
    require(isinstance(prop_runs, dict), "property_run_ids must be an object")
    run_ids = list(tc_runs.values()) + list(prop_runs.values())
    require(all(isinstance(r, str) and r.strip() for r in run_ids) and len(set(run_ids)) == len(run_ids),
            f"regression round {last['round']} has empty or repeated run IDs")
    for bug in report["bug_fixes"]:
        label = bug["bug_id"]
        require(bug["status"] == "closed", f"{label} is not closed")
        require(bug["retest_result"] == "pass" and strings(bug["retest_run_ids"], label + " retest runs"),
                f"{label} has no passing targeted retest (VER-26)")
        require(utc(bug["fixed_utc"], label) < started,
                f"{label} was fixed after regression round {last['round']} started; run a new round (VER-29)")
        require(not set(bug["retest_run_ids"]) & set(run_ids),
                f"{label}: a targeted retest run is reused as regression evidence")
        require(bug.get("ai_hypothesis") is not True, f"{label}: root cause is still an unconfirmed AI hypothesis")
    formal = report.get("formal_summary") or {}
    diagnostic_ids = strings(formal.get("diagnostic_run_ids", []), "formal diagnostic run IDs")
    require(not diagnostic_ids.intersection(run_ids), "R-053: a diagnostic run is used in final regression")
    props = formal.get("properties") or []
    if props or prop_runs:
        require(formal.get("gate_3c_approved") is True, "formal properties ran without Gate 3c approval")
        ids = index(props, "property_id", "formal properties")
        require(set(ids) == set(prop_runs), f"regression round {last['round']} does not run exactly the formal properties")
        for pid, prop in ids.items():
            require(prop["status"] in ("proven", "bounded"), f"formal property {pid} is {prop['status']}")
            require(prop["status"] != "bounded" or (isinstance(prop.get("depth"), int) and prop["depth"] > 0),
                    f"formal property {pid} is bounded without a depth")
            require(prop.get("cover_status") == "reached", f"formal property {pid} has no reached cover (vacuous)")
            require(prop.get("run_id") == prop_runs[pid] and prop.get("regression_round") == last["round"],
                    f"formal property {pid} result is not from the last regression round")
    return tc_runs, prop_runs, last["round"]


def check_coverage(root, report, last_round):
    """Quality policy 3 (VER-35): a code-coverage report of the last regression round, every uncovered item
    analyzed, and the coverage level accepted by a human verification engineer."""
    cov = report.get("code_coverage") or {}
    require(cov.get("status") in ("baseline_only", "target_met"),
            f"code coverage status is {cov.get('status')!r}; a measured report is required (VER-35)")
    require(cov.get("regression_round") == last_round,
            f"code coverage is not from the last regression round {last_round}")
    artifact(root, cov.get("report_file") or "")
    metrics = cov.get("metrics") or []
    require(metrics, "code coverage report has no metric table")
    for row in metrics:
        covered, coverable = row["covered"], row["coverable"]
        require(0 <= covered <= coverable, f"coverage metric {row['metric']} has covered > coverable")
        require(coverable == 0 or abs(row["pct"] - 100.0 * covered / coverable) < 0.01,
                f"coverage metric {row['metric']} percentage does not match its counts")
    for item in cov.get("uncovered_items") or []:
        require(item["analysis"] == "reachable_test_needed" or (item.get("reason") or "").strip(),
                f"uncovered item {item['item']} is {item['analysis']} without a reason")
    review = cov.get("engineer_review") or {}
    require(review.get("decision") == "accepted" and (review.get("reviewer") or "").strip()
            and (review.get("reviewed_at") or "").strip(),
            "a human verification engineer has not accepted the coverage level (VER-35)")


def check_logic_depth(report):
    """Every measured combinational depth is within the specification limit (PPA-001a)."""
    for row in (report.get("synth_sign_off") or {}).get("logic_depth") or []:
        measured = row.get("measured_levels")
        require(measured is not None, f"logic depth of clock {row['clock']} was not measured")
        require(measured <= row["max_levels"],
                f"clock {row['clock']}: logic depth {measured} exceeds the limit {row['max_levels']}")


def check_gate5(root, final):
    plan, cases = load_plan(root, approved=True)
    report = read(artifact(root, "schemas/verification_report.json"))
    meta = report["metadata"]
    check_formal_signoff(root, report.get("formal_summary") or {})
    version = meta.get("quality_policy_version")
    require(version in (2, 3), "legacy report cannot authorize Gate 5; quality_policy_version 2 or 3 is required")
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
    capability_hash = check_capability_signoff(root, plan["metadata"]["spec_path"])
    approval_hash = json_hash({"report": reviewed_report, "capability_results_sha256": capability_hash}
                              if capability_hash is not None else reviewed_report)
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
    final_runs = None
    if version == 3:
        final_runs, _, last_round = check_regression(report, cases)
        check_coverage(root, report, last_round)
        check_logic_depth(report)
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
        require(final_runs is None or run == final_runs[tc],
                f"{tc}: baseline receipt is not from the last full regression round (VER-29)")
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
