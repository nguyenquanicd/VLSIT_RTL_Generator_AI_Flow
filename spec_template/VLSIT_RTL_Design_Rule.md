# VLSIT Default RTL Rules for ASIC Synthesis and Tapeout (v2)

> **Purpose:** Default synthesizable SystemVerilog RTL rules for VLSIT projects. Priority: predictable ASIC synthesis, DFT/CDC/lint cleanliness, and tapeout readiness.
> **Repository:** https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
> **Language baseline:** IEEE 1800-2017, limited to constructs the selected synthesis frontend supports.
> **Tag `[NEW]`:** rule added in v2 (not in v1). All other rules keep the v1 intent.

## 0. How to apply this document (for AI agents)

- **MUST / MUST NOT** = mandatory. **SHOULD** = default; deviation needs a written reason in the module header or review notes.

## 1. Scope

- **SCP-01** Covers synthesizable design RTL only. Testbenches, verification-only SVA, and models belong to separate verification source sets.
- **SCP-02** The synthesis environment (top, filelist, parameter overrides, tool and version, options, constraints, libraries) MUST be recorded with every synthesis result. A construct is accepted only when the selected frontend elaborates and synthesizes it as intended.
- **SCP-03** `[NEW]` The only simulation code allowed inside a design file is the simulation branch selected by the flow macro `VLSIT_SYNTHESIS`: the body of `` `ifndef VLSIT_SYNTHESIS `` (up to its `` `else `` or `` `endif ``) or the `` `else `` body of `` `ifdef VLSIT_SYNTHESIS ``, with at most one `` `else `` and no `` `elsif ``. The synthesis, lint, CDC, formal, and equivalence flows define the macro, so this branch is never compiled for them. The synthesizable branch and all other lines follow every rule; the simulation branch is excluded from the rules of this document (it may use P1, P2, P6, P14, P20, P27 constructs) and the checker reports each such branch as a warning with this reason. No other macro gets this exception. It extends SCP-01 and P12 and does not change them.

## 2. Naming (single source)

Use lowercase snake_case for name portions unless the table says uppercase.

| Object | Convention | Example |
|---|---|---|
| Module | `m_<function>` | `m_alu` |
| Input port | `i_<name>` | `i_valid` |
| Output port | `o_<name>` | `o_ready` |
| Input / output interrupt | `i_int_<name>` / `o_int_<name>` | `i_int_timer` |
| DFT input / output | `i_dft_<name>` / `o_dft_<name>` | `i_dft_test_en` |
| DFT scan-mode input / output | `i_dft_scan_<name>` / `o_dft_scan_<name>` | `i_dft_scan_en`, `o_dft_scan_out` |
| Bidirectional port (pad wrapper only) | `io_<name>` | `io_data` |
| Clock input | `i_clk_<domain>` | `i_clk_core` |
| Active-low reset input | `i_rst_n_<domain>` | `i_rst_n_core` |
| Sequential state (any flop or register) | `reg_<name>` | `reg_state` |
| Combinational / interconnect signal | `w_<name>` | `w_result` |
| Module parameter | `PARA_<UPPERCASE>` | `PARA_DATA_W` |
| Localparam | `LPARA_<UPPERCASE>` | `LPARA_COUNT_W` |
| Type name | `<name>_type_def` | `alu_op_type_def` |
| Enum member | `ENUM_<FUNCTION>_<VALUE>` uppercase | `ENUM_ALU_OP_ADD` |
| FSM current state | `reg_fsm_<function>_current_state` | `reg_fsm_ctrl_current_state` |
| FSM next state | `w_fsm_<function>_nxt_state` | `w_fsm_ctrl_nxt_state` |
| FSM state enum member | `ENUM_ST_<FUNCTION>` uppercase | `ENUM_ST_IDLE` |
| Instance, single | `u_<function>` (module name without `m_`) | `m_decode` → `u_decode` |
| Instance, repeated in one parent | `u_<function>_<index>` | `u_lane_0`, `u_lane_1` |
| Instance of a library cell or macro | `u_dont_touch_<function>` | `u_dont_touch_sync_ff`, `u_dont_touch_sram` |
| Generate block | `gen_<function>` | `gen_lane` |
| Combinational process label | `p_com_<function>` | `p_com_control` |
| Sequential process label | `p_ff_<function>` | `p_ff_control` |

- **NAM-09** `[NEW]` The instance name of every technology library cell or memory macro (an instance of a module that is not a design module `m_<function>`) is `u_dont_touch_<function>`, lowercase, with `<function>` naming what the cell does and the whole name within NAM-07. The prefix lets the implementation flow apply `dont_touch` by name pattern. Such cells are instantiated only in the dedicated wrapper modules (CLK-02, HIE-07). It specializes the instance row of the table and does not change `u_<function>` for design modules.
- **NAM-10** `[NEW]` A port at an integration boundary (an IP wrapper, block or TOP port) that belongs to one of these groups uses the group prefix: control and status `i_ctrl_<name>` / `o_ctrl_<name>` and `i_sts_<name>` / `o_sts_<name>`; pad ring `i_pad_<name>`, `o_pad_<name>`, `o_pad_<name>_oe` (`io_<name>` stays pad wrapper only); DMA handshake `i_dma_<name>_req` / `_ack` and `o_dma_<name>_req` / `_ack`; power control `i_power_<name>` / `o_power_<name>`; observation `i_debug_<name>` / `o_debug_<name>`; reset output `o_rst_n_<domain>`. A block that exports an instance port inserts the instance name after the prefix (`o_pad_uart_0_tx`). Clock and reset inputs, interrupt, DFT and protocol ports keep the table, NAM-06 and PRT-01. Existing RTL is not renamed for this rule: its wrapper provides the names.
- **NAM-01** Every replicated name, signal, array, instance, or generated structure uses a zero-based index (`_0`, `_1`, …), local to the parent module and object group. Packed ranges include bit 0 (`[PARA_DATA_W-1:0]`).
- **NAM-02** Values and identifiers fixed by an external protocol or the spec keep their external form.
- **NAM-03** `reg_` means sequential state, not the Verilog `reg` type. Declare such signals as `logic` (or a logic-based enum).
- **NAM-04** Use abbreviations only from the NAM-08 table, consistently. Prefer clear names over undocumented shorthand.
- **NAM-05** `[NEW]` Any other active-low signal (not a reset) ends in `_n` (for example `o_irq_n`). The `_n` goes before any index suffix only if the spec does not fix the name.
- **NAM-06** `[NEW]` Every port used for DFT is named `i_dft_<name>` (input) or `o_dft_<name>` (output). A port used for scan mode is named `i_dft_scan_<name>` or `o_dft_scan_<name>`. These prefixes take precedence over the generic `i_`/`o_` forms, including for DFT clocks and resets. Scan chains replicated per NAM-01, for example `i_dft_scan_in_0`, `o_dft_scan_out_0`.
- **NAM-07** `[NEW]` Every name defined in RTL code MUST NOT exceed 30 characters, counting its prefix and suffix. This covers module, port, signal, parameter, localparam, type, enum member, instance, generate block, and process label names. Shorten the `<function>` or `<name>` part using abbreviations per NAM-04.
- **NAM-08** `[NEW]` When a word or phrase in the table below appears in a name, write its abbreviation. Match the longest phrase first (`output enable` before `enable`). A word not in the table is written in full. `int` and `config` are SystemVerilog reserved words: they appear only inside a longer name, never as a complete identifier.

| Word or phrase | Abbreviation | Word or phrase | Abbreviation |
|---|---|---|---|
| address | `addr` | data | `data` (keep in full) |
| next | `nxt` | interrupt | `int` |
| counter | `cnt` | configuration, configure | `config` |
| enable | `en` | output enable | `oe` |
| clock | `clk` | reset | `rst` |
| request | `req` | acknowledge | `ack` |
| response | `resp` | command | `cmd` |
| select | `sel` | control | `ctrl` |
| status | `sts` | write / read | `wr` / `rd` |
| transmit / receive | `tx` / `rx` | buffer | `buf` |
| pointer | `ptr` | index | `idx` |
| length | `len` | source / destination | `src` / `dst` |
| error | `err` | frequency | `freq` |
| divider | `div` | threshold | `thr` |
| arbiter | `arb` | grant | `gnt` |
| priority | `prio` | multiplexer | `mux` |
| decoder / encoder | `dec` / `enc` | maximum / minimum | `max` / `min` |
| number | `num` | parity | `par` |

Keep in full, never abbreviate: `data`, `valid`, `ready`, `mode`, `depth`, `done`, `busy`, and any name fixed by an external protocol (NAM-02).

## 3. Declarations and data types

### 3.1 Data types and ports

- **TYP-01** Use unsigned 4-state `logic` vectors for all hardware data, with explicit dimensions. Two's-complement values are unsigned vectors; extension and comparison are written explicitly in bit-level logic.
- **TYP-02** Ports:

| Direction | Declaration | Example |
|---|---|---|
| Input | `input wire`, keep packed range | `input wire [PARA_DATA_W-1:0] i_data` |
| Output | `output logic` | `output logic o_ready` |
| Bidirectional (pad/IO wrapper only) | `inout wire` | `inout wire [PAD_W-1:0] io_pad` |

- **TYP-03** Because every port has an explicit type, undeclared identifiers (implicit nets) are found by lint and elaboration checks (see P5). The `default_nettype` directive is not used in design RTL: it is compile-unit state that changes the meaning of every file compiled after it.
- **TYP-04** Internal signals and state use `logic`. Enum-typed signals are allowed only with a logic-based enum.
- **TYP-05** Port interfaces are packed vectors. Types are module-local. SV `interface` and `package` are used only in simulation (verification source set), never in design RTL (see P11).
- **TYP-06** `[NEW]` No redundant declarations. A one-bit port, internal signal, or enum base type is declared without a range (`logic w_x`, `input wire i_x`, `typedef enum logic {...}`), never with a one-bit range such as `[0:0]`; one bit of a vector is selected with `[i]`, never `[i:i]`. An internal signal, localparam, or type that nothing in the module uses is not declared. Ports and parameters belong to the interface and are exempt. A one-bit signal may connect to a vector port of width 1. The "explicit dimensions" of TYP-01 apply to vectors of two or more bits.
- **TYP-07** `[NEW]` Every declared dimension, packed or unpacked, is written most-significant bit (MSB) first and least-significant bit (LSB) last, `[MSB:LSB]`, never `[LSB:MSB]`. A packed vector and an unpacked array both follow this order, for example `logic [PARA_BLK_BITS-1:0] reg_chain [PARA_CTX_N-1:0];`, never `logic [PARA_BLK_BITS-1:0] reg_chain [0:PARA_CTX_N-1];`. A dimension with literal bounds is written high to low, so `[3:0]`, never `[0:3]`; a one-bit range is not written at all (TYP-06). This applies to ports, internal signals, memories, function and task arguments, and user-defined types.

### 3.2 Parameters and constants

- **PAR-01** Overridable parameters: `parameter logic [31:0] PARA_<NAME> = <default>`. Derived localparams use `localparam logic [31:0] LPARA_<NAME>` and are placed in the parameter port list immediately after the parameters (confirm frontend support). Fixed protocol encodings follow PAR-04 and use the exact field width. Localparams are not instance overrides.
- **PAR-02** Immediately above every parameter, write exactly these three comment lines, in this order. "Configurable" alone is not acceptable.
  - `// Parameter Description: ...` purpose of the parameter, plus dependencies or restrictions on other parameters.
  - `// Parameter values: ...` legal values or inclusive range, and the default value.
  - `// Parameter unit: ...` unit of the value (for example `bit`, `byte`, `us`). This line is required. A parameter without a physical unit uses `count` for a quantity or `none` for a mode or flag code.
