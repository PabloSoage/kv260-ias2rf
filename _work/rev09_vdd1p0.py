#!/usr/bin/env python3
"""
Rev09 G3: the PHY's 1.0 V core (VDD1P0) gets its own buck next to the PHY instead of a 56 mm feed from +1V0.

Why: VDD1P0 must stay within 0.95 to 1.1 V at up to 260 mA (SNLS604G sections 5.3 and 5.5). From +1V0 (U1004
TPS562201, VFB 749 to 787 mV) the worst case is 0.987 V at the buck, less up to 28 mV of plane drop (F1), less
about 0.2 ohm of feed and bead at 85 C (52 mV): 0.907 to 0.935 V, below the window. TI's own note asks for a
regulator for VDD1P0. An LDO is too hot in the sealed case (0.6 W from +3V3_D, or the TPS7A8300 on +1V8_D up to
about 1.3 W), so a small buck from +3V3_D.

  U1202  TPS628501-Q1 (SLUSDM0N, January 2026): 1 A, AEC-Q100 grade 1, SOT583. VIN, EN and MODE on +3V3_D
         (always on, forced PWM: +-1 % feedback accuracy, fixed frequency for EMI); PG open (allowed, section 8.3).
  COMP/FSET to ground: compensation setting 1, fixed 2.25 MHz, no spread spectrum (Table 8-1); the on-time at
         3.3 V to 1.03 V is 140 ns, above the 50 ns minimum.
  R1206/R1207  21.5 k / 30.1 k 1 %: VOUT = 0.6 V x (1 + 21.5 / 30.1) = 1.029 V nominal; with VFB +-1 % and the
         resistors at their limits 1.010 to 1.048 V, inside 0.95 to 1.1 V with 60 mV and 52 mV to spare.
  No feed-forward capacitor: optional (section 8.1), the PHY's load is steady; the strip at the tab's root has
         no room for it.
  L1202  0.47 uH, Murata DFE201612PD-R47M=P2 (Table 9-1, 2.0 x 1.6 mm; AEC-Q200, 3.2 A, 32 mohm max).
  C1229/C1230  CIN 2 x 10 uF 6.3 V 0603 (Table 7-1, GCM188D70J106M); C1231/C1232 COUT 2 x 10 uF (10 uF minimum
         for setting 1 at 1 V and above, Table 8-1), plus the PHY's own pin decoupling.
The PHY has no supply sequencing constraint (SNLS604G, Figure 5-1 note 2), so the buck starts with +3V3_D.

FB1202 (the bead from +1V0) goes. Text edit of the current sheets/CONTROL.kicad_sch (after rev09_t1.py), with
the same helpers; refuses to run twice.

Usage:  python _work/rev09_vdd1p0.py
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_work"))
import add_ethernet as AE                                          # noqa: E402
from rev06_eth import highest, sym_block                           # noqa: E402
from rev09_t1 import pin_points, drop_at                           # noqa: E402

R0402, C0402, C0603 = AE.R0402, AE.C0402, "Capacitor_SMD:C_0603_1608Metric"
TWO = {
    "L1202": ("Device:L", "0.47u DFE201612PD-R47M=P2", "Inductor_SMD:L_Murata_DFE201610P", "ETH_BK_SW", "ETH_1V0",
              "VDD1P0 buck inductor, 0.47 uH (SLUSDM0N Table 9-1), Murata DFE201612PD-R47M=P2, AEC-Q200, 3.2 A"),
    "C1229": ("Device:C", "10u 6.3V X7T", C0603, "+3V3_D", "GND", "VDD1P0 buck input (GCM188D70J106M, Table 7-1)"),
    "C1230": ("Device:C", "10u 6.3V X7T", C0603, "+3V3_D", "GND", "VDD1P0 buck input (GCM188D70J106M, Table 7-1)"),
    "C1231": ("Device:C", "10u 6.3V X7T", C0603, "ETH_1V0", "GND", "VDD1P0 buck output (10 uF minimum, Table 8-1)"),
    "C1232": ("Device:C", "10u 6.3V X7T", C0603, "ETH_1V0", "GND", "VDD1P0 buck output (10 uF minimum, Table 8-1)"),
    "R1206": ("Device:R", "21.5k 1%", R0402, "ETH_1V0", "ETH_BK_FB", "VDD1P0 buck divider: 1.029 V nominal"),
    "R1207": ("Device:R", "30.1k 1%", R0402, "ETH_BK_FB", "GND", "VDD1P0 buck divider: 1.029 V nominal"),
}
BUCK = {"1": "+3V3_D", "2": "+3V3_D", "3": "+3V3_D", "4": "GND", "5": "ETH_BK_FB", "6": "NC",
        "7": "ETH_BK_SW", "8": "GND"}


def main():
    s = AE.Sheet()
    if "TPS628501-Q1" in s.t: sys.exit("already applied")
    AE.PWR[0] = highest("#PWR")
    st, en = sym_block(s.t, "FB1202")
    fx, fy = map(float, re.search(r"\n\t\t\(at ([-\d.]+) ([-\d.]+) ", s.t[st:en]).groups())
    dropped = drop_at(s, pin_points(s, "FB1202"))
    st, en = sym_block(s.t, "FB1202")
    s.t = s.t[:st] + s.t[en + len("\n\t)"):]
    X0, Y0 = 640.08, 487.68
    p = s.inst("kv260-ias2rf:TPS628501-Q1", "U1202", "TPS628501-Q1", "Package_TO_SOT_SMD:SOT-583-8",
               X0 + 30.48, Y0 + 25.4)
    for num, net in BUCK.items(): s.connect(p[num], net)
    # FB1202's slot and the free end of the second row of rev09_t1's grid
    slots = [(fx, fy)] + [(X0 - 66.04 + c * 10.16, Y0 + 50.8 + 25.4) for c in range(12, 20)]
    for (px, py), (ref, (lib, val, fp, n1, n2, desc)) in zip(slots, TWO.items()):
        q = s.inst(lib, ref, val, fp, px, py, desc)
        s.connect(q["1"], n1); s.connect(q["2"], n2)
    s.save()
    t = open(AE.SHEET, encoding="utf-8").read()
    desc = {r: v[5] for r, v in TWO.items()}
    desc["U1202"] = ("PHY VDD1P0 buck, 3.3 V to 1.029 V, 260 mA load; forced PWM 2.25 MHz; replaces the +1V0 feed "
                     "(worst case below 0.95 V)")
    for ref, d in desc.items():
        st, en = sym_block(t, ref)
        b = re.sub(r'(\(property "Description" ")[^"]*(")', lambda m: m.group(1) + d + m.group(2), t[st:en], count=1)
        t = t[:st] + b + t[en:]
    open(AE.SHEET, "w", encoding="utf-8", newline="\n").write(t)
    print(f"FB1202 out ({dropped} attached items); U1202 and {len(TWO)} passives in; #PWR up to {AE.PWR[0]}")


if __name__ == "__main__":
    main()
