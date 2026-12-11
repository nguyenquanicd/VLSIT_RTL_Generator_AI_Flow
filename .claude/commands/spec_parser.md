# Phase 1: Specification Parser — /spec_parser

Convert an approved hardware specification into traceable, atomic requirements. Gate 1 requires explicit user approval.

## Inputs

Use the supplied specification path. In this repository flow, an HDS created or revised by `/spec_writer` or `/autoflow` uses `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md` (uppercase function name; spaces and hyphens become underscores). Otherwise identify a likely specification file by name and content; ask for a path if none is identifiable. Check that it describes an IP interface, parameters, behavior, or timing. If suitability is uncertain, explain the evidence and ask whether to continue.

## Requirement extraction

When the specification is a folder, read the TOP file and every module specification linked in HDS section 14.2 (`spec/modules/M<NN>_<module>.md`); extract module features, functions, function blocks, ports, FSMs, waveforms and PPA as requirements traced to their module file and section, and list a `new` or `structural` module without a module file as a Gate 1 blocker. For an HDS authored in this flow, check section 11.2 against the template before Gate 1. Preserve sequence IDs, applicability, ordering, external dependencies and observable results as traceable inputs. Flag unsupported or unconfirmed paths explicitly. Examples and software driver choices become design requirements only where the approved HDS makes them normative.

1. Read every section. Assign unique, zero-padded REQ-IDs starting with REQ-001. Classify functional, interface, timing, and constraint requirements. Mark optional behavior explicitly.
2. Split behaviors that can fail independently or require separate checks. Do not create requirements for rationale, out-of-scope statements, or illustrative waveforms.
3. Preserve exact source references, protocol standard revisions and clauses, legal parameter values, observable effects, timing, and error cases. Record RTL module and parameter mappings separately from verification intent.
4. If the Markdown HDS contains TeX equations, preserve the formula in its original TeX form in any extracted requirement and cite its section/equation location. Do not calculate a numeric requirement from a formula unless all operands, units, and applicability conditions are specified.
5. Score ambiguity from 0 to 1. Scores above 0.3 require user review. After three unsuccessful clarification attempts, mark needs_human_decision=true and ambiguity_score=0.35; block Gate 1 until the user resolves, retains, or removes the requirement.
6. Extract the target frequency and the maximum combinational logic depth of every clock domain (HDS section 13, PPA-001 and PPA-001a; clock IDs of section 17.1.1) into `timing_targets` and as `constraint` requirements. If either is missing for a clock domain, list it as a Gate 1 blocker and ask the user; do not invent a value.
7. Provide an sva_hint such as property, static, or cover where the source supports it. Do not infer an assertion from implementation details.
8. Show the requirement table, the timing targets, ambiguity analysis, proposed splits/merges, and mappings. Use .agents/skills/decision_prompt_standard.md for decisions and approval.

## Output and gate

Validate against `.claude/skills/rtl-flow-maintainer/schemas/structured_spec_schema.json`. Write `schemas/structured_spec.json` only with the reviewed content. Set `gate_1_approved=true` only after explicit approval; otherwise keep it false and report blockers. Do not generate RTL, SVA, or tests.
