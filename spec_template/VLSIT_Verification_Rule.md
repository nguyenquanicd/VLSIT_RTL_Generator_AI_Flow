# VLSIT Default Verification Rules for Simulation, Formal Verification and Assertions (v3)

> **Purpose:** Default rules for simulation testbenches, formal verification, protocol assertions, bug fixing, regression and the analysis of failing checks in VLSIT projects. They complement `VLSIT_RTL_Design_Rule.md`, which covers design RTL only (SCP-01 of that file).
> **Repository:** https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
> **Tag `[NEW]`:** v2 adds independent authoring, functional testcase quality and evidence requirements. v3 adds formal verification in parallel with simulation (VER-21 to VER-25), the bug-fix and regression policy (VER-26 to VER-29), documents written for expert review (VER-30 to VER-33), the independent model (VER-36 to VER-38), the official model of external devices (VER-39 to VER-41) and the honesty rule (VER-34), aligned with the companion skills `vlsit-verification-generator` and `vlsit-formal-verification`.

## 0. How to apply this document (for AI agents)

- **MUST / MUST NOT** = mandatory. **SHOULD** = default; deviation needs a written reason in the testbench header or review notes.
- The rules do not change the phases, gates or approvals of any flow that uses them. A flow decides when verification code is written; these rules decide how it is written and judged.

## 1. Scope

- **SCOPE-01** Covers verification source sets: testbenches, bus functional models, reference models, protocol assertions, formal properties and assumptions, adapters and the logs of their runs. A rule that names a test applies to a formal property in the same way unless the rule says otherwise. Design RTL is covered by `VLSIT_RTL_Design_Rule.md`.

## 2. Sources of truth

- **VER-01** Every stimulus, expected value and check MUST be derived from the approved specification and from the exact standard revision and clause of each protocol on the ports, and MUST name the requirement ID or the clause it comes from (in its name or in a comment). It MUST NOT be derived from the behavior of the RTL.
- **VER-02** Plan, testcase, assertion and oracle authorship MUST occur in a clean context limited to the approved specification, incorporated protocol clauses, approved configuration and contract data traceable to those sources. Exclude DUT RTL and RTL-derived port lists, internal states, waveforms and inferred behavior. Use RTL separately for integration, execution and diagnosis. Return to clean authoring for revisions to intent. Report interface mismatches and obtain specification clarification when needed.
- **VER-03** When the specification and a standard conflict, or either is silent about a behavior the test needs, the test MUST NOT choose the behavior by itself. Record the open point and ask the designer.

## 3. Separation

- **VER-04** Verification code MUST be kept in its own source set and folders, outside the design file set and its `filelist.f`. The design rules (naming, `always_ff`, reset style, no delays, and so on) do not apply to it and the RTL rule check and RTL lint run on the design folder only.

## 4. Assertions

- **VER-05** Each protocol assertion MUST be named with the standard and clause (for example `APB-04 ... (IHI0024D 3.1, 4.1)`) or with the requirement ID, and MUST count how many times its antecedent was true (hits) and how many times its consequent failed (fails). The run prints this table.
- **VER-06** Assertions MUST sample at the active clock edge before the flip-flops of the design update. A simulator without concurrent assertions MAY implement them as clocked checks with the same sampling.
- **VER-07** A rule that binds the requester or the device checks that the stimulus is legal. When a test breaks such a rule on purpose (for example an orphan response or a wrong response code), the test MUST mask exactly that assertion for exactly that cycle through a named input and state it in the header. An assertion MUST NOT be removed or weakened to make a run pass.
- **VER-08** A check or assertion that reports a failure MUST make the process exit with a non-zero status. A test passes only when its checking logic and its exit status both pass.

## 5. Failing checks

- **VER-09** When a check or assertion fails, first read the clause or requirement it comes from, the RTL that drives the signals, the test (stimulus, expected value, assertion and masks) and the cycle trace. When this shows which of them is wrong, fix that one and say what was changed and why.
- **VER-10** When the cause is **not** clear, the agent MUST give the designer a detailed analysis and wait for the decision before changing the RTL or the test. The analysis has these parts:

