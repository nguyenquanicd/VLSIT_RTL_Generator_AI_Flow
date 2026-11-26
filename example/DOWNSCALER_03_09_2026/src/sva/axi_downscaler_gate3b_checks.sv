// Gate 3b contract checks. Clocked immediate assertions support Icarus.
// Expectations use only the approved external handshake and slice rules.
`timescale 1ns/1ps
module axi_downscaler_gate3b_checks #(
  parameter integer RATIO = 2,
  parameter bit CHECK_RESET_RELEASE = 0,
  parameter bit LEGACY_INITIAL_RESET = 0
) (
  input wire clk, resetn,
  input wire s_valid, s_ready, s_last,
  input wire [63:0] s_data,
  input wire [7:0] s_keep,
  input wire m_valid, m_ready, m_last,
  input wire [31:0] m_data,
  input wire [3:0] m_keep,
  input wire err_protocol
);
  localparam integer CAPACITY = 512;
  bit pending_last [0:CAPACITY-1];
  integer head = 0, tail = 0, pending = 0;
  integer slice_index;
  bit s_held = 0, m_held = 0, reset_seen = 0, previous_reset = 0;
  logic [72:0] s_previous;
  logic [36:0] m_previous;
  time last_rising_edge;

  // Each counter is the explicit antecedent cover for a clocked check.
  integer warn_accept = 0, warn_stall = 0, warn_other = 0;
  integer last_set = 0, last_clear = 0, input_accepted = 0, output_accepted = 0;
  integer output_hold = 0, input_hold = 0, output_stall = 0;
  integer input_pressure = 0, release_progress = 0;
  bit saw_pressure = 0;
  integer reset_low = 0, reset_exit = 0, reset_release = 0;
  integer startup_unobserved = 0;

  always @(posedge clk) begin
    last_rising_edge = $time;
    if (!resetn) begin
      previous_reset = 0;
      // NL: Output VALID must be low on sampled clocks during reset.
      // REQ-011; Arm IHI 0051B section 2.8.2.
      if (LEGACY_INITIAL_RESET && !reset_seen) begin
        // The archived harness starts reset low at time zero. Its first
        // sampled edge initializes the DUT and is excluded from reset coverage.
        startup_unobserved++;
      end else begin
        A_RESET_LOW: assert (m_valid === 1'b0) else $fatal(1,"A_RESET_LOW");
        reset_low++;
      end
      reset_seen = 1;
      head = 0; tail = 0; pending = 0;
      m_held = 0; s_held = 0; saw_pressure = 0;
    end else if (reset_seen) begin
      if (!previous_reset) begin
        // NL: At the first edge observing released reset, no output is valid yet.
        // REQ-011; Arm IHI 0051B section 2.8.2.
        A_RESET_EXIT: assert (m_valid === 1'b0) else $fatal(1,"A_RESET_EXIT");
        reset_exit++;
      end
      previous_reset = 1;
      // NL: The warning is high exactly at acceptance of an empty input beat.
      // REQ-006; Arm IHI 0051B sections 2.2, 2.5.1 and 2.6.1.
      A_WARN: assert ((err_protocol == (s_valid && s_ready && s_keep == 0)) === 1'b1)
        else $fatal(1,"A_WARN valid=%b ready=%b keep=%h warning=%b",s_valid,s_ready,s_keep,err_protocol);
      if (s_valid && s_keep == 0) begin
        if (s_ready) warn_accept++; else warn_stall++;
      end else warn_other++;

      if (m_held) begin
        // NL: Once output VALID is high, hold it and the payload until acceptance.
        // REQ-007; Arm IHI 0051B sections 2.2 and 2.2.1.
        A_OUT_HOLD: assert (m_valid === 1'b1 && {m_last,m_keep,m_data} === m_previous)
          else $fatal(1,"A_OUT_HOLD");
        output_hold++;
      end
      if (s_held) begin
        // NL: Test driver must hold input VALID and payload through a stall.
        // REQ-007 environment obligation, not a DUT assertion.
        A_INPUT_ENV: assert (s_valid === 1'b1 && {s_last,s_keep,s_data} === s_previous)
          else $fatal(1,"A_INPUT_ENV");
        input_hold++;
      end
      m_held = (m_valid === 1'b1 && m_ready === 1'b0);
      s_held = (s_valid === 1'b1 && s_ready === 1'b0);
      if (m_held) begin m_previous = {m_last,m_keep,m_data}; output_stall++; end
      if (s_held) s_previous = {s_last,s_keep,s_data};
      if (s_held && !m_ready) begin
        input_pressure++;
        saw_pressure = 1;
      end
      if (saw_pressure && s_valid && s_ready && m_ready) begin
        release_progress++;
        saw_pressure = 0;
      end

      if (s_valid && s_ready) begin
        input_accepted++;
        A_MODEL_CAPACITY: assert (pending <= CAPACITY-RATIO)
          else $fatal(1,"A_MODEL_CAPACITY (verification model)");
        for (slice_index=0; slice_index<RATIO; slice_index++) begin
          pending_last[tail] = s_last && slice_index == RATIO-1;
          tail = (tail+1)%CAPACITY;
          pending++;
        end
      end
      if (m_valid && m_ready) begin
        output_accepted++;
        // NL: No output transfer may appear without a corresponding input slice.
        // REQ-001 and REQ-003, using accepted transfers only.
        A_OUTPUT_HAS_INPUT: assert (pending > 0) else $fatal(1,"A_OUTPUT_HAS_INPUT");
        // NL: Only the last slice of a packet-ending input carries TLAST.
        // REQ-003; Arm IHI 0051B sections 2.4.3 and 2.6.
        A_LAST: assert (m_last === pending_last[head])
          else $fatal(1,"A_LAST expected=%b observed=%b",pending_last[head],m_last);
        if (pending_last[head]) last_set++; else last_clear++;
        head = (head+1)%CAPACITY;
        pending--;
      end
    end
  end

  generate if (CHECK_RESET_RELEASE) begin : reset_driver_check
    always @(posedge resetn) begin
      // NL: The dedicated driver releases reset at a rising edge, after sampling.
      // REQ-011 environment obligation; legacy regression release is not credited.
      A_RESET_RELEASE_ENV: assert (clk === 1'b1 && $time == last_rising_edge)
        else $fatal(1,"A_RESET_RELEASE_ENV");
      reset_release++;
    end
  end endgenerate

  final begin
    $display("COVER warn_accept=%0d warn_stall=%0d warn_other=%0d last_set=%0d last_clear=%0d",
             warn_accept,warn_stall,warn_other,last_set,last_clear);
    $display("COVER output_hold=%0d input_hold=%0d output_stall=%0d input_pressure=%0d release_progress=%0d",
             output_hold,input_hold,output_stall,input_pressure,release_progress);
    $display("COVER startup_unobserved=%0d", startup_unobserved);
    $display("COVER reset_low=%0d reset_exit=%0d reset_release=%0d input_accepted=%0d output_accepted=%0d pending=%0d",
             reset_low,reset_exit,reset_release,input_accepted,output_accepted,pending);
  end
endmodule
