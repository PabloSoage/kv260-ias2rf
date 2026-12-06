#!/usr/bin/env python3
"""
Per-rail current budget for the Rev03 adapter board.

Every load carries its source and a confidence mark, because the difference
between a measured figure and a guess is the whole point of a budget:

  V  verified — measured, or taken from a file in a repository we have
  E  estimate — engineering judgement from the device class. NEEDS CHECKING
  ?  unknown  — placeholder, must be replaced before anything is ordered

analog.com would not serve its datasheets while this was written (repeated
timeouts, and the mirrors return 403/410), so the converter figures are marked
E and the exact table and page to check is named for each. Swapping in a real
number is a one-line edit here; the totals, the regulator choices and the
dissipation all follow automatically.

Usage:  py _work/power_budget.py
"""

# (rail, load, volts, milliamps, confidence, source / what to check)
LOADS = [
    # ---- FPGA ---------------------------------------------------------
    # 18 Nov 2026 (Rev08 RF and power audit): the FPGA rows are Vivado 2026.1 report_power on the routed Rev08
    # design (fpga/artix/.build_rev06/artix_top_routed.dcp), vectorless, worst case: 70 C ambient, maximum
    # process, still air. At 25 C typical: VCCINT 416 mA, VCCAUX 313 mA, VCCADC 21 mA, 1.20 W on chip.
    # The first estimate had VCCINT 700 mA and VCCAUX 100 mA: VCCAUX feeds the three MMCMs (0.40 W) and the
    # I/O (0.33 W, IDELAY/ISERDES/LVDS), so it is three to four times what was assumed.
    ("+1V0", "XC7A50T VCCINT + VCCBRAM", 1.0, 735, "V",
     "Vivado report_power, routed Rev08 design, 70 C, maximum process: VCCINT 716 mA + VCCBRAM 19 mA "
     "(416 + 4 mA at 25 C typical). Confidence 'Low' (vectorless): to be measured on the first board"),
    ("+1V8_D", "XC7A50T VCCAUX", 1.8, 365, "V",
     "Vivado report_power, same run: 365 mA at 70 C maximum process, 313 mA at 25 C typical. "
     "Three MMCMs (0.40 W) and the I/O (0.33 W) dominate; it was estimated at 100 mA until 18 Nov"),
    ("+1V8_D", "XC7A50T VCCADC (XADC, filtered from VCCAUX by FB1101)", 1.8, 31, "V",
     "Vivado report_power: 31 mA at 70 C maximum process, 21 mA typical"),
    # The link bank moved from +1V2 to +2V5 on 25 Sep: the FPGA drives LVDS_25
    # on three link pairs, which needs a 2.5 V bank (docs/IAS_LINK_SPEC.md §3).
    # 25 Sep, CONTROL drawn: bank 34 at 2.5 V holds only the three link
    # output pairs; the ADC and link INPUT pairs sit in the 3.3 V bank 14
    # (LVDS_25 inputs are allowed there, UG471). Bank 35 at 1.8 V drives the
    # ADAR1000 ribbon and the converter SPI.
    ("+2V5", "XC7A50T VCCO_34, three LVDS_25 output pairs", 2.5, 100, "V",
     "Vivado report_power: Vcco25 61 mA; 100 mA kept as the figure, which covers it"),
    ("+1V8_D", "XC7A50T VCCO_35, ADAR ribbon (35 lines), SPI, HK", 1.8, 30, "E",
     "static control lines, SPI a few MHz; Vivado to confirm"),
    ("+1V2", "Termination bias: 2 link pairs + CLK_FPGA, divider", 1.2, 1, "V",
     "sheets/POWER: 1.10k/1.02k from +2V5. All three pairs are AC-coupled, so "
     "the terminations draw no DC; 1 mA is the divider's own current"),
    ("+3V3_D", "XC7A50T VCCO, converter and Pmod banks", 3.3, 200, "E", "DS181"),
    ("+3V3_D", "QSPI config flash MT25QL128", 3.3, 35, "V",
     "MT25QL128 Table 42: 22 mA max in quad read at 133 MHz (boot), 35 mA max "
     "while programming (ICC4/ICC5); the larger is counted"),
    ("+3V3_D", "DONE LED", 3.3, 4, "V", "sheets/CONTROL: (3.3 - 2.0) V / 330 ohm"),

    # ---- converters ---------------------------------------------------
    ("+1V8_A", "AD9484 AVDD", 1.8, 300, "V",
     "AD9484 datasheet, POWER SUPPLY table: IAVDD 283 mA typ, 300 mA max. "
     "Quoted at the rated 500 MSPS, so 400 MSPS is a little lower - using the "
     "500 MSPS figure is the conservative choice. Cross-check: "
     "(283+89) mA x 1.8 V = 670 mW, which is the stated SDR-mode dissipation"),
    ("+1V8_D", "AD9484 DRVDD, LVDS drivers", 1.8, 100, "V",
     "AD9484 datasheet, POWER SUPPLY table: IDRVDD 89 mA typ, 100 mA max in "
     "SDR mode. Set by the LVDS driver bias, so nearly independent of rate"),
    ("+1V8_A", "AD9253 AVDD", 1.8, 200, "V",
     "AD9253 datasheet Rev. D, Table 1, -125 grade: IAVDD 183 mA typ, 200 mA "
     "max - all FOUR channels at 125 MSPS. We use two channels at 62.5 MSPS "
     "and can power the other two down over SPI, so this is an upper bound. "
     "Cross-check: (183+71) mA x 1.8 V = 457 mW, the stated four-channel "
     "sine-wave figure"),
    # DRVDD IS 1.8 V. The first version of this budget had it on +3V3_D;
    # absolute maximum is 2.0 V, so that would have destroyed the ADC.
    ("+1V8_D", "AD9253 DRVDD, LVDS drivers", 1.8, 100, "V",
     "AD9253 datasheet Rev. D, Table 1: DRVDD 1.7-1.9 V; IDRVDD 71 mA typ, "
     "100 mA max, ANSI-644 mode. Abs. max DRVDD 2.0 V"),
    ("+3V3_A", "AD9708 AVDD, radar DAC", 3.3, 25, "V",
     "AD9708 datasheet: Analog Supply Current IAVDD 25 mA"),
    ("+3V3_A", "AD9767 AVDD, dual SDR DAC", 3.3, 75, "V",
     "AD9763/65/67 datasheet Rev. G, Table 1: IAVDD 71 mA typ, 75 mA max, "
     "whole chip at IOUTFS = 20 mA per DAC. Cross-check: (75+15) mA x 5 V = "
     "450 mW, the stated dissipation"),
    ("+3V3_D", "AD9708 DVDD", 3.3, 3, "V",
     "AD9708 datasheet: Digital Supply Current IDVDD 3 mA"),
    ("+3V3_D", "AD9767 DVDD", 3.3, 19, "V",
     "Same table: IDVDD 15 mA at 100 MSPS (no maximum given). Digital "
     "current scales with clock, so 15 x 125/100 = 19 mA at the part's full "
     "125 MSPS. Measured at DVDD = 5 V, so at 3.3 V this over-estimates"),
    # The AD8352s moved from +3V3_A to +5V0 when ADC_RADAR was drawn (24 Sep):
    # the datasheet characterises the part at 5 V only (Table 1), AERIS-10
    # runs its two at 5 V, and 3 V is merely inside the allowed range.
    ("+5V0", "AD8352 radar drivers, x2 (via +5V_IFR)", 5.0, 78, "V",
     "AD8352 datasheet Rev. C, Table 1, POWER INTERFACE: quiescent current "
     "37 typ / 39 max mA per device at ENB 3 V. 2 x 39 = 78 mA. Drawn on "
     "sheets/ADC_RADAR"),
    ("+5V0", "AD8352 SDR drivers, x2 (via +5V_IFS)", 5.0, 78, "V",
     "Same figure, one AD8352 per AD9253 channel. Drawn on sheets/ADC_SDR"),

    # ---- clock ---------------------------------------------------------
    # Clock, as drawn on sheets/CLOCK.kicad_sch (docs/CLOCK_SPEC.md). The
    # ADCLK944 of the first plan became an ADCLK948 (2 selectable inputs),
    # and the TCXO a Si549 programmable XO: a TCXO cannot give 400-500 MHz.
    # Both sit on +3V3_CLK, a ferrite-filtered branch of +3V3_D.
    ("+3V3_D", "ADCLK948 LVPECL fan-out (via +3V3_CLK)", 3.3, 330, "V",
     "ADCLK948 datasheet Rev. B, Table 4: IVCC 288 typ / 330 max mA at 3.3 V "
     "+/-10 %, outputs loaded - so it covers the current into the 200 ohm "
     "pull-downs. Only 4 of 8 outputs are used; the open ones draw nothing, "
     "so this is an upper bound"),
    ("+3V3_D", "Si549 programmable XO, LVPECL (via +3V3_CLK)", 3.3, 153, "V",
     "Si549 datasheet Revision H: IDD LVPECL 107 typ / 153 max mA"),
    ("+3V3_D", "Si549 LVPECL pull-downs, 2 x 130 ohm", 3.3, 30, "E",
     "About 15 mA per leg into Rp at a ~2 V output level. Whether the "
     "datasheet's IDD already includes it is not stated, so counted apart"),

    # ---- RF routing and glue -------------------------------------------
    ("+3V3_D", "M3SWA2-34DR+ SPDT, x4, VDD", 3.3, 12, "V",
     "Mini-Circuits M3SWA2-34DR+ datasheet, DC ELECTRICAL SPECIFICATIONS: "
     "IDD 1.6 mA typ, 2.9 mA max per part. 4 x 2.9 = 11.6 mA"),
    ("-3V3", "M3SWA2-34DR+ SPDT, x4, VEE", -3.3, 8, "V",
     "Same table: VEE -3.3 V required, IEE 1.8 mA max per part. 4 x 1.8 = 7.2 mA. "
     "This rail was wrongly deleted when B-03 was first closed; see "
     "docs/BLOCKERS_AND_RISKS.md B-03"),
    # 2 Oct: the "level translators" and "housekeeping" estimates replaced by
    # the parts drawn on CONTROL. The only translator is the 74LVC1G07 on
    # PROG_B (ICC 10 uA max, its datasheet); bank 35 at 1.8 V talks to the
    # ADAR1000s and the carrier directly.
    ("+1V8_D", "Housekeeping: TMP1075, M24C02, 74LVC1G07, pull-ups", 1.8, 2, "V",
     "TMP1075 85 uA max converting (its 6.5); M24C02-F 0.8 mA max reading "
     "(DS9398 Table 14); 74LVC1G07 10 uA; HK_ALERT, WC and the two HK pull-ups "
     "at 10k draw 0.18 mA each when low. Sum 1.6 mA, rounded up"),

    # ---- Rev08 (docs/REV08_PLAN.md sections 3 and 9) ---------------------
    # The VHF/UHF front end on its own 3.0 V rail (LP5907 from +3V3_D, 250 mA).
    ("+2V8_RF", "RFFC5072 mixer and synthesiser", 2.8, 125, "E",
     "REV08_PLAN section 9: 125 mA with the PLL and the mixer on"),
    ("+2V8_RF", "SPF5043Z LNA and IF amplifier, x2", 2.8, 50, "E",
     "REV08_PLAN section 9: 25 mA each at the bias the front end uses"),
    ("+2V8_RF", "Preselector and bypass switches, attenuator, rest", 2.8, 5, "E",
     "PE4259 x4, PE42442 x2, SKY13418 x2, PE4312: tens of uA each; 5 mA "
     "allowed for the bias networks"),
    ("+3V3_D", "Status LEDs and TCA6416A expanders, x2", 3.3, 15, "E",
     "REV08_PLAN section 3.1: 8 status LEDs written on change, at most a "
     "few lit; expanders 1.5 uA idle"),
    ("+3V3_D", "Rail LED on +3V3_D", 3.3, 1, "V", "REV08_PLAN 3.1: 1 mA each"),
    ("+5V0", "Rail LED on +5V0", 5.0, 1, "V", "REV08_PLAN 3.1: 1 mA each"),
    ("+1V8_D", "Rail LED on +1V8_D", 1.8, 1, "V", "REV08_PLAN 3.1: 1 mA each"),
    ("+12V", "Rail LED on +12V", 12.0, 1, "V", "REV08_PLAN 3.1: 1 mA each"),
    ("+3V3_D", "Rail LED on +1V0 (through its transistor, from +3V3_D)", 3.3, 1, "E",
     "REV08_PLAN 3.1: +1V0 is below an LED's forward voltage"),
    ("+3V3_D", "GPS receiver on J1503 (module and active antenna; the PTC holds 200 mA)", 3.3, 60, "E",
     "u-blox NEO-M9N about 32 mA plus an active antenna about 20 mA; INTEGRATIONS 2.1 (18 Nov)"),
    ("+3V3_D", "GPS PPS buffer SN74LVC1G17 and its two 330 ohm outputs (one into a J9 ground)", 3.3, 1, "E",
     "10 mA while the pulse is high, 10 % duty: 1 mA mean"),
    # 18 Nov 2026 audit: loads that existed on the board but were missing from this table.
    # Rev09: the DP83TG720S-Q1 (1000BASE-T1, SGMII) replaces the RTL8211FSI (152 mA estimated at 3.3 V).
    ("+3V3_D", "DP83TG720S-Q1 VDDA3P3 (through FB1201), SGMII, linked", 3.3, 100, "V",
     "SNLS604G section 5.5, active mode SGMII: 95 mA typical, 100 mA maximum"),
    ("+3V3_D", "DP83TG720S-Q1 VDDIO at 3.3 V (through FB1203), SGMII", 3.3, 8, "V",
     "SNLS604G section 5.5, active mode SGMII: 6.5 mA typical, 8 mA maximum"),
    ("+3V3_D", "DP83TG720S-Q1 VDD1P0 from U1202 (TPS628501-Q1): 260 mA at 1.048 V, at the buck's input", 3.3, 97, "E",
     "SNLS604G 5.5: VDD1P0 200 mA typical, 260 mA maximum in SGMII; the buck's highest output 1.048 V; "
     "85 % efficiency (SLUSDM0N Figure 9-7, 1.1 V out, 3.3 V in, PWM, 87 % at 0.26 A and 25 C, less 2 points hot)"),
    ("+3V3_D", "TCAN330 CAN transceiver, transmitting dominant into the car's 60 ohm", 3.3, 55, "V",
     "TCAN330 data sheet SLLSEQ7F, supply current, normal mode, dominant, RL = 60 ohm: 55 mA max"),
    ("+5V0", "Enclosure fan on J1002 (50 x 50 mm, 5 V)", 5.0, 100, "E",
     "POWER_SPEC 1.2: about 0.1 A; F1002 holds 0.5 A"),
    ("+5V0", "Bias tee on J961 at its current limit (JP1301 at 5 V, antenna shorted or a hungry LNA)", 5.0, 155, "V",
     "AP22652 with RLIM 210 k: 95-155 mA (RX_VU_SPEC 1.3); off at power-up, counted at its limit so a "
     "short at the antenna cannot overload anything"),
    # Not counted: the CH340X, which draws from the USB cable.
]

