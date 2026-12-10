
import json
from pathlib import Path
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge, Timer


# FIFO configuration
FIFO_DEPTH = 10
DATA_WIDTH = 16
TOTAL_CYCLES = 200
RANDOM_SEED = 42


async def write_data(dut, data):
    await FallingEdge(dut.clk)

    dut.wr_en.value = 1
    dut.rd_en.value = 0
    dut.din.value = data

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.wr_en.value = 0


async def read_data(dut, expected):
    await FallingEdge(dut.clk)

    dut.rd_en.value = 1
    dut.wr_en.value = 0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    actual = int(dut.dout.value)

    assert actual == expected, (
        f"Expected {expected}, got {actual}"
    )

    dut.rd_en.value = 0


# --------------------------------------------------
# DIRECTED FIFO TEST
# --------------------------------------------------

@cocotb.test()
async def fifo_test(dut):

    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    # Initialize inputs
    dut.rst.value = 1
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    dut.din.value = 0

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert int(dut.empty.value) == 1
    assert int(dut.full.value) == 0

    dut._log.info("PASS: Reset test")

    # Release reset
    dut.rst.value = 0

    # Test reading from empty FIFO
    await FallingEdge(dut.clk)

    dut.rd_en.value = 1

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert int(dut.empty.value) == 1

    dut._log.info("PASS: Empty protection")

    dut.rd_en.value = 0

    # Write values until FIFO becomes full
    for i in range(1, FIFO_DEPTH + 1):
        await write_data(dut, i)

    assert int(dut.full.value) == 1

    dut._log.info("PASS: FIFO full test")

    # Attempt write while full
    await write_data(dut, 99)

    assert int(dut.full.value) == 1

    dut._log.info("PASS: Full protection")

    # Simultaneous read and write while full
    await FallingEdge(dut.clk)

    dut.wr_en.value = 1
    dut.rd_en.value = 1
    dut.din.value = 99

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    # Oldest value should be read
    assert int(dut.dout.value) == 1

    # FIFO should remain full
    assert int(dut.full.value) == 1

    dut._log.info("PASS: Simultaneous read/write")

    dut.wr_en.value = 0
    dut.rd_en.value = 0

    # Read remaining values
    for i in range(2, FIFO_DEPTH + 1):
        await read_data(dut, i)

    # Read the newly written value
    await read_data(dut, 99)

    assert int(dut.empty.value) == 1

    dut._log.info("PASS: FIFO empty test")
    dut._log.info("ALL DIRECTED TESTS PASSED!")


# --------------------------------------------------
# RANDOMIZED FIFO TEST
# --------------------------------------------------

@cocotb.test()
async def fifo_random_test(dut):

    # Fixed seed makes the test reproducible
    rng = random.Random(RANDOM_SEED)

    # Start clock
    cocotb.start_soon(
        Clock(dut.clk, 10, unit="ns").start()
    )

    # Initialize inputs
    dut.rst.value = 1
    dut.wr_en.value = 0
    dut.rd_en.value = 0
    dut.din.value = 0

    reference_fifo = []
    expected_dout = 0

    # Reset hardware
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert int(dut.empty.value) == 1
    assert int(dut.full.value) == 0

    dut.rst.value = 0

    writes = 0
    reads = 0
    rejected_writes = 0
    rejected_reads = 0

    for cycle in range(TOTAL_CYCLES):

        await FallingEdge(dut.clk)

        # Generate random inputs
        wr = rng.randint(0, 1)
        rd = rng.randint(0, 1)
        data = rng.randint(0, (1 << DATA_WIDTH) - 1)

        dut.wr_en.value = wr
        dut.rd_en.value = rd
        dut.din.value = data

        # Predict hardware behavior
        do_read = rd and len(reference_fifo) > 0

        do_write = wr and (
            len(reference_fifo) < FIFO_DEPTH or do_read
        )

        if rd and not do_read:
            rejected_reads += 1

        if wr and not do_write:
            rejected_writes += 1

        # Wait for hardware operation
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

        # Update Python reference model
        if do_read:
            expected_dout = reference_fifo.pop(0)
            reads += 1

        if do_write:
            reference_fifo.append(data)
            writes += 1

        # Compare output data
        actual_dout = int(dut.dout.value)

        assert actual_dout == expected_dout, (
            f"Cycle {cycle}: Expected {expected_dout}, "
            f"got {actual_dout}"
        )

        # Check full and empty flags
        expected_full = int(
            len(reference_fifo) == FIFO_DEPTH
        )

        expected_empty = int(
            len(reference_fifo) == 0
        )

        assert int(dut.full.value) == expected_full, (
            f"Cycle {cycle}: Full flag mismatch. "
            f"Expected {expected_full}, "
            f"got {int(dut.full.value)}"
        )

        assert int(dut.empty.value) == expected_empty, (
            f"Cycle {cycle}: Empty flag mismatch. "
            f"Expected {expected_empty}, "
            f"got {int(dut.empty.value)}"
        )

    # Print randomized test results
    dut._log.info("RANDOMIZED FIFO TEST PASSED")
    dut._log.info(f"FIFO depth: {FIFO_DEPTH}")
    dut._log.info(f"Total cycles: {TOTAL_CYCLES}")
    dut._log.info(f"Successful writes: {writes}")
    dut._log.info(f"Successful reads: {reads}")
    dut._log.info(f"Rejected writes: {rejected_writes}")
    dut._log.info(f"Rejected reads: {rejected_reads}")
    dut._log.info(
        f"Final FIFO occupancy: {len(reference_fifo)}"
    )

    # Generate machine-readable verification report
    report = {
        "project": "Synchronous FIFO",
        "randomized_test": "PASS",
        "seed": RANDOM_SEED,
        "total_cycles": TOTAL_CYCLES,
        "successful_writes": writes,
        "successful_reads": reads,
        "rejected_writes": rejected_writes,
        "rejected_reads": rejected_reads,
        "final_occupancy": len(reference_fifo),
        "fifo_depth": FIFO_DEPTH,
        "data_width": DATA_WIDTH
    }

    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    with open(report_dir / "fifo_results.json", "w") as file:
        json.dump(report, file, indent=4)

    dut._log.info("Verification report generated!")
