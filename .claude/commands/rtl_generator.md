# Phase 3R: RTL Generator — /rtl_generator

Generate synthesizable SystemVerilog from the approved specification and configuration. This is the RTL implementation branch; it does not create a verification oracle.

## Preconditions and sources

Require Gate 1 and Gate 2 approval. Read the approved specification, schemas/structured_spec.json, and schemas/final_config.json. Use the configured RTL rule file. For a legacy configuration without an explicit source_kind, treat its old path as unsupplied and use a rule file explicitly supplied for this design or spec_template/VLSIT_RTL_Design_Rule.md. Do not use historical Result snapshots as design inputs. Ask about unresolved behavior rather than inventing it.

## Generation

Implement the approved hierarchy. The IP top holds connections only (HIE-02): when the approved specification places logic in the top of a new design, stop and ask which child module owns it. For fixes, modifications and rework, preserve the existing module hierarchy unless the user explicitly requests a hierarchy change, and report the logic that an existing top contains. Start each named function group with a concise comment tied to its specification function block. Describe its purpose and, where relevant, update or hold conditions, reset, priority, data transformation or error handling.

1. Derive the module list and compile order from the approved specification. When it is a folder, build each module from its own module specification linked in HDS section 14.2: implement the function blocks of its section 4 as the logic of that module (one functional group per block, in the order of the block diagram) and the child instances as instances. Historical RV32IM module counts and names are examples, not universal requirements.
2. Read `timing_targets` of schemas/structured_spec.json (target frequency and maximum combinational logic depth per clock domain). Plan each data path so that no register-to-register path exceeds the depth limit: pipeline long arithmetic, comparator, multiplexer and priority chains at the stages the specification allows; never add or remove a cycle of latency visible at a port unless the specification defines it, and ask the user when the limit cannot be met within the specified latency. Record the planned pipeline stages per path.
3. Put one module in each matching file under src/rtl/. Follow the selected RTL rules for naming, module structure, types, comments, width handling, clock/reset behavior, and synthesis restrictions. Tag implementing blocks with their REQ-IDs. Apply ARI-05 in spec_template/VLSIT_RTL_Design_Rule.md even when an external rule file is selected. Reject remainder operators `%` and `%=` in design source. Inspect the generated RTL or use a checker that reports ARI-05 and record the replacement rationale.
4. Generate each module in dependency order. Lint immediately after each module; repair issues before proceeding. Preserve actual tool output and distinguish unavailable tools from passing checks.
5. Create src/rtl/filelist.f in compile order. Check the complete design hierarchy and top module.
6. Use one design-root Makefile shared by all phases. Put tool checks, lint, and synthesis commands in documented recipes. Provide make help and allow command inspection with make -n. Save logs, tool versions, and exit codes; do not hide EDA invocations in helper scripts.
7. If synthesis is available, run the configured technology and corners through Make targets. Diagnose failures, repair RTL, and rerun. Record actual results in schemas/synth_report.json; label unavailable or unrun checks accurately.
8. Measure the combinational logic depth with a Make target (`make logic-depth`), for example Yosys `ltp -noff` on the mapped netlist, or the timing report of the user's synthesis tool with the target clock period. Record in `logic_depth` of schemas/synth_report.json, per clock domain: the target frequency, the depth limit, the measured maximum depth, the start and end point of the deepest path, the tool, the command and the log. Fix every path above the limit (restructure or pipeline within the specified latency) and measure again; a path that cannot meet it is reported to the user with options, never hidden. Logic depth and synthesis timing estimates are early checks, not timing sign-off.

Apply R-110 using the approved section 11.3 capability contract. Drive the ordinary generated RO inputs in the owning child or wrapper from the same effective parameters or derived constants used by that instance. Keep the top structural and the values independent of runtime enable. Keep the CSR-Generator, its generated module and submodule pin as supplied. Use the existing workbook fields and ports. Hand off the approved addresses, encodings and legal configuration matrix to verification, which measures readback independently.

## Boundary and report

The RTL may use the specification and RTL style rules. It must not read generated SVA, tests, coverage results, or RTL-derived expected behavior as a specification substitute. Report generated files, REQ-ID mapping, lint and synthesis status, the logic-depth table (limit against measured per clock domain), unresolved requirements, and exact commands needed to reproduce checks. Lint and synthesis are implementation checkpoints, not Gate 3a or Gate 3b approvals.

For full delivery, pair the generated RTL with the independent /tb_generator suite and /verification evidence. Keep the design coding rules for RTL. See spec_template/VLSIT_Verification_Rule.md.
