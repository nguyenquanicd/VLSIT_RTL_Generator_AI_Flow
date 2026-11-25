# VLSIT Default Verification Rules for Simulation Testbenches and Assertions (v2)

> **Purpose:** Default rules for simulation testbenches, protocol assertions and the analysis of failing checks in VLSIT projects. They complement `VLSIT_RTL_Design_Rule.md`, which covers design RTL only (SCP-01 of that file).
> **Repository:** https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
> **Tag `[NEW]`:** v2 adds independent authoring, functional testcase quality and evidence requirements.

## 0. How to apply this document (for AI agents)

- **MUST / MUST NOT** = mandatory. **SHOULD** = default; deviation needs a written reason in the testbench header or review notes.
- The rules do not change the phases, gates or approvals of any flow that uses them. A flow decides when verification code is written; these rules decide how it is written and judged.

## 1. Scope

- **SCOPE-01** Covers verification source sets: testbenches, bus functional models, reference models, protocol assertions, adapters and the logs of their runs. Design RTL is covered by `VLSIT_RTL_Design_Rule.md`.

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
- **VER-18** A demonstrated false PASS, fabricated evidence or a weak/vacuous case reported as effective puts verification on INTEGRITY_HOLD. Acknowledge the false claim, retract affected PASS, coverage and closure claims, preserve original evidence and require correction, fresh runs and engineer review before restoring claims. Transparently reported weak or unqualified cases remain open quality findings.

## 9. Retention and resource use

- **VER-19** Preserve the testbench, environment, reusable generators for cases and applicable environment components, generator inputs and manifest, commands, seeds, tool versions, environment-variable names and provisioning, logs, reports and waveforms. Keep test sources in src/tb and retain separate run outputs in work/sim/<run-id>. Use documented Make targets for EDA runs. A replay uses a new run ID and preserves historical evidence.
- **VER-20** Set RAM and disk budgets, begin with one concurrent job and raise limits only with measured headroom. Record peak RAM, artifact sizes and capture scope. Stop or reschedule when resource limits are exceeded and preserve evidence. Use scoped captures and verified lossless compression when needed.
