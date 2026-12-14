// SPDX-License-Identifier: Apache-2.0
// IEEE 802.3 Clause 22 MDIO/MDC Master + DP83TG720S-Q1 1000BASE-T1 Reset/Init/Status Controller
//
// References (TI DP83TG720S-Q1, SNLS604G, and SNLA404):
//   - PHY_ADDR = 0 (STRP_1 and RX_CTRL open; CONTROL_SPEC section 10).
//   - Open-drain MDIO on Bank 14 LVCMOS33 M15 (2.2 kOhm pull-up R1213 to 3.3 V VDDIO);
//     push-pull ETH_RSTN on K13.
//   - Indirect MMD access via REGCR (0x0D) and ADDAR (0x0E) (SNLS604G 6.4.9.2, Table 6-15).
//   - Startup sequence after reset (SNLA404 / SNLS604G):
//       1) Read PHYID1 (0x02) and PHYID2 (0x03).
//       2) Read MMD1 0x0834 (1834h PMA_PMD_CONTROL, 7.2.87 Table 7-91) bit 14 for strapped master/slave.
//       3) Optional master/slave override via MMD1 0x0834[14] (ms_override_en / ms_force_master).
//       4) Enable SGMII + AN in MMD1F 0x0608 (SGMII_CTRL_1 = 0x027B, 7.2.51 Table 7-55).
//       5) Optional SGMII output swing in MMD1F 0x0428 (A2D_REG_40[14:13], 7.2.23 Table 7-27;
//          left at 720 mV reset value 2'b11 at boot unless overridden or reinit_p is pulsed).
//       6) Soft restart via MII_REG_1F (0x1F = 0x4000, 7.2.15 Table 7-19).
//   - Periodic polling: BMSR (0x01[2] link_status, 7.2.2 Table 7-6), MII_REG_10 (0x10[13] descr_lock_bit,
//     7.2.7 Table 7-11), and MMD1F 0x0871 (SQI_REG_1[3:1] sqi_out, [7:5] worst_sqi_out, 7.2.79 Table 7-83).
//
// Mutation (run.ps1 -Mutate eth_no_init): skips the startup register sequence.

`timescale 1ns/1ps
`default_nettype none

