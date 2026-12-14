// SPDX-License-Identifier: Apache-2.0
// Testbench: cold-start hold unit (hk_cold_hold), HK I2C integration (hk_i2c_master + hk_cold_hold),
// and front-end EXP_OUT / RFFC_WR masking logic.
//
// Mutations checked via run.ps1 -Mutate:
//   - cold_no_failsafe : failed polls never engage hold/sensor_fault
//   - stuck_low_ok     : hk_i2c_master ignores stuck-low SDA before poll, reading 0.0 C as valid

`timescale 1ns/1ps
`default_nettype none

module tb_cold_hold;

    reg clk = 1'b0;
    always #4.0 clk = ~clk; // 125 MHz

    integer pass_cnt = 0;
    integer fail_cnt = 0;

    task automatic check(input cond, input [8*80-1:0] msg);
        begin
            if (cond) begin
                pass_cnt = pass_cnt + 1;
            end else begin
                $display("FAIL_CHK: %0s (t=%0t)", msg, $time);
                fail_cnt = fail_cnt + 1;
            end
        end
    endtask

    function automatic [15:0] tmp_c(input integer deg_c);
        reg signed [11:0] q;
        begin
            q = deg_c * 16;
            tmp_c = {q, 4'b0000};
        end
    endfunction

    // -------------------------------------------------------------------------
    // Part 1: Unit test on hk_cold_hold (STALE_CYC = 200)
    // -------------------------------------------------------------------------
    reg         u_rst       = 1'b1;
    reg         u_poll_done = 1'b0;
    reg         u_poll_err  = 1'b0;
    reg  [15:0] u_tmp_raw   = 16'd0;
    reg         u_ovr_set_p = 1'b0;

    wire        u_hold, u_hold_eff, u_hold_init, u_sensor_fault, u_fault_sticky, u_override;
    wire [7:0]  u_release_cnt;

    hk_cold_hold #(
        .STALE_CYC (200)
    ) u_dut (
        .clk          (clk),
        .rst          (u_rst),
        .poll_done    (u_poll_done),
        .poll_err     (u_poll_err),
        .tmp_raw      (u_tmp_raw),
        .ovr_set_p    (u_ovr_set_p),
        .hold         (u_hold),
        .hold_eff     (u_hold_eff),
        .hold_init    (u_hold_init),
        .sensor_fault (u_sensor_fault),
        .fault_sticky (u_fault_sticky),
        .override     (u_override),
        .release_cnt  (u_release_cnt)
    );

    task automatic send_poll(input err, input [15:0] raw);
        begin
            @(posedge clk);
            u_poll_done <= 1'b1;
            u_poll_err  <= err;
            u_tmp_raw   <= raw;
            @(posedge clk);
            u_poll_done <= 1'b0;
            u_poll_err  <= 1'b0;
            @(posedge clk);
        end
    endtask

    task automatic reset_unit;
        begin
            @(posedge clk);
            u_rst       <= 1'b1;
            u_poll_done <= 1'b0;
            u_poll_err  <= 1'b0;
            u_ovr_set_p <= 1'b0;
            repeat (4) @(posedge clk);
            u_rst <= 1'b0;
            @(posedge clk);
        end
    endtask

    // -------------------------------------------------------------------------
    // Part 2: Integration test (hk_i2c_master + hk_cold_hold)
    // -------------------------------------------------------------------------
    reg  i_rst      = 1'b1;
    reg  i_poll_en  = 1'b0;
    reg  force_sda0 = 1'b0;

    tri1 i_scl_w, i_sda_w;
    wire i_scl_t, i_sda_t;
    assign i_scl_w = i_scl_t ? 1'bz : 1'b0;
    assign i_sda_w = (i_sda_t && !force_sda0) ? 1'bz : 1'b0;

    wire [15:0] i_tmp_raw, i_ack_err_cnt;
    wire        i_tmp_valid, i_alert, i_last_ack_err, i_busy;
    wire        i_poll_done, i_poll_err;

    hk_i2c_master #(
        .CLK_DIV  (2),
        .POLL_DIV (200)
    ) u_i2c (
        .clk          (clk),
        .rst          (i_rst),
        .poll_en      (i_poll_en),
        .req_valid    (1'b0),
        .req_ready    (),
        .req_dev_addr (7'd0),
        .req_wr_len   (3'd0),
        .req_wdata    (32'd0),
        .req_rd_len   (2'd0),
        .req_done     (),
        .req_ack_err  (),
        .req_rdata    (),
        .tmp_raw      (i_tmp_raw),
        .tmp_valid    (i_tmp_valid),
        .alert_active (i_alert),
        .last_ack_err (i_last_ack_err),
        .ack_err_cnt  (i_ack_err_cnt),
        .busy         (i_busy),
        .poll_done    (i_poll_done),
        .poll_err     (i_poll_err),
        .hk_scl_t     (i_scl_t),
        .hk_scl_in    (i_scl_w),
        .hk_sda_t     (i_sda_t),
        .hk_sda_in    (i_sda_w),
        .hk_alert_n   (1'b1)
    );

    wire       i_hold, i_hold_eff, i_hold_init, i_sensor_fault, i_fault_sticky, i_override;
    wire [7:0] i_release_cnt;

    hk_cold_hold #(
        .STALE_CYC (200000)
    ) u_int_hold (
        .clk          (clk),
        .rst          (i_rst),
        .poll_done    (i_poll_done),
        .poll_err     (i_poll_err),
        .tmp_raw      (i_tmp_raw),
        .ovr_set_p    (1'b0),
        .hold         (i_hold),
        .hold_eff     (i_hold_eff),
        .hold_init    (i_hold_init),
        .sensor_fault (i_sensor_fault),
        .fault_sticky (i_fault_sticky),
        .override     (i_override),
        .release_cnt  (i_release_cnt)
    );

    // -------------------------------------------------------------------------
    // Part 3: Front-end EXP_OUT and RFFC_WR masking helper (mirrors artix_top)
    // -------------------------------------------------------------------------
    function automatic [31:0] fe_cold_mask(input [31:0] w, input hold);
        begin
            if (hold && w[31:28] == 4'h2)
                fe_cold_mask = {w[31:16], 1'b0, w[14:8], (w[7:0] & ~8'h60) | 8'h80};
            else
                fe_cold_mask = w;
        end
    endfunction

    function automatic fe_cmd_allowed(input [31:0] w, input hold);
        begin
            fe_cmd_allowed = ~(hold & (w[31:28] == 4'h4));
        end
    endfunction

    integer k, polls_seen, cyc;
    reg [31:0] masked_exp;

    initial begin
        // =====================================================================
        // Unit checks on hk_cold_hold
        // =====================================================================
        reset_unit();
        check(u_hold === 1'b1 && u_hold_eff === 1'b1 && u_hold_init === 1'b1, "unit: power-up hold_init");
        check(u_sensor_fault === 1'b0 && u_fault_sticky === 1'b0 && u_override === 1'b0 && u_release_cnt === 8'd0,
              "unit: power-up flags clear");

        // First reading -30 C: hold stays 1, init clears
        send_poll(1'b0, tmp_c(-30));
        check(u_hold === 1'b1 && u_hold_eff === 1'b1 && u_hold_init === 1'b0, "unit: -30 C holds and clears init");

        // -22 C for 150 readings (inside hysteresis band: still held, release_cnt = 0)
        for (k = 0; k < 150; k = k + 1)
            send_poll(1'b0, tmp_c(-22));
        check(u_hold === 1'b1 && u_release_cnt === 8'd0, "unit: -22 C x150 stays held");

        // -19 C: 99 readings held (release_cnt == 99), 100th releases
        for (k = 0; k < 99; k = k + 1)
            send_poll(1'b0, tmp_c(-19));
        check(u_hold === 1'b1 && u_release_cnt === 8'd99, "unit: -19 C x99 still held at cnt=99");
        send_poll(1'b0, tmp_c(-19));
        check(u_hold === 1'b0 && u_hold_eff === 1'b0 && u_release_cnt === 8'd0, "unit: -19 C x100 releases");

        // -21 C stays released
        send_poll(1'b0, tmp_c(-21));
        check(u_hold === 1'b0 && u_hold_eff === 1'b0, "unit: -21 C stays released");

        // -24 C engages
        send_poll(1'b0, tmp_c(-24));
        check(u_hold === 1'b1 && u_hold_eff === 1'b1 && u_release_cnt === 8'd0, "unit: -24 C engages hold");

        // Release again with 100 warm readings
        for (k = 0; k < 100; k = k + 1)
            send_poll(1'b0, tmp_c(-19));
        check(u_hold === 1'b0 && u_sensor_fault === 1'b0, "unit: re-released after 100 warm readings");

        // Two NACKs: no fault; 3rd NACK engages with sensor_fault
        send_poll(1'b1, 16'h0000);
        send_poll(1'b1, 16'h0000);
        check(u_hold === 1'b0 && u_sensor_fault === 1'b0, "unit: 2 NACKs no fault");
        send_poll(1'b1, 16'h0000);
        check(u_hold === 1'b1 && u_sensor_fault === 1'b1 && u_fault_sticky === 1'b1, "unit: 3rd NACK faults and holds");

        // 100 warm readings release again; fault_sticky remains 1
        for (k = 0; k < 100; k = k + 1)
            send_poll(1'b0, tmp_c(-19));
        check(u_hold === 1'b0 && u_sensor_fault === 1'b0 && u_fault_sticky === 1'b1, "unit: 100 warm releases after fault");

        // Stale timeout (STALE_CYC = 200) engages with sensor_fault
        repeat (205) @(posedge clk);
        check(u_hold === 1'b1 && u_sensor_fault === 1'b1 && u_fault_sticky === 1'b1, "unit: stale timeout holds with fault");

        // Bench override drops hold_eff while hold stays 1; reset clears override
        @(posedge clk);
        u_ovr_set_p <= 1'b1;
        @(posedge clk);
        u_ovr_set_p <= 1'b0;
        @(posedge clk);
        check(u_override === 1'b1 && u_hold === 1'b1 && u_hold_eff === 1'b0, "unit: override drops hold_eff only");

        reset_unit();
        check(u_override === 1'b0 && u_hold === 1'b1 && u_hold_eff === 1'b1 && u_hold_init === 1'b1 && u_fault_sticky === 1'b0,
              "unit: reset clears override and faults");

        // After reset, first reading warm (-19 C) releases at once
        send_poll(1'b0, tmp_c(-19));
        check(u_hold === 1'b0 && u_hold_eff === 1'b0 && u_hold_init === 1'b0, "unit: warm first reading releases at once");

        // Out-of-range reading (0x8000 = -128 C) counts as failed poll (3rd faults and holds)
        send_poll(1'b0, 16'h8000);
        send_poll(1'b0, 16'h8000);
        check(u_hold === 1'b0 && u_sensor_fault === 1'b0, "unit: 2 out-of-range no fault");
        send_poll(1'b0, 16'h8000);
        check(u_hold === 1'b1 && u_sensor_fault === 1'b1, "unit: 3rd out-of-range faults and holds");

        // =====================================================================
        // Integration checks on hk_i2c_master + hk_cold_hold
        // =====================================================================
        // Case A: No device on bus (pull-ups only -> NACK)
        i_rst      = 1'b1;
        i_poll_en  = 1'b0;
        force_sda0 = 1'b0;
        repeat (6) @(posedge clk);
        i_rst      = 1'b0;
        i_poll_en  = 1'b1;

        polls_seen = 0;
        cyc = 0;
        while (polls_seen < 4 && cyc < 50000) begin
            @(posedge clk);
            if (i_poll_done) polls_seen = polls_seen + 1;
            cyc = cyc + 1;
        end
        repeat (4) @(posedge clk);
        check(polls_seen >= 3, "int_nack: at least 3 polls completed");
        check(i_hold === 1'b1 && i_sensor_fault === 1'b1 && i_tmp_valid === 1'b0,
              "int_nack: holds with sensor_fault and no valid reading");

        // Case B: SDA stuck low -> must fail safe, never report valid 0.0 C
        i_rst      = 1'b1;
        i_poll_en  = 1'b0;
        force_sda0 = 1'b1;
        repeat (6) @(posedge clk);
        i_rst      = 1'b0;
        i_poll_en  = 1'b1;

        polls_seen = 0;
        cyc = 0;
        while (polls_seen < 4 && cyc < 50000) begin
            @(posedge clk);
            if (i_poll_done) polls_seen = polls_seen + 1;
            cyc = cyc + 1;
        end
        repeat (4) @(posedge clk);
        check(polls_seen >= 3, "int_stuck_low: at least 3 polls completed");
        check(i_tmp_valid === 1'b0, "int_stuck_low: never gives valid 0.0 C reading");
        check(i_hold === 1'b1 && i_sensor_fault === 1'b1, "int_stuck_low: holds with sensor_fault");

        // =====================================================================
        // Front-end EXP_OUT and RFFC_WR masking checks (top.v fe_cold_mask)
        // =====================================================================
        masked_exp = fe_cold_mask(32'h2000_8060, 1'b1);
        check(masked_exp[5] === 1'b0 && masked_exp[6] === 1'b0 && masked_exp[7] === 1'b1 && masked_exp[15] === 1'b0,
              "fe_mask: EXP_OUT LNA/conv/ENBL off and bias tee disabled while held");
        check(fe_cold_mask(32'h2000_8060, 1'b0) === 32'h2000_8060,
              "fe_mask: EXP_OUT unmasked when released");
        check(fe_cmd_allowed(32'h4000_1234, 1'b1) === 1'b0 && fe_cmd_allowed(32'h4000_1234, 1'b0) === 1'b1,
              "fe_mask: RFFC_WR dropped while held and allowed when released");

        if (fail_cnt == 0) begin
            $display("PASS: tb_cold_hold (%0d checks)", pass_cnt);
        end else begin
            $display("FAIL: tb_cold_hold (%0d/%0d checks failed)", fail_cnt, pass_cnt + fail_cnt);
        end
        $finish;
    end

endmodule
`default_nettype wire