# rail -> (source rail, converter type, efficiency or dropout)
# Two pre-regulator bucks exist purely to keep the analogue LDOs cool. The
# first pass of this budget had +3V3_A as an LDO straight off 5 V (1.43 W) and
# +1V8_A off 3V3 (0.90 W) - the same class of mistake the Rev01 design made
# with its ADP151. Dropping a buck in front of each LDO keeps the LDO's noise
# rejection where it matters while cutting the dissipation to something a
# small package can actually shed.
# As drawn on sheets/POWER (25 Sep). The +3V6 pre-regulator is gone: with the
# AD8352s on 5 V, +3V3_A carries 100 mA and its LDO straight off +5V0
# dissipates 0.17 W. +1V2 is a resistor divider (a "ldo" here: same sums).
TREE = {
    "+5V0":   ("+12V",   "buck", 0.90),   # LMR33630
    "+3V3_D": ("+5V0",   "buck", 0.90),   # TPS563201, 3 A (a 2 A TPS562201 until the Rev08 audit, P5)
    "+3V3_A": ("+5V0",   "ldo",  None),   # TPS7A8300
    "+2V5":   ("+5V0",   "buck", 0.88),   # TPS562201; FPGA LVDS banks + feeds +1V8_A
    "+1V8_A": ("+2V5",   "ldo",  None),   # TPS7A8300
    "+1V8_D": ("+3V3_D", "ldo",  None),   # TPS7A8300 at 1.85 V since the Rev08 audit (P4)
    "+1V2":   ("+2V5",   "ldo",  None),   # divider
    "+1V0":   ("+5V0",   "buck", 0.88),
    # Charge-pump inverter. Reinstated after B-03 was reopened: the RF switches
    # need VEE = -3.3 V. A few milliamps, so a small pump is plenty.
    "-3V3":   ("+3V3_D", "pump", 0.80),
    "+2V8_RF": ("+3V3_D", "ldo",  None),  # LP5907MFX-2.8 (Rev08 front end; 3.0 V until the audit, P8)
}

