# Phase 4: Testbench Generator — /tb_generator

Build a plain SystemVerilog testbench and saved test cases from the approved verification contract. The test plan must be traceable to REQ-IDs and independent of RTL implementation.

## Sources and boundary

Require Gate 3a approval and matching contract, specification, and configuration revisions. Read the verification contract, golden sources, and recorded user choices. Use structured_spec.json only to cross-check REQ-IDs. Read spec_template/VLSIT_Verification_Rule.md. Apply VER-02 to the entire plan, testcase and oracle, including interface assumptions. Ask about specification gaps.

## Procedure

1. Build a test-plan table from contract TC-IDs with REQ-ID coverage, purpose, `test_type` (`directed`, `combined`, `constrained_random`, `fault_injection`, `stress`), the `functions` the test exercises, legal stimulus, expected observable behavior, covered failure modes (FM-IDs), parameter applicability, and exclusions. Warn about requirements and failure modes without tests or properties. Apply VER-13 to VER-15. Save the primary-function inventory, function-to-test-to-check matrix and risk-ranked test IDs. The selected suite must retain at least ten qualifying integrated cases and cover every primary function.
2. Explain all-applicable versus selected tests, trade-offs, and an example before selection. Follow .agents/skills/decision_prompt_standard.md. Apply parameter conditions from schemas/final_config.json.
3. Save each generated case under src/tb/tests/. Start each test block with the VER-14 header and five or more executable check IDs. Save each check definition in the test plan. Build a self-written, contract-derived model for every DUT interface and end-to-end function (VER-36, VER-37); directed checks may also use explicit expected values from golden sources. Two RTL designs that only talk to each other are not a testbench. Do not use UVM unless the user explicitly requests it. Every test runs with every applicable SVA and the reference-model scoreboard enabled; a checker disabled for a test is recorded in the test plan with the reason and needs user approval at Gate 4.
4. Create src/tb/filelist_tb.f and schemas/selected_testplan.json. Compile against the contract-derived interface shell before Gate 4. Shell compilation checks syntax/elaboration, not DUT behavior.
5. Extend the one design-root Makefile with documented targets for testbench compilation, one TC, and regression. Keep compiler and simulator invocations visible in recipes; do not hide them in a runner script. Preserve all test files and logs.
6. Present the environment architecture first: a block diagram (stimulus, driver, DUT adapter, monitor, reference model, scoreboard, SVA, coverage) and a component table with the responsibility, the interface and the golden source of each component; store both under `environment` in `schemas/selected_testplan.json`. Write them for expert review in `docs/verification_environment.md` under VER-30, with an environment figure and a testbench-structure figure (draw.io or Mermaid, each with a legend), one entry per component (file, role, inputs and outputs, what it checks, what it cannot detect), the model that covers each DUT interface and function (VER-36), how a test is written and run, and the oracles with their blind spots. Write `docs/test_plan.md` under VER-31: per test the ID, objective, requirements and clauses, ordered flow, configuration, checks with expected observations and failure conditions, targeted defect and status. Then present selected tests, requirement and failure-mode gaps, disabled checkers, compile results, and the exact plan for review. Gate 4 is approved by the user when run independently; full /autoflow may auto-approve only when the rule-based testcase review passes, no unresolved problem remains and shell compilation passes.

During later DUT integration, inspect RTL only to map contract signals to ports. Treat mismatch as a failure and keep expected behavior fixed.

Keep a project verification README with Make targets, environment variables and replay commands. Save reusable case and applicable component generators, their inputs, a generation manifest and the generated source. A generator produces files; the top-level Makefile keeps simulator execution visible.

## Gate 4 evidence check

Use the record format in [Gate evidence](../../scripts/README.md#gate-4-and-gate-5-evidence). Before approval run python <flow-repo>/scripts/check_verification_gate.py gate4 --root <design-root>. Record its baseline hash only upon Gate 4 approval. A failed or unavailable check blocks approval, including full autoflow. Keep the human or permitted autoflow review of actual testcase behavior and shell compilation.
