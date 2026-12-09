
const FIFO_DEPTH = 8;

let fifo = [];
let operationCount = 0;

// Load actual Cocotb verification report
async function loadReport() {
    try {
        const response = await fetch("../reports/fifo_results.json");

        if (!response.ok) {
            throw new Error("Report file not found");
        }

        const report = await response.json();

        document.getElementById("report-status").textContent =
            `Randomized Verification: ${report.randomized_test}`;

        document.getElementById("cycles").textContent =
            report.total_cycles;

        document.getElementById("writes").textContent =
            report.successful_writes;

        document.getElementById("reads").textContent =
            report.successful_reads;

        document.getElementById("rejected").textContent =
            report.rejected_writes + report.rejected_reads;

    } catch (error) {
        document.getElementById("report-status").textContent =
            "Unable to load report. Open the dashboard through a local web server.";
    }
}

// Draw FIFO memory
function updateDisplay() {
    const memory = document.getElementById("fifo-memory");

    memory.innerHTML = "";

    for (let i = 0; i < FIFO_DEPTH; i++) {
        const slot = document.createElement("div");

        slot.className = "memory-slot";

        const value = fifo[i] !== undefined ? fifo[i] : "Empty";

        slot.innerHTML = `
            <small>Slot ${i}</small>
            <strong>${value}</strong>
        `;

        memory.appendChild(slot);
    }

    document.getElementById("occupancy").textContent =
        `${fifo.length} / ${FIFO_DEPTH}`;

    document.getElementById("full-status").textContent =
        fifo.length === FIFO_DEPTH ? "YES" : "NO";

    document.getElementById("empty-status").textContent =
        fifo.length === 0 ? "YES" : "NO";
}

// Add operation to log
function addLog(message) {
    const log = document.getElementById("operation-log");

    const item = document.createElement("li");

    item.textContent = message;

    log.prepend(item);

    operationCount++;

    // Keep the latest 10 operations
    while (log.children.length > 10) {
        log.removeChild(log.lastChild);
    }
}

// Write operation
document.getElementById("write-btn").addEventListener("click", () => {

    const input = document.getElementById("data-input");
    const value = Number(input.value);

    if (input.value.trim() === "" ||
        !Number.isInteger(value) ||
        value < 0 ||
        value > 255) {

        addLog("ERROR: Enter a valid integer from 0 to 255.");
        return;
    }

    if (fifo.length >= FIFO_DEPTH) {
        addLog("WRITE REJECTED: FIFO is full.");
        return;
    }

    fifo.push(value);

    addLog(`WRITE: ${value} successfully stored.`);

    updateDisplay();
});

// Read operation
document.getElementById("read-btn").addEventListener("click", () => {

    if (fifo.length === 0) {
        addLog("READ REJECTED: FIFO is empty.");
        return;
    }

    const value = fifo.shift();

    document.getElementById("last-read").textContent = value;

    addLog(`READ: ${value} successfully retrieved.`);

    updateDisplay();
});

// Reset operation
document.getElementById("reset-btn").addEventListener("click", () => {

    fifo = [];

    document.getElementById("last-read").textContent = "None";

    addLog("RESET: FIFO cleared.");

    updateDisplay();
});

// Initial setup
updateDisplay();
loadReport();
