// TC-008 | REQ-012
// Description: Structural check only — axi_downscaler_top has no TSTRB,
//              TUSER, TID, or TDEST ports. This is enforced by the RTL port
//              list itself (successful elaboration/compile of the DUT with
//              only the basic AXI4-Stream signal set IS the verification).
task automatic tc_008_excluded_sideband_signals();
  $display("[REVIEW] TC-008: structural review required; a named-port instance does not rule out extra DUT ports");
  tb_unchecked_count++;
endtask
