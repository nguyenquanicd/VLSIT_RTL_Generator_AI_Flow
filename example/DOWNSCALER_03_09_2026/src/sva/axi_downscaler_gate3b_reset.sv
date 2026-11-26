// Dedicated REQ-011 scenario with synchronous release and no traffic pending.
`timescale 1ns/1ps
module axi_downscaler_gate3b_reset;
  logic clk=0, resetn=1, s_valid=0, m_ready=0;
  wire s_ready, m_valid, m_last, err_protocol, err_fifo;
  wire [31:0] m_data;
  wire [3:0] m_keep;
  integer drained=0;
  always #5 clk=~clk;

  axi_downscaler_top #(.PR_WIDTH_IN(64),.PR_WIDTH_OUT(32),.PR_FIFO_DEPTH(16)) dut (
    .i_clk(clk),.i_resetn(resetn),.i_s_axis_tvalid(s_valid),.i_s_axis_tdata(64'hAABBCCDD11223344),
    .i_s_axis_tkeep(8'hFF),.i_s_axis_tlast(1'b1),.o_s_axis_tready(s_ready),
    .o_m_axis_tvalid(m_valid),.o_m_axis_tdata(m_data),.o_m_axis_tkeep(m_keep),
    .o_m_axis_tlast(m_last),.i_m_axis_tready(m_ready),.o_err_fifo(err_fifo),.o_err_protocol(err_protocol));
  axi_downscaler_gate3b_checks #(.CHECK_RESET_RELEASE(1)) checker_i (
    .clk(clk),.resetn(resetn),.s_valid(s_valid),.s_ready(s_ready),.s_data(64'hAABBCCDD11223344),
    .s_keep(8'hFF),.s_last(1'b1),.m_valid(m_valid),.m_ready(m_ready),
    .m_data(m_data),.m_keep(m_keep),.m_last(m_last),.err_protocol(err_protocol));

  initial begin
    $dumpfile("wave.vcd");
    $dumpvars(0,axi_downscaler_gate3b_reset);
    #2 resetn=0;
    repeat (4) @(posedge clk);
    resetn <= 1;
    @(posedge clk);
    @(negedge clk);
    s_valid=1; m_ready=1;
    @(posedge clk);
    while (s_ready!==1'b1) @(posedge clk);
    @(negedge clk);
    s_valid=0;
    while (drained<2) begin
      @(posedge clk);
      if (m_valid && m_ready) drained++;
    end
    @(negedge clk);
    #2 resetn=0;
    repeat (3) @(posedge clk);
    resetn <= 1;
    repeat (2) @(negedge clk);
    $display("RESET SCENARIO COMPLETE");
    $finish;
  end
  initial begin #2000; $fatal(1,"reset scenario timeout"); end
endmodule
