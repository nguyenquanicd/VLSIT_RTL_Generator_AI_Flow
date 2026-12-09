# Phase 5b · RTL Code Coverage — /code_coverage

## User decisions

Follow `.agents/skills/decision_prompt_standard.md` for every choice. Show the measured baseline before asking the user to set a target. Explain the metric, denominator, scope, uncovered points, valid options, trade-offs, an example, and the best-supported recommendation. Do not treat an example percentage as an approved target.

Phase 5 always measures code coverage and writes `docs/coverage_report.md` (VER-35); this command does that measurement and, when the user sets a target, the closure loop. A human verification engineer approves the coverage level before Gate 5.

## Evidence and scope

- Read current `work/sim_results.json` and logs when called inside Phase 5, plus `schemas/verification_report.json`, `schemas/selected_testplan.json`, approved `schemas/verification_contract.json`, `schemas/final_config.json`, `schemas/structured_spec.json`, and `schemas/rtm.json`. Prefer the current run over an older report. Reuse an existing coverage result only if RTL/configuration, test plan, simulator, and coverage settings match. Requirement coverage and mutation score are not code coverage.
- Measure the elaborated synthesizable DUT RTL hierarchy. Exclude testbench and SVA from the DUT code-coverage denominator. State per-instance or merged scope, metric, covered/coverable denominator, exclusions, simulator/version, and evidence paths. Do not combine unlike metrics into one percentage.
- Measure every metric the installed simulator supports, for example line/statement, branch, condition/expression, toggle, and FSM coverage. A target, if any, applies to one metric the user names; recommend line/statement as the easiest first metric to interpret, but do not invent a threshold. If the simulator cannot measure coverage, stop and ask the user for one that can (for example Verilator with `--coverage`, or a commercial simulator); do not report the coverage step as done.
- If the preceding regression was not coverage-instrumented, rerun its unchanged approved test plan with instrumentation before asking for the target. Never estimate a baseline.

## One Makefile for all test runs

- Keep one canonical `<design-root>/Makefile` for testbench compile, individual tests, regression, coverage instrumentation/merge/report, and reruns for coverage closure. Create it if missing; otherwise extend the existing file. Put every tool invocation in its documented recipe; do not run equivalent commands directly or create per-step runner scripts.
- Provide a `help` target documenting targets, required variables, tool/version assumptions, inputs, and outputs. Provide at least `tb-compile`, `test`, `regression`, `coverage-baseline`, `coverage-regression`, and `coverage-report`, and expose `COVERAGE_MAX_ROUNDS` (default 5). `make -n <target>` must display the commands to be executed.
- Run targets from the design root and record the target, variables, exit status, log/report paths, and tool versions. Spell out compiler, simulator, coverage-instrumentation, merge, and report-tool invocations in the Makefile recipe; do not hide EDA execution inside helpers or runner scripts. A visible helper may process report data only and must be kept in the project.

## Baseline, target, and closure

