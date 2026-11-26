// INT-010: Accepted empty transfers through backpressure
// Software flow: no CSR. Transaction sequence: Send two empty beats with TLAST=0 then 1; drain them. Send 14 empty beats with the sink initially stalled; hold the pending input until accepted and drain both slices per input. Send two nonempty beats without reset.
// Method: input warning checker and independent output slice scoreboard.
// Targeted fault: warning based on TVALID and TKEEP without TREADY.
// Timeout: 512 cycles per phase. Replay: make integrated-test TC=10.
// CK-COUNT REQ-001: after draining accepted input -> two accepted output beats per accepted input.
// CK-DATA REQ-002: at each output handshake -> correct LSB-first bytes qualified by TKEEP.
// CK-LAST REQ-003: at each output handshake -> TLAST only on the final slice of a terminating input.
// CK-KEEP REQ-006: at each output handshake -> two zero-keep slices for each accepted empty input.
// CK-FIFO REQ-005: on each legal traffic cycle -> no spurious FIFO error.
// CK-RESET REQ-011: after reset before any input -> output valid low.
// CK-PROTO REQ-006: on each legal traffic cycle -> no warning for nonempty or idle inputs.
// CK-HOLD REQ-007: after a stalled output -> valid and qualified payload stable.
// CK-PRESSURE REQ-004: while the sink is stalled -> sustained input backpressure.
// CK-ERR-ACCEPT REQ-006: empty input at VALID and READY -> warning high at handshake.
// CK-ERR-STALL REQ-006: empty input at VALID with READY low -> warning low on every stalled edge.
// CK-ERR-STALL-HIT REQ-006: after the pressure phase -> at least one stalled empty input was observed.
      10: begin
        exercise(2,2,0,0,3,1,0,0);
        exercise(14,0,60,0,3,1,1,0);
        exercise(2,0,0,0,0,1,0,0);
      end
