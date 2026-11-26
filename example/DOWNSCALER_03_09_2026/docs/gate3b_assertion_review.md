# Gate 3b assertion review

Gate 3a and Gate 4 are approved. Gate 3b is pending explicit review. The Gate 4 baseline hash revalidated; the approved testcase sources, shared harness and Makefile are unchanged. Gate 5 was not run.

[Assertion source](../src/sva/axi_downscaler_gate3b_checks.sv) | [Adapter](../src/sva/axi_downscaler_gate3b_integrated.sv) | [Reset scenario](../src/sva/axi_downscaler_gate3b_reset.sv) | [Command and status record](../work/gate3b_review/20261126_072946_140283/commands.json)

## Properties and activated conditions

| Property | Source | Expected behavior | Observations |
|---|---|---|---|
| A_WARN | REQ-006, IHI 0051B 2.2 and 2.5.1 | Warning only for empty input acceptance. Low on stalls, idle and nonempty inputs. | 16 empty accept, 57 empty stall, 269 other sampled cycles |
| A_LAST, A_OUTPUT_HAS_INPUT | REQ-001, REQ-003, IHI 0051B 2.4.3 and 2.6 | Track slices from accepted inputs. TLAST appears only on the last slice of a terminating input, and the model drains. | 23 TLAST asserted, 125 TLAST clear |
| A_OUT_HOLD | REQ-007, IHI 0051B 2.2 | Retain output VALID, data, KEEP and LAST through backpressure. | 140 checks. Also observed 140 output valid while ready was low. |
| A_INPUT_ENV | REQ-007, environment check | Hold input stable during backpressure. | 140 checks. Observed 106 source pressure samples and 4 recovery events. |
| A_RESET_LOW, A_RESET_EXIT | REQ-011, IHI 0051B 2.8.2 | Output VALID low during reset and at the first sample observing release. | Dedicated run: 7 reset samples and 2 exit samples. |
| A_RESET_RELEASE_ENV | REQ-011, environment check | Dedicated driver releases reset after a rising clock edge. | 2 synchronized releases. |

Icarus compiled with the interface shell and ran all ten cases with the real DUT plus the dedicated reset scenario. The checker uses clocked immediate assertions with explicit activity counters. This is simulation evidence. No formal proof was run. The dedicated reset scenario asserts reset asynchronously and releases at the rising edge, with no transfer pending at reset. The frozen Gate 4 harness initializes reset low at time zero and releases on a falling edge; its first sampled reset edge is excluded and the harness is not used as evidence of correct reset release. The original strict monitor exposed an X at that first edge. Aborting an outstanding packet at reset and exact internal FIFO-full behavior remain outside this interface-only review.

[Shell compile](../work/gate3b_review/20261126_072946_140283/sva-shell-compile.log) | [DUT compile](../work/gate3b_review/20261126_072946_140283/sva-dut-compile.log) | [Reset log](../work/gate3b_review/20261126_072946_140283/reset/assert-reset.log) | [Reset VCD](../work/gate3b_review/20261126_072946_140283/reset/trace/wave.vcd) | [Activity record](../work/gate3b_review/20261126_072946_140283/assertion_coverage.json)

A disposable RTL copy reproduced the old warning without READY. A_WARN rejected it at 155 ns while VALID=1, READY=0 and TKEEP=0. [Negative log](../work/gate3b_review/20261126_072946_140283/warning_mutant/assert-fault-INT-010.log) | [Negative VCD](../work/gate3b_review/20261126_072946_140283/warning_mutant/INT-010/wave.vcd)

## Regression evidence

| Case | Warning accept/stall hits | TLAST set/clear hits | Output hold hits | Log | Waveform |
|---|---:|---:|---:|---|---|
| INT-001 | 0/0 | 1/1 | 0 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-001.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-001/wave.vcd) |
| INT-002 | 0/0 | 1/7 | 0 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-002.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-002/wave.vcd) |
| INT-003 | 0/0 | 5/5 | 0 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-003.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-003/wave.vcd) |
| INT-004 | 0/0 | 1/5 | 5 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-004.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-004/wave.vcd) |
| INT-005 | 0/0 | 5/5 | 10 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-005.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-005/wave.vcd) |
| INT-006 | 0/0 | 1/27 | 58 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-006.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-006/wave.vcd) |
| INT-007 | 0/0 | 3/9 | 9 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-007.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-007/wave.vcd) |
| INT-008 | 0/0 | 1/31 | 0 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-008.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-008/wave.vcd) |
| INT-009 | 0/0 | 2/2 | 0 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-009.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-009/wave.vcd) |
| INT-010 | 16/57 | 3/33 | 58 | [log](../work/gate3b_review/20261126_072946_140283/assert-INT-010.log) | [VCD](../work/gate3b_review/20261126_072946_140283/INT-010/wave.vcd) |
