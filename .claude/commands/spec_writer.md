# Phase 0: Specification Writer — /spec_writer

Create a reviewable hardware IP specification from the user's design description. The approved specification is the golden source for both RTL and verification.

## Inputs and decisions

1. Inspect the user's description and existing specification files. Ask only for missing facts that affect behavior or interface: IP purpose, ports and protocols, clocks and resets, parameters and legal values, functional behavior, timing, errors, and optional features.
2. For each user decision, follow .agents/skills/decision_prompt_standard.md. Explain terms, supported options, effects, a concrete example, and a reasoned recommendation. Do not invent missing requirements.
3. Separate normative requirements from assumptions, examples, implementation suggestions, and unresolved decisions. Record each requirement's source. Identify the exact revision and errata of any applicable protocol standard.

## Design specification requirements

Use the repository HDS template and commercial section guide under spec_template/. Confirm feature applicability and supported profiles, interface and protocol timing, clock/reset domains, errors and recovery, and observable acceptance criteria. Link normative requirement IDs to approved evidence or user decisions and to verification intent. Show source-grounded architecture diagrams, finite-state-machine diagrams for applicable controllers and timing waveforms for key paths. Record unsupported or unresolved behavior explicitly.

Keep software-visible register definitions in the CSR workbook. If any software-visible registers exist, reserve byte offset 0x0 for the read-only <prefix>_version register with major [31:16], minor [15:0] and initial value 0x00010000 unless approved otherwise. For a registerless IP, document its actual use interface.

In HDS section 11.2 include the Mermaid programming overview and its matching step table. Give initialization, interrupt service, Direct Memory Access (DMA) and each operating mode its own numbered subsection with scope, prerequisites and limits. Provide at least five distinct supported mode sequences. If fewer exist, state the actual count and obtain the designer's agreement to the shortfall. Preserve explicit applicability entries for unsupported interrupt or DMA paths and explain any approved alternative. For each applicable sequence use the template columns No., Step, Option (M/O), Interface, CSR and Description. Include exact register and field operations, the purpose and observable effect of each step, conditional branches and completion or recovery where applicable. Mark non-register steps N/A with a reason and cite the owner documentation for external control registers. Use spec_template/examples/digital_signature_software_sequences.md as a worked structure and preserve the distinction between confirmed behavior and open integration points.

## Output and review

Write the design HDS as the authoritative Markdown file `spec/VLSIT_<DESIGN_FUNCTION>_HDS.md`. Write `<DESIGN_FUNCTION>` in uppercase and replace spaces or hyphens with underscores; for example, a FIFO HDS is `spec/VLSIT_FIFO_HDS.md`. If the user specifies another output path, keep the requested directory and use the required basename; update repository links when revising or renaming an existing HDS. Include overview, scope, features, parameter table, interface and protocol table, clock/reset behavior, functional behavior, timing and latency, error handling, register map, constraints, and open questions where applicable. Define externally observable behavior precisely enough for an RTL-independent verification oracle.

Write equations as TeX math in Markdown: `$...$` for inline equations and `$$...$$` on separate lines for display equations. For example, write `$f_{out}=f_{clk}/N$` inline. For a display equation, place `$$` on its own line before and after `T_{frame}=N_{cycles}/f_{clk}`. Keep display equations outside Markdown tables. Store figures beside the HDS under `spec/figures/` and link them with relative Markdown image paths. The `.md` remains the editable source; DOCX/PDF are generated later from approved final documentation.

Before presenting the HDS for approval, reconcile the numbered 11.2 subsections with the feature/profile tables and CSR workbook. Verify that each table has six columns, each supplied action is supported, and overview step IDs and optional branches agree with the Mermaid flowchart. Identify DMA, interrupt and other platform-owned actions separately. Record unsupported paths, designer-approved mode shortfalls and unresolved behavior explicitly. The bundled example illustrates structure and cannot substitute for another IP specification.

Review the draft with the user, apply corrections, and obtain explicit approval before Gate 1 parsing. Report the path and unresolved items. Do not create RTL, SVA, or a testbench in this phase.
