// Specification-only diagnostic suite for the approved 64-to-32 configuration.
`timescale 1ns/1ps
module axi_downscaler_integrated_tb;
  logic clk = 0;
  logic resetn = 0;
  logic [63:0] s_data = 0;
  logic [7:0] s_keep = 0;
  logic s_valid = 0, s_last = 0, m_ready = 0;
  wire s_ready, m_valid, m_last, err_fifo, err_protocol;
  wire [31:0] m_data;
  wire [3:0] m_keep;
  int testcase;
  always #5 clk = ~clk;

  axi_downscaler_top #(.PR_WIDTH_IN(64), .PR_WIDTH_OUT(32), .PR_FIFO_DEPTH(16)) dut (
      .i_clk(clk), .i_resetn(resetn), .i_s_axis_tdata(s_data),
      .i_s_axis_tkeep(s_keep), .i_s_axis_tvalid(s_valid), .i_s_axis_tlast(s_last),
      .o_s_axis_tready(s_ready), .o_m_axis_tdata(m_data), .o_m_axis_tkeep(m_keep),
      .o_m_axis_tvalid(m_valid), .o_m_axis_tlast(m_last), .i_m_axis_tready(m_ready),
      .o_err_fifo(err_fifo), .o_err_protocol(err_protocol));

  // The log records actual checker observations. The postprocessor enforces
  // that every planned check has at least one observation.
  task automatic check(input string id, input bit condition);
    if (!condition) begin
      $display("CHECK %s FAIL time=%0t", id, $time);
      $fatal(1, "functional checkpoint failed");
    end
    $display("CHECK %s PASS time=%0t", id, $time);
  endtask

  task automatic reset_case();
    @(negedge clk);
    resetn = 0;
    s_valid = 0;
    m_ready = 0;
    repeat (4) @(negedge clk);
    resetn = 1;
    @(posedge clk);
    check("CK-RESET", m_valid === 1'b0);
  endtask

  task automatic exercise(input int words, gap, initial_stall, stall_period,
                          keep_kind, last_kind, need_pressure, need_rate);
    logic [63:0] expected_data [0:31];
    logic [7:0] expected_keep [0:31];
    logic expected_last [0:31];
    logic [36:0] held;
    logic [31:0] slice_data;
    logic [3:0] slice_keep;
    bit holding, pending, pressure_seen, empty_stall_seen;
    logic [31:0] data_mask;
    int sent, consumed, tick, gap_left, backpressure, prior_output;

    sent = 0;
    consumed = 0;
    gap_left = 0;
    backpressure = 0;
    prior_output = -1;
    holding = 0;
    pending = 0;
    pressure_seen = 0;
    empty_stall_seen = 0;

    for (tick = 0; tick < 512 && consumed < 2*words; tick++) begin
      @(negedge clk);
      m_ready = (tick >= initial_stall) &&
                ((stall_period == 0) || ((tick % stall_period) < stall_period-2));
      if (!pending && sent < words && gap_left == 0) begin
        s_data = {32'hACED0000 ^ (32'(testcase) << 8) ^ 32'(sent),
                  32'h31790000 ^ (32'(testcase) << 8) ^ 32'(sent)};
        case (keep_kind)
          1: s_keep = (sent == words-1) ? 8'h3F : 8'hFF;
          2: s_keep = sent % 2 ? 8'hA5 : 8'h5A;
          3: s_keep = 8'h00;
          default: s_keep = 8'hFF;
        endcase
        case (last_kind)
          1: s_last = sent == words-1;
          2: s_last = (sent % 2 == 1) || sent == words-1;
          default: s_last = 1;
        endcase
        pending = 1;
      end
      s_valid = pending;
      if (gap_left > 0) gap_left--;
      @(posedge clk);
      check("CK-FIFO", err_fifo === 1'b0);
      if (s_valid && s_keep == 0) begin
        if (s_ready === 1'b1) check("CK-ERR-ACCEPT", err_protocol === 1'b1);
        else begin
          empty_stall_seen = 1;
          check("CK-ERR-STALL", s_ready === 1'b0 && err_protocol === 1'b0);
        end
      end else check("CK-PROTO", err_protocol === 1'b0);

      if (holding) check("CK-HOLD", m_valid === 1'b1 && {m_last,m_keep,m_data} === held);
      holding = (m_valid === 1'b1 && m_ready === 1'b0);
      if (holding) held = {m_last,m_keep,m_data};

      if (s_valid && s_ready === 1'b1) begin
        expected_data[sent] = s_data;
        expected_keep[sent] = s_keep;
        expected_last[sent] = s_last;
        sent++;
        pending = 0;
        gap_left = gap;
      end
      if (s_valid && s_ready === 1'b0 && !m_ready) begin
        backpressure++;
        if (backpressure == 3) pressure_seen = 1;
      end else backpressure = 0;

      if (m_valid && m_ready) begin
        if (consumed >= 2*sent) check("CK-COUNT", 0);
        slice_data = consumed % 2 ? expected_data[consumed/2][63:32]
                                  : expected_data[consumed/2][31:0];
        slice_keep = consumed % 2 ? expected_keep[consumed/2][7:4]
                                  : expected_keep[consumed/2][3:0];
        data_mask = {{8{slice_keep[3]}},{8{slice_keep[2]}},
                     {8{slice_keep[1]}},{8{slice_keep[0]}}};
        if (slice_keep != 0) check("CK-DATA", (m_data & data_mask) === (slice_data & data_mask));
        check("CK-KEEP", m_keep === slice_keep);
        check("CK-LAST", m_last === (expected_last[consumed/2] && consumed % 2 == 1));
        if (need_rate && prior_output >= 0) check("CK-RATE", tick == prior_output+1);
        prior_output = tick;
        consumed++;
      end
    end

    @(negedge clk);
    s_valid = 0;
    m_ready = 1;
    @(posedge clk);
    check("CK-COUNT", sent == words && consumed == 2*sent && m_valid === 1'b0);
    if (need_pressure) check("CK-PRESSURE", pressure_seen);
    if (need_pressure && keep_kind == 3) check("CK-ERR-STALL-HIT", empty_stall_seen);
    check("CK-PROTO", err_protocol === 1'b0);
  endtask

  initial begin
    if (!$value$plusargs("TC=%d", testcase)) $fatal(1, "Required argument +TC=1 through 10");
    $dumpfile("wave.vcd");
    $dumpvars(0, axi_downscaler_integrated_tb);
    reset_case();
    case(testcase)
    `include "dispatch.svh"
      default: $fatal(1, "Unknown testcase");
    endcase
    $display("SCENARIO COMPLETE %0d", testcase);
    $finish;
  end

  initial begin
    #20000;
    $fatal(1, "watchdog: no scenario completion");
  end
endmodule