1. Reuse or run the approved baseline regression through the Makefile. Save raw coverage data and logs under `work/coverage/`.
2. Show the measured percentage, metric, numerator/denominator, scope, simulator/version, uncovered-point summary, and functional test result before asking for a target. If the baseline regression has any functional failure, stop closure and diagnose it before asking for a target. Explain that line/statement coverage measures eligible DUT code points reached by simulation; it differs from REQ-ID coverage, functional coverage, and mutation score.
3. Ask for a target from 0–100% for the measured metric, or let the user continue without a target. If the user wants another supported metric, measure and show its baseline first; never translate percentages between metrics. Example: 60% means at least 60% of the declared coverable points in that metric and scope. Recommend line/statement as the easiest initial metric to interpret. Recommend a threshold only when project requirements or evidence support it; there is no universal threshold. If the user already supplied the target and metric, show the baseline and continue without asking them to repeat it.
4. For uncovered points, RTL may be used only to locate structural gaps. Derive legal stimulus and expected behavior from the approved verification contract and its specification/configuration/exact-standard sources. Never use RTL behavior as the golden result. If no contract-backed test can cover a point, request clarification or mark it unreachable/excluded only with evidence and user review.
5. Generate only tests for specified legal behavior. Save each as a persistent SystemVerilog file in `src/tb/tests/`, with unique TC-ID, REQ-ID/standard-clause trace, deterministic seed where applicable, and a failing check. Preserve the Gate 4-approved `test_cases` array; append closure tests under `coverage_closure.test_cases` in `schemas/selected_testplan.json`, including the user-selected metric/target, uncovered code point, and specification clause. Add each test to `src/tb/filelist_tb.f` and register it with the testbench dispatcher so `make test TC=<TC-ID>` can select it; Makefile regression targets run both base and coverage-closure tests. Never use ephemeral or in-memory tests.
6. After each addition, compile and run only the new test (`make test TC=<TC-ID>` with coverage), merge its coverage with the baseline database, and create a report using only Makefile targets; do not rerun the full suite after each addition (VER-26, VER-27). Count a new test's coverage only after its functional checks pass. When the closure loop ends, the full suite, base and closure tests together, runs once as the next regression round of VER-28, and its merged coverage is the final measured result. Keep each round's log and report.
7. Continue until target reached, five closure rounds, or two consecutive rounds add no coverable points. After each round, show the user persisted TC-IDs/files, specification trace, Make targets, and measured change. Do not weaken checks, change the target, suppress points, or modify RTL just to raise coverage. A functional failure is a verification failure and exits this loop for spec-based diagnosis.
8. If unmet, show the remaining gap and ask whether to revise the target, clarify missing specification, or stop with target unmet. Never report an unmet target as pass. Gate 5 remains unapproved while a selected mandatory target is unmet.

## Coverage report and engineer review

Write `docs/coverage_report.md` from the coverage database of the final regression round (VER-35), for a human verification engineer:
1. Summary table: per metric, covered / coverable and percentage, merged; the target and its status where one was set; the regression round and the run IDs it comes from.
2. Per-instance table of the DUT hierarchy with the same metrics.
3. Uncovered items, one row each: file:line or signal/state, metric, analysis (`reachable: test needed` with the planned TC-ID, `unreachable` with the specification or parameter reason, `excluded` with the reason and reviewer), and status.
4. Scope and exclusions, simulator and version, Make targets and commands to reproduce, paths of the raw database and tool reports.
5. A review block for the engineer: decision (`accepted` or `more tests required` with the items), name, date, comment.

Show the report to the user and ask the engineer for the decision; record it in `code_coverage.engineer_review`. If more tests are required, add them through steps 4 to 6 of the closure loop and measure again on the next regression round. Never fill in the engineer's decision yourself.

## Outputs

- Keep tests under `src/tb/tests/`, update plan and file list, and keep raw databases, per-round logs, and merged reports under `work/coverage/`.
- Update `schemas/verification_report.json` with status (`baseline_only`, `target_met`, or `target_unmet`; `not_supported` blocks Gate 5 and `not_requested` is only for historical reports), the per-metric table `metrics`, the `report_file` `docs/coverage_report.md`, the `regression_round`, the `uncovered_items`, the `engineer_review`, metric, baseline/final/target percentages, covered/coverable counts, scope/exclusions, simulator/version, added TC-IDs and source-file paths, iteration count, and evidence paths. Preserve functional simulation and mutation results separately.
- Report the final measured result, target status, all generated testcase paths, and the Makefile targets the user can run to reproduce compile, regression, and coverage.

Keep structural diagnosis separate from authoring. Pass specification-backed obligations to a clean VER-02 authoring context. Apply VER-14 and VER-16 to VER-18 to closure cases. Report structural hits separately from functional credit and submit new evidence for engineer review. See spec_template/VLSIT_Verification_Rule.md.

After changing the selected cases or evidence, invalidate any Gate 5 approval in both the verification report and RTM. Reconcile base and coverage-closure evidence using the shared Gate 5 checker.
