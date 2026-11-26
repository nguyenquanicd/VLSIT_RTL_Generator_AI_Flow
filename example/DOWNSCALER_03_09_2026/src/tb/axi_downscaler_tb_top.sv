module axi_downscaler_tb_top;
  int testcase;
  axi_downscaler_top #(.PR_WIDTH_IN(LP_WIDTH_IN),.PR_WIDTH_OUT(LP_WIDTH_OUT),.PR_FIFO_DEPTH(LP_FIFO_DEPTH)) u_dut (
    .i_clk(tb_clk),.i_resetn(tb_resetn),
    .i_s_axis_tdata(tb_s_tdata),.i_s_axis_tvalid(tb_s_tvalid),.o_s_axis_tready(tb_s_tready),
    .i_s_axis_tlast(tb_s_tlast),.i_s_axis_tkeep(tb_s_tkeep),
    .o_m_axis_tdata(tb_m_tdata),.o_m_axis_tvalid(tb_m_tvalid),.i_m_axis_tready(tb_m_tready),
    .o_m_axis_tlast(tb_m_tlast),.o_m_axis_tkeep(tb_m_tkeep),.o_err_fifo(tb_err_fifo),.o_err_protocol(tb_err_protocol));
  initial tb_clk=1'b0; always #5 tb_clk=~tb_clk;
  task automatic reset_for_case();
    @(negedge tb_clk);
    tb_resetn = 0;
    tb_s_tvalid = 0;
    tb_s_tdata = '0;
    tb_s_tlast = 0;
    tb_s_tkeep = '0;
    tb_m_tready = 0;
    repeat (10) @(posedge tb_clk);
    @(negedge tb_clk);
    tb_resetn = 1;
    repeat (5) @(posedge tb_clk);
  endtask
  initial begin #1_000_000; $fatal(1,"[TIMEOUT]"); end
  initial begin
    $dumpfile("wave.vcd");
    $dumpvars(0, axi_downscaler_tb_top);
  end

  initial begin
    tb_pass_count = 0;
    tb_fail_count = 0;
    tb_unchecked_count = 0;
    if (!$value$plusargs("TC=%d", testcase)) testcase = 0;
    if (testcase < 0 || testcase > 12) $fatal(1, "Unknown testcase: %0d", testcase);
    if (testcase == 0 || testcase == 1) begin
      reset_for_case();
      tc_001_reset_default_state();
    end
    if (testcase == 0 || testcase == 2) begin
      reset_for_case();
      tc_002_basic_downscale_transfer();
    end
    if (testcase == 0 || testcase == 3) begin
      reset_for_case();
      tc_003_back_to_back_throughput();
    end
    if (testcase == 0 || testcase == 4) begin
      reset_for_case();
      tc_004_m_axis_handshake_stall();
    end
    if (testcase == 0 || testcase == 5) begin
      reset_for_case();
      tc_005_fifo_backpressure();
    end
    if (testcase == 0 || testcase == 6) begin
      reset_for_case();
      tc_006_no_spurious_err_fifo();
    end
    if (testcase == 0 || testcase == 7) begin
      reset_for_case();
      tc_007_protocol_error_detect();
    end
    if (testcase == 0 || testcase == 8) begin
      reset_for_case();
      tc_008_excluded_sideband_signals();
    end
    if (testcase == 0 || testcase == 9) begin
      reset_for_case();
      tc_009_clock_freq_target();
    end
    if (testcase == 0 || testcase == 10) begin
      reset_for_case();
      tc_010_latency_measurement();
    end
    if (testcase == 0 || testcase == 11) begin
      reset_for_case();
      tc_011_width_ratio_default();
    end
    if (testcase == 0 || testcase == 12) begin
      reset_for_case();
      tc_012_bit_toggle_coverage();
    end
    $display("TESTBENCH SUMMARY: %0d PASS, %0d FAIL, %0d UNCHECKED",
             tb_pass_count, tb_fail_count, tb_unchecked_count);
    if (tb_fail_count != 0) $fatal(1, "One or more functional checks failed");
    if (tb_pass_count + tb_unchecked_count != (testcase == 0 ? 12 : 1))
      $fatal(1, "Missing testcase verdict");
    $finish;
  end
  // TC-010, REQ-015: measure actual rising-edge transfers. The target is advisory.
  task automatic tc_010_latency_measurement();
    int unsigned latency_cycles;
    @(negedge tb_clk);
    tb_s_tdata = 64'hFEED_FACE_1234_5678;
    tb_s_tkeep = 8'hFF;
    tb_s_tlast = 1'b1;
    tb_s_tvalid = 1'b1;
    tb_m_tready = 1'b1;
    @(posedge tb_clk);
    while (!(tb_s_tvalid && tb_s_tready)) @(posedge tb_clk);
    latency_cycles = 0;
    @(negedge tb_clk);
    tb_s_tvalid = 1'b0;
    do begin
      @(posedge tb_clk);
      latency_cycles++;
    end while (!(tb_m_tvalid && tb_m_tready));
    @(posedge tb_clk);
    while (!(tb_m_tvalid && tb_m_tready)) @(posedge tb_clk);
    @(negedge tb_clk);
    tb_m_tready = 1'b0;
    $display("[INFO] TC-010 latency_measurement: %0d cycles (soft target 2-4)",
             latency_cycles);
    tb_unchecked_count++;
  endtask

  // TC-005 | REQ-004, REQ-007, REQ-008
  // Hold the output stalled until the input shows sustained backpressure.
  // Keep the pending input valid until accepted after releasing the output.
  task automatic tc_005_fifo_backpressure();
    localparam int LP_STALL_LIMIT = 3;
    localparam int LP_FILL_LIMIT = 4 * LP_FIFO_DEPTH;
    localparam int LP_DRAIN_LIMIT = 4 * LP_FIFO_DEPTH;
    int stall_count, sent_count, receive_count, tick;
    bit saturated, pending, ok;

    stall_count = 0;
    sent_count = 0;
    receive_count = 0;
    saturated = 0;
    ok = 1;

    @(negedge tb_clk);
    tb_m_tready = 0;
    tb_s_tvalid = 1;
    tb_s_tdata = 64'd1;
    tb_s_tlast = 1;
    tb_s_tkeep = 8'hFF;
    for (tick = 0; tick < LP_FILL_LIMIT && !saturated; tick++) begin
      @(posedge tb_clk);
      if (tb_s_tready === 1'b1) begin
        sent_count++;
        stall_count = 0;
      end else if (tb_s_tready === 1'b0) begin
        stall_count++;
      end else begin
        ok = 0;
      end
      @(negedge tb_clk);
      if (stall_count >= LP_STALL_LIMIT) saturated = 1;
      else if (stall_count == 0) tb_s_tdata = 64'(sent_count + 1);
    end

    if (!saturated || sent_count == 0) begin
      $error("[FAIL] TC-005 no sustained input backpressure while output stalled");
      ok = 0;
    end
    pending = 1;
    tb_m_tready = 1;
    for (tick = 0; tick < LP_DRAIN_LIMIT && (pending || receive_count < 2*sent_count); tick++) begin
      @(posedge tb_clk);
      if (pending && tb_s_tready === 1'b1) begin
        sent_count++;
        pending = 0;
      end
      if (tb_m_tvalid === 1'b1) begin
        if (tb_m_tdata !== ((receive_count % 2 == 0) ? 32'(receive_count/2 + 1) : 32'd0)
            || tb_m_tlast !== (receive_count % 2 == 1) || tb_m_tkeep !== 4'hF) begin
          $error("[FAIL] TC-005 corrupt or reordered beat %0d during drain", receive_count);
          ok = 0;
        end
        receive_count++;
      end
      @(negedge tb_clk);
      if (!pending) tb_s_tvalid = 0;
    end
    if (pending || receive_count != 2*sent_count || tb_s_tready !== 1'b1
        || tb_m_tvalid !== 1'b0) begin
      $error("[FAIL] TC-005 did not drain and recover: input=%0d output=%0d ready=%b valid=%b",
             sent_count, receive_count, tb_s_tready, tb_m_tvalid);
      ok = 0;
    end
    tb_s_tvalid = 0;
    tb_m_tready = 0;
    if (ok) begin
      $display("[PASS] TC-005 fifo_backpressure: accepted %0d inputs, checked %0d outputs",
               sent_count, receive_count);
      tb_pass_count++;
    end else begin
      tb_fail_count++;
    end
  endtask
endmodule