| Part | Content |
|---|---|
| Failure | Test, check or assertion name, simulation time, seed, signal values and the cycle trace around it. |
| Specification says | The requirement ID or protocol clause, quoted, with file and section. |
| RTL does | File and lines that produce the observed behavior and what they do in these cycles. |
| Test does | Stimulus, expected value and assertion with file and lines, and how the expected value was derived. |
| Candidates | A. the RTL is wrong, B. the test is wrong, C. the specification is silent or contradictory: the evidence for and against each one. |
| Impact | What each candidate means for the design and for the other tests. |
| Options | What the designer can decide (fix the RTL, fix the test, clarify the specification) and the change each needs; a recommendation may be given and is marked as such. |

## 6. Strength of the testbench

- **VER-11** A testbench SHOULD be shown able to fail: on a copy of the RTL, inject bugs that match requirements (a rule not applied, a signal stuck, a phase one cycle late), run it and record which check or assertion caught each one. A bug nothing catches means a missing check or stimulus. Report how many bugs were injected, how many were caught, and which were equivalent to the original design. Never inject bugs into the delivered RTL.
- **VER-12** The report SHOULD state which standards, clauses and requirements the testbench was derived from, the seeds used, every failure with its decision, and what was not verified (formal proof, coverage, a protocol feature the stimulus does not drive).

## 7. Functional testcase design and Gate 4

- **VER-13** Deliver at least ten distinct executable integrated testcases. Each of the ten checks an interaction between two or more specified functions in one coherent sequence. Map every primary function to an executable check in a function-to-test-to-check matrix. Rank by risk and unique observations. Repeated seeds and cosmetic variants do not count. Ask the specification owner about gaps and keep Gate 4 open while the required suite is incomplete.
- **VER-14** Each testcase must have a structured source header with test ID, objective, requirements, ordered software or transaction flow, configuration and prerequisites, verification method, independent oracle, targeted defect and replay instructions. Implement at least five distinct functional checkpoints or assertions per case. Document each check ID, source requirement, trigger, expected observation, checker, deadline and failure condition. Count a checkpoint and its backing assertion once. Repeated hits, duplicate predicates and printed markers do not count.
- **VER-15** Reuse shared drivers, monitors and independent checkers, and isolate per-test state. At Gate 4 reconcile the function matrix, test sources, checks, selected cases and contract-shell compilation. Coverage-closure tests also follow VER-14 and the runtime evidence rules.

## 8. Runtime evidence and Gate 5

- **VER-16** Record activity and outcome per test and required check ID. Missing, skipped or vacuous checks block PASS and functional credit. Demonstrate fault detection for each testcase using a baseline and a controlled fault in a disposable copy or at the interface. If injection is technically infeasible, record why and use a known-bad observation exercising the same checker, or leave detection unqualified. Compile failures, crashes and unrelated timeouts do not qualify. Preserve existing per-requirement mutation thresholds where applicable.
- **VER-17** Prioritize the ten highest-risk cases. Save one native simulator waveform per delivered testcase, bound to test/run ID, configuration, seed and source/build hashes. Scope signals and time to show the interactions and required checks. Missing capture is an open gap. A named hardware verification engineer reviews each testcase source, actual result and every waveform. Record hashes, engineer identity, date, findings and disposition. Pending, rejected or disputed reviews block Gate 5.
- **VER-18** A demonstrated false PASS, fabricated evidence, any practice listed in VER-34, or a weak/vacuous case reported as effective puts verification on INTEGRITY_HOLD. Acknowledge the false claim, retract affected PASS, coverage and closure claims, preserve original evidence and require correction, fresh runs and engineer review before restoring claims. Transparently reported weak or unqualified cases remain open quality findings.

## 9. Retention and resource use

- **VER-19** Preserve the testbench, environment, reusable generators for cases and applicable environment components, generator inputs and manifest, commands, seeds, tool versions, environment-variable names and provisioning, logs, reports and waveforms. Keep test sources in src/tb and retain separate run outputs in work/sim/<run-id>. Use documented Make targets for EDA runs. A replay uses a new run ID and preserves historical evidence.
- **VER-20** Set RAM and disk budgets, begin with one concurrent job and raise limits only with measured headroom. Record peak RAM, artifact sizes and capture scope. Stop or reschedule when resource limits are exceeded and preserve evidence. Use scoped captures and verified lossless compression when needed.

## 10. Formal verification in parallel with simulation `[NEW]`

