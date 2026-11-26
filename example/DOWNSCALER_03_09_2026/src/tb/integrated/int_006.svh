// INT-006: FIFO saturation and ordered recovery
// Software flow: no CSR. Transaction sequence: Reset, drive 14 input words, apply source gap 0, first sink delay 60, stall period 0, keep pattern 0, and packet rule 1. Drain and compare.
// Method: compare observed handshakes against a specification-only slice model.
// Targeted fault: final-slice TLAST stuck low. Reproduce via make integrated-test.
// All checks are bounded to 512 cycles; a mismatch or absence of observations fails.
// CK-COUNT REQ-001: after draining accepted input -> two accepted output beats per accepted input.
// CK-DATA REQ-002: at each output handshake -> the correct LSB-first qualified bytes.
// CK-LAST REQ-003: at each output handshake -> TLAST only on the final slice of a terminating input.
// CK-KEEP REQ-001: at each output handshake -> input byte qualifiers preserved per slice.
// CK-FIFO REQ-005: on each legal traffic cycle -> no spurious FIFO error.
// CK-RESET REQ-011: after reset before any input -> output valid low.
// CK-PROTO REQ-006: on each legal traffic cycle -> no warning for nonempty or idle inputs.
// CK-HOLD REQ-007: after a stalled valid output -> valid, data, keep and last stable.
// CK-PRESSURE REQ-004: under extended output stall -> three consecutive cycles of input backpressure.
      6: begin  exercise(14,0,60,0,0,1,1,0); end
