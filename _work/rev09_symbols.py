#!/usr/bin/env python3
"""
Rev09 (G3, automotive connectors) symbols for the project library, appended to symbols/kv260-ias2rf.kicad_sym
or replaced in place:

  DP83TG720S-Q1  TI 1000BASE-T1 PHY with SGMII, VQFN-36 6x6 mm (RHA0036A) with exposed pad (pin 37 here).
                 Pin table from the TI datasheet SNLS604G (June 2026), section 4, Table 4-1; pin states from
                 Table 4-3 (SGMII). The strap pins (LED_0, LED_1, RX_D[3:0], RX_CTRL) are latched at reset and
                 outputs after, so bidirectional.

Usage:  py _work/rev09_symbols.py
"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "symbols", "kv260-ias2rf.kicad_sym")
T = "\t"


def pin(kind, x, y, ang, name, num, hide=False):
    h = " (hide yes)" if hide else ""
    return (f'{T*3}(pin {kind} line\n{T*4}(at {x:.2f} {y:.2f} {ang})\n{T*4}(length 2.54){h}\n'
            f'{T*4}(name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'{T*4}(number "{num}" (effects (font (size 1.27 1.27))))\n{T*3})')


def prop(name, val, x=0, y=0, hide=True):
    return (f'{T*2}(property "{name}" "{val}"\n{T*3}(at {x} {y} 0)\n'
            f'{T*3}(effects (font (size 1.27 1.27)) (hide {"yes" if hide else "no"}))\n{T*2})')


def symbol(name, ref, desc, source, fp, w, h, pins):
    out = [f'{T}(symbol "{name}"', f'{T*2}(pin_names (offset 0.508))', f'{T*2}(exclude_from_sim no)',
           f'{T*2}(in_bom yes)', f'{T*2}(on_board yes)',
           prop("Reference", ref, 0, h + 1.27, False), prop("Value", name, 0, -h - 1.27, False),
           prop("Footprint", fp), prop("Datasheet", ""), prop("Description", desc),
           prop("ki_keywords", "kv260-ias2rf"), prop("SymbolSource", source),
           f'{T*2}(symbol "{name}_0_1"\n{T*3}(rectangle\n{T*4}(start {-w:.2f} {h:.2f})\n{T*4}(end {w:.2f} {-h:.2f})\n'
           f'{T*4}(stroke (width 0.254) (type default))\n{T*4}(fill (type background))\n{T*3})\n{T*2})',
           f'{T*2}(symbol "{name}_1_1"'] + pins + [f'{T*2})', f'{T})']
    return "\n".join(out)


# left = MAC side (SGMII, management, control, unused RGMII inputs), right = line side, clock, straps;
# top = supplies, bottom = ground
W, H = 17.78, 33.02
L = [("input", "TX_D1/TX_P", 32), ("input", "TX_D0/TX_M", 33), ("bidirectional", "RX_D2/RX_P", 24),
     ("bidirectional", "RX_D3/RX_M", 23), None,
     ("input", "MDC", 1), ("bidirectional", "MDIO", 36), ("input", "~{RESET}", 3), ("open_collector", "~{INT}", 2),
     None, ("input", "TX_CLK", 28), ("input", "TX_CTRL", 29), ("input", "TX_D3", 30), ("input", "TX_D2", 31),
     None, ("bidirectional", "RX_D1", 25), ("bidirectional", "RX_D0", 26), ("output", "RX_CLK", 27),
     ("bidirectional", "RX_CTRL", 15)]
R = [("bidirectional", "TRD_P", 12), ("bidirectional", "TRD_M", 13), None,
     ("input", "WAKE", 8), ("open_collector", "INH", 10), None,
     ("input", "XI", 5), ("output", "XO", 4), ("bidirectional", "CLKOUT/GPIO_2", 16), None,
     ("bidirectional", "LED_0/GPIO_0", 35), ("bidirectional", "LED_1/GPIO_1", 6), ("input", "STRP_1", 14), None,
     ("no_connect", "DNC", 17), ("no_connect", "DNC", 18), ("no_connect", "DNC", 19), ("no_connect", "DNC", 20)]
TOP = [("VDDA3P3", 11), ("VSLEEP", 7), ("VDDIO", 22), ("VDDIO", 34), ("VDD1P0", 9), ("VDD1P0", 21)]
pins = []
y = H - 3.81
for p in L:
    if p: pins.append(pin(p[0], -W - 2.54, y, 0, p[1], p[2]))
    y -= 2.54
y = H - 3.81
for p in R:
    if p: pins.append(pin(p[0], W + 2.54, y, 180, p[1], p[2]))
    y -= 2.54
x = -6.35
for name, num in TOP:
    pins.append(pin("power_in", x, H + 2.54, 270, name, num)); x += 2.54
pins.append(pin("power_in", 0, -H - 2.54, 90, "GND", 37))
phy = symbol("DP83TG720S-Q1", "U", "1000BASE-T1 automotive Ethernet PHY with SGMII, AEC-Q100 grade 1 (-40 to 125 C), VQFN-36 6x6 mm",
             "Pin table from the TI DP83TG720S-Q1 datasheet SNLS604G (June 2026), section 4, Table 4-1 and Table 4-3 "
             "(SGMII pin states); pin 37 is the exposed pad (ground). Package RHA0036A, land pattern page 176.",
             "Package_DFN_QFN:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm_ThermalVias", W, H, pins)

# TPS628501-Q1: the PHY's own 1.0 V buck (VDD1P0). Pin table from SLUSDM0N (rev N, January 2026), Table 5-1,
# SOT583 DRL package
bp = [pin("power_in", -10.16, 3.81, 0, "VIN", 1), pin("input", -10.16, 1.27, 0, "EN", 2),
      pin("input", -10.16, -1.27, 0, "MODE/SYNC", 3), pin("passive", -10.16, -3.81, 0, "COMP/FSET", 4),
      pin("power_out", 10.16, 3.81, 180, "SW", 7), pin("input", 10.16, -1.27, 180, "FB", 5),
      pin("open_collector", 10.16, -3.81, 180, "PG", 6), pin("power_in", 0, -8.89, 90, "GND", 8)]
buck = symbol("TPS628501-Q1", "U", "2.7 to 6 V, 1 A synchronous step-down converter, adjustable (0.6 V feedback), "
              "AEC-Q100 grade 1, SOT583 (DRL); TPS628501QDRLRQ1",
              "Pin table from the TI TPS62850x-Q1 datasheet SLUSDM0N (January 2026), Table 5-1, DRL package.",
              "Package_TO_SOT_SMD:SOT-583-8", 7.62, 6.35, bp)

# MX150 2-way right-angle header (J1001, the 12 V input): its pins where Barrel_Jack has them, so the instance
# changes symbol in place and keeps its wiring
mx = symbol("MX150_1x02_RA", "J", "Molex MX150 right-angle unshrouded header, 2 ways, 3.5 mm pitch (75900-0421); "
            "mates with an MX150 receptacle on a harness from the enclosure's sealed bulkhead",
            "Molex SD-75900-002 rev G.", "kv260-ias2rf:Molex_MX150_75900-0421_1x02_P3.50mm_Horizontal", 5.08, 5.08,
            [pin("passive", 7.62, 2.54, 180, "1", 1), pin("passive", 7.62, -2.54, 180, "2", 2)])

t = open(LIB, encoding="utf-8").read()
for name, block in (("DP83TG720S-Q1", phy), ("TPS628501-Q1", buck), ("MX150_1x02_RA", mx)):
    i = t.find(f'\n\t(symbol "{name}"\n')
    if i >= 0:
        j = t.find('\n\t(symbol "', i + 5); j = j if j > 0 else t.rfind("\n)")
        t = t[:i] + "\n" + block + t[j:]
    else:
        k = t.rfind("\n)"); t = t[:k] + "\n" + block + t[k:]
open(LIB, "w", encoding="utf-8", newline="\n").write(t)
print("symbols written")