- **VER-21** Formal verification is a separate branch of the flow (`/formal_verification`, procedure of the companion skill `vlsit-formal-verification`). Its plan, properties, assumptions and covers MUST be written from the approved specification, the incorporated protocol clauses and the approved configuration only, in the clean context of VER-02, and each one names its requirement ID or clause.
- **VER-22** The formal test plan states, per requirement: the claim, the properties, the assumptions with their source, the covers that show the behavior can happen, the expected result (full proof or bounded depth with the reason for the depth) and the requirements left to simulation with the reason. Properties use only the keywords of the profile of the formal tool that the user supplied. Nothing runs on the design before the user approves the formal plan (Gate 3c).
- **VER-23** After Gate 3c and DUT integration, formal runs and simulation runs proceed as two independent branches. Neither waits for the other or is skipped because the other passed. When the agent can run background jobs or sub-agents, it runs them concurrently with separate Make targets (`formal`, `test`/`regress`) and separate run directories; otherwise it interleaves them. Gate 5 needs the results of both branches.
- **VER-24** A formal result is reported exactly as the tool gives it: proven, failed with a counterexample trace, bounded to depth N, or not run with the reason. A proof whose covers were never reached, or whose antecedent is never active, is vacuous and is not evidence. A missing tool is reported as not run, never as proven.
- **VER-25** A counterexample is a verification failure and is analyzed under VER-09 and VER-10 like a failing test. A property or assumption is not weakened, removed or masked to remove a counterexample; a change to it needs a triage record and the user's approval. Formal work never edits the design RTL; a design fix follows VER-26.
- **R-053 (companion formal skill)** Prove or cover DUT behavior under documented top-level environment constraints. Do not force or assume internal DUT signals to obtain proof or cover. For an unavoidable diagnostic, analyze the signal, alternatives and effect on reachability and proof, then ask the user for a decision before applying it. Retain the approved diagnostic separately. It cannot supply proof, activation, coverage or Gate 5 evidence.

## 11. Bug fixing and regression `[NEW]`

- **VER-26** After a bug is fixed (in the RTL, the test, an assertion, a formal property or an assumption), rerun only the test(s) or formal property(ies) that exposed the bug, with the same seed and configuration, to show that the failure is gone. Do not run the regression after a fix. Record the bug ID, the failing run ID, the fix, the retest run ID and its result. If the retest still fails, the bug stays open.
- **VER-27** After a retest passes, continue with the plan: write and run the next planned tests and formal properties in plan order. Tests that passed before a fix are not rerun at that point; mark their earlier PASS as `stale` when the fix touched a file they use. A stale PASS is not sign-off evidence.
- **VER-28** Run the full regression, meaning every planned test in the testlist and every planned formal property, once, only after every planned test and property has been written and run at least once and every known bug has a passing retest. The regression has a round number and its own run IDs.
- **VER-29** When the regression finds a failure, analyze it under VER-09 and VER-10, fix it, retest only the failing test or property under VER-26, finish any plan work left, then run the full regression again as the next round. Gate 5 evidence comes only from the last full regression round, which must start after the last fix and pass completely. Earlier per-test runs and retests are history, not sign-off evidence.

## 12. Documents for expert review `[NEW]`

Every document below is read by a human verification expert. Write it so that the reader can check each statement against a file, a line, a log or a waveform without asking the author.

- **VER-30** The verification environment document (`docs/verification_environment.md`) describes, before tests are run: the strategy and the method of each requirement (simulation, formal or both) with the reason; a figure of the environment (DUT, adapter, drivers, monitors, reference model, scoreboard, assertions, formal wrapper) and a figure of the testbench structure, each with a legend; one entry per component (file, role, inputs and outputs, what it checks, what it cannot detect); how a test is written and run (Make targets, seeds, configurations); and how correctness is ensured (oracles and their blind spots). After the last regression it is updated to the as-built state.
- **VER-31** The test plan description gives, per test or formal property: ID, objective, requirement IDs and clauses, ordered stimulus or software flow, configuration, the checks with their expected observations and failure conditions, the targeted defect, and the status (planned, written, passed, failed, stale, in final regression).
- **VER-32** Each bug has a record (`BUG-NN`) in `docs/bug_report.md` and in the report JSON: the test or property and run ID that exposed it, seed and configuration, the first failing check with time and values, the specification clause or requirement, the root cause with `file:line` of the RTL, test or property, the category (`dut`, `testbench`, `specification`, `environment`, `tool`), the fix with the changed files and lines and why it is correct, the retest run ID and result, and the regression round that confirmed it. An AI hypothesis is labeled as such until a human confirms it.
- **VER-33** The verification report states, in this order: what was verified and with which method, the run history (per-test runs, retests and regression rounds), the final regression result, each bug with its status, what was not verified and why, and the exact commands to replay the final regression. Every number in the report is traceable to a run receipt or log.

