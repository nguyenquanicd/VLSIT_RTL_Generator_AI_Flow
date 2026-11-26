// INT-009: Fresh operation after a reset between packets
// Software flow: no CSR. Transaction sequence: Complete one full packet and reset. Reset, drive 1 input words, apply source gap 0, first sink delay 0, stall period 0, keep pattern 1, and packet rule 0. Drain and compare.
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
      9: begin exercise(1,0,0,0,0,0,0,0); reset_case(); exercise(1,0,0,0,1,0,0,0); end
