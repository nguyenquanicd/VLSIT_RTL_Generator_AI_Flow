// Observation-only adapter. The Gate 4-approved harness stays unchanged.
module axi_downscaler_gate3b_integrated;
  axi_downscaler_integrated_tb scenario();
  axi_downscaler_gate3b_checks #(.LEGACY_INITIAL_RESET(1)) checker_i (
    .clk(scenario.clk), .resetn(scenario.resetn),
    .s_valid(scenario.s_valid), .s_ready(scenario.s_ready),
    .s_last(scenario.s_last), .s_data(scenario.s_data), .s_keep(scenario.s_keep),
    .m_valid(scenario.m_valid), .m_ready(scenario.m_ready),
    .m_last(scenario.m_last), .m_data(scenario.m_data), .m_keep(scenario.m_keep),
    .err_protocol(scenario.err_protocol));
endmodule
