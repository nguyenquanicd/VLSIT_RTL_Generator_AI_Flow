# Gate 3a review: AXI4-Stream baseline and REQ-006

**Gate 3a approved.** This page preserves the review and pre-fix simulation. See the [Gate 4/5 review](integrated_verification_review.md) for the fresh run. The selected normative document is [Arm IHI 0051B, Issue B, ID040921](https://documentation-service.arm.com/static/64819f1516f0f201aa6b963c), AXI4-Stream profile. Sections 2.2, 2.4.3, 2.5.1 and 2.6.1 cover handshake, downsizing, TKEEP and empty packet-ending transfers. The warning and fixed output slice count are DOWNSCALER policy.

- Accept an empty beat when VALID and READY are both high.
- Forward two empty output beats at 64 to 32 bits. Only the final slice can carry the input TLAST. Payload bytes with TKEEP=0 have no data requirement.
- Assert the warning only for the accepting cycle. Each acceptance is a distinct event, including consecutive accepts. Stalled empty input produces no warning.

Review the [specification](../spec/axi_downscaler_spec.md), [contract](../schemas/verification_contract.json), [test plan](../schemas/selected_testplan.json) and [INT-010 testcase](../src/tb/integrated/int_010.svh).

## Diagnostic results

Icarus compiled the interface shell and DUT. INT-001 through INT-009 completed. INT-010 completed its initial two accepted empty beats and began the stalled phase. At 155 ns, the waveform shows VALID=1, READY=0, TKEEP=0 and o_err_protocol=1. CK-ERR-STALL expected warning low and failed. The simulator stopped at that checkpoint, so later drain and recovery checks in this case remain unexecuted. The RTL was not edited.

- [INT-010 log](../work/integrated_audit/20261126_003233_056245/baseline-INT-010.log)
- [INT-010 VCD waveform](../work/integrated_audit/20261126_003233_056245/INT-010/wave.vcd)
- [Waveform observation](../work/integrated_audit/20261126_003233_056245/req006_waveform_observation.json)

Gate 3a was explicitly approved after this review. FIFO overflow and underflow reachability, reset timing and behavior with data pending, other width ratios, and timing closure remain separate open items. The previous 10-pass and shared TLAST fault evidence belongs to the earlier baseline.
