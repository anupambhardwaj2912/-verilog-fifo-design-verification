SIM = icarus
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(PWD)/rtl/fifo.v

TOPLEVEL = fifo
COCOTB_TEST_MODULES = test_fifo

export PYTHONPATH := $(PWD)/testbench:$(PYTHONPATH)

include $(shell cocotb-config --makefiles)/Makefile.sim