- **PAR-03** Derive dependent widths (address, counter, field positions) from parameters or localparams; do not repeat literals. Name design-specific constants as parameters, localparams, or enum members; fixed protocol encodings follow PAR-04.
- **PAR-04** Fixed protocol encodings (for example, burst types, response codes, opcodes, and status values) are named width-matched `localparam logic` constants with the prefix `LPARA_`; use those names in `case` items, comparisons, and assignments instead of repeating the numeric encoding. Use an overridable `parameter` only for a configuration choice that the specification explicitly allows the integrator to select; a standard-defined encoding itself is never overridable. For example, AHB `HBURST` values use localparams, while a selected burst policy may be a parameter if the specification exposes that option.

```systemverilog
module m_ahb_ctrl #(
  localparam logic [2:0] LPARA_HBURST_SINGLE = 3'b000,
  localparam logic [2:0] LPARA_HBURST_INCR = 3'b001,
  localparam logic [2:0] LPARA_HBURST_WRAP4 = 3'b010,
  localparam logic [2:0] LPARA_HBURST_INCR4 = 3'b011,
  localparam logic [2:0] LPARA_HBURST_WRAP8 = 3'b100,
  localparam logic [2:0] LPARA_HBURST_INCR8 = 3'b101,
  localparam logic [2:0] LPARA_HBURST_WRAP16 = 3'b110,
  localparam logic [2:0] LPARA_HBURST_INCR16 = 3'b111
) (
  input  wire [2:0] i_ahb_hburst,
  output logic      o_hburst_valid
);

// HBURST decode: marks each defined 3-bit encoding as valid.
always_comb begin : p_com_hburst
  o_hburst_valid = 1'b0;
  case (i_ahb_hburst)
    LPARA_HBURST_SINGLE,
    LPARA_HBURST_INCR,
    LPARA_HBURST_WRAP4,
    LPARA_HBURST_INCR4,
    LPARA_HBURST_WRAP8,
    LPARA_HBURST_INCR8,
    LPARA_HBURST_WRAP16,
    LPARA_HBURST_INCR16: o_hburst_valid = 1'b1;
    default:             o_hburst_valid = 1'b0;
  endcase
end
endmodule
```

