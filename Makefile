
SIM = icarus
TOPLEVEL_LANG = verilog

VERILOG_SOURCES = $(PWD)/mutations/fifo_m01.v

TOPLEVEL = fifo
COCOTB_TEST_MODULES = test_fifo

export PYTHONPATH := $(PWD)/testbench:$(PYTHONPATH)

COMPILE_ARGS += -P fifo.DEPTH=10
COMPILE_ARGS += -P fifo.DATA_WIDTH=16

include $(shell cocotb-config --makefiles)/Makefile.sim
