---
document_type: asic_ip_design_specification
document_id: "<PROJECT>-<IP>-SPEC"
title: "<IP full name> Design Specification"
ip_name: "<IP name>"
version: "0.1"
status: "Draft"
language: "SystemVerilog IEEE 1800-2017"
rtl_rules: "VLSIT_RTL_Design_Rule.md"
csr_spec: "VLSIT_CSR_Specification_Template.xlsx"
---

# <IP Name> Design Specification

> **Purpose:** Normative design contract for architecture, RTL, verification, DFT, and physical integration of this IP.
>
> Replace every angle-bracket placeholder. Mark inapplicable sections **N/A** with a reason. Do not silently omit a required decision. Use **TBD** only with its technical impact and the decision needed recorded in [Assumptions, dependencies, and decisions](#20-assumptions-dependencies-and-decisions).
>
> Requirement terms: **shall** = mandatory and testable; **should** = recommended; **may** = optional. Give every mandatory requirement a stable REQ-<AREA>-<NNN> identifier and a verification method.
>
> Source format: Keep this file as Markdown. Use `$...$` for inline TeX math and `$$...$$` for display equations on separate lines. Link figures with relative paths. Generate DOCX/PDF as derived exports from the approved Markdown; do not maintain them as separate sources.

## Document map

1. [Purpose, scope, and product context](#1-purpose-scope-and-product-context)
2. [Normative references and precedence](#2-normative-references-and-precedence)
3. [Requirements and traceability](#3-requirements-and-traceability)
4. [Features and configurations](#4-features-and-configurations)
5. [Architecture](#5-architecture)
6. [External interfaces and ports](#6-external-interfaces-and-ports)
7. [Clock, reset, and power](#7-clock-reset-and-power)
8. [Parameters and elaboration configurations](#8-parameters-and-elaboration-configurations)
9. [Data representation and arithmetic](#9-data-representation-and-arithmetic)
10. [Detailed functional behavior](#10-detailed-functional-behavior)
11. [Register and programming model (CSR from workbook)](#11-register-and-programming-model)
12. [Error handling and recovery](#12-error-handling-and-recovery)
13. [Performance, power, and area](#13-performance-power-and-area)
14. [RTL implementation contract](#14-rtl-implementation-contract)
15. [Verification specification](#15-verification-specification)
16. [DFT and testability](#16-dft-and-testability)
17. [Physical design and timing integration](#17-physical-design-and-timing-integration)
18. [Security, safety, and reliability](#18-security-safety-and-reliability)
19. [Requirement-to-verification traceability](#19-requirement-to-verification-traceability)
20. [Assumptions, dependencies, and decisions](#20-assumptions-dependencies-and-decisions)
21. [Glossary](#21-glossary)
22. [References used to shape this template](#22-references-used-to-shape-this-template)

## 1. Purpose, scope, and product context

### 1.1 Purpose and scope

State the problem this IP solves, intended users/system context, observable behavior, and architectural boundary.

**Included:** <functions, interfaces, configurations, deliverables>

**Excluded:** <unsupported functions and responsibilities owned by other blocks>

### 1.2 Deployment assumptions

| Item | Specification |
|---|---|
| Target SoC / product class | <...> |
| Technology / library assumptions | <...> |
| Operating modes and workload | <...> |
| Security / privilege context | <...> |
| External dependencies | <memory, endpoint, firmware, clock/reset controller, etc.> |

### 1.3 Feature summary

| Feature ID | Feature | Required / optional | Configuration condition | Requirements |
|---|---|---|---|---|
| FEAT-001 | <...> | Required | Always present | REQ-FUNC-001 |

### 1.4 Real-world applications of the features

For every feature of 1.3 name the real product or system that uses it and why that application needs it (rule R-041). Name a concrete system and an example product, not a field ("three-phase inverter of a brushless DC motor drive in an e-bike controller", not "motor control"); give the quantity that the application fixes, at least one number with unit, and the failure that follows when the feature is missing or wrong. Ask the user; if the user does not know, propose the application from a reference IP or a standard and record it as an assumption in section 20.

| Feature ID | Real-world application (named system, example product) | What the application needs from the feature | Typical values | Consequence if missing or wrong | Requirements | Source |
|---|---|---|---|---|---|---|
| FEAT-001 | <named system, example product> | <need that fixes a value of the IP> | <number with unit, range> | <failure seen by the user> | REQ-FUNC-001 | <user answer date / standard clause / reference IP / ASM-nnn> |

## 2. Normative references and precedence

### 2.1 Normative references

Record exact title, revision, document ID, controlled location/URL, and applicable clauses. Do not cite an unspecified “latest” revision.

| Ref ID | Document and revision | Applicable clauses | Authority / notes |
|---|---|---|---|
| REF-001 | <protocol specification and revision> | <clauses> | Protocol authority |
| REF-002 | <project architecture / product requirements> | <sections> | Product behavior |
| REF-003 | VLSIT RTL Design Rules v2, VLSIT_RTL_Design_Rule.md (same folder as this template) | All applicable rules | Mandatory RTL coding, hierarchy, reset, CDC, and naming baseline |
| REF-004 | IEEE 1800-2017 SystemVerilog | Synthesizable subset | Subject to REF-003 and selected frontend support |
| REF-005 | VLSIT CSR Specification Template workbook, VLSIT_CSR_Specification_Template.xlsx (same folder as this template) | Configuration and register definition sheets for this IP | Sole authority for the register interface, register map, fields, access types, and reset values (Section 11) |

### 2.2 Source-of-truth and conflict handling

1. The selected external protocol revision defines protocol behavior for the declared interface profile.
2. Approved product requirements and decisions define product-specific behavior.
3. This specification defines the IP contract and shall remain consistent with the selected protocol and the VLSIT RTL Design Rules v2.
4. REF-003 is the mandatory RTL coding, hierarchy, reset, CDC, and naming baseline. If a proposed requirement conflicts with it, revise the specification requirement or choose a compliant implementation; do not create a local RTL exception.
5. REF-005 is the only place where CSRs are specified. Do not declare registers, fields, offsets, access types, or reset values in this specification.
6. Record the exact protocol revision, role, and optional-signal configuration. Do not include protocol signals absent from the selected revision/profile.
7. Resolve conflicts through an explicit product decision; do not guess or weaken a requirement.

### 2.3 Compliance declaration

| Standard | Revision / profile | Role implemented | Options | Deviations |
|---|---|---|---|---|
| <e.g. AMBA AXI4> | <...> | <Manager/Subordinate, requester/completer> | <...> | None / list |

## 3. Requirements and traceability

Use unique permanent IDs. State one normative behavior per requirement where practical, including trigger, observable result, clock/timing, configuration, source, and verification method. Avoid vague adjectives unless quantified.

| ID | Requirement using shall/should/may | Source | Applies to | Verification method |
|---|---|---|---|---|
| REQ-FUNC-001 | <The IP shall ...> | REF-002 §x | All configurations | Simulation / formal / inspection |
| REQ-IF-001 | <...> | REF-001 §x | CFG-A | Protocol checker |
| REQ-RESET-001 | <...> | <...> | All configurations | Reset test / assertion |

Suggested ID areas: FUNC, IF, CLK, RESET, REG, PARAM, ERR, PERF, PPA, RTL, VER, DFT, PD, SEC, SAFE, INT.
## 4. Features and configurations

| Configuration ID | Enabled features | Disabled features | Interfaces / widths | Intended use | Verification target |
|---|---|---|---|---|---|
| CFG-BASE | <...> | <...> | <...> | <...> | <...> |

For each optional feature, state whether it is absent, tied off, or present but runtime-disabled. Define illegal combinations and required elaboration/integration response.

## 5. Architecture

### 5.1 Overview and block responsibilities

Describe the main blocks, data/control path, fixed architectural trade-offs, and invariants.

| Block | Responsibility | Inputs / outputs | Clock/reset domain | State or storage |
|---|---|---|---|---|
| <block> | <...> | <...> | <...> | <...> |

### 5.2 Block diagram

Show blocks, interfaces, memories/macros, clock/reset domains, and CDC paths. Insert the draw.io diagram made by the specification skill (image plus its `.drawio` source) instead of the sketch below.

~~~mermaid
flowchart LR
  IN[Input interface] --> CORE[Control and datapath]
  CORE --> MEM[Memory or external interface]
  CORE --> OUT[Output interface]
~~~

### 5.3 Transaction and dataflow

Describe request acceptance, processing, response/completion, and resource release. Add sequence diagrams for multi-step operations.

### 5.4 Invariants

List conditions that must always hold: ordering, ownership, mutual exclusion, outstanding limits, one-hot encodings, and data/valid coupling.

## 6. External interfaces and ports

### 6.1 Interface inventory

| Interface ID | Type and revision | Role | Direction at IP boundary | Clock domain | Required / optional | Configurations |
|---|---|---|---|---|---|---|
| IF-001 | <AXI4/APB/custom> | <role> | <...> | CLK-CORE | Required | All |

### 6.2 Complete port list

List clocks, resets, test signals, interrupts, and all sidebands. Define reset/idle value and timing for each port or explain N/A. Select one static protocol revision/profile per top-level wrapper and include only signals in that revision plus selected optional signals (REF-003 PRT-03). Do not use a fixed superset port list; deliver separate structural wrappers when multiple port profiles are required.

| Port | Direction | Width | Meaning | Clock domain | Reset / idle value | Timing / sampling | Configurations |
|---|---|---:|---|---|---|---|---|
| <port> | Input / Output | <bits> | <...> | <domain / async> | <...> | <edge, setup/hold, handshake> | <...> |

### 6.3 Protocol behavior

For each interface cite the exact standard revision, role, profile, and optional features. Specify IP choices and restrictions without duplicating the standard.

For each channel/transaction type define:

- Acceptance condition, sampling edge, and valid/ready or request/ack stability under backpressure.
- Outstanding capacity, IDs, ordering, interleaving, and response association.
- Address alignment, legal burst types/lengths, size, byte enables, and boundary restrictions.
- Protection, cacheability, QoS, region, user, parity, and sideband behavior.
- Error mapping, timeout, unsupported transactions, reset of in-flight work, and constrained latency/throughput.

| Case | Legal behavior | Illegal / unsupported case | IP response | Requirement IDs |
|---|---|---|---|---|
| <...> | <...> | <...> | <...> | REQ-IF-... |

### 6.4 Interrupts and events

| Signal/event | Polarity | Assert condition | Clear/deassert condition | Mask/priority | Crossing | Reset state |
|---|---|---|---|---|---|---|
| <...> | <...> | <...> | <...> | <...> | <...> | <...> |

## 7. Clock, reset, and power

### 7.1 Clock domains

| Domain | Clock port | Edge | Frequency range | Source | Relationship to other clocks | Gating policy |
|---|---|---|---|---|---|---|
| CLK-CORE | i_clk_core | Rising | <min/nominal/max> | <...> | <sync/async> | <...> |

### 7.2 CDC and RDC

For each crossing state source/destination domains, signal type, approved structure, latency, reset relationship, constraints, and verification method. Specify synchronizer/FIFO ownership and bundled-data assumptions. No unsynchronized crossing is implicit.

| Crossing ID | From → to | Signals | Structure | Reset handling | Constraints / verification |
|---|---|---|---|---|---|
| CDC-001 | <...> | <...> | <...> | <...> | <...> |

### 7.3 Reset domains and sequencing

| Reset ID | Port | Polarity / assertion | Sync or async | Scope | Deassertion | Reset value |
|---|---|---|---|---|---|---|
| RST-CORE | i_rst_n_core | Active-low | Async assertion / synchronized release | <...> | <...> | <...> |

Specify reset sources; global/local/software resets; assertion/release timing; stopped-clock behavior; cross-domain sequencing; interface behavior during release; state reset values; resetless payload validity guards; effects on transactions, interrupts, and status; and warm/partial/retention reset support.

### 7.4 Power intent (if applicable)

Describe power domains, isolation, retention, power-good sequencing, low-power entry/exit, clock stop/restart, powered-down input behavior, and UPF/CPF ownership. If absent, state why it is N/A.

## 8. Parameters and elaboration configurations

Every overridable parameter needs name, purpose, default, legal values/range, dependencies, and impact on ports, behavior, hierarchy, timing, and verification coverage. Identify the delivered default configuration. Parameters shall use parameter logic [31:0] PARA_<NAME>; immediately above each parameter, use exactly these three comments in order: // Parameter Description: ..., // Parameter values: ... (legal values/range and default), // Parameter unit: ... (bit, byte, us, count, or none as applicable).

Use VLSIT names PARA_... for parameters and LPARA_... for localparams. Declare overridable parameters and derived localparams as logic [31:0], except fixed protocol encodings, which use the exact field width per PAR-04. Place derived localparams in the parameter port list immediately after the overridable parameters. Use explicit widths and derive dependent widths. A selected wrapper port list is static; parameter values shall not create or remove ports.

| Parameter | Purpose | Default | Legal values / range | Dependencies / invalid combinations | Effect |
|---|---|---|---|---|---|
| PARA_DATA_W | <...> | <...> | <...> | <...> | <...> |

| Configuration | Parameter overrides | Features/interfaces | Expected hierarchy | Elaboration/lint/synthesis target |
|---|---|---|---|---|
| CFG-BASE | <defaults> | <...> | <...> | <...> |

Define behavior for illegal configurations. Do not leave invalid widths, ranges, or feature combinations unspecified.

## 9. Data representation and arithmetic

Define bit numbering, packing, byte lanes, endianness, extension, truncation, alignment, numeric ranges, overflow/carry, saturation, rounding, divide-by-zero, command/status/error encodings, and invalid/reserved/don't-care behavior. Use don't-cares only if arbitrary behavior is permitted by the external contract.

Represent packed hardware data as unsigned 4-state logic vectors per REF-003. If a bit pattern has signed two's-complement meaning, define that mathematical behavior here and require explicit bit-level extension/comparison in RTL; do not require signed RTL declarations or casts.

| Quantity | Width | Encoding / range | Extension / truncation | Overflow / invalid behavior |
|---|---:|---|---|---|
| <...> | <...> | <...> | <...> | <...> |

## 10. Detailed functional behavior

### 10.1 Modes and state transitions

| Mode/state | Entry condition | Behavior | Exit condition | Outputs / side effects |
|---|---|---|---|---|
| <...> | <...> | <...> | <...> | <...> |

### 10.2 Operations

For every operation define inputs, preconditions, acceptance point, exact function, result, completion, latency, ordering, and exceptions.

| Operation ID | Inputs / preconditions | Processing semantics | Result / completion | Latency / ordering |
|---|---|---|---|---|
| OP-001 | <...> | <...> | <...> | <...> |

### 10.3 Cycle-level behavior

Use timing diagrams/cycle tables where prose can be ambiguous; state active edge and when values are sampled/observed.

| Cycle / event | Input condition | State/action | Output condition |
|---|---|---|---|
| t0 | <...> | <...> | <...> |

### 10.4 Arbitration, buffering, and throughput

Define arbitration/tie-breaking, fairness or starvation guarantees, FIFO depths, simultaneous enqueue/dequeue, backpressure, outstanding limits, cross-port ordering, acceptance-to-result latency, initiation interval, and sustained throughput.

### 10.5 Memories and storage

| Storage ID | Kind | Depth × width | Ports | Read latency | Write mask | Reset/init | ECC/parity | Implementation |
|---|---|---|---|---|---|---|---|---|
| MEM-001 | <array/SRAM/FIFO> | <...> | <...> | <...> | <...> | <...> | <...> | <inferred/macro> |

Define collisions, read-during-write, initialization/validity, invalid addresses, memory compiler, and wrapper requirements.

## 11. Register and programming model

Mark N/A if there are no software-visible registers.

### 11.1 CSR specification source

The CSR specification of this IP shall be defined only in the VLSIT CSR Specification Template workbook (REF-005, `VLSIT_CSR_Specification_Template.xlsx`). This document shall not declare or restate the register interface, register map, register fields, offsets, access types, or reset values. The workbook is the single source of truth, so the two documents cannot diverge.

| Item | Specification |
|---|---|
| CSR workbook file | <name and location of the project copy of VLSIT_CSR_Specification_Template.xlsx> |
| Sheet used for this IP | <sheet name> |
| Workbook revision / date | <revision or date> |
| CSR generator | APB-CSR-Generator, <version or commit> (`https://github.com/nguyenquanicd/APB-CSR-Generator`) |
| CSR module name | <`Module Name` cell of the sheet: `m_vlsit_csr_<function>`, a different function name for every register set (rule R-036)> |
| Register prefix | <the keyword that starts every register name, 2 to 8 lower-case characters (rule R-032)> |
| Asynchronous | <0 = one clock, i_clk_apb only; 1 = APB clock i_clk_apb and register clock i_clk_reg> |
| APB clock and register clock | <the clock of section 7 that drives i_clk_apb, and that drives i_clk_reg> |
| Source of `i_protect_en` and `i_slverr_en` | <IP input port, or constant tie-off; constant after reset> |

Workbook requirements:

- Each register-map sheet contains `Table - Configuration` and `Table - Register Definition`.
- `Table - Configuration` sets `Module Name`, `Protocol` (APB), `Data Width` (32), `Address Width` (16), `Write Strobe` (4), and `Asynchronous` (0 or 1). The protocol, widths, and strobe are fixed by the CSR template.
- `Table - Register Definition` uses the columns REGISTER, OFFSET, BIT NAME, FIELD WIDTH, BIT TYPE, RESET VALUE, and DESCRIPTION. A register row (name, offset, reset value) is followed by one row per field (bit name, bit range such as `[31]` or `[28:27]`, bit type, reset value, description).
- BIT TYPE is one of `rw`, `ro`, `rwi`, `w1c`, `w0c`, `w2c`, or `r2c`, as defined on the `Register_Description` sheet. Reserved bits use the bit name `reserved`.
- If software-visible registers exist, reserve byte offset 0x0 for the 32-bit read-only version register named <prefix>_version. Bits [31:16] encode major and [15:0] encode minor. The initial default is 0x00010000 unless the designer supplies a version. An IP without software-visible registers does not need a version CSR.
- Every software-visible register and field shall be declared in the workbook. The CSR RTL is generated from the workbook and shall comply with REF-003.
- Names and descriptions follow the register conventions of the specification skill: every register is `<prefix>_<function>` with fewer than 30 characters and every field name has at most 20 characters; the register description is one line `Full name. Main meaning.`; the field description gives the explanation, `Usage:`, a `Values:` block of hexadecimal value lines, `Unit:` and `Limits:` with a blank line between the parts; a reserved field has a fixed description; the enable, injection and status interrupt registers carry the same fields as the raw interrupt register.
- The register RTL is built by APB-CSR-Generator from the workbook, never written by hand. Register and field names are lower-case identifiers, because they become port names (`o_<reg>_<field>`, `i_<reg>_<field>`, `i_hw_wdata_<reg>_<field>`, `i_hw_we_<reg>_<field>`); the fields of a register cover bits 31..0 once, and a field named `reserved` is type `ro`.
- A register behavior that the CSR template cannot express (another bus protocol, other widths, other access types, partial-strobe writes) is recorded as a decision in [Assumptions, dependencies, and decisions](#20-assumptions-dependencies-and-decisions). Do not add register tables to this document.

### 11.2 Software sequences

Document separate initialization, interrupt service and Direct Memory Access (DMA) sequences, followed by one separate sequence for each of at least five distinct supported operating modes. Show reset and basic configuration through enable and readiness for initialization. For interrupt service, show setup, cause detection, servicing and acknowledgement. For DMA, show ownership, buffer or descriptor setup as applicable, trigger, completion and error handling. For each mode, give its selection, operation, completion and exit or mode-switch conditions where applicable. Ask the designer about gaps. Keep an explicit applicability entry for unsupported interrupts or DMA. If fewer than five modes exist, document all supported modes and the designer-approved shortfall.

Give each sequence its own numbered level-four subsection under 11.2. Within each applicable subsection, put its scope, entry prerequisites and limitations before its step table. For an unsupported sequence, keep its subsection and explain why it does not apply. Document the exact interface action and register or field references. Use N/A with a reason for non-register actions. Keep the basic Mermaid overview and its matching table. Use the same six columns for each additional sequence table.

Use register and field names exactly as written in the workbook. Describe error clearing, safe reconfiguration, ordering, completion polling, and updates while active when applicable.

This subsection must contain at least one Mermaid programming/use flowchart and a matching step-by-step table, even when the IP has no CSR; in that case explain why the CSR column is N/A and describe the normal interface-use sequence.

#### 11.2.1 Common programming overview

Mark every flowchart node with a unique step ID and `[M]` or `[O]`, and use the same ID and option in the table. `M` means mandatory for the shown operating path; `O` means optional or conditional, with its selection condition shown in the flowchart. The Interface column names the master-facing protocol and action. The CSR column names the exact workbook register/field and software write/read/poll value or action, or `N/A` with a reason for any step without a register access. The Description column explains the purpose and role of the step.

```mermaid
flowchart TD
    S01["S01 [M] <mandatory programming/use action>"]
```

| No. | Step | Option (M/O) | Interface | CSR | Description |
|---|---|---|---|---|---|
| S01 | <Action from the flowchart> | M | <Master-facing protocol and action> | <Exact workbook register.field and write/read/poll value, or N/A with reason> | <Purpose and role of this step> |

The table and flowchart must agree one-to-one. Use exact register/field names and values from the CSR workbook. When no software-visible CSR exists, explain that in the CSR cell and identify the IP's actual usage interface in the Interface cell. Explain the purpose of every step; do not leave a placeholder in a completed specification.

Repeat the subsection structure for each sequence. Replace the heading, scope, limitations and sample step with specification-derived content.

#### 11.2.2 Initialization

**Scope and prerequisites:** Identify the supported configuration and required entry state.

**Limitations:** Describe the restrictions on this sequence or state that no sequence-specific restrictions apply.

| No. | Step | Option (M/O) | Interface | CSR | Description |
|---|---|---|---|---|---|
| Sequence step ID | Step name | M or O | Protocol and action | Register.field, access and value, or N/A with reason | Purpose and observable effect |

### 11.3 CSR connection to the design

For R-093 link the source JSON using **Capability contract:** [CSR source](path/to/regs.json).
Classify every section 8 parameter in the contract. Record RO field layouts at
fixed nonzero offsets, software units, legal options, encodings and defaults.
Identify the owner and instance for wrapper-owned fields. For an IP without a
software consumer, record and link the approved mode-none contract. Describe
the software discovery sequence in section 11.2.

Name each register and field only as written in the workbook; do not repeat offsets, widths, types, or reset values.

| Workbook register.field | Direction at the CSR | Design signal | Clock domain of the signal | Behavior notes |
|---|---|---|---|---|
| <register.field> | <control out / status in / hardware load> | <signal or function of the IP> | <clock of section 7> | <for example: set by hardware for one cycle, cleared by software> |

A signal from a clock domain other than the register clock is synchronized by the IP, not by the CSR. In one cycle a software write to an `rwi` field wins over a hardware load of the same field, so state how the IP repeats a load that was lost; a hardware load to a `w1c` field wins over a software clear, so a new event is kept.

### 11.4 APB access behavior of the CSR

State the behavior that the generated module gives (APB-CSR-Generator, version 2.4), or the decision that changes it (section 20).

| Case | Behavior |
|---|---|
| Normal read or write | <PREADY after 1 wait state when Asynchronous = 0; when Asynchronous = 1 the wait states depend on the clock ratio and software waits for PREADY> |
| Write with PSTRB not all ones | <PSLVERR and no change when `i_slverr_en` = 1; whole-word write when 0> |
| Address not word aligned | <PSLVERR when `i_slverr_en` = 1> |
| Aligned address that is not a register | <OKAY; read returns 0; write is ignored> |
| Non-secure access (PPROT[1] = 1) | <PSLVERR when `i_protect_en` = 1 and `i_slverr_en` = 1> |
| Reserved bits | <read as 0; write ignored> |
| Reset | <registers take the reset value of the workbook; asynchronous assert, release synchronous to the register clock> |

## 12. Error handling and recovery

| Error ID | Detection condition | Observable response/status | Interrupt | Clear/recovery | Reset behavior |
|---|---|---|---|---|---|
| ERR-001 | <...> | <...> | <...> | <...> | <...> |

Define malformed requests, illegal register access, protocol errors, timeout, ECC/parity, resource exhaustion, and fatal conditions. Specify retry/drop/drain/abort/error-completion behavior and status precedence for simultaneous errors.

## 13. Performance, power, and area

Separate hard requirements from estimates/goals. Record configuration, process/library corner, voltage, temperature, activity, and measurement method for each metric.

| Metric ID | Metric | Target / limit | Conditions | Measurement method | Hard / goal |
|---|---|---|---|---|---|
| PPA-001 | Target frequency, per clock domain (mandatory) | <MHz per clock ID of section 17.1.1> | <corner, voltage, config> | STA with named constraints; RTL synthesis gives an early estimate only | Hard |
| PPA-001a | Maximum combinational logic depth, per clock domain (mandatory) | <N levels between two registers, or register and port> | <technology or library, unit: gate levels of the mapped netlist> | Longest register-to-register path in levels after synthesis (`ltp`/timing report) | Hard |
| PPA-002 | Area | <...> | <library, utilization> | Cell area / placed area | <...> |
| PPA-003 | Dynamic/leakage power | <...> | <activity and corner> | <tool/method> | <...> |
| PERF-001 | Latency / throughput | <...> | <traffic> | Simulation / analysis | <...> |

Do not claim timing closure from RTL synthesis alone. Link the SDC and analysis flow for clocks, I/O delays, uncertainty, exceptions, and corners.

PPA-001 and PPA-001a are mandatory for every clock domain; a specification without them is not approved at Gate 1. Derive the logic-depth limit from the target frequency and the library: the clock period minus clock-to-Q, setup time and uncertainty, divided by the delay of a typical gate of the target library, with a margin for wiring. Example: 500 MHz (2 ns), 0.25 ns of register overhead and 0.06 ns per gate level give at most about 25 levels; with a 30% wiring margin, set 18 levels. State the pipeline policy: which data paths are pipelined, the number of stages, the resulting latency, and which latencies may change if a path exceeds the limit (any change of latency visible at a port is a specification change). Paths that are not single-cycle (multicycle) are listed with their SDC exception in section 17.1.3.

## 14. RTL implementation contract

### 14.1 Required coding baseline

The VLSIT RTL Design Rules v2 in VLSIT_RTL_Design_Rule.md (same folder as this template) is the mandatory RTL coding authority. Specifications and RTL deliverables shall comply with it; do not add project-local RTL exceptions.

At minimum: use one synthesizable module per .sv file with matching module/filename; follow the hierarchy in section 14.2; keep the IP top structural: interface, parameters, interconnect declarations and named instances only; use ANSI ports with input wire and output logic; end every active-low non-reset signal name in _n; use unsigned four-state logic vectors; and keep SVA/testbench/UVM code outside synthesis RTL. Use always_comb or continuous assignments for combinational logic, with defaults and explicit case defaults, and always_ff for state with one clock per process and separate next-state logic.

Declare overridable parameters as parameter logic [31:0] PARA_<NAME>, with exactly the three PAR-02 comment lines immediately above each declaration. Declare derived localparams as localparam logic [31:0] LPARA_<NAME> in the parameter port list immediately after parameters; fixed protocol encodings use a width-matched localparam per PAR-04. Prefer direct RTL over a function for a simple one-use expression; document every function and use it only for reuse or a clearer nontrivial abstraction per COM-06. Use dedicated reset-synchronizer and CDC modules; asynchronous reset assertion may be asynchronous but release shall be synchronous per receiving domain. Test reset override/mux logic belongs in a wrapper/reset controller, not a functional leaf. CDC source values are registered with no combinational logic before the first synchronizer stage or between stages.

Use statically bounded, zero-based generate loops and declare genvar in the generate-for header. Use named port and parameter connections. Prefer clock enables; any ICG must use an approved dedicated module with a scan test-enable. Do not use signed/two-state hardware types, packages/imports, interfaces, RTL macros, initial blocks, simulation delays, casex, plain always, latches, multiple drivers, positional/wildcard connections, or unsupported constructs. Each RTL file header shall contain Project, Author: <USER_NAME> (user), AI Flow, AI Flow Page, Date, and Description. Indent with spaces only, do not use the default_nettype directive (lint/elaboration checking finds undeclared identifiers), comment each logic section, and keep RTL comment lines at or below 100 characters. REF-003 is the detailed authority.
### 14.2 RTL hierarchy

For a new design, or a user-requested hierarchy redesign, analyze datapath, control, clock and reset domains, interfaces and reuse before drafting diagrams or module specs. The LLM must propose one initial hierarchy with the fewest modules that satisfy the design constraints. Keep non-shared logic estimated at fewer than 200 RTL code lines or fewer than 500 gates as a named function block inside its owning module, never in the IP top: the top holds connections only (HIE-02), so logic without another owner goes into one child module, for example `m_<ip>_core`, instead of several small ones. Estimate from the design at spec time. Exclude blank and comment-only lines and use no line-counting, synthesis or gate measurement to make the decision. State why each separate module is needed. Retain required integration and technology boundaries. Put only actual modules in the hierarchy and map requirements to the owning modules. For bug fixes, modifications and rework of an existing design, preserve the existing hierarchy unless the user explicitly requests a hierarchy change.

| Module | Responsibility | Parent / instance | Clock/reset domains | Interface | Source | Module specification |
|---|---|---|---|---|---|---|
| m_<function> | <responsibility and function groups> | <parent/u_instance> | <...> | <...> | <top / new / structural / reused / generated> | <[M01](modules/M01_m_<function>.md) or N/A: reason> |

Identify the top, state owners and placement of protocol adapters, decode, arithmetic and register logic. The top owns no logic: give each function block of section 5.1 an owning child module. Source is `top` for the IP top (described by this file), `new` or `structural` for a module written for this IP, `reused` for a library module with its own specification, and `generated` for generated RTL such as the CSR block. Every `new` and `structural` module has its own module specification `modules/M<NN>_<module>.md` beside this file, written from `VLSIT_Module_Specification_Template.md` and linked in the last column; a `reused` or `generated` module links its own document or the CSR workbook.

### 14.3 Synthesis assumptions

| Item | Value / source |
|---|---|
| Top / source file list | <...> |
| Frontend version and options | <...> |
| Parameters/configuration | <...> |
| Libraries/corners | <...> |
| Memory flow | <...> |
| Lint rule configuration | <...> |

## 15. Verification specification

### 15.1 Scope and strategy

State applicable levels: block simulation, protocol compliance, integration, formal, CDC/RDC, lint, synthesis checks, emulation, and post-silicon. Define environments, reproducibility/seed policy, and configurations.

### 15.2 Requirement-based test plan

| Test ID | Requirements | Scenario / stimulus | Expected result | Test type | Configuration |
|---|---|---|---|---|---|
| TEST-001 | REQ-FUNC-001 | <...> | <...> | Directed / random / formal | CFG-BASE |

Cover reset/release, min/max parameters, backpressure, simultaneous events, ordering, errors, invalid inputs, boundaries, and low-power transitions as applicable.

### 15.3 Assertions and coverage

Keep SVA and verification-only logic outside synthesis RTL. For each property define invariant, clock/reset disable conditions, linked requirements, and acceptance criteria. Define functional coverage points/crosses, protocol checker, X policy, and how resetless payload is validity-guarded.

| Property / coverage ID | Intent | Requirements | Checker / source set | Acceptance criterion |
|---|---|---|---|---|
| SVA-001 / COV-001 | <...> | <...> | Verification | <...> |

### 15.4 Formal, CDC, and RDC

| Analysis | Scope | Assumptions / constraints | Evaluation method |
|---|---|---|---|
| Formal | <...> | <...> | <...> |
| CDC / RDC | <crossings/domains> | <...> | <...> |

## 16. DFT and testability

Coordinate with the SoC DFT methodology; mark unsupported test methods explicitly.

| Topic | Requirement / decision |
|---|---|
| Scan architecture and scan eligibility | <...> |
| Scan/test clocks, controls, reset behavior | <...> |
| Test-mode entry/exit and safe state | <...> |
| MBIST, memory repair, LBIST | <...> |
| Test access, wrappers, test points | <...> |
| Clock-gating test enable | <...> |
| ATPG constraints and exclusions | <...> |
| DFT insertion architecture and generated test artifacts | <...> |

List test ports and tie-offs in Section 6. Define test-mode priority relative to reset, power-down, and functional controls. Use the project-approved clock-gating cell/methodology where needed.

## 17. Physical design and timing integration

### 17.1 Timing constraints and budgets

The IP specification shall define a complete timing-constraint contract for every supported configuration and operating mode. Identify which constraints are owned by the IP and which must be supplied by the SoC integrator. Deliver the corresponding SDC (or flow-equivalent constraint files) with the IP; placeholders below describe required content and are not executable constraints.

#### 17.1.1 Clock and analysis scenarios

For every clock, specify the source object, period/frequency, waveform/duty cycle, primary or generated-clock relationship, master clock, divide/multiply/phase relationship, source/network latency, uncertainty, transition, clock group, and active mode. Define asynchronous, logically exclusive, and physically exclusive relationships where applicable. Identify PVT/RC corners, setup/hold analysis views, operating modes, and case-analysis assumptions.

| Clock ID | Port / source object | Primary/generated and master | Period, waveform, phase / ratio | Latency / uncertainty / transition | Clock group / mode | Constraint source |
|---|---|---|---|---|---|---|
| CLK-CORE | <port or pin> | <primary / generated; master> | <...> | <...> | <...> | <SDC path> |

#### 17.1.2 Interface timing budgets

Specify min and max input/output delays relative to the correct real or virtual clock. Include external device timing assumptions, input driver or transition, output load, source/sink latency allocation, mode conditions, and the budget reserved for the IP versus the surrounding SoC. State how asynchronous control inputs are synchronized and constrained.

| Interface / port group | Direction | Reference clock | External min / max delay | Input transition / output load | IP timing budget | Mode / condition | Constraint source |
|---|---|---|---|---|---|---|---|
| <...> | Input / Output | <...> | <...> | <...> | <...> | <...> | <SDC path> |

Also specify required max transition, max capacitance, max fanout, driving-cell assumptions, and any interface-specific max/min delay requirements.

#### 17.1.3 Timing exception inventory

Specify every exception with its exact SDC command, path endpoints, applicable operating mode, intended timing behavior, and architectural rationale. Avoid broad wildcards or whole-domain exceptions unless every path in scope has the stated timing behavior.

| Exception ID | Type / SDC command | From | Through | To | Value and setup/hold/min/max meaning | Mode / condition | Technical rationale |
|---|---|---|---|---|---|---|---|
| EXC-001 | <set_false_path / set_multicycle_path / set_max_delay / set_min_delay / set_clock_groups / other> | <exact collection> | <optional exact collection> | <exact collection> | <...> | <...> | <architectural timing behavior / applicable requirement> |

Document any use of the following, with tool version and flow-specific semantics:

- **False paths — set_false_path:** identify precise startpoints, through-points, and endpoints, and explain why no functional timing relationship exists. A false-path exception removes the path from normal setup/hold constraint checking; it shall not be used to silence a difficult or failing synchronous path. For asynchronous crossings, identify the CDC structure and prove the crossing separately with CDC/RDC analysis.
- **Multicycle paths — set_multicycle_path:** state the intended launch/capture edges and exact number of setup cycles. Also state the corresponding hold relationship and any explicit -hold value; do not assume a generic hold adjustment without checking the target tool and clock relationship. Specify the functional enable/handshake protocol that prevents early capture or data change.
- **Maximum/minimum delay — set_max_delay and set_min_delay:** state the required bound, whether it applies to datapath only or includes clock effects, exact endpoints, and the reason a normal setup/hold relationship is insufficient.
- **Clock groups — set_clock_groups:** list every clock group and whether the relationship is asynchronous or exclusive. Explain the architecture that supports the exception and ensure synchronizer and CDC requirements remain analyzed by the CDC flow.
- **Case analysis and disabled timing arcs — set_case_analysis / set_disable_timing, if used:** identify the mode or arc, the configuration in which it applies, and the timing paths/arcs excluded by the constraint. Do not disable arcs or modes merely to remove violations.
- **Overlapping exceptions:** define the intended exception for paths that match more than one constraint, according to the selected STA tool and version's precedence rules.

Illustrative SDC forms (replace placeholders, use exact objects, and confirm syntax and semantics for the selected tool/version):

~~~tcl
create_clock -name CLK_CORE -period <period> [get_ports i_clk_core]
create_generated_clock -name CLK_DIV -source [get_pins <source_pin>] \
  -divide_by <ratio> [get_pins <generated_clock_pin>]
set_input_delay -clock CLK_CORE -max <max_delay> [get_ports <input_port>]
set_input_delay -clock CLK_CORE -min <min_delay> [get_ports <input_port>]
set_output_delay -clock CLK_CORE -max <max_delay> [get_ports <output_port>]
set_output_delay -clock CLK_CORE -min <min_delay> [get_ports <output_port>]

set_false_path -from [get_pins <launch_pin>] -to [get_pins <capture_pin>]
set_multicycle_path -setup <setup_cycles> \
  -from [get_pins <launch_pin>] -to [get_pins <capture_pin>]
set_multicycle_path -hold <hold_cycles> \
  -from [get_pins <launch_pin>] -to [get_pins <capture_pin>]
set_max_delay <max_delay> -from [get_pins <launch_pin>] \
  -to [get_pins <capture_pin>]
set_min_delay <min_delay> -from [get_pins <launch_pin>] \
  -to [get_pins <capture_pin>]
set_clock_groups -asynchronous \
  -group [get_clocks CLK_A] -group [get_clocks CLK_B]
~~~

### 17.2 Physical assumptions

| Topic | Requirement / assumption |
|---|---|
| Hard/memory macros and views | <...> |
| Floorplan, placement region, pin placement | <...> |
| Utilization/congestion target | <...> |
| Power intent, clock/reset trees | <...> |
| High-fanout controls, physical-only cells | <...> |
| ECO/spare cells | <...> |
| Extraction and timing-analysis corners | <...> |
| Delivery form: RTL/netlist/hardened layout | <...> |

For soft RTL, distinguish SoC requirements from implementation guidance.

## 18. Security, safety, and reliability

Mark each topic Required, N/A with reason, or TBD.

| Topic | Requirement / rationale | Verification method / expected behavior |
|---|---|---|
| Security boundary and threat assumptions | <...> | <...> |
| Access control / privilege | <...> | <...> |
| Secure clearing / zeroization | <...> | <...> |
| Information leakage / side channels | <...> | <...> |
| ECC/parity and fault detection | <...> | <...> |
| Safety goal / integrity level | <...> | <...> |
| Diagnostics, fail-safe state, recovery | <...> | <...> |
| Error injection for silicon tests | <Only with an ASIL target: for each safety mechanism the software-controlled, guarded injection placed before its detector, or the reason it has none; otherwise N/A> | <software sequence and expected alarm / status> |
| Clock and reset monitors | <Only with an ASIL target: implemented outside the IP at integration; state the Assumption of Use and what the safety result is without them; otherwise N/A> | <integration check> |

## 19. Requirement-to-verification traceability

| Requirement ID | RTL module/location | Test/property | Verification method / analysis | Configuration |
|---|---|---|---|---|
| REQ-FUNC-001 | <...> | TEST-001 | <...> | CFG-BASE |

## 20. Assumptions, dependencies, and decisions

Record technical assumptions, external dependencies, and unresolved decisions here. Give each item an ID and state its effect on behavior, interface, timing, verification, or integration.


| ID | Type | Assumption / dependency / unresolved decision | Technical impact / version / configuration | Resolution / status |
|---|---|---|---|---|
| ASM-001 | Assumption | <...> | <...> | <...> |
| DEP-001 | Dependency | <IP, protocol endpoint, macro, tool, firmware> | <...> | <...> |

## 21. Glossary

| Term / acronym | Definition |
|---|---|
| <term> | <...> |

## 22. References used to shape this template

These sources informed the document organization. Add exact licensed/project manuals to [Normative references](#21-normative-references); this template does not replace them.

1. Arm, *Introducing the Arm architecture*: distinguishes architecture specifications, product-specific Technical Reference Manuals (TRMs), and Configuration/Integration Manuals (CIMs), with CIMs aimed at SoC integration.  
   <https://developer.arm.com/-/media/Arm%20Developer%20Community/PDF/Learn%20the%20Architecture/Introducing%20the%20Arm%20architecture.pdf>
2. Arm, *CoreLink SIE-200 System IP for Embedded Technical Reference Manual*, DDI 0571: functional-description example includes function, port list, bus properties, and read/write timing.  
   <https://developer.arm.com/documentation/ddi0571/latest/functional-description/ahb5-to-internal-sram-interface-module>
3. Synopsys, *DesignWare DW_axi IP Directory*: lists Databook, Installation Guide, Release Notes, and User Guide as distinct documents.  
   <https://www.synopsys.com/dw/ipdir.php?c=DW_axi>
4. Synopsys, *Using DW_ahb_dmac in an AXI Subsystem*: references Databook functional-description and integration-considerations chapters; discusses configuration, interface propagation, subsystem connections, clock assumptions, performance/area trade-offs, and integration.  
   <https://www.synopsys.com/dw/dwtb/ahb_dmac/ahb_dmac.html>
5. Synopsys, *What Is Static Timing Analysis?*: overview of static timing analysis and definitions of false-path and multicycle-path concepts.  
   <https://www.synopsys.com/glossary/what-is-static-timing-analysis.html>

