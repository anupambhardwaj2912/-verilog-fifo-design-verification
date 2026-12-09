# Synchronous FIFO Design and Verification
## Live Project Dashboard

Explore the interactive FIFO demonstration and
verification results:

[Open FIFO Verification Dashboard](https://anupambhardwaj2912.github.io/-verilog-fifo-design-verification/dashboard/)

## Project Overview

This project implements and verifies a synchronous First-In, First-Out (FIFO) buffer using Verilog HDL.

The FIFO stores data temporarily and outputs it in the same order in which it was written. Functional verification is performed using Python and Cocotb, including directed tests and randomized testing with a Python reference model.

An interactive web dashboard is also included to display verification results and demonstrate FIFO operations.

## Design Specifications

| Parameter | Value |
|---|---|
| Data Width | 8 bits |
| FIFO Depth | 8 entries |
| Clock | Synchronous |
| Reset | Active-high, synchronous |
| Read Enable | `rd_en` |
| Write Enable | `wr_en` |
| Full Flag | `full` |
| Empty Flag | `empty` |

## Features

- Synchronous FIFO architecture.
- Separate read and write pointers.
- Pointer wrap-around logic.
- FIFO occupancy counter.
- Full and empty flag generation.
- Protection against invalid read and write operations.
- Simultaneous read and write support when FIFO is full.
- Directed functional verification.
- 200-cycle randomized verification.
- Python reference model for checking expected FIFO behavior.
- JSON verification report generation.
- Interactive browser-based FIFO demonstration.

## Tools and Technologies

- Verilog HDL
- Icarus Verilog
- Python
- Cocotb
- HTML, CSS and JavaScript
- Visual Studio Code
- Git and GitHub

## Project Structure

```text
verilog-fifo-project/
│
├── rtl/
│   └── fifo.v
│
├── testbench/
│   ├── tb_fifo.v
│   └── test_fifo.py
│
├── simulation/
│
├── reports/
│   └── fifo_results.json
│
├── dashboard/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── Makefile
└── README.md
```

## Running the Verilog Testbench

Compile the Verilog design and testbench:

```bash
iverilog -g2012 -s tb_fifo -o simulation/fifo_test rtl/fifo.v testbench/tb_fifo.v
```

Run the simulation:

```bash
vvp simulation/fifo_test
```

## Running Cocotb Verification

Activate the Python virtual environment:

```bash
source .venv/bin/activate
```

Run the Cocotb test suite:

```bash
make
```

The test suite includes directed testing and randomized testing against a Python reference model.

## Verification Results

The randomized verification run completed successfully.

| Metric | Result |
|---|---:|
| Total Randomized Cycles | 200 |
| Successful Writes | 96 |
| Successful Reads | 90 |
| Rejected Writes | 6 |
| Rejected Reads | 9 |
| Final FIFO Occupancy | 6 |
| Randomized Test | PASS |

Random seed: `42`

## Interactive Dashboard

The project includes a browser-based dashboard that displays the generated JSON verification report and provides an interactive FIFO demonstration.

To launch it locally from the project root:

```bash
python -m http.server 8001
```

Open:

```text
http://localhost:8001/dashboard/
```

**Note:** The interactive JavaScript FIFO demonstration is separate from the Verilog RTL simulation. The verification metrics are loaded from the Cocotb-generated JSON report.

## Learning Outcomes

Through this project, I gained practical experience with:

- RTL design using Verilog.
- Synchronous digital design concepts.
- FIFO architecture and pointer management.
- Functional verification using Cocotb.
- Python-based reference modeling.
- Directed and randomized testing.
- Simulation and debugging.
- Basic web dashboard development.

## Author

Electronics and Communication Engineering Graduate

**Project:** Synchronous FIFO Design and Verification