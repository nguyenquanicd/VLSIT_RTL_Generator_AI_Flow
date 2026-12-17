---
module: "<m_module>"
top_specification: "../VLSIT_<DESIGN_FUNCTION>_HDS.md"
revision: "0.1"
---

# M<NN>. <m_module> module specification

This file is one section of the IP specification (rules R-081 to R-084). The TOP specification `../VLSIT_<DESIGN_FUNCTION>_HDS.md` holds the IP-level requirements, interfaces, registers and PPA targets; this file narrows them to one module and adds only what the module needs. Refer to the TOP specification instead of copying it. Every behavior traces to a requirement of the TOP specification (`REQ-...`).

## 1. Overview

| Item | Value |
|---|---|
| Module | `<m_module>` |
| Parent and instance names | <parent / u_instance, from TOP section 14.2> |
| Purpose | <what the module does, in design terms> |
| TOP requirements implemented | <REQ-...> |
| Clock and reset domains | <clock and reset of each domain, from TOP section 7> |

## 2. Features

| Feature ID | Feature | Configuration or applicability | Requirement |
|---|---|---|---|
| MF-01 | <feature> | <always / parameter value> | <REQ-...> |

## 3. Functions

| Function ID | Function | Trigger | Observable result | Latency (cycles) | Requirement |
|---|---|---|---|---|---|
| MFN-01 | <function> | <event or condition> | <what changes at a port or in a register> | <n> | <REQ-...> |

## 4. Architecture

### 4.1 Function blocks and child instances

Name each function block for the RTL group comment. Describe its responsibility and relevant update, hold, reset and priority behavior.

List the function blocks (logic written directly in the RTL of this module, drawn with a dashed outline) and the child module instances (solid outline). At most 10 function blocks.

| Block | Type | Function | State elements | Inputs (from) | Outputs (to) |
|---|---|---|---|---|---|
| <Byte counter> | function | <what it computes> | <registers and width, or none> | <block or port> | <block or port> |
| <u_child> | instance (`<m_child>`) | <function of the child> | <see its module specification> | <block or port> | <block or port> |

### 4.2 Block diagram

<Insert the draw.io block diagram with `vlsit_spec_diagram.py insert <this file> --section 4.2`: function blocks dashed with label line 2 `(function)`, child instances solid, every block connected to a peer by a labeled interface.>

## 5. Interface

### 5.1 Port table

| Port | Direction | Width | Signal type | Clock domain | Reset value | Function | Connected to |
|---|---|---|---|---|---|---|---|
| <i_name> | input | <w> | <level / pulse / clock / reset / data / static> | <domain> | <value> | <function> | <block or parent port> |

### 5.2 Interface groups and protocol

<Each interface group of the ports: protocol or handshake, active side, ordering and back-pressure rules, with the TOP section that defines it.>

## 6. Parameters

| Parameter | Default | Legal values | Effect on ports, logic and latency |
|---|---|---|---|
| <PARA_NAME> | <value> | <range> | <effect> |

## 7. FSMs

<For each FSM of this module: purpose, state table (state, function, outputs, exits) and the draw.io figure with its JSON source (R-068 to R-070). Write "None: <reason>" when the module has no FSM.>

## 8. Waveforms

| WF ID | Function | Scenario | Signals | Figure |
|---|---|---|---|---|
| MWF-01 | <MFN-01> | <success / error / corner case> | <signals> | <figures/<file>.svg> |

Cover every function of section 3 and the success and error case of every interface group of section 5.2 (R-084).

## 9. Registers used

| Register.field | Access | Use in this module |
|---|---|---|
| <prefix_reg.field> | <rw / ro / w1c / ...> | <effect> |

Write "None" when the module uses no register field.

## 10. PPA

| Clock domain | Target frequency | Depth target (TOP 13.1) | Deepest path of this module (estimate and method) | Decision |
|---|---|---|---|---|
| <CLK-CORE> | <MHz> | <N levels> | <path, estimated levels> | <within target / pipeline / split, latency effect> |

Area and power estimate: <flip-flop count, memories, relative size, activity assumptions>.

## 11. Reset, errors and corner cases

<Reset values and behavior, error detection and reporting, back-pressure, boundary and simultaneous events.>

## 12. Verification notes

| Item | Method | Check |
|---|---|---|
| <MFN-01> | <simulation / formal / both> | <what must be observed> |

## 13. Open items

| ID | Item | Owner | Status |
|---|---|---|---|
| <MOI-01> | <open question> | <owner> | <open / closed> |
