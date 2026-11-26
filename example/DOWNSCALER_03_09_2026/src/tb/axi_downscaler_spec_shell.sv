// Interface-only shell for diagnostic elaboration. Do not simulate this shell.
// Source: spec/axi_downscaler_spec.md sections 3 and 4; PR_ is the TB adapter prefix.
module axi_downscaler_top #(
  parameter PR_WIDTH_IN = 64, PR_WIDTH_OUT = 32, PR_FIFO_DEPTH = 16
) (
  input i_clk, i_resetn,
  input [PR_WIDTH_IN-1:0] i_s_axis_tdata,
  input i_s_axis_tvalid, i_s_axis_tlast,
  input [PR_WIDTH_IN/8-1:0] i_s_axis_tkeep,
  output o_s_axis_tready,
  output [PR_WIDTH_OUT-1:0] o_m_axis_tdata,
  output o_m_axis_tvalid, o_m_axis_tlast,
  output [PR_WIDTH_OUT/8-1:0] o_m_axis_tkeep,
  input i_m_axis_tready,
  output o_err_fifo, o_err_protocol
);
endmodule
