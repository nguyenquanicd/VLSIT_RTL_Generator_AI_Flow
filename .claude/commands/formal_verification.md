# Phase 5F: Formal verification — /formal_verification

Plan and run formal verification of the DUT as a branch that runs in parallel with simulation (`/verification`). Present the formal results for Gate 5 together with the simulation results. Only the user can approve Gate 3c and Gate 5.

## Companion skill

Follow the procedure of the companion skill `vlsit-formal-verification` (repository `VLSIT_CODEX_CLAUDE_SKILLS`, installed under `~/.claude/skills/` or `~/.codex/skills/`): specification review, standards compliance, test plan, SVA limited to the keywords of the tool profile, approval, execution and report. This command adds the flow integration: gates, parallel execution, the bug-fix and regression policy and the Gate 5 records. When this command and the skill differ, this command wins for flow integration and the skill wins for formal method. If the skill is not installed, say so, offer to install it, and meanwhile apply the steps below as the minimum.

## Sources and preflight

Require approved Gate 1 requirements, Gate 2 configuration and Gate 3a verification contract. Read spec_template/VLSIT_Verification_Rule.md and apply VER-02, VER-09, VER-10 and VER-21 to VER-34. The formal plan, properties, assumptions and covers are written from the approved specification, the exact protocol clauses and the approved configuration only, in a clean context without DUT RTL (VER-02, VER-21). RTL is read only to bind the formal wrapper to the DUT ports, to check the tool profile against the RTL constructs, and to diagnose a counterexample.

Ask the user for the formal tool, its version and licence setup; never pick a tool on the user's behalf. Use the tool profile of the companion skill (for example `q3aformal`); another tool needs its own profile first. Add `formal` (all properties), `formal-prop PROP=<id>` (one property) and `formal-regress` targets to the single design-root Makefile, with help text for tool, version, inputs and outputs.

## Procedure

1. **Plan (may start right after Gate 3a, in parallel with `/sva_generator` and `/tb_generator`).** Review the specification for formal blockers, select the requirements suited to formal (control logic, protocol rules, FIFO and counter invariants, arbitration, safety and liveness with bounds) and write `docs/formal_test_plan.md` under VER-22: per requirement the claim, properties, assumptions with source, covers, expected result and depth, and the requirements left to simulation with the reason. Keep the requirement method consistent with `schemas/verification_contract.json`; a disagreement is raised to the user, not resolved silently.
2. **Write the properties** under `src/formal/` in a wrapper bound to the DUT ports, labeled with REQ-ID and clause, using only keywords of the active tool profile. Compile them with the tool before calling them ready.
3. **Gate 3c.** Show the plan, the property list, the assumptions and the compile result. Nothing runs on the DUT before the user approves Gate 3c. Record the approval in `schemas/formal_plan.json` with the plan and property hashes.
4. **Run in parallel with simulation (VER-23).** After Gate 3c and DUT integration, run the planned properties in plan order through `make formal-prop PROP=<id>` in `work/formal/<run-id>/`, while `/verification` runs simulation tests. Do not wait for simulation, and do not stop formal because a simulation test failed. Record each result exactly as the tool reports it (VER-24), with the cover status and the run ID.
5. **Counterexample and bug fix.** Analyze each counterexample under VER-09 and VER-10 and write a `BUG-NN` record (VER-32) shared with the simulation branch. After a fix, rerun only the property that failed (and the simulation test, if one also exposed the bug) under VER-26; do not run the regression. Then continue with the next planned property (VER-27). Never weaken a property or assumption to remove a counterexample without a triage record and user approval (VER-25).
6. **Final regression.** When every planned property has run at least once and every bug has a passing retest, take part in the single full regression of VER-28: `make formal-regress` runs every planned property in the same regression round as the simulation testlist. A failure starts the loop of VER-29.
7. **Report.** Update `docs/formal_report.md` and `formal_summary` in `schemas/verification_report.json`: per property the requirement, status, depth, cover result, run ID, trace file and regression round; the bugs found by formal; the requirements not proven and why; and the exact Make targets. Merge the summary into the Gate 5 dashboard of `/verification`.

## Integrity

A not-run, bounded or vacuous result is never reported as proven. Formal runs never edit the design RTL; mutation used to qualify a property runs on a copy and is not proof. The integrity rule VER-34 applies: expert reviewers audit the plan, properties, assumptions and logs.
