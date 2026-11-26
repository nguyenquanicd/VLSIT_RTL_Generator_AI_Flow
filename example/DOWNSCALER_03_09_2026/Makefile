# Icarus diagnostic runner for the archived default configuration.
IVERILOG ?= iverilog
VVP ?= vvp
RUN_DIR ?= work/sim
TC ?= all
TRACE_DIR ?= $(RUN_DIR)

TB_FILES := $(wildcard src/tb/tests/*.sv)
TB_COMMON := src/tb/axi_downscaler_tb_signals.sv src/tb/axi_downscaler_bfm.sv src/tb/axi_downscaler_tb_top.sv

.PHONY: help tool-check compile shell-compile test regression
help:
	@echo "compile: build historical DUT/TB. shell-compile: elaborate with spec interface only."
	@echo "test: run TC=TC-001 through TC-012. regression: run archived suite."
	@echo "Create RUN_DIR and a fresh TRACE_DIR first. Set IVERILOG and VVP for your installation; put simulator runtime libraries on PATH."
	@echo "This diagnostic runner does not establish Gate 4 or 5 approval."

tool-check:
	"$(IVERILOG)" -V
	"$(VVP)" -V

compile:
	"$(IVERILOG)" -g2012 -s axi_downscaler_tb_top -o "$(RUN_DIR)/tb.vvp" -f "$(RTL_FILELIST)" $(TB_COMMON) $(TB_FILES)

RTL_FILELIST ?= src/rtl/filelist.f

shell-compile:
	"$(IVERILOG)" -g2012 -s axi_downscaler_tb_top -o "$(RUN_DIR)/shell.vvp" src/tb/axi_downscaler_spec_shell.sv $(TB_COMMON) $(TB_FILES)

test:
	cd "$(TRACE_DIR)" && test ! -e wave.vcd && "$(VVP)" "$(abspath $(RUN_DIR)/tb.vvp)" "+TC=$(if $(filter all,$(TC)),0,$(patsubst TC-%,%,$(TC)))"

regression: TC=all
regression: test

# Gate-policy-v2 diagnostic suite. Authoring artifacts still need gate approval.
INTEGRATED_TB := src/tb/integrated/axi_downscaler_integrated_tb.sv
INTEGRATED_FLAGS := -g2012 -I src/tb/integrated -s axi_downscaler_integrated_tb

.PHONY: integrated-shell integrated-compile integrated-test
integrated-shell:
	"$(IVERILOG)" $(INTEGRATED_FLAGS) -o "$(RUN_DIR)/integrated-shell.vvp" src/tb/axi_downscaler_spec_shell.sv "$(INTEGRATED_TB)"

integrated-compile:
	"$(IVERILOG)" $(INTEGRATED_FLAGS) -o "$(RUN_DIR)/integrated.vvp" -f "$(RTL_FILELIST)" "$(INTEGRATED_TB)"

integrated-test:
	cd "$(TRACE_DIR)" && test ! -e wave.vcd && "$(VVP)" "$(abspath $(RUN_DIR)/integrated.vvp)" "+TC=$(TC)"