module eth_mdio #(
    parameter [4:0]   PHY_ADDR     = 5'd0,       // STRP_1 and RX_CTRL open -> 0 (CONTROL_SPEC section 10)
    parameter integer MDC_DIV      = 64,         // 125 MHz / 64 = 1.953 MHz MDC
    parameter integer RST_CYC      = 1_250_000,  // 10 ms reset pulse @ 125 MHz (override in sim)
    parameter integer POLL_DIV     = 125_000     // 1 ms status poll interval (override in sim)
) (
    input  wire        clk,
    input  wire        rst,

    // On-demand MDIO transaction interface
    input  wire        req_valid,
    input  wire        req_write,
    input  wire [4:0]  req_reg,
    input  wire [15:0] req_wdata,
    output wire        req_ready,
    output reg         resp_valid,
    output reg  [15:0] resp_rdata,

    // DP83TG720S-Q1 configuration controls
    input  wire        ms_override_en,
    input  wire        ms_force_master,
    input  wire [1:0]  sgmii_swing,     // 11=720 mV (reset), 10=900 mV, 00=1000 mV, 01=1260 mV
    input  wire        reinit_p,        // one-cycle pulse to re-apply config and soft restart

    // Status outputs
    output reg         phy_rst_done,
    output reg         phy_init_done,
    output reg         copper_link_up,
    output reg         t1_descr_lock,
    output reg         t1_is_master,
    output reg  [2:0]  sqi_cur,
    output reg  [2:0]  sqi_worst,
    output reg  [15:0] bmsr_val,
    output wire        int_pending,

    // Board PHY pins
    output reg         eth_mdc,
    inout  wire        eth_mdio,
    output reg         eth_rst_n,
    input  wire        eth_int_n
);

    wire mdio_in;
    reg  mdio_out;
    reg  mdio_oe;

    // Open-drain driver for Bank 14 LVCMOS33 M15 pulled up externally to 3.3 V VDDIO via R1213 (2.2 kOhm):
    // Drive LOW only (I=0, T=0 when mdio_oe && !mdio_out); Hi-Z (T=1) otherwise.
    IOBUF #(
        .DRIVE      (4),
        .IOSTANDARD ("LVCMOS33"),
        .SLEW       ("SLOW")
    ) u_iobuf_mdio (
        .O  (mdio_in),
        .IO (eth_mdio),
        .I  (1'b0),
        .T  (~(mdio_oe & ~mdio_out))
    );

    (* ASYNC_REG = "TRUE" *) reg [1:0] int_sync_r;
    always @(posedge clk) begin
        if (rst) int_sync_r <= 2'b11;
        else     int_sync_r <= {int_sync_r[0], eth_int_n};
    end
    assign int_pending = ~int_sync_r[1];

    localparam integer HALF_DIV = (MDC_DIV >= 4) ? (MDC_DIV / 2) : 2;
    reg [7:0]  div_cnt;
    wire       mdc_rise_tick = (div_cnt == HALF_DIV - 1);
    wire       mdc_fall_tick = (div_cnt == (2 * HALF_DIV) - 1);

    reg [23:0] rst_cnt;
    reg [23:0] poll_cnt;

    localparam [1:0] ST_IDLE = 2'd0, ST_SHIFT = 2'd1, ST_DONE = 2'd2;
    localparam [1:0] KIND_HOST = 2'd0, KIND_INIT = 2'd1, KIND_POLL = 2'd2;

    reg [1:0]  st;
    reg [1:0]  cur_kind;
    reg [5:0]  bit_idx;   // 0..63 (32 preamble 1s + 32 frame bits)
    reg [31:0] tx_frame;
    reg [15:0] rx_shift;
    reg        cur_write;

    reg        init_active;
    reg        init_from_reinit;
    reg        reinit_pend;
    reg [4:0]  init_step;

    reg        poll_active;
    reg [2:0]  poll_step;

    // 32-bit Clause 22 frame helper: {ST(01), OP(01=wr,10=rd), PHYAD[4:0], REGAD[4:0], TA(10), DATA[15:0]}
    function [31:0] mk_frame;
        input        wr;
        input [4:0]  reg_addr;
        input [15:0] wdata;
        begin
            mk_frame = {2'b01, (wr ? 2'b01 : 2'b10), PHY_ADDR, reg_addr, 2'b10, wdata};
        end
    endfunction

    assign req_ready = (st == ST_IDLE) && phy_rst_done && phy_init_done &&
                       !init_active && !poll_active && !reinit_pend;

    always @(posedge clk) begin
        if (rst) begin
            div_cnt          <= 8'd0;
            eth_mdc          <= 1'b0;
            rst_cnt          <= RST_CYC;
            phy_rst_done     <= 1'b0;
            phy_init_done    <= 1'b0;
            eth_rst_n        <= 1'b0;
            poll_cnt         <= 24'd0;
            st               <= ST_IDLE;
            cur_kind         <= KIND_HOST;
            bit_idx          <= 6'd0;
            tx_frame         <= 32'd0;
            rx_shift         <= 16'd0;
            mdio_out         <= 1'b1;
            mdio_oe          <= 1'b0;
            resp_valid       <= 1'b0;
            resp_rdata       <= 16'd0;
            bmsr_val         <= 16'd0;
            copper_link_up   <= 1'b0;
            t1_descr_lock    <= 1'b0;
            t1_is_master     <= 1'b0;
            sqi_cur          <= 3'd0;
            sqi_worst        <= 3'd0;
            cur_write        <= 1'b0;
            init_active      <= 1'b0;
            init_from_reinit <= 1'b0;
            reinit_pend      <= 1'b0;
            init_step        <= 5'd0;
            poll_active      <= 1'b0;
            poll_step        <= 3'd0;
        end else begin
            resp_valid <= 1'b0;

            if (reinit_p)
                reinit_pend <= 1'b1;

            if (rst_cnt != 24'd0) begin
                rst_cnt      <= rst_cnt - 24'd1;
                eth_rst_n    <= 1'b0;
                phy_rst_done <= 1'b0;
            end else begin
                eth_rst_n    <= 1'b1;
                phy_rst_done <= 1'b1;
            end

            // MDC divider: run only during active MDIO transactions (no free-running MDC crosstalk)
            if (st == ST_IDLE) begin
                div_cnt <= 8'd0;
                eth_mdc <= 1'b0;
            end else if (mdc_fall_tick) begin
                div_cnt <= 8'd0;
                eth_mdc <= 1'b0;
            end else begin
                div_cnt <= div_cnt + 8'd1;
                if (mdc_rise_tick)
                    eth_mdc <= 1'b1;
            end

            if (poll_cnt != 24'd0 && !poll_active && !init_active)
                poll_cnt <= poll_cnt - 24'd1;

            case (st)
                ST_IDLE: begin
                    mdio_oe  <= 1'b0;
                    mdio_out <= 1'b1;
                    if (phy_rst_done) begin
`ifdef MUTATE_ETH_NO_INIT
                        if (!phy_init_done || reinit_pend) begin
                            phy_init_done <= 1'b1;
                            reinit_pend   <= 1'b0;
                            init_active   <= 1'b0;
                            poll_cnt      <= 24'd0;
                        end else
`else
                        if ((!phy_init_done && !init_active) || (reinit_pend && !init_active && !poll_active)) begin
                            init_active      <= 1'b1;
                            init_from_reinit <= reinit_pend;
                            reinit_pend      <= 1'b0;
                            phy_init_done    <= 1'b0;
                            init_step        <= 5'd0;
                        end else if (init_active) begin
                            cur_kind <= KIND_INIT;
                            bit_idx  <= 6'd0;
                            div_cnt  <= (2 * HALF_DIV) - 1;
                            st       <= ST_SHIFT;
                            case (init_step)
                                5'd0:  begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h02, 16'h0000); end // PHYID1
                                5'd1:  begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h03, 16'h0000); end // PHYID2
                                5'd2:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h0001); end // MMD1 addr
                                5'd3:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h0834); end // PMA_PMD_CONTROL (1834h)
                                5'd4:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h4001); end // MMD1 data
                                5'd5:  begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h0E, 16'h0000); end // read strapped M/S
                                5'd6:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h0001); end // MMD1 addr (override)
                                5'd7:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h0834); end
                                5'd8:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h4001); end
                                5'd9:  begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, {1'b0, ms_force_master, 14'h0001}); end
                                5'd10: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h001F); end // MMD1F addr
                                5'd11: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h0608); end // SGMII_CTRL_1
                                5'd12: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h401F); end // MMD1F data
                                5'd13: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h027B); end // cfg_sgmii_en=1, mr_an_enable=1
                                5'd14: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h001F); end // MMD1F addr
                                5'd15: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h0428); end // A2D_REG_40
                                5'd16: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h401F); end // MMD1F data
                                5'd17: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, {1'b0, sgmii_swing, 13'h0002}); end
                                default: begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h1F, 16'h4000); end // MII_REG_1F soft restart
                            endcase
                        end else
