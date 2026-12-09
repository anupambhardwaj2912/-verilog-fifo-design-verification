
module tb_fifo;

    reg clk;
    reg rst;
    reg wr_en;
    reg rd_en;
    reg [7:0] din;

    wire [7:0] dout;
    wire full;
    wire empty;

    integer i;

    fifo dut (
        .clk(clk),
        .rst(rst),
        .wr_en(wr_en),
        .rd_en(rd_en),
        .din(din),
        .dout(dout),
        .full(full),
        .empty(empty)
    );

    // Clock generation
    initial clk = 0;
    always #5 clk = ~clk;

    // Write task
    task write_data(input [7:0] data);
    begin
        @(negedge clk);
        wr_en = 1;
        rd_en = 0;
        din = data;

        @(posedge clk);
        #1;
        wr_en = 0;
    end
    endtask

    // Read and check task
    task read_check(input [7:0] expected);
    begin
        @(negedge clk);
        rd_en = 1;
        wr_en = 0;

        @(posedge clk);
        #1;

        if (dout !== expected)
            $fatal(1, "FAIL: Expected %0d, got %0d",
                   expected, dout);
        else
            $display("PASS: Read data = %0d", dout);

        rd_en = 0;
    end
    endtask

    initial begin

        clk = 0;
        rst = 1;
        wr_en = 0;
        rd_en = 0;
        din = 0;

        // Test 1: Reset
        @(posedge clk);
        #1;
        if (!empty || full || dout !== 0)
            $fatal(1, "FAIL: Reset test");

        $display("PASS: Reset test");

        rst = 0;

        // Test 2: Read while empty
        @(negedge clk);
        rd_en = 1;
        @(posedge clk);
        #1;

        if (!empty)
            $fatal(1, "FAIL: Empty protection");

        $display("PASS: Empty protection");
        rd_en = 0;

        // Test 3: Write 8 values
        for (i = 1; i <= 8; i = i + 1)
            write_data(i);

        if (!full)
            $fatal(1, "FAIL: Full flag");

        $display("PASS: FIFO full test");

        // Test 4: Attempt write while full
        write_data(99);

        if (!full)
            $fatal(1, "FAIL: Full protection");

        $display("PASS: Full protection");

        // Test 5: Simultaneous read and write
        @(negedge clk);
        wr_en = 1;
        rd_en = 1;
        din = 99;

        @(posedge clk);
        #1;

        if (dout !== 1 || !full)
            $fatal(1, "FAIL: Simultaneous operation");

        $display("PASS: Simultaneous read/write");

        wr_en = 0;
        rd_en = 0;

        // Test 6: Read remaining values
        for (i = 2; i <= 8; i = i + 1)
            read_check(i);

        read_check(99);

        if (!empty)
            $fatal(1, "FAIL: Empty flag after reading");

        $display("PASS: FIFO empty after reading");

        $display("ALL FIFO TESTS PASSED!");

        $finish;

    end

endmodule
