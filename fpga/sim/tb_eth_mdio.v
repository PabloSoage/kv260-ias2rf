// SPDX-License-Identifier: Apache-2.0
// Unit testbench for eth_mdio (DP83TG720S-Q1): startup sequence, strapped vs forced Master/Slave,
// SGMII swing override (A2D_REG_40 0x0428), soft restart (0x1F = 0x4000), BMSR/MII_REG_10/SQI polling,
// and on-demand MDIO read/write.
//
// Mutation checked via run.ps1 -Mutate:
//   - eth_no_init : skips startup register writes -> SGMII_CTRL_1 and soft restart missing

`timescale 1ns/1ps
`default_nettype none

module tb_eth_mdio;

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

    reg        rst             = 1'b1;
    reg        req_valid       = 1'b0;
    reg        req_write       = 1'b0;
    reg  [4:0] req_reg         = 5'd0;
    reg [15:0] req_wdata       = 16'd0;
    wire       req_ready, resp_valid;
    wire [15:0] resp_rdata;

    reg        ms_override_en  = 1'b0;
    reg        ms_force_master = 1'b0;
    reg  [1:0] sgmii_swing     = 2'b11; // 720 mV reset
    reg        reinit_p        = 1'b0;

    wire       phy_rst_done, phy_init_done, copper_link_up, t1_descr_lock, t1_is_master;
    wire [2:0] sqi_cur, sqi_worst;
    wire [15:0] bmsr_val;
    wire       int_pending;
    wire       eth_mdc, eth_rst_n;
    tri1       eth_mdio;

    eth_mdio #(
        .PHY_ADDR (5'd0),
        .MDC_DIV  (4),
        .RST_CYC  (10),
        .POLL_DIV (40)
    ) u_dut (
        .clk             (clk),
        .rst             (rst),
        .req_valid       (req_valid),
        .req_write       (req_write),
        .req_reg         (req_reg),
        .req_wdata       (req_wdata),
        .req_ready       (req_ready),
        .resp_valid      (resp_valid),
        .resp_rdata      (resp_rdata),
        .ms_override_en  (ms_override_en),
        .ms_force_master (ms_force_master),
        .sgmii_swing     (sgmii_swing),
        .reinit_p        (reinit_p),
        .phy_rst_done    (phy_rst_done),
        .phy_init_done   (phy_init_done),
        .copper_link_up  (copper_link_up),
        .t1_descr_lock   (t1_descr_lock),
        .t1_is_master    (t1_is_master),
        .sqi_cur         (sqi_cur),
        .sqi_worst       (sqi_worst),
        .bmsr_val        (bmsr_val),
        .int_pending     (int_pending),
        .eth_mdc         (eth_mdc),
        .eth_mdio        (eth_mdio),
        .eth_rst_n       (eth_rst_n),
        .eth_int_n       (1'b1)
    );

    // Behavioral DP83TG720S-Q1 Clause 22 MDIO Slave (PHYAD=5'd0)
    reg [15:0] phy_regs [0:31];
    reg [15:0] mmd1_1834, mmd1f_0428, mmd1f_0608, mmd1f_0871;
    reg [4:0]  mmd_devad;
    reg [15:0] mmd_addr;
    integer    soft_restarts = 0;
    integer    a2d40_writes  = 0;

    reg        mdio_drv_en  = 1'b0;
    reg        mdio_drv_val = 1'b1;
    assign eth_mdio = mdio_drv_en ? mdio_drv_val : 1'bz;

    reg [5:0]  mdio_bit    = 6'd0;
    reg [31:0] mdio_sh     = 32'd0;
    reg [1:0]  mdio_op     = 2'd0;
    reg [4:0]  mdio_pa     = 5'd0;
    reg [4:0]  mdio_ra     = 5'd0;
    reg [15:0] mdio_rd_buf = 16'd0;
    reg [15:0] mdio_wr_buf = 16'd0;

    integer idx;
    initial begin
        for (idx = 0; idx < 32; idx = idx + 1) phy_regs[idx] = 16'h0000;
        phy_regs[0]  = 16'h1140;
        phy_regs[1]  = 16'h0145; // BMSR: link up
        phy_regs[2]  = 16'h2000; // PHYID1
        phy_regs[3]  = 16'hA284; // PHYID2
        phy_regs[16] = 16'h2005; // MII_REG_10: descr_lock[13]=1, link_up[0]=1
        mmd1_1834    = 16'h8001; // strapped slave
        mmd1f_0428   = 16'h6002; // 720 mV reset
        mmd1f_0608   = 16'h007B; // SGMII_CTRL_1 reset
        mmd1f_0871   = 16'h00AE; // sqi_cur=7, sqi_worst=5
        mmd_devad    = 5'd0;
        mmd_addr     = 16'd0;
    end

    always @(posedge eth_mdc or negedge eth_rst_n) begin
        if (!eth_rst_n) begin
            mdio_bit    <= 6'd0;
            mdio_drv_en <= 1'b0;
        end else if (mdio_bit == 6'd0) begin
            mdio_drv_en <= 1'b0;
            if (mdio_sh[0] === 1'b1 && eth_mdio === 1'b0)
                mdio_bit <= 6'd1;
            mdio_sh <= {mdio_sh[30:0], eth_mdio};
        end else begin
            mdio_bit <= mdio_bit + 6'd1;
            if (mdio_bit == 6'd1 && eth_mdio !== 1'b1) mdio_bit <= 6'd0;
            else if (mdio_bit == 6'd2) mdio_op[1] <= eth_mdio;
            else if (mdio_bit == 6'd3) mdio_op[0] <= eth_mdio;
            else if (mdio_bit >= 6'd4 && mdio_bit <= 6'd8)  mdio_pa <= {mdio_pa[3:0], eth_mdio};
            else if (mdio_bit >= 6'd9 && mdio_bit <= 6'd13) mdio_ra <= {mdio_ra[3:0], eth_mdio};
            else if (mdio_bit == 6'd14 && mdio_op == 2'b10 && mdio_pa == 5'd0) begin
                if (mdio_ra == 5'h0E && phy_regs[13][15:14] != 2'b00) begin
                    if (mmd_devad == 5'h01 && mmd_addr == 16'h0834)      mdio_rd_buf <= mmd1_1834;
                    else if (mmd_devad == 5'h1F && mmd_addr == 16'h0428) mdio_rd_buf <= mmd1f_0428;
                    else if (mmd_devad == 5'h1F && mmd_addr == 16'h0608) mdio_rd_buf <= mmd1f_0608;
                    else if (mmd_devad == 5'h1F && mmd_addr == 16'h0871) mdio_rd_buf <= mmd1f_0871;
                    else mdio_rd_buf <= 16'h0000;
                end else begin
                    mdio_rd_buf <= phy_regs[mdio_ra];
                end
                mdio_drv_en  <= 1'b1;
                mdio_drv_val <= 1'b0;
            end else if (mdio_bit >= 6'd15 && mdio_bit <= 6'd30 && mdio_op == 2'b10 && mdio_pa == 5'd0) begin
                mdio_drv_en  <= 1'b1;
                mdio_drv_val <= mdio_rd_buf[30 - mdio_bit];
            end else if (mdio_bit == 6'd31 && mdio_op == 2'b10 && mdio_pa == 5'd0) begin
                mdio_drv_en <= 1'b0;
            end else if (mdio_bit >= 6'd16 && mdio_bit <= 6'd31) begin
                if (mdio_op == 2'b01 && mdio_pa == 5'd0) begin
                    mdio_wr_buf <= {mdio_wr_buf[14:0], eth_mdio};
                    if (mdio_bit == 6'd31) begin
                        if (mdio_ra == 5'h0D) begin
                            phy_regs[13] <= {mdio_wr_buf[14:0], eth_mdio};
                            mmd_devad    <= {mdio_wr_buf[3:0], eth_mdio};
                        end else if (mdio_ra == 5'h0E) begin
                            phy_regs[14] <= {mdio_wr_buf[14:0], eth_mdio};
                            if (phy_regs[13][15:14] == 2'b00) begin
                                mmd_addr <= {mdio_wr_buf[14:0], eth_mdio};
                            end else begin
                                if (mmd_devad == 5'h01 && mmd_addr == 16'h0834)      mmd1_1834  <= {mdio_wr_buf[14:0], eth_mdio};
                                else if (mmd_devad == 5'h1F && mmd_addr == 16'h0428) begin
                                    mmd1f_0428   <= {mdio_wr_buf[14:0], eth_mdio};
                                    a2d40_writes <= a2d40_writes + 1;
                                end
                                else if (mmd_devad == 5'h1F && mmd_addr == 16'h0608) mmd1f_0608 <= {mdio_wr_buf[14:0], eth_mdio};
                                else if (mmd_devad == 5'h1F && mmd_addr == 16'h0871) mmd1f_0871 <= {mdio_wr_buf[14:0], eth_mdio};
                            end
                        end else begin
                            phy_regs[mdio_ra] <= {mdio_wr_buf[14:0], eth_mdio};
                            if (mdio_ra == 5'h1F && {mdio_wr_buf[14:0], eth_mdio} == 16'h4000)
                                soft_restarts <= soft_restarts + 1;
                        end
                    end
                end
            end else if (mdio_bit >= 6'd32) begin
                mdio_drv_en <= 1'b0;
                mdio_bit    <= 6'd0;
            end
        end
    end

    integer cyc;
    initial begin
        repeat (6) @(posedge clk);
        rst <= 1'b0;

        // Wait for startup sequence + first full poll cycle
        cyc = 0;
        while ((!phy_init_done || !copper_link_up || !t1_descr_lock || sqi_cur == 3'd0) && cyc < 30000) begin
            @(posedge clk);
            cyc = cyc + 1;
        end
        check(phy_rst_done === 1'b1 && phy_init_done === 1'b1, "boot: reset and init complete");
        check(soft_restarts == 1, "boot: soft restart 0x1F=0x4000 issued once");
        check(mmd1f_0608 === 16'h027B, "boot: SGMII_CTRL_1 enabled");
        check(mmd1f_0428 === 16'h6002 && a2d40_writes == 0, "boot: A2D_REG_40 left at 720 mV reset value");
        check(t1_is_master === 1'b0, "boot: strapped slave sampled");
        check(copper_link_up === 1'b1 && bmsr_val === 16'h0145, "poll: BMSR link up");
        check(t1_descr_lock === 1'b1, "poll: MII_REG_10 descr_lock_bit=1");
        check(sqi_cur === 3'd7 && sqi_worst === 3'd5, "poll: SQI_REG_1 cur=7 worst=5");

        // On-demand host read of PHYID2 (0x03)
        while (!req_ready) @(posedge clk);
        req_valid <= 1'b1;
        req_write <= 1'b0;
        req_reg   <= 5'h03;
        @(posedge clk);
        req_valid <= 1'b0;
        cyc = 0;
        while (!resp_valid && cyc < 5000) begin
            @(posedge clk);
            cyc = cyc + 1;
        end
        check(resp_valid === 1'b1 && resp_rdata === 16'hA284, "host: PHYID2 readback 0xA284");

        // Override SGMII swing to 1000 mV (2'b00) and Master/Slave to Master, then pulse reinit_p
        ms_override_en  <= 1'b1;
        ms_force_master <= 1'b1;
        sgmii_swing     <= 2'b00;
        @(posedge clk);
        reinit_p <= 1'b1;
        @(posedge clk);
        reinit_p <= 1'b0;
        @(posedge clk);

        cyc = 0;
        while ((!phy_init_done || soft_restarts < 2) && cyc < 30000) begin
            @(posedge clk);
            cyc = cyc + 1;
        end
        check(soft_restarts == 2, "reinit: second soft restart issued");
        check(mmd1_1834 === 16'h4001 && t1_is_master === 1'b1, "reinit: master override applied to 1834h");
        check(mmd1f_0428 === 16'h0002 && a2d40_writes == 1, "reinit: A2D_REG_40 updated to 1000 mV (0x0002)");

        if (fail_cnt == 0)
            $display("PASS: tb_eth_mdio (%0d checks)", pass_cnt);
        else
            $display("FAIL: tb_eth_mdio (%0d/%0d checks failed)", fail_cnt, pass_cnt + fail_cnt);
        $finish;
    end

endmodule
`default_nettype wire
