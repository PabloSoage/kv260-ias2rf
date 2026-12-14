// SPDX-License-Identifier: Apache-2.0
// Cold-start hold (BOARD_MANUAL section 7): keeps every transmit and RF enable off while the board is too cold.
//
// Fed by hk_i2c_master's TMP1075 poll (U1104 at 0x48, every 100 ms). It runs on the Artix alone, so the board is
// protected whether or not the Kria has booted.
//
//   - Engage: any valid reading below ENGAGE_RAW (-23 C).
//   - Release: RELEASE_READS consecutive valid readings at or above RELEASE_RAW (-20 C), 10 s at the 100 ms poll.
//     A reading between the two thresholds keeps the present state and restarts the count (3 C hysteresis).
//   - Power-up: the hold is on until the first valid reading. A first reading at or above -20 C releases it at once.
//     A colder one turns it into a cold hold, which then needs the full release dwell.
//   - Fail safe: ERR_LIMIT consecutive failed polls (NACK, or the bus found stuck low before the start), or no
//     valid reading for STALE_CYC clock cycles (polling disabled, or the bus hung), engage the hold and set
//     sensor_fault. The release dwell then starts again from zero.
//   - Readings outside -55 C to +127.9375 C (the 12-bit TMP1075's range) count as failed polls.
//   - Bench override: ovr_set_p sets override, which keeps hold_eff low whatever the sensor says. Only a reset
//     clears it. The CSR write that raises ovr_set_p carries a key (top.v), so a stray write cannot set it.
//
// Mutation (run.ps1 -Mutate cold_no_failsafe): failed polls never engage the hold.
//
// tmp_raw is the TMP1075 temperature register, {MSB, LSB}: a signed 12-bit value in [15:4], 0.0625 C per LSB.

`timescale 1ns/1ps
`default_nettype none

module hk_cold_hold #(
    parameter signed [11:0] ENGAGE_RAW    = -12'sd368,   // -23.0 C
    parameter signed [11:0] RELEASE_RAW   = -12'sd320,   // -20.0 C
    parameter signed [11:0] MIN_RAW       = -12'sd880,   // -55.0 C
    parameter signed [11:0] MAX_RAW       = 12'sd2047,   // +127.9375 C (max 12-bit signed)
    parameter integer       RELEASE_READS = 100,         // 10 s of 100 ms polls
    parameter integer       ERR_LIMIT     = 3,           // consecutive failed polls
    parameter integer       STALE_CYC     = 125_000_000  // 1 s at the 125 MHz link clock
) (
    input  wire        clk,
    input  wire        rst,

    input  wire        poll_done,     // one-cycle pulse at the end of each background poll
    input  wire        poll_err,      // with poll_done: the poll failed
    input  wire [15:0] tmp_raw,       // valid with poll_done when !poll_err

    input  wire        ovr_set_p,     // bench override (keyed write); cleared by reset only

    output reg         hold,          // the hold as the sensor sets it
    output wire        hold_eff,      // what gates the outputs: hold and not overridden
    output reg         hold_init,     // still waiting for the first valid reading after reset
    output reg         sensor_fault,  // live: the last ERR_LIMIT polls failed, or the readings went stale
    output reg         fault_sticky,  // a sensor fault was seen since reset
    output reg         override,
    output reg  [7:0]  release_cnt    // consecutive warm readings counted toward release
);

    localparam integer STALE_W = 32;

    wire signed [11:0] t = tmp_raw[15:4];
    wire in_range = (t >= MIN_RAW) && (t <= MAX_RAW);
    wire good     = poll_done && !poll_err && in_range;
    wire bad      = poll_done && (poll_err || !in_range);

    reg [7:0]         err_run;
    reg [STALE_W-1:0] stale_cnt;

    assign hold_eff = hold & ~override;

    always @(posedge clk) begin
        if (rst) begin
            hold         <= 1'b1;
            hold_init    <= 1'b1;
            sensor_fault <= 1'b0;
            fault_sticky <= 1'b0;
            override     <= 1'b0;
            release_cnt  <= 8'd0;
            err_run      <= 8'd0;
            stale_cnt    <= 32'd0;
        end else begin
            if (ovr_set_p)
                override <= 1'b1;

            // Stale readings: count from the last valid one
            if (good)
                stale_cnt <= 32'd0;
            else if (stale_cnt != STALE_CYC[STALE_W-1:0])
                stale_cnt <= stale_cnt + 32'd1;

            if (good) begin
                err_run      <= 8'd0;
                sensor_fault <= 1'b0;
                if (t < ENGAGE_RAW) begin
                    hold        <= 1'b1;
                    hold_init   <= 1'b0;
                    release_cnt <= 8'd0;
                end else if (t >= RELEASE_RAW) begin
                    if (hold_init) begin
                        // first valid reading after reset, already warm
                        hold        <= 1'b0;
                        hold_init   <= 1'b0;
                        release_cnt <= 8'd0;
                    end else if (hold) begin
                        if (release_cnt + 8'd1 >= RELEASE_READS[7:0]) begin
                            hold        <= 1'b0;
                            release_cnt <= 8'd0;
                        end else begin
                            release_cnt <= release_cnt + 8'd1;
                        end
                    end
                end else begin
                    // inside the hysteresis band: keep the state, restart the dwell
                    hold_init   <= 1'b0;
                    release_cnt <= 8'd0;
                end
            end else if (bad) begin
                release_cnt <= 8'd0;
`ifdef MUTATE_COLD_NO_FAILSAFE
                if (1'b0) begin
`else
                if (err_run + 8'd1 >= ERR_LIMIT[7:0]) begin
`endif
                    hold         <= 1'b1;
                    sensor_fault <= 1'b1;
                    fault_sticky <= 1'b1;
                end
                if (err_run != 8'hFF)
                    err_run <= err_run + 8'd1;
            end

            if (stale_cnt == STALE_CYC[STALE_W-1:0] - 32'd1 && !good) begin
                hold         <= 1'b1;
                sensor_fault <= 1'b1;
                fault_sticky <= 1'b1;
                release_cnt  <= 8'd0;
            end
        end
    end

endmodule
`default_nettype wire
