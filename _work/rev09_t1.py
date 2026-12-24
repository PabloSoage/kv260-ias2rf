#!/usr/bin/env python3
"""
Rev09 G3: the Ethernet port becomes automotive 1000BASE-T1 (owner's decision, 4 Dec 2026; the private
docs/rev09/g3_connectors.md). The RTL8211FSI and its RJ45 with magnetics are replaced by a TI DP83TG720S-Q1
and a single-pair H-MTD jack. The SGMII side to the FPGA (balls R2/R1, R3/T2, the AC capacitors C1218 to
C1221, the bias R1215/R1216/R1212/R1217/C1222) and the management lines (P1, M15, K13) are not touched, so
the gateware's SGMII core stays.

All from the datasheet SNLS604G (June 2026):
  U1201 DP83TG720S-Q1  SGMII by straps MAC[2:0] = 000, the default (RX_D2, RX_D1, RX_D0 left on their
                       internal pull-downs; RX_D2 is RX_P, which sits behind C1218 so it reads its pull-down);
                       autonomous (LED_1 open), slave (LED_0 open; R1202 2.49 k to VDDIO, DNP, makes it the
                       master), PHY address 0 (STRP_1 and RX_CTRL open). Table 6-16 to 6-20.
  VDDIO                3.3 V from +3V3_D through FB1203 (BLM18HE102SN1, Table 8-2), the plane under the PHY:
                       MDIO is pulled up to it (R1213 2.2 k, the pin table's value) and read by a 3.3 V bank
                       (M15); RESET (R1214 10 k) is driven by a 3.3 V bank (K13); MDC comes from a 2.5 V bank
                       (P1, LVCMOS25), whose high level (2.4 V at this load) clears the 2.0 V VIH (section 5.5).
                       Straps then use 2.49 k for mode 2 (Table 6-17).
  VDD1P0               1.0 V, 200 mA typical and 260 mA maximum in SGMII (section 5.5), from +1V0 (the FPGA
                       core buck, TPS562201 2 A, 0.74 A at its worst today) through FB1202. Window 0.95 to 1.1 V;
                       +1V0 is set at 1.017 V and the feed is 55 mm (0.8 mm, mostly L6), so FB1202 is a low-DCR
                       bead (BLM21PG221SH1 class, 0.04 ohm) instead of TI's BLM18KG601SH1: about 30 mV at 260 mA
                       for feed and bead [E, to confirm with the F1 DC run]. Superseded by rev09_vdd1p0.py:
                       the worst case was below 0.95 V, so the PHY has its own buck and FB1202 goes.
  VDDA3P3, VSLEEP      3.3 V from +3V3_D through FB1201 (BLM18KG601SH1); sleep is not used, so VSLEEP is
                       tied to VDDA3P3 and WAKE to VSLEEP (pin table); INH has its 10 k pull-down (R1201).
  Decoupling           per pin as Table 8-2 / Figure 8-3: 10 nF + 100 nF on each pin, 2.2 uF on pins 22, 9,
                       21 and 11.
  Unused               TX_CLK, TX_CTRL, TX_D3, TX_D2 (Hi-Z inputs in SGMII, no pull) to ground; INT, CLKOUT,
                       RX_CLK and the DNC pins open.
  Crystal              Y1201 25 MHz and C1201/C1202 stay (the PHY asks for +-100 ppm, ESR 100 ohm or less).
  MDI network          Figure 8-1 and Table 8-1, and the simplified schematic of SNLS777B: TRD_P/M -> L1201
                       common-mode choke (Murata DLW32MH101XT2) -> C1226/C1227 100 nF DC blocking -> J1201;
                       R1203/R1204 1 k 1 % (1206, larger than 0805 for ESD) from each line to the common-mode
                       node, C1228 4.7 nF and R1205 100 k (ESD shunt) from it to ground.
  J1201                Rosenberger H-MTD right-angle single plug, waterproof (E6S24A-40MT5), two signal
                       contacts and the shield; the shield keeps R1218 1 M / C1223 1 nF 2 kV to ground.

Footprints still to draw from the makers' drawings: L1201 and J1201 (see their Description).
Text edit of sheets/CONTROL.kicad_sch with add_ethernet.py's helpers. Refuses to run twice.

Usage:  py _work/rev09_t1.py
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_work"))
import add_ethernet as AE                                          # noqa: E402
from rev06_eth import highest, sym_block                           # noqa: E402

GONE = (["U1201", "J1201", "L1201", "FB1201", "R1213", "R1214"] + [f"R{n}" for n in range(1201, 1211)]
        + [f"C{n}" for n in range(1203, 1216)] + ["C1217"])
R0402, C0402, C0603, C0805, R1206 = (AE.R0402, AE.C0402, "Capacitor_SMD:C_0603_1608Metric", AE.C0805,
                                     "Resistor_SMD:R_1206_3216Metric")
FB0603 = "Inductor_SMD:L_0603_1608Metric"
PHY = {1: "ETH_MDC", 36: "ETH_MDIO", 3: "ETH_RSTN", 2: "NC",
       32: "ETH_SGTX_PHY_P", 33: "ETH_SGTX_PHY_N", 24: "ETH_SGRX_PHY_P", 23: "ETH_SGRX_PHY_N",
       28: "GND", 29: "GND", 30: "GND", 31: "GND", 25: "NC", 26: "NC", 27: "NC", 15: "NC",
       12: "ETH_TRD_P", 13: "ETH_TRD_N", 8: "ETH_AVDD33", 10: "ETH_INH", 5: "ETH_XI", 4: "ETH_XO", 16: "NC",
       35: "ETH_LED0", 6: "NC", 14: "NC", 17: "NC", 18: "NC", 19: "NC", 20: "NC",
       11: "ETH_AVDD33", 7: "ETH_AVDD33", 22: "ETH_VDDIO", 34: "ETH_VDDIO", 9: "ETH_1V0", 21: "ETH_1V0", 37: "GND"}
# Murata JEFL243C_9125E-01 section 5: windings 1-2 and 4-3, dots on 1 and 4; both lines enter on a dot.
# TRD_M takes winding 1-2 and TRD_P winding 4-3, the order of the pins at the board (no crossing); the PHY
# corrects the line polarity itself (SNLS604G 6.4.7.2), so the pair's sense does not matter
CMC = {"1": "ETH_TRD_N", "2": "ETH_CMC_N", "4": "ETH_TRD_P", "3": "ETH_CMC_P"}
JACK = {"1": "ETH_MDI_P", "2": "ETH_MDI_N", "SH": "ETH_SHIELD"}
TWO = {
    "FB1201": ("Device:FerriteBead", "BLM18KG601SH1", FB0603, "+3V3_D", "ETH_AVDD33", "PHY VDDA3P3 and VSLEEP (Table 8-2)"),
    "FB1202": ("Device:FerriteBead", "BLM21PG221SH1", "Inductor_SMD:L_0805_2012Metric", "+1V0", "ETH_1V0", "PHY VDD1P0, 260 mA max: a low-DCR bead (0.04 ohm class) for the 55 mm feed [E]"),
    "FB1203": ("Device:FerriteBead", "BLM18HE102SN1", FB0603, "+3V3_D", "ETH_VDDIO", "PHY VDDIO 3.3 V (Table 8-2)"),
    "C1203": ("Device:C", "10n", C0402, "ETH_VDDIO", "GND", "VDDIO pin 34"),
    "C1204": ("Device:C", "100n", C0402, "ETH_VDDIO", "GND", "VDDIO pin 34"),
    "C1205": ("Device:C", "10n", C0402, "ETH_VDDIO", "GND", "VDDIO pin 22"),
    "C1206": ("Device:C", "100n", C0402, "ETH_VDDIO", "GND", "VDDIO pin 22"),
    "C1207": ("Device:C", "2.2u", C0603, "ETH_VDDIO", "GND", "VDDIO pin 22"),
    "C1208": ("Device:C", "10n", C0402, "ETH_1V0", "GND", "VDD1P0 pin 9"),
    "C1209": ("Device:C", "100n", C0402, "ETH_1V0", "GND", "VDD1P0 pin 9"),
    "C1210": ("Device:C", "2.2u", C0603, "ETH_1V0", "GND", "VDD1P0 pin 9"),
    "C1211": ("Device:C", "10n", C0402, "ETH_1V0", "GND", "VDD1P0 pin 21"),
    "C1212": ("Device:C", "100n", C0402, "ETH_1V0", "GND", "VDD1P0 pin 21"),
    "C1213": ("Device:C", "2.2u", C0603, "ETH_1V0", "GND", "VDD1P0 pin 21"),
    "C1214": ("Device:C", "10n", C0402, "ETH_AVDD33", "GND", "VDDA3P3 pin 11"),
    "C1215": ("Device:C", "100n", C0402, "ETH_AVDD33", "GND", "VDDA3P3 pin 11"),
    "C1217": ("Device:C", "2.2u", C0603, "ETH_AVDD33", "GND", "VDDA3P3 pin 11"),
    "C1224": ("Device:C", "100n", C0402, "ETH_AVDD33", "GND", "VSLEEP pin 7 (tied to VDDA3P3, sleep not used)"),
    "R1201": ("Device:R", "10k", R0402, "ETH_INH", "GND", "INH pull-down (pin table: 10 k)"),
    "R1202": ("Device:R", "2.49k 1%", R0402, "ETH_LED0", "ETH_VDDIO", "DNP: strap MS = 1, master (Table 6-17); open = slave"),
    "R1213": ("Device:R", "2.2k", R0402, "ETH_MDIO", "ETH_VDDIO", "MDIO pull-up to VDDIO (pin table: 2.2 k)"),
    "R1214": ("Device:R", "10k", R0402, "ETH_RSTN", "ETH_VDDIO", "power-on reset to VDDIO; the FPGA (K13) can hold the PHY in reset"),
    "C1226": ("Device:C", "100n 1%", C0402, "ETH_CMC_P", "ETH_MDI_P", "MDI DC blocking (Table 8-1)"),
    "C1227": ("Device:C", "100n 1%", C0402, "ETH_CMC_N", "ETH_MDI_N", "MDI DC blocking (Table 8-1)"),
    "R1203": ("Device:R", "1k 1%", R1206, "ETH_MDI_P", "ETH_MDI_CM", "MDI common-mode termination (Table 8-1)"),
    "R1204": ("Device:R", "1k 1%", R1206, "ETH_MDI_N", "ETH_MDI_CM", "MDI common-mode termination (Table 8-1)"),
    "C1228": ("Device:C", "4.7n", C0603, "ETH_MDI_CM", "GND", "MDI coupling capacitor (Table 8-1)"),
    "R1205": ("Device:R", "100k", R0402, "ETH_MDI_CM", "GND", "MDI ESD shunt (Table 8-1)"),
}
AE.DNP = {"R1202"}
AE.POWER.update({"+1V0": ("power:+1V0", "+1V0")})


def pin_points(s, ref):
    """Sheet coordinates of every pin end of an instance (all are at rotation 0, no mirror)."""
    st, en = sym_block(s.t, ref)
    b = s.t[st:en]
    lib_id = re.search(r'\(lib_id "([^"]+)"\)', b).group(1)
    x, y, rot = map(float, re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)", b).groups())
    assert rot == 0 and "(mirror" not in b, ref
    pins = s.need(lib_id)
    return [(round(x + px, 2), round(y - py, 2)) for px, py, _ in pins.values()]


def drop_at(s, pts):
    """Remove labels, no-connects, wires and power/flag symbols that sit on these points."""
    n = 0
    key = {(f"{x:.2f}", f"{y:.2f}") for x, y in pts}
    def hit(xs, ys): return (f"{float(xs):.2f}", f"{float(ys):.2f}") in key
    for pat in (r'\n\t\(label "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+) [-\d.]+\).*?\n\t\)(?=\n)',
                r'\n\t\(no_connect\s*\(at ([-\d.]+) ([-\d.]+)\).*?\n\t\)(?=\n)'):
        for m in reversed(list(re.finditer(pat, s.t, re.S))):
            if hit(m[1], m[2]):
                s.t = s.t[:m.start()] + s.t[m.end():]; n += 1
    for m in reversed(list(re.finditer(r'\n\t\(wire\s*\(pts\s*\(xy ([-\d.]+) ([-\d.]+)\)\s*\(xy ([-\d.]+) ([-\d.]+)\)\).*?\n\t\)(?=\n)', s.t, re.S))):
        if hit(m[1], m[2]) or hit(m[3], m[4]):
            s.t = s.t[:m.start()] + s.t[m.end():]; n += 1
    for m in reversed(list(re.finditer(r'\n\t\(symbol\n\t\t\(lib_id "power:[^"]+"\)\n\t\t\(at ([-\d.]+) ([-\d.]+) [-\d.]+\).*?\n\t\)(?=\n)', s.t, re.S))):
        if hit(m[1], m[2]) and re.search(r'"Reference" "#PWR', m.group(0)):
            s.t = s.t[:m.start()] + s.t[m.end():]; n += 1
    return n


def main():
    s = AE.Sheet()
    if "DP83TG720S-Q1" in s.t: sys.exit("already applied")
    AE.PWR[0] = highest("#PWR")
    X0, Y0 = 640.08, 487.68
    pts, dropped = [], 0
    for ref in GONE:
        pts += pin_points(s, ref)
    dropped = drop_at(s, pts)
    for ref in GONE:
        st, en = sym_block(s.t, ref)
        s.t = s.t[:st] + s.t[en + len("\n\t)"):]
    # the RJ45 shield's stub wire and its label (the wire is written at column 0, so drop_at misses it)
    m = re.search(r'\n\(wire\n\t\t\(pts\n\t\t\t\(xy 718\.82 497\.84\) \(xy 711\.20 497\.84\)\n.*?\n\t\)', s.t, re.S)
    s.t = s.t[:m.start()] + s.t[m.end():]
    m = re.search(r'\n\t\(label "ETH_SHIELD"\n\t\t\(at 711\.20 497\.84 180\).*?\n\t\)(?=\n)', s.t, re.S)
    s.t = s.t[:m.start()] + s.t[m.end():]
    # the old part's lib symbols are no longer used
    for name in ("kv260-ias2rf:RTL8211FSI-CG", "kv260-ias2rf:HR911130C", "Device:L"):
        if s.t.count(f'(lib_id "{name}")') == 0:
            i = s.t.find(f'\n\t\t(symbol "{name}"'); j = s.t.find("\n\t\t)\n", i)
            if i > 0: s.t = s.t[:i] + s.t[j + len("\n\t\t)"):]
    p = s.inst("kv260-ias2rf:DP83TG720S-Q1", "U1201", "DP83TG720S-Q1",
               "Package_DFN_QFN:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm_ThermalVias", X0, Y0)
    for num, net in PHY.items(): s.connect(p[str(num)], net)
    p = s.inst("Filter:Choke_CommonMode_FerriteCore_1243", "L1201", "DLW32MH101XT2L",
               "kv260-ias2rf:L_CMC_Murata_DLW32MH_3225", X0 + 45.72, Y0 - 25.4)
    for num, net in CMC.items(): s.connect(p[num], net)
    p = s.inst("Connector_Generic_Shielded:Conn_01x02_Shielded", "J1201", "H-MTD E6S24A-40MT5-Z",
               "kv260-ias2rf:HMTD_Rosenberger_E6S24A_RA", X0 + 91.44, Y0 - 25.4)
    for num, net in JACK.items(): s.connect(p[num], net)
    fx, fy = X0 + 60.96, Y0 - 50.8
    p = s.inst("power:PWR_FLAG", "#FLG1203", "PWR_FLAG", "", fx, fy, in_bom=False)
    s.connect(p["1"], "ETH_VDDIO")
    # the two-pin parts take the slots of the old grid that are now empty (C1201, C1202, R1211 and C1216 stay)
    x, y = X0 - 66.04, Y0 + 50.8
    kept = {(1, 0), (2, 0), (7, 1), (11, 1)}
    slots = [(c, r) for r in range(2) for c in range(20) if (c, r) not in kept]
    for k, (ref, (lib, val, fp, n1, n2, desc)) in enumerate(TWO.items()):
        c, r = slots[k]
        px, py = x + c * 10.16, y + r * 25.4
        p = s.inst(lib, ref, val, fp, px, py, desc)
        s.connect(p["1"], n1); s.connect(p["2"], n2)
    # descriptions the generic instance writer leaves empty
    desc = {"U1201": "1000BASE-T1 PHY, SGMII to the FPGA (Rev09 G3)",
            "L1201": "MDI common-mode choke (Table 8-1); Murata DLW32MH101XT2L, AEC-Q200, 100 mA, 2.6 ohm; windings 1-2 and 4-3",
            "J1201": "H-MTD single-pair jack, waterproof, right angle. Footprint from Rosenberger drawing MB 780, to draw"}
    desc.update({r: v[5] for r, v in TWO.items()})
    s.save()
    t = open(AE.SHEET, encoding="utf-8").read()
    for ref, d in desc.items():
        st, en = sym_block(t, ref)
        b = re.sub(r'(\(property "Description" ")[^"]*(")', lambda m: m.group(1) + d + m.group(2), t[st:en], count=1)
        t = t[:st] + b + t[en:]
    t = t.replace("RTL8211FSI SGMII PHY", "DP83TG720S-Q1 1000BASE-T1 PHY")
    open(AE.SHEET, "w", encoding="utf-8", newline="\n").write(t)
    print(f"removed {len(GONE)} parts and {dropped} attached items; added U1201, L1201, J1201 and {len(TWO)} "
          f"passives; #PWR up to {AE.PWR[0]}")


if __name__ == "__main__":
    main()