- **VER-35** Simulation always produces a code-coverage report, `docs/coverage_report.md`, measured on the final regression round of VER-28 with the coverage-instrumented Make target; a coverage target is optional, the report is not. It states the simulator and version, the command, the DUT scope (testbench and assertions excluded) and, for every metric the simulator supports (line or statement, branch, condition or expression, toggle, FSM state and transition), the covered and coverable counts and the percentage, merged and per instance. It lists every uncovered item with its analysis: reachable and needs a test (with the planned test), unreachable in the approved configuration (with the specification or parameter reason), or excluded (with the reason and the reviewer). Metrics are never averaged together, and code coverage is reported apart from requirement coverage, functional coverage and mutation score. A human verification engineer reviews the report and records the decision on the coverage level (accepted, or more tests required with the items to cover), with name, date and comment, in `code_coverage.engineer_review` of the report JSON. Gate 5 is not approved without an accepted decision on the coverage of the last round. If the simulator cannot measure coverage, stop and ask the user for a simulator that can; a missing coverage report is never reported as complete.

## 13. Independent model `[NEW]`

- **VER-36** Every verification environment contains at least one self-written verification model, derived from the approved specification or the protocol standard (VER-01), that computes the expected behavior and is compared with the DUT. Every DUT interface and every end-to-end function is covered by such a model. An expected value calculated from the specification stays valid for a directed check, but does not replace the model of that interface or function. An environment in which two RTL designs, or two instances of one design, only exchange traffic with each other is not verification, and its runs earn no PASS. The test plan names the model of each interface and function.
- **VER-37** The model shares nothing with the design: it does not instantiate, import, include, copy or translate RTL of the DUT or its peer, and does not read internal DUT signals to form an expected value.
- **VER-38** Every difference between the model and the RTL is recorded as a failure. When the specification does not clearly decide which side is right, keep **both** unchanged and give the user the VER-10 analysis, which then also states the first difference, the behavior of each side, the arguments for each side, and the change and impact of fixing the RTL, fixing the model or clarifying the specification. The user chooses; record the decision with name, date and reason. Gate 5 stays closed while such a difference is open.

### 13.1 Official model of an external device `[NEW]`

- **VER-39** Before writing a model of an external device that the DUT connects to (flash, RAM, camera sensor, PHY, codec), search for the simulation model published by the manufacturer of that part or by the body that owns its standard. The test plan records for each device the part number, every source searched with date and result, and the model used. A DUT without an external device states so. Without network access, give the user the list of sources to search and record the device as not searched, never as "no model exists". A self-written device model is used only when no official model is found or usable, with the reason.
- **VER-40** A usable official model is integrated as the device that the DUT talks to: unmodified (adaptation goes into a wrapper), with its own timing checks enabled and with the speed grade and configuration of the target part; a timing violation it reports fails the test. A simulator that ignores the timing checks of the model is recorded as a limitation. The official model does not replace the self-written model of VER-36, which still monitors the interface and judges the DUT. When the official model deviates from a clear datasheet, do not edit it: record the clause and report it to the user. When the datasheet is not clear, apply VER-38.
- **VER-41** Do not download a third-party model, accept its terms, or place its files in a repository or delivery without the user's agreement and a license that allows it. Record source, version, license, redistribution status and approval. When redistribution is not allowed or unknown, keep the files outside version control; a run without them is not run, never PASS.

## 14. Honesty `[NEW]`

- **VER-34** The following are integrity violations and are reported as integrity incidents under VER-18, never hidden: a test or property that checks nothing or always passes; an expected value copied from the DUT output or from RTL; a `force`, `release`, `$deposit` or similar override of a design signal to make a check pass; an assertion, check, property or assumption removed, weakened, masked or disabled to make a run pass without an approved triage record; a PASS printed without a check behind it or with the exit status ignored; a log, receipt, waveform or report edited, reused from another run or written without running the tool; a skipped, timed-out, not-run or stale test counted as passed; a bounded or vacuous formal result reported as proven; coverage numbers that do not come from the tool's report of the final round, or an uncovered item hidden by an exclusion without a reason; and a regression claimed without its run IDs. Expert reviewers audit tests, simulations and reports for these practices; any found is extracted and counted in the evaluation of the model that produced it. When a limitation exists, state it plainly: an honest open gap is not a violation.