```systemverilog
// Parameter Description: datapath width of the operands and the result.
// Parameter values: legal values are 8, 16, 32, or 64; default is 32.
// Parameter unit: bit
parameter logic [31:0] PARA_DATA_W = 32,
```

### 3.3 Enums (finite-state machines and coded fields)

- **ENM-01** Define enum types inside the owning module, logic-based, with explicit member values, named `<name>_type_def`, members `ENUM_<FUNCTION>_<VALUE>`.
- **ENM-02** Every FSM MUST define its states as an enum (ENM-05), which keeps the code readable and lets the synthesis frontend analyze the state encoding. FSM state signals are named per ENM-04 and have the enum type.

```systemverilog
typedef enum logic [1:0] {
  ENUM_ALU_OP_ADD = 2'b00,
  ENUM_ALU_OP_SUB = 2'b01,
  ENUM_ALU_OP_AND = 2'b10
} alu_op_type_def;

alu_op_type_def reg_alu_op;
```

- **ENM-03** `[NEW]` Every FSM MUST define behavior for unused encodings (safe recovery state) unless the spec states they are unreachable and the project accepts don't-care per COM-04.
- **ENM-04** `[NEW]` An FSM (Finite State Machine) uses these state signal names. `<function>` identifies the FSM and follows the NAM-08 abbreviations.
  - Current state: `reg_fsm_<function>_current_state`.
  - Next state: `w_fsm_<function>_nxt_state`.
  - To satisfy NAM-07, `<function>` is at most 8 characters.
- **ENM-05** `[NEW]` Define FSM states as a logic-based enum (ENM-01). Every state member is named `ENUM_ST_<FUNCTION>`, uppercase, with an explicit value, for example `ENUM_ST_IDLE`. This is ENM-01 with the function part `ST`; `<FUNCTION>` is the state name.

```systemverilog
// FSM states: idle until a request arrives, then run, then done.
// Unused encoding 2'b11 recovers to ENUM_ST_IDLE.
typedef enum logic [1:0] {
  ENUM_ST_IDLE = 2'b00,
  ENUM_ST_RUN  = 2'b01,
  ENUM_ST_DONE = 2'b10
} ctrl_state_type_def;

ctrl_state_type_def reg_fsm_ctrl_current_state;
ctrl_state_type_def w_fsm_ctrl_nxt_state;
```

- **ENM-06** `[NEW]` The current-state register of an FSM (`reg_fsm_<function>_current_state`) is assigned in an `always_ff` of its own that holds that register only: its reset value and its update from the next state. Every other flip-flop of the module (output registers, counters, flags, handshake bits) is in another `always_ff`. Each FSM has its own current-state block. This is part 1 of the three-process FSM structure (SEQ-02) made explicit, and it keeps the state update visible to the FSM extraction of the synthesis frontend.

## 4. Combinational logic