`endif
                        if (poll_active) begin
                            cur_kind <= KIND_POLL;
                            bit_idx  <= 6'd0;
                            div_cnt  <= (2 * HALF_DIV) - 1;
                            st       <= ST_SHIFT;
                            case (poll_step)
                                3'd0:    begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h01, 16'h0000); end // BMSR
                                3'd1:    begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h10, 16'h0000); end // MII_REG_10
                                3'd2:    begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h001F); end // MMD1F addr
                                3'd3:    begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0E, 16'h0871); end // SQI_REG_1
                                3'd4:    begin cur_write <= 1'b1; tx_frame <= mk_frame(1'b1, 5'h0D, 16'h401F); end // MMD1F data
                                default: begin cur_write <= 1'b0; tx_frame <= mk_frame(1'b0, 5'h0E, 16'h0000); end // read SQI_REG_1
                            endcase
                        end else if (req_valid) begin
                            cur_kind  <= KIND_HOST;
                            cur_write <= req_write;
                            tx_frame  <= mk_frame(req_write, req_reg, req_wdata);
                            bit_idx   <= 6'd0;
                            div_cnt   <= (2 * HALF_DIV) - 1;
                            st        <= ST_SHIFT;
                        end else if (poll_cnt == 24'd0) begin
                            poll_active <= 1'b1;
                            poll_step   <= 3'd0;
                        end
                    end
                end

                ST_SHIFT: begin
                    // Drive outgoing MDIO on MDC falling edge so PHY samples on rising edge
                    if (mdc_fall_tick) begin
                        if (bit_idx < 6'd32) begin
                            mdio_oe  <= 1'b1;
                            mdio_out <= 1'b1; // 32-bit preamble
                        end else if (bit_idx < 6'd46) begin
                            mdio_oe  <= 1'b1;
                            mdio_out <= tx_frame[31 - (bit_idx - 6'd32)];
                        end else if (!cur_write) begin
                            mdio_oe  <= 1'b0; // TA (bits 46..47) + Read data (48..63)
                        end else begin
                            mdio_oe  <= 1'b1;
                            mdio_out <= tx_frame[31 - (bit_idx - 6'd32)];
                        end
                    end

                    // Sample incoming MDIO & advance bit counter on MDC rising edge
                    if (mdc_rise_tick) begin
                        if (!cur_write && bit_idx >= 6'd48)
                            rx_shift <= {rx_shift[14:0], mdio_in};
                        if (bit_idx == 6'd63)
                            st <= ST_DONE;
                        else
                            bit_idx <= bit_idx + 6'd1;
                    end
                end

                ST_DONE: begin
                    if (mdc_fall_tick) begin
                        mdio_oe <= 1'b0;
                        st      <= ST_IDLE;
                        if (cur_kind == KIND_INIT) begin
                            if (init_step == 5'd5) begin
                                t1_is_master <= rx_shift[14];
                                init_step    <= ms_override_en ? 5'd6 : 5'd10;
                            end else if (init_step == 5'd9) begin
                                t1_is_master <= ms_force_master;
                                init_step    <= 5'd10;
                            end else if (init_step == 5'd13) begin
                                init_step <= (sgmii_swing != 2'b11 || init_from_reinit) ? 5'd14 : 5'd18;
                            end else if (init_step == 5'd18) begin
                                init_active   <= 1'b0;
                                phy_init_done <= 1'b1;
                                poll_cnt      <= 24'd0;
                            end else begin
                                init_step <= init_step + 5'd1;
                            end
                        end else if (cur_kind == KIND_POLL) begin
                            if (poll_step == 3'd0) begin
                                bmsr_val       <= rx_shift;
                                copper_link_up <= rx_shift[2]; // BMSR bit 2 = link_status
                                poll_step      <= 3'd1;
                            end else if (poll_step == 3'd1) begin
                                t1_descr_lock <= rx_shift[13]; // MII_REG_10 bit 13 = descr_lock_bit
                                poll_step     <= 3'd2;
                            end else if (poll_step == 3'd5) begin
                                sqi_cur     <= rx_shift[3:1];
                                sqi_worst   <= rx_shift[7:5];
                                poll_active <= 1'b0;
                                poll_cnt    <= POLL_DIV;
                            end else begin
                                poll_step <= poll_step + 3'd1;
                            end
                        end else begin
                            resp_valid <= 1'b1;
                            resp_rdata <= rx_shift;
                        end
                    end
                end

                default: st <= ST_IDLE;
            endcase
        end
    end

endmodule
`default_nettype wire