VOLTS = {"+12V": 12.0, "+5V0": 5.0, "+3V6": 3.6, "+3V3_D": 3.3, "+3V3_A": 3.3,
         "+2V5": 2.5, "+1V8_A": 1.85, "+1V8_D": 1.85, "+1V2": 1.2, "+1V0": 1.017,
         "-3V3": -3.3, "+2V8_RF": 2.8}

MARGIN = 1.30          # design margin on every rail


def main():
    rails = {}
    for rail, name, v, ma, conf, src in LOADS:
        rails.setdefault(rail, []).append((name, v, ma, conf, src))

    print("PER-RAIL LOADS")
    print()
    direct = {}
    for rail in sorted(rails, key=lambda r: -VOLTS[r]):
        print(f"  {rail}  ({VOLTS[rail]:.1f} V)")
        tot = 0
        for name, v, ma, conf, src in rails[rail]:
            print(f"      [{conf}] {name:52s} {ma:5d} mA")
            tot += ma
        direct[rail] = tot
        print(f"          {'subtotal':52s} {tot:5d} mA")
        print()

    # Propagate loads up the tree, innermost first.
    order = ["-3V3", "+2V8_RF", "+1V2", "+1V8_D", "+1V8_A", "+2V5", "+1V0", "+3V3_A",
             "+3V3_D", "+5V0", "+12V"]
    load = {r: direct.get(r, 0) for r in VOLTS}
    diss = {}

    for rail in order:
        if rail not in TREE:
            continue
        src, kind, eff = TREE[rail]
        i_out = load[rail]
        v_out, v_in = VOLTS[rail], VOLTS[src]
        if kind == "ldo":
            i_in = i_out                       # LDO passes its output current
            diss[rail] = (v_in - v_out) * i_out / 1000.0
        elif kind == "pump":
            p_out = abs(v_out) * i_out / 1000.0
            p_in = p_out / eff
            i_in = p_in / v_in * 1000.0
            diss[rail] = p_in - p_out
        else:
            p_out = v_out * i_out / 1000.0
            p_in = p_out / eff
            i_in = p_in / v_in * 1000.0
            diss[rail] = p_in - p_out
        load[src] = load.get(src, 0) + i_in

    print("REGULATOR CHAIN")
    print()
    print(f"  {'rail':8s} {'Vout':>6s} {'Iout':>8s} {'type':>6s} {'from':>8s} "
          f"{'diss':>8s}   sizing")
    for rail in order:
        if rail not in TREE:
            continue
        src, kind, eff = TREE[rail]
        i = load[rail]
        d = diss[rail]
        need = i * MARGIN / 1000.0
        warn = ""
        if kind == "ldo" and d > 0.8:
            warn = "  <-- hot for an LDO: its junction is checked in the CFD"
        elif kind == "ldo" and d > 0.4:
            warn = "  <-- needs a thermal pad"
        print(f"  {rail:8s} {VOLTS[rail]:5.2f}V {i:7.0f}mA {kind:>6s} {src:>8s} "
              f"{d:7.2f}W   >= {need:.2f} A{warn}")

    print()
    i12 = load["+12V"]
    p12 = 12.0 * i12 / 1000.0
    print(f"INPUT: {i12:.0f} mA at 12 V  =  {p12:.1f} W")
    print(f"  with {int((MARGIN-1)*100)} % margin: {i12*MARGIN/1000:.2f} A, "
          f"{p12*MARGIN:.1f} W")
    print(f"  jack and input protection rated for >= {round(i12*MARGIN/1000*2)/2:.1f} A")
    i12_a = i12 / 1000.0
    print(f"SINGLE POWER ENTRY (J1001 5 A / L1004 6 A -> F1001 + KV260 U1010 -> J1004):")
    print(f"  adapter worst {i12_a:.2f} A + KV260 (0.92 A idle / 3.00 A rated / 2.98 A nom ILIM / 3.19 A +7 %)")
    print(f"  J1001 / L1004 total: 1.90 A typ (power_audit.py), {i12_a + 3.00:.2f} A at KV260 rating, "
          f"{i12_a + 18.0 / 6.04:.2f} A at nominal ILIM, {i12_a + 3.19:.2f} A worst case")

    print()
    n_e = sum(1 for *_, c, _ in LOADS if c == "E")
    n_v = sum(1 for *_, c, _ in LOADS if c == "V")
    print(f"CONFIDENCE: {n_v} verified, {n_e} estimated, of {len(LOADS)} loads.")
    print("  This budget sizes the regulators and the input. It is NOT a")
    print("  thermal sign-off. Before ordering, replace every [E] with the")
    print("  datasheet figure named beside it.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