- **COM-01** Use `always_comb` or continuous assignment. One process owns each output; one assignment source per signal.
- **COM-02** Assign a default value to every process-owned output at the top of the process, before conditional or case logic, so every path drives every output.
- **COM-03** Case statements: use plain `case` by default. Use `casez` only for intentional wildcard decode. Every `case`/`casez` MUST have an explicit `default`. Use `unique case` only when alternatives are truly mutually exclusive and completeness assumptions hold.
- **COM-04** Default-branch value:
  - Plain `case`: `default` ALWAYS assigns a defined value (the spec's recovery or safe value). `'x` is not allowed.
  - `casez`: `default` assigns `'x` (to every output owned by the process) only when the `casez` is full-case, meaning its items explicitly cover every legal binary selector encoding, and the spec declares the remaining encodings don't-care. The full-case coverage MUST be described in the comment above the process. Otherwise `default` assigns a defined value.
  - `casez` treats `?`/Z bits as wildcards, so `default` does not detect every X/Z selector.
  - Every `'x` default is a review item because it can cause RTL-versus-netlist mismatch.

```systemverilog
// Result selection: computes the requested operation and returns zero for unsupported opcodes.
always_comb begin : p_com_result
  w_result = '0;
  case (i_op)
    ENUM_ALU_OP_ADD: w_result = $bits(w_result)'(i_a + i_b);
    ENUM_ALU_OP_SUB: w_result = $bits(w_result)'(i_a - i_b);
    default:         w_result = '0;
  endcase
end
```

- **COM-05** `[NEW]` Combinational loops are not allowed. Feedback passes through a register.
- **COM-06** `[NEW]` Functions used in RTL are `automatic`, deterministic, and side-effect free (see P9). Prefer direct RTL for a simple expression used once; use a function when logic is reused at multiple RTL call sites or a nontrivial transform is clearer as one named unit. Every function MUST have an immediately preceding comment describing its behavior and any non-obvious width or bit/byte ordering. If a nontrivial function has one call site, its comment also states why the abstraction improves clarity. A function is a source-level abstraction and does not by itself imply shared hardware or reduced area. `[NEW]` A function body reads only its formal `input` arguments, its own local variables, parameters and localparams, and the results of other functions that follow this rule. Every module signal (port, `w_*`, `reg_*`) that the function needs is passed as an `input` argument; a function never reads a module signal by name (P34). Tasks are not used in design RTL. Equivalence and synthesis frontends report a function that reads a module signal as a simulation/synthesis mismatch (for example Formality FMR_VLOG-091, escalated to error FM-089), because its value is not visible in the sensitivity of the caller.
- **COM-07** `[NEW]` An inferred latch is not allowed. Every signal that a combinational process drives MUST be assigned on every path: assign its default at the top of the process (COM-02) so that no `if` or `case` branch leaves it unassigned, and give every `case` a `default` (COM-03). A latch reported by lint (for example verilator `LATCH` or slang `inferred-latch`) is an error and MUST NOT be waived. Intentional storage uses a flip-flop (SEQ-01). Check every legal parameter option and synthesis define branch, including the default, enum options, range boundaries and legal combinations needed to activate each distinct generate path. Check all bits or elements driven by a combinational process, including paths where a loop executes zero times. Record the command, result and logs for each configuration. An unrun configuration remains open.
- **COM-08** `[NEW]` A selection with three or more conditional branches (an `if` followed by two or more `else if`) MUST be written as a `case` or `casez` statement, chosen under COM-03 and COM-04, not as an `if` / `else if` chain. A selection on the value of one signal is a plain `case`. A priority selection among independent conditions is a `casez` on the concatenated condition bits with `?` for the bits of lower priority; it keeps the original priority, and its `default` assigns a defined value unless COM-04 allows `'x`. A chain of one or two conditions (with or without a final `else`), the reset test that opens a sequential process, and an elaboration-time `if` in a generate block are not counted.
- **COM-09** `[NEW]` A value-producing expression uses the bitwise operators `&`, `|`, `^`, and `~`, never the logical operators `&&`, `||`, and `!`. For example, write `assign o_in_rd_en = w_start_new | w_coll_rd;`, never `assign o_in_rd_en = w_start_new || w_coll_rd;`. This applies to continuous assignments, procedural assignments, concatenations, port connections, and the value branches of `? :`.
- **COM-10** `[NEW]` The logical operators `&&`, `||`, and `!` are used only in a condition: the condition of `if` / `else if`, the condition of `? :`, and the condition of a `for` or `while` loop. They are never used where a value is produced (COM-09). Use `~` for bitwise inversion, `&` for bitwise AND, and `|` for bitwise OR in a value expression. The relational operators (`==`, `!=`, `<`, `<=`, `>`, `>=`) are not logical operators and are allowed in both contexts.
- **COM-11** `[NEW]` Procedural control nesting MUST NOT exceed four levels in one `always_comb`, `always_ff`, or function. Count each `if` / `else if` / `else` chain and each `case` / `casez` statement as one level; an `else if` continues the level of its `if`, and a `begin` / `end` block does not add a level. A `case` or `if` inside a `case` item, and a `case` inside an `if`, adds one level. `for` and `while` bodies do not add a level under this rule, and the reset test that opens a sequential process is not counted (COM-08). When a function needs more than four levels, restructure it with a `case`, a helper function, or a submodule.
- **COM-12** `[NEW]` A variable index or part-select base into a vector or array MUST be in range for every value it can take in every parameter configuration. When the index can exceed the declared range (for example a 5-bit index into a vector of `PARA_X_MAX` bits, or a 9-bit index into a 287-entry history), the access is guarded so that an out-of-range index never reaches the select, either by `(w_idx < LEN) ? vec[w_idx] : '0` or by sizing the vector to the full index range. An out-of-range read returns X in simulation and an arbitrary value in synthesis, and an out-of-range write is dropped in simulation, so equivalence tools report a mismatch (P35). This applies to every packed and unpacked dimension, read and write, bit or element select, fixed slice and the full span of an indexed slice. Check both declared bounds, signed or negative indexes, and parameter-dependent sizes and active entry counts. Use widened arithmetic or compare the base against the last legal base to avoid overflow. Document a bound proof or guard on every variable access and check boundary and first-outside cases. A cast or truncation is not a bounds proof.
- **COM-13** `[NEW]` In one `always_ff` or `always_comb`, all assignments to one signal MUST belong to a single selection statement: one `if` / `else if` / `else` chain or one `case` / `casez` (with any nesting inside its branches), plus the reset branch that opens a sequential process and, in an `always_comb`, the default assignment at its top (COM-02). Two or more independent top-level statements that each assign the same signal (for example `if (a) x <= 0; if (b) x <= 1;`), or an unconditional assignment after a selection that assigns it, MUST NOT be written: the priority is then hidden in statement order (the last executed assignment wins), a reader must simulate every statement to know the next value, and a later edit reorders the priority silently. The signal is counted by its name, so the elements and bits of a vector or array count as the same signal; a group of bits with its own function is declared as a signal of its own. Write the priority explicitly: list the conditions from the highest priority (the statement that came last) to the lowest in one chain, as a `casez` on the concatenated condition bits when there are three or more (COM-08), and compute a complex next value in an `always_comb` (`w_<name>_nxt`) that the `always_ff` loads (SEQ rules). For example:

```systemverilog
// Wrong: reg_dpid_i is assigned by four independent if statements; the last true one wins.
if (w_edge_i[19]) reg_dpid_i[gen_ep] <= 1'b0;
if (w_edge_i[20]) reg_dpid_i[gen_ep] <= 1'b1;
if (w_hit_setup[gen_ep] & (gen_ep == 0)) reg_dpid_i[0] <= 1'b1;
if (w_hit_i_commit[gen_ep]) reg_dpid_i[gen_ep] <= ~reg_dpid_i[gen_ep];

// Right: one casez, highest priority first.
casez ({w_hit_i_commit[gen_ep], w_hit_setup[gen_ep] & (gen_ep == 0), w_edge_i[20], w_edge_i[19]})
  4'b1???: reg_dpid_i[gen_ep] <= ~reg_dpid_i[gen_ep];
  4'b01??: reg_dpid_i[gen_ep] <= 1'b1;
  4'b001?: reg_dpid_i[gen_ep] <= 1'b1;
  4'b0001: reg_dpid_i[gen_ep] <= 1'b0;
  default: reg_dpid_i[gen_ep] <= reg_dpid_i[gen_ep];
endcase
```

## 5. Arithmetic and widths

- **ARI-01** Size operands explicitly before arithmetic, comparison, shift, concatenation, and assignment, so expression width and extension are intentional.
- **ARI-02** Assign an expression to a result of the intended width with a destination-width cast: `w_result = $bits(w_result)'(i_a + i_b);`. Preserve carry or overflow in a wider unsigned intermediate before narrowing.
- **ARI-03** Use sized unsigned literals (`8'd3`). Language-level sizing literals and simple Boolean constants are not magic numbers (see P10).
- **ARI-04** Procedural `for` loops in `always_comb` MUST have static bounds. The loop index is an `int` declared in the `for` header, for example `for (int idx = 0; idx < PARA_N; idx++)`. It is never declared outside the loop. Prefer `generate` for structural replication.
- **ARI-05** Do not use the remainder operator `%` or compound assignment `%=` in authored or modified synthesizable RTL, including constant expressions used for elaboration. Resolve static calculations before generating RTL. For runtime remainder behavior, establish the operand width, signedness, divisor range, and reachable input bounds, then choose the smallest equivalent combinational implementation that meets timing. Use a bit slice for a fixed power of two with nonnegative operands, a single compare and subtract only when the dividend is proven below twice the divisor, and terminal-count wrap for an existing cyclic counter. For other cases, compare bounded reduction or shared logic when applicable. Preserve signed remainder behavior and boundary cases. Do not substitute a division operator or an unconditional subtract chain as a shortcut. Use synthesis area and timing to justify a choice when competing implementations are plausible and synthesis is available. Otherwise record the reasoning and the measurement gap.
- **ARI-06** Do not use case or wildcard equality operators `===`, `!==`, `==?` or `!=?` in synthesizable RTL, including elaboration expressions and inactive synthesis branches. Use width-matched `==` or `!=` for binary values, and explicit fixed masks for intentional masked comparison. RTL must not depend on detecting X or Z. These operators remain available in simulation-only verification sources.

## 6. Sequential logic, clocks, and resets

### 6.1 Flip-flops

- **SEQ-01** Model state with `always_ff` and nonblocking assignments. One process updates a given state element. Each process uses one explicit clock; every clock domain is named and documented.
- **SEQ-02** Do not mix sequential and combinational responsibilities in one process. Compute next-state in `always_comb` (`w_*_nxt`), register it in `always_ff`.
- **SEQ-03** Prefer clock-enable logic for conditional state updates over clock gating.
- **SEQ-04** Reset is a design decision from the spec; not every flop needs reset. Control state and validity state MUST be reset. Payload/datapath registers MAY be resetless only when consumers ignore them until an associated valid or initialization state is set; document that condition.

```systemverilog
// Payload capture: stores the next payload.
// Validity state controls when this resetless value is consumed.
always_ff @(posedge i_clk_core) begin : p_ff_payload
  reg_payload <= w_payload_nxt;
end

// Validity control: asynchronously clears the valid state.
// Otherwise it tracks the next-cycle condition.
always_ff @(posedge i_clk_core, negedge i_rst_n_core) begin : p_ff_control
  if (!i_rst_n_core)
    reg_valid <= 1'b0;
  else
    reg_valid <= w_valid_nxt;
end
```

### 6.2 Reset policy

- **RST-01** Use the reset style the spec and methodology select (asynchronous active-low as above, or synchronous). Do not mix styles within one process.
- **RST-02** An asynchronous reset source is synchronized for each receiving clock domain: asynchronous assertion, synchronous deassertion, in a dedicated reset-synchronizer module per domain.
- **RST-03** Reset behavior MUST map to cells in the target library and reset methodology.
- **RST-04** `[NEW]` Resets used by flops MUST be controllable in test mode (scan): any reset override or mux for test lives in the wrapper/reset-controller module, not inside functional leaf logic. Test controls are DFT ports named per NAM-06.

### 6.3 Clock domains and clock gating

- **CLK-01** A clock-domain crossing uses a project-approved structure in a dedicated module (for example a 2-flop synchronizer for single-bit level, handshake or async FIFO with Gray pointers for multi-bit). Crossing sources are registered in their own domain; no combinational logic between the launch flop and the synchronizer.
- **CLK-02** `[NEW]` Synchronizer and clock-gating cells are instantiated in dedicated modules (`m_*_sync`, `m_clk_gate`) so constraints and `dont_touch` apply cleanly.
- **CLK-03** Clock gating MAY be used only with the project-approved integrated clock-gating cell inside a dedicated module. `[NEW]` The module has a test-enable input (named per NAM-06) so gated clocks are forced on in scan mode.
- **CLK-04** Clock generation, dividers, and exceptions are defined by the architecture and constraints; use the edge convention of the domain (see P16).

## 7. Hierarchy, instances, generate, memories

- **HIE-01** One synthesizable module per `.sv` file; the file name equals the module name.
- **HIE-02** Implement the hierarchy in the specification. The IP top holds connections only: interface, parameters, interconnect declarations and named instances, also inside `generate`. An `assign` or a port connection in the top may rename, slice, concatenate, replicate or resize signals, or give a constant. The top MUST NOT contain a process, a function, a gate primitive, an operator on signals (also not `~` or `?:`) or a selection by a run-time index; that logic goes into a named child module. Keep required library and integration boundaries. For fixes, modifications, rework and conversion of existing RTL, preserve the existing module hierarchy unless the user explicitly requests a hierarchy change, and report the logic that the top contains.
- **HIE-03** Connect all ports and parameter overrides by name. Keep bus and its valid/ready/sideband order stable. The grouping and the layout of the module ports follow FIL-06 and FIL-05.
- **HIE-04** Repeated explicit instances of one module get zero-based suffixes. Generate replication starts at index 0 with a descriptive block name; the elaborated hierarchy carries the index (`gen_lane[0].u_lane`).
- **HIE-05** Use compile-time parameters and statically bounded generate loops for structural variation. The `genvar` is declared in the generate-`for` header (`for (genvar gen_idx = 0; ...)`), never separately outside it. Keep elaboration choices separate from run-time behavior.
- **HIE-06** Describe arrays and memories in the pattern the frontend and memory flow support. Confirm inference (depth, width, ports) in synthesis reports. A memory macro sits behind a wrapper that follows the project integration rules. `[NEW]` The wrapper provides the DFT/BIST hooks and bypass required by the methodology.
- **HIE-07** `[NEW]` Technology-specific cells (ICG, synchronizer, memory macro, pad) appear only in dedicated wrapper modules, never in generic logic.

```systemverilog
// Generate one lane instance for each lane in the parameterized design.
for (genvar gen_idx = 0; gen_idx < PARA_LANE_COUNT; gen_idx++) begin : gen_lane
  m_lane u_lane (
    .i_data (i_data[gen_idx]),
    .o_data (o_data[gen_idx])
  );
end
```

## 8. File template and structure

### 8.1 Structure

1. File header comment.
2. `` `timescale 1ns/1ps `` (simulation only; not hardware timing).
3. ANSI module declaration: `parameter` list, then dependent `localparam` list, then ports.
4. Module-local type declarations.
5. Internal signal declarations.
6. Body in order: continuous assignments → combinational processes → sequential processes → submodule instances. Include only what the module needs.

- **FIL-01** Header fields: Project, Author (`<USER_NAME> (user)`), AI Flow, AI Flow Page, Date, Description. The human user is the author; the AI flow is recorded separately.
- **FIL-02** Use ANSI-style declaration.
- **FIL-03** `[NEW]` Indent and align with space characters only. The examples in this document use 2 spaces per indent level.
- **FIL-04** `[NEW]` Branch layout: in an `if`, `else if`, or `else` without `begin`, the statement of the branch is on its own line, indented two spaces more than the `if` or `else`; it never follows the condition or `else` on the same line, and statements of different branches are not aligned to a common column. With `begin`, the `begin` stays at the end of the `if` or `else` line and the statements are indented two spaces more. Example:

```systemverilog
always_ff @(posedge i_clk_core, negedge i_rst_n_core) begin : p_ff_control
  if (!i_rst_n_core)
    reg_valid <= 1'b0;
  else
    reg_valid <= w_valid_nxt;
end
```

- **FIL-05** `[NEW]` Port list alignment: the ports of a module are written one per line in four columns, direction keyword, type, width, and name, and each column starts at the same position for every port of the module. Each column is as narrow as its longest entry plus one space: the direction column is as wide as the longest keyword used, the type column as wide as the longest type, the width column as wide as the longest width. A port without a width leaves the width column blank, so that the names stay aligned. The comma follows the name. Example:

```systemverilog
module m_example (
  // Clock and reset
  input  wire                          i_clk_core,
  input  wire                          i_rst_n_core,

  // Data interface
  input  wire                          i_valid,
  input  wire  [PARA_DATA_W-1:0]       i_data,
  output logic                         o_ready,
  output logic [PARA_DATA_W-1:0]       o_result
);
```

- **FIL-06** `[NEW]` Port groups: the ports are declared in groups of one function, not all inputs and then all outputs. A function is a clock and reset pair, a protocol or interface (for example APB, a write interface, a memory port), a control or status set, or a data path; the inputs and the outputs of the same function are in the same group. Each group starts with a comment line that names it, and one blank line separates the groups. The clock and reset group is first. This replaces the grouping by direction.

### 8.2 Template

```systemverilog
/*
 * Project      : <PROJECT_NAME>
 * Author       : <USER_NAME> (user)
 * AI Flow      : VLSIT RTL Generator AI Automation Flow
 * AI Flow Page : https://github.com/nguyenquanicd/VLSIT_RTL_Generator_AI_Model
 * Date         : YYYY-MM-DD
 * Description  : <MODULE_DESCRIPTION>
 */
`timescale 1ns/1ps

module m_example_alu #(
  // Parameter Description: datapath width of the operands and the result.
  // Parameter values: legal values are 8, 16, 32, or 64; default is 32.
  // Parameter unit: bit
  parameter logic [31:0] PARA_DATA_W = 32,
  localparam logic [31:0] LPARA_OP_W = 1
) (
  input wire [PARA_DATA_W-1:0] i_a,
  input wire [PARA_DATA_W-1:0] i_b,
  input wire [LPARA_OP_W-1:0]  i_op,
  output logic [PARA_DATA_W-1:0] o_result
);

  // Module-local type declarations
  typedef enum logic [LPARA_OP_W-1:0] {
    ENUM_EXAMPLE_OP_ADD = 1'b0,
    ENUM_EXAMPLE_OP_SUB = 1'b1
  } example_op_type_def;

  // Internal signal declarations
  logic [PARA_DATA_W-1:0] w_result;

  // Output mapping forwards the internally computed ALU result to the module interface.
  assign o_result = w_result;

  // ALU result selection: computes the requested operation and returns zero for unsupported opcodes.
  always_comb begin : p_com_result
    w_result = '0;
    case (i_op)
      ENUM_EXAMPLE_OP_ADD: w_result = $bits(w_result)'(i_a + i_b);
      ENUM_EXAMPLE_OP_SUB: w_result = $bits(w_result)'(i_a - i_b);
      default:             w_result = '0;
    endcase
  end

  // Sequential processes, if required by the module
  // Submodule instances

endmodule
```

### 8.3 Structural top example (`m_design_top.sv`)

```systemverilog
module m_design_top (
  input wire i_clk_core,
  input wire i_rst_n_core,
  input wire i_valid,
  output logic o_ready
);
  logic w_valid_to_unit;
  logic w_ready_from_unit;

  // Control block handles input qualification and produces the unit request.
  m_control u_control (
    .i_valid       (i_valid),
    .o_valid       (w_valid_to_unit)
  );

  // Functional unit contains the design logic and returns the handshake response.
  m_unit u_unit (
    .i_clk_core    (i_clk_core),
    .i_rst_n_core  (i_rst_n_core),
    .i_valid       (w_valid_to_unit),
    .o_ready       (w_ready_from_unit)
  );

  // Response mapping forwards the unit handshake to the design boundary.
  m_response u_response (
    .i_ready       (w_ready_from_unit),
    .o_ready       (o_ready)
  );
endmodule
```

## 9. Standard protocol interface naming

- **PRT-01** Port form: `<direction>_<protocol>_<signal>` where `<direction>` is `i`/`o` at the current module boundary (not the Requester/Completer or Manager/Subordinate role) and `<signal>` is the exact mnemonic of the selected protocol revision in lowercase. Do not shorten mnemonics.
- **PRT-02** Protocol clock and reset follow Section 2: APB `PCLK`/`PRESETn` → `i_clk_apb`/`i_rst_n_apb`; AXI `ACLK`/`ARESETn` → `i_clk_axi`/`i_rst_n_axi`. Use another domain suffix when the integration defines a different domain.
- **PRT-03** Include only signals present in the configured protocol revision and interface. Record protocol name, revision, role, and optional-signal configuration with the module interface.

| Protocol | Tag | Signal set | Example |
|---|---|---|---|
| AMBA APB | `apb` | PADDR, PPROT, PSELx, PENABLE, PWRITE, PWDATA, PSTRB, PREADY, PRDATA, PSLVERR; optional PWAKEUP, PAUSER, PWUSER, PRUSER, PBUSER, check signals (PADDRCHK, PREADYCHK, …) | `i_apb_paddr`, `o_apb_pready` |
| AMBA AXI4 | `axi` | AW: AWID, AWADDR, AWLEN, AWSIZE, AWBURST, AWLOCK, AWCACHE, AWPROT, AWQOS, AWREGION, AWUSER, AWVALID, AWREADY. W: WDATA, WSTRB, WLAST, WUSER, WVALID, WREADY. B: BID, BRESP, BUSER, BVALID, BREADY. AR: ARID, ARADDR, ARLEN, ARSIZE, ARBURST, ARLOCK, ARCACHE, ARPROT, ARQOS, ARREGION, ARUSER, ARVALID, ARREADY. R: RID, RDATA, RRESP, RLAST, RUSER, RVALID, RREADY | `o_axi_awaddr`, `i_axi_rdata` |
| AMBA AXI4-Lite | `axil` | AWVALID/AWREADY/AWADDR/AWPROT; WVALID/WREADY/WDATA/WSTRB; BVALID/BREADY/BRESP; ARVALID/ARREADY/ARADDR/ARPROT; RVALID/RREADY/RDATA/RRESP. Do not add AXI4-only fields | `o_axil_awvalid`, `i_axil_rdata` |

- **PRT-04** AXI3-only fields and AXI5/ACE extensions are used only when the selected interface specification defines them. Other protocols use their conventional lowercase tag and canonical mnemonics.
- References: Arm IHI 0024D (APB), Arm IHI 0022H (AXI and ACE; AXI4-Lite in Part B).

## 10. Prohibited constructs (single location)

`P1–P22` keep the v1 numbering. `P23+` are `[NEW]`.

| ID | Prohibited | Use instead |
|---|---|---|
| P1 | Delay controls (`#`) in RTL. `#(...)` parameter overrides are allowed | No delay in synthesizable RTL |
| P2 | `initial` blocks and simulation-time initialization | Reset behavior, or a macro initialization supported by the flow |
| P3 | `casex` | `case`; `casez` only per COM-03 |
| P4 | `defparam` | Named parameter override at the instance |
| P5 | Implicit nets from undeclared identifiers | Declare all signals; find them with lint and elaboration checks (TYP-03) |
| P6 | Plain `always` (any event-control or wildcard form) | `always_comb`, `always_ff` |
| P7 | `always_latch` and inferred or intentional latches (COM-07) | Default assignments (COM-02, COM-07) or edge-triggered state |
| P8 | Multiple drivers on one signal | One assignment source |
| P9 | Functions with side effects or static state | Deterministic `automatic` functions (COM-06) |
| P10 | Unexplained magic numbers | Named `localparam` or enum member for fixed encodings; `parameter` only for specification-approved configurable values (PAR-04) |
| P11 | `package` declarations and imports; SV `interface`/`modport` in design RTL. Allowed in simulation-only verification sources | Module-local types; packed-vector ports |
| P12 | `` `define `` and `` `undef `` in RTL. Macros defined by the flow may be referenced | Parameters and localparams |
| P13 | Positional instance connections and `.*` | Named connections (HIE-03) |
| P14 | Testbench-only system tasks and random stimulus | Put them in verification sources |
| P15 | Combinational logic that gates or derives a functional clock; a clock used as ordinary data | Clock enable, or approved ICG (CLK-03) |
| P16 | State on both edges, or on an edge different from the domain convention, without architectural approval | Document edge relationship and constraints when unavoidable |
| P17 | `inout` in functional logic | Pad or IO wrapper only |
| P18 | Commented-out RTL code | Remove; keep in version control |
| P19 | SVA in the synthesizable RTL source set | Verification files (Section 12) |
| P20 | `reg`, `wire`, `integer`, or other non-`logic` declarations for ordinary signals (exceptions: `wire` inputs and `wire` inouts) | TYP-02, TYP-04 |
| P21 | Two-state types (`bit`, `byte`, `shortint`, `int`, `longint`, enums based on them). Exceptions: `int` only as a procedural `for` index declared in the `for` header (ARI-04); `genvar` only as an index declared in the generate-`for` header (HIE-05). Neither is declared outside its loop, and neither is a hardware signal | 4-state `logic` |
| P22 | Signed declarations, casts, literals (`signed`, `$signed`, `8'sd3`) | Unsigned vectors and literals (TYP-01) |
| P23 | `[NEW]` Combinational loops | Register the feedback (COM-05) |
| P24 | `[NEW]` Internal tri-state: `'z` / `1'bz` assignments outside the pad or IO wrapper | Mux logic |
| P25 | `[NEW]` Synthesis pragmas that change function or hide logic (`translate_off`/`synthesis off`, `full_case`, `parallel_case`) | Explicit RTL; `unique case` per COM-03 |
| P26 | `[NEW]` Hierarchical (cross-module) references in RTL, `force`/`release`, `fork`/`join`, `wait`, `disable` | Ports and named connections |
| P27 | `[NEW]` Non-synthesizable data types and constructs: `real`, `string`, `event`, classes, dynamic or associative arrays, queues | Static packed/unpacked `logic` arrays |
| P28 | `[NEW]` Unregistered logic between a clock-domain crossing launch flop and its synchronizer; logic between synchronizer stages | CLK-01 |
| P29 | `[NEW]` Tab characters (`\t`) in RTL source files | Space characters only (FIL-03) |
| P30 | `[NEW]` One-bit ranges (`[0:0]`, `[i:i]`) and internal signals, localparams, or types that nothing uses | Range-free one-bit declarations; remove the unused declaration (TYP-06) |
| P31 | `[NEW]` Ascending dimensions, `[LSB:MSB]` (`[0:PARA_CTX_N-1]`, `[0:3]`), for packed or unpacked arrays | MSB:LSB order for every dimension (TYP-07) |
| P32 | `[NEW]` Logical operators `&&`, `\|\|`, `!` in a value-producing expression | Bitwise `&`, `\|`, `~` (COM-09, COM-10) |
| P33 | `[NEW]` More than four nested `case` / `casez` / `if` / `else if` levels in one procedural block or function | Restructure with `case`, a helper function, or a submodule (COM-11) |
| P34 | `[NEW]` A function that reads a module signal (port, `w_*`, `reg_*`) by name; any `task` in design RTL | Pass the signal as an `input` argument (COM-06) |
| P35 | Any vector or array access outside a declared bound or legal active capacity, including its full slice | Range proof or guards for every dimension (COM-12) |
| P36 | `[NEW]` A `` `default_nettype `` directive, with any value, in design RTL | Explicit declarations; lint finds undeclared identifiers (TYP-03) |
| P37 | `[NEW]` One signal assigned by two or more independent top-level statements of the same process (`if (a) x <= 0; if (b) x <= 1;`) | One `if` / `else if` chain or one `case` / `casez` per signal, priority written explicitly (COM-13) |

## 11. Tapeout readiness checklist

Confirm before accepting an RTL handoff:

- **Reproducibility:** synthesis top, parameter values, filelist, frontend version, options, constraints, and target libraries are recorded; the final report preserves the exact tool configuration and logs.
- **Elaboration and lint:** the intended configuration elaborates with the expected hierarchy. Lint findings for width, unsigned sizing, inferred storage, multiple drivers, undriven and unused signals, and unsupported constructs are resolved or waived. `[NEW]` Waivers carry a rationale and reviewer. `[NEW]` An inferred latch is never waived; it is fixed (COM-07).
- **CDC/RDC `[NEW]`:** CDC and reset-domain-crossing analysis is clean or waived; every crossing uses an approved structure (CLK-01, RST-02).
- **Synthesis QoR:** register, memory, and logic inference matches the architecture; unresolved cells are explained; reset maps to library cells (RST-03).
- **Equivalence `[NEW]`:** RTL-to-netlist formal equivalence is planned for the flow; don't-care use (COM-04) is reviewed because it can produce RTL-versus-netlist mismatch. The RTL is read by the equivalence tool without any RTL-interpretation or simulation/synthesis mismatch message and without a message filter or waiver (functions per COM-06, indexes per COM-12, P6, P2, P25, P8, P36).
- **DFT readiness `[NEW]`:** scan-insertable design: no latches, comb loops, or internal tri-states; clocks and resets are controllable in test mode; ICGs have test enable (CLK-03); memories have wrappers with test hooks (HIE-06).
- **Constraints and power `[NEW]`:** SDC covers all clocks (including generated), I/O, and exceptions matching architectural intent; UPF or power intent is consistent with the RTL hierarchy when low-power is used.
- **Source-set hygiene:** verification-only files are excluded from the synthesis filelist.
- **Timing:** timing claims are supported by the project constraints and STA flow. RTL synthesis alone is not timing signoff.

## 12. Comments and assertions

- **CMT-01** Add a concise functional comment before each distinct logic section: each continuous-assignment group, each combinational or sequential process, and each related group of submodule instances. State the behavior, assumptions, reset/validity conditions, and recovery behavior. Start each named function group with a concise comment tied to its specification function block. Describe its purpose and, where relevant, update or hold conditions, reset, priority, data transformation or error handling.
- **CMT-02** Also explain design intent, protocol assumptions, non-obvious sizing, resetless-state conditions, and synthesis-sensitive structures. Describe behavior or rationale, not statement-by-statement paraphrase.
- **CMT-03** Keep comments synchronized with the implementation.
- **CMT-05** `[NEW]` A comment line MUST NOT exceed 100 characters. Split a longer comment into several `//` lines, each a readable phrase, so it does not overflow the screen. The parameter comment structure is defined by PAR-02.
- **CMT-04** Write and bind SVA in dedicated verification files that belong to the verification source set (see P19).

## 13. Checker identifiers and aliases

`vlsit_rtl_check.py` reports a small number of identifiers that are not rules of this document. Each maps to a rule above or marks an exemption. Findings use canonical rule IDs where available. The checker does not emit aliases that collide with permanent skill rule IDs.

| Checker ID | Reported meaning | Canonical rule or status |
|---|---|---|
| R-019 | A selection with three or more conditional branches | COM-08 |
| R-027 | Simulation branch selected by `VLSIT_SYNTHESIS` (warning) | SCP-03 |
| R-032 | Library cell model `VLSIT_CELL_<FUNCTION>`, pin names accepted (warning) | Exemption, section 2 table |
| R-035 | No redundant declaration | TYP-06 |
| R-036 | The `always_ff` of an FSM current state holds that register only | ENM-06 |
| R-038 | No `default_nettype directive | TYP-03, P5 |
| R-040 | Output of an APB-CSR-Generator older than 2.0 (warning) | Exemption |
| CHK-11 | Tapeout readiness checklist of section 11 | Manual, section 11 |
