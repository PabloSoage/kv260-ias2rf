#!/usr/bin/env python3
"""
Rev08 power audit (18 November 2026): can anything on the board be damaged, or run outside its rating, by its own
supplies, by the vehicle's supply, or by the boards it is wired to? This version checks the board with the audit's
fixes (docs/AUDIT_Rev08.md): U1002 TPS563201 (3 A), U1006 at 1.85 V, +1V0 at 1.017 V, +2V8_RF (LP5907-2.8), F1001
(now a 3 A time-lag 1206 fuse, Rev09 G6), U1506 TCAN3403-Q1, and the Pmod and FPGA_IRQ gated in the gateware.

    python _work/power/power_audit.py          # about 20 s; writes docs/sim/power_*.png and docs/sim/power_audit.json

Eight checks, all from datasheet figures (marked [V]) or stated engineering estimates ([E]):

  1  budget      every rail's load, typical and worst case, against its regulator's rating; regulator dissipation.
                 The loads are _work/power_budget.py's, which now carries Vivado's report_power for the FPGA.
  2  windows     each rail's set point with its regulator's reference tolerance, the divider's 1 % resistors, ripple,
                 load step and copper drop, against the recommended range and the absolute maximum of every part on it
  3  headroom    each LDO's worst-case input minus its worst-case output, against its maximum dropout
  4  input       input current against the battery voltage (9-16 V), and the input fuse's continuous rating against temperature
  5  start-up    a behavioural transient of every rail from the moment 12 V is applied: soft-starts, UVLOs, LDOs
                 tracking their inputs; checked against the 7-series power-up rule and the converters' input limits
  6  transients  ISO 7637-2 pulses 1, 2a, 3a, 3b, ISO 16750-2 load dump (suppressed and not), jump start and reverse
                 battery through the input stage as drawn (fuse, SMCJ33CA, LM74502-Q1 with back-to-back FETs, SMBJ18CA,
                 the +12V capacitors and the board as a constant-power load)
  7  faults      the board's outward supplies shorted: bias tee, GPS, fan; and what each limiter lets through
  8  backpower   the lines that cross to the KV260 or the USB host, when one side is powered and the other is not

Python only (numpy, matplotlib), no circuit simulator: the transients are explicit time-stepped node equations with
piecewise device models, small steps (1-10 ns) inside the fast pulses.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "_work"))
import power_budget as pb  # noqa: E402

OUT = os.path.join(ROOT, "docs", "sim")
sys.stdout.reconfigure(encoding="utf-8")
RESULT = {}


def hdr(t):
    print("\n" + t + "\n" + "-" * len(t))


# ------------------------------------------------------------------------------------------------ 1. budget
# Typical case: 25 C, typical process (Vivado), CAN recessive, bias tee off, fan on, GPS on.
TYPICAL_OVERRIDE = {
    "XC7A50T VCCINT + VCCBRAM": 420, "XC7A50T VCCAUX": 313, "XC7A50T VCCADC (XADC, filtered from VCCAUX by FB1101)": 21,
    "TCAN330 CAN transceiver, transmitting dominant into the car's 60 ohm": 5,
    "Bias tee on J961 at its current limit (JP1301 at 5 V, antenna shorted or a hungry LNA)": 0,
    # DP83TG720S-Q1, SNLS604G 5.5 typical in SGMII; VDD1P0 200 mA at 1.029 V through U1202 at 87 % (SLUSDM0N Fig. 9-7)
    "DP83TG720S-Q1 VDDA3P3 (through FB1201), SGMII, linked": 95,
    "DP83TG720S-Q1 VDDIO at 3.3 V (through FB1203), SGMII": 6.5,
    "DP83TG720S-Q1 VDD1P0 from U1202 (TPS628501-Q1): 260 mA at 1.048 V, at the buck's input": 72,
}
# rated output current of each rail's regulator [V, data sheets]
RATING = {"+5V0": ("LMR33630ADDA", 3.0), "+3V3_D": ("TPS563201", 3.0), "+2V5": ("TPS562201", 2.0),
          "+1V0": ("TPS562201", 2.0), "+1V8_A": ("TPS7A8300", 2.0), "+1V8_D": ("TPS7A8300", 2.0),
          "+3V3_A": ("TPS7A8300", 2.0), "+2V8_RF": ("LP5907MFX-2.8", 0.25), "-3V3": ("LM2663M", 0.2),
          "+1V2": ("divider", 0.001)}
# thermal resistance junction to board used by the board model (SIGNAL_INTEGRITY 9.6) [V/E as there]
THETA_JB = {"+1V8_D": 12.3, "+1V8_A": 12.3, "+3V3_A": 12.3, "+2V8_RF": 51.0}


def chain(override=None, extra=None, tree=None):
    """Re-run power_budget's propagation with some loads replaced; returns (direct, load, dissipation, i12)."""
    tree = dict(pb.TREE if tree is None else tree)
    direct = {}
    for rail, name, v, ma, conf, src in pb.LOADS:
        if override and name in override:
            ma = override[name]
        direct[rail] = direct.get(rail, 0) + ma
    for rail, ma in (extra or {}).items():
        direct[rail] = direct.get(rail, 0) + ma
    load = {r: direct.get(r, 0) for r in pb.VOLTS}
    diss = {}
    order = ["-3V3", "+2V8_RF", "+1V2", "+1V8_D", "+1V8_A", "+2V5", "+1V0", "+3V3_A", "+3V3_D", "+5V0", "+12V"]
    for rail in order:
        if rail not in tree:
            continue
        src, kind, eff = tree[rail]
        i_out = load[rail]
        v_out, v_in = pb.VOLTS[rail], pb.VOLTS[src]
        if kind == "ldo":
            i_in, diss[rail] = i_out, (v_in - v_out) * i_out / 1000
        else:
            p_out = abs(v_out) * i_out / 1000
            p_in = p_out / eff
            i_in, diss[rail] = p_in / v_in * 1000, p_in - p_out
        load[src] = load.get(src, 0) + i_in
    return direct, load, diss, load["+12V"]


def check_budget():
    hdr("1. BUDGET: every regulator against its rating (typical / worst case)")
    _, lt, dt, i12t = chain(TYPICAL_OVERRIDE)
    _, lw, dw, i12w = chain()
    rows = []
    print("  %-8s %-14s %7s | %8s %8s %6s | %7s %7s" % ("rail", "regulator", "rating", "typ mA", "worst mA", "use", "typ W", "worst W"))
    for rail in ("+5V0", "+3V3_D", "+2V5", "+1V0", "+1V8_A", "+1V8_D", "+3V3_A", "+2V8_RF", "-3V3"):
        part, amps = RATING[rail]
        use = lw[rail] / 1000 / amps
        flag = "  <-- over 80 % of rating" if use > 0.8 else ""
        if rail in dw and dw[rail] > 0.8 and pb.TREE[rail][1] == "ldo":
            flag += "  <-- LDO above 0.8 W"
        print("  %-8s %-14s %5.2f A | %8.0f %8.0f %5.0f%% | %7.2f %7.2f%s"
              % (rail, part, amps, lt[rail], lw[rail], 100 * use, dt.get(rail, 0), dw.get(rail, 0), flag))
        rows.append(dict(rail=rail, part=part, rating_a=amps, typ_ma=round(lt[rail]), worst_ma=round(lw[rail]),
                         use=round(use, 3), typ_w=round(dt.get(rail, 0), 3), worst_w=round(dw.get(rail, 0), 3)))
    print("  input at 12 V: %.0f mA typical (%.1f W), %.0f mA worst case (%.1f W)" % (i12t, 12 * i12t / 1000, i12w, 12 * i12w / 1000))
    RESULT["budget"] = dict(rows=rows, input_typ_ma=round(i12t), input_worst_ma=round(i12w))
    return lt, lw, i12t, i12w


# ------------------------------------------------------------------------------------------------ 2. windows
def divider(vref_min, vref_typ, vref_max, rt, rb, tol=0.01):
    lo = vref_min * (1 + rt * (1 - tol) / (rb * (1 + tol)))
    hi = vref_max * (1 + rt * (1 + tol) / (rb * (1 - tol)))
    return lo, vref_typ * (1 + rt / rb), hi


RAILS = {
    # rail: (min, typ, max) of the regulator output at its pins, ripple+load step (V, each way), copper drop at the loads (V)
    "+5V0": divider(0.985, 1.0, 1.015, 100e3, 24.9e3) + (0.010, 0.0),       # LMR33630 VFB [V]; ripple 6 mV calc
    "+3V3_D": divider(0.749, 0.768, 0.787, 33.2e3, 10e3) + (0.040, 0.020),  # TPS562201 VFB [V]; D-CAP2 step [E]
    "+2V5": divider(0.749, 0.768, 0.787, 22.6e3, 10e3) + (0.030, 0.031),
    "+1V0": divider(0.749, 0.768, 0.787, 3.24e3, 10e3) + (0.020, 0.034),    # R1031 3.24 k (P7); drop: SI 4.4 at 735 mA
    "+1V8_A": (1.85 * 0.99, 1.85, 1.85 * 1.01, 0.005, 0.100),               # TPS7A8300 1 % [V]; drop SI 9.1
    # +1V8_D at 1.85 V since the audit (P4: U1006's 50 mV pin grounded). SI 4.4's path to the FPGA balls is 184-263
    # mohm (single path, an upper bound); it carries the FPGA's 426 mA (VCCAUX 365 + VCCADC 31 + VCCO_35 30)
    "+1V8_D": (1.85 * 0.99, 1.85, 1.85 * 1.01, 0.005, 0.263 * 0.426),
    "+1V8_D (ADC DRVDD branch)": (1.85 * 0.99, 1.85, 1.85 * 1.01, 0.005, 0.030),
    "+3V3_A": (3.3 * 0.99, 3.3, 3.3 * 1.01, 0.005, 0.010),
    "+2V8_RF": (2.8 * 0.97, 2.8, 2.8 * 1.03, 0.005, 0.010),                 # LP5907-2.8, 3 % over temperature [V]
    "-3V3": (-3.400 + 0.008 * 3.5, -3.318 + 0.008 * 3.5, -3.235 + 0.008 * 3.5, 0.010, 0.0),  # LM2663 follows +3V3_D
}
# part, rail, recommended min, max, absolute max (None where the data sheet gives none) [V unless marked]
WINDOWS = [
    ("XC7A50T VCCINT (DS181)", "+1V0", 0.95, 1.05, 1.10),
    ("XC7A50T VCCAUX, VCCO_35, VCCADC (DS181)", "+1V8_D", 1.71, 1.89, 2.00),
    ("XC7A50T VCCO_34 at 2.5 V (DS181)", "+2V5", 2.375, 2.625, 3.60),
    ("XC7A50T VCCO_14/15 at 3.3 V (DS181)", "+3V3_D", 3.135, 3.465, 3.60),
    ("AD9484 AVDD", "+1V8_A", 1.70, 1.90, 2.00),
    ("AD9253 AVDD", "+1V8_A", 1.70, 1.90, 2.00),
    ("AD9484 / AD9253 DRVDD", "+1V8_D (ADC DRVDD branch)", 1.70, 1.90, 2.00),
    ("AD9767 / AD9708 AVDD", "+3V3_A", 2.70, 5.50, 6.50),
    ("AD8352 x4 (via ferrites)", "+5V0", 3.00, 5.25, 5.50),
    ("Si549 (via FB401)", "+3V3_D", 3.135, 3.465, 3.80),
    ("ADCLK948 (via FB401), 3.3 V +-10 %", "+3V3_D", 2.97, 3.63, 3.90),
    ("DP83TG720S-Q1 VDDA3P3, VDDIO (via FB1201, FB1203), 3.3 V +-10 %", "+3V3_D", 2.97, 3.63, 4.00),
    ("TCAN3403-Q1 (VCC and VIO)", "+3V3_D", 3.00, 3.60, 6.00),
    ("M3SWA2-34DR+ VDD", "+3V3_D", 3.00, 3.60, None),
    ("RFFC5072", "+2V8_RF", 2.70, 3.30, 3.60),
    ("SPF5043Z x2 (drain through 1 uH)", "+2V8_RF", 2.70, 5.25, 5.50),
    ("PE4312, PE4259, PE42442, SKY13418 (2.3-3.6 V) [E]", "+2V8_RF", 2.30, 3.60, 4.00),
]


def check_windows():
    hdr("2. VOLTAGE WINDOWS: worst-case rail at the part against its range and absolute maximum")
    out = []
    for part, rail, rmin, rmax, amax in WINDOWS:
        lo, typ, hi, ripple, drop = RAILS[rail]
        if rail == "-3V3":
            continue
        # the clock and PHY rails sit behind a ferrite: 0.05-0.10 V of extra drop at their currents [E]
        extra = 0.05 if ("FB401" in part or "FB120" in part) else 0.0
        vmin, vmax = lo - ripple - drop - extra, hi + ripple
        ok = vmin >= rmin and vmax <= rmax
        abs_ok = amax is None or vmax < amax
        flag = "" if ok else ("  <-- outside the recommended range" if abs_ok else "  <-- ABOVE ABSOLUTE MAXIMUM")
        print("  %-48s %-8s %.3f-%.3f V   range %.3f-%.3f%s" % (part, rail, vmin, vmax, rmin, rmax, flag))
        out.append(dict(part=part, rail=rail, vmin=round(vmin, 3), vmax=round(vmax, 3), rmin=rmin, rmax=rmax,
                        absmax=amax, ok=ok, abs_ok=abs_ok))
    lo, typ, hi, rip, _ = RAILS["-3V3"]
    print("  %-48s %-8s %.3f to %.3f V   M3SWA2 VEE: -3.3 typ, -3.6 most negative" % ("M3SWA2-34DR+ VEE (LM2663 from +3V3_D)", "-3V3", lo - rip, hi + rip))
    RESULT["windows"] = out


# ------------------------------------------------------------------------------------------------ 3. headroom
def check_headroom():
    hdr("3. LDO HEADROOM: worst-case input minus worst-case output against maximum dropout")
    rows = []
    # (LDO, input rail, output rail, load mA, series R on the input (ohm), dropout max at its rated current, rated mA)
    cases = [
        ("U1005 +1V8_A", "+2V5", "+1V8_A", 500, 0.02, 0.200, 2000),
        ("U1006 +1V8_D (1.85 V, from +3V3_D)", "+3V3_D", "+1V8_D", 629, 0.02, 0.200, 2000),
        ("U1007 +3V3_A", "+5V0", "+3V3_A", 100, 0.02, 0.200, 2000),
        ("U1315 +2V8_RF (through FB1301)", "+3V3_D", "+2V8_RF", 180, 0.15 + 0.02, 0.250, 250),
    ]
    for name, rin, rout, ma, rser, vdo, irated in cases:
        lo_in = RAILS[rin][0] - RAILS[rin][3] - ma / 1000 * rser
        hi_out = RAILS[rout][2]
        typ_head = RAILS[rin][1] - ma / 1000 * rser - RAILS[rout][1]
        need = vdo * ma / irated           # dropout scales with current (a resistive pass device) [E]
        head = lo_in - hi_out
        flag = "" if head > need else "  <-- can enter dropout at the worst corner"
        print("  %-40s worst %.3f V (typical %.3f V), dropout at %d mA up to %.3f V%s"
              % (name, head, typ_head, ma, need, flag))
        rows.append(dict(ldo=name, worst_headroom=round(head, 3), typ_headroom=round(typ_head, 3), dropout=round(need, 3),
                         ok=head > need))
    RESULT["headroom"] = rows


# ------------------------------------------------------------------------------------------------ 4. input and fuse
# F1001: Bel 0685T3000-01 (C1T series, 1206 time-lag, 3 A, 63 V AC/DC at 50 A, 50 mOhm cold, 1.64 A2s melting at
# 10 In) since G6 (solder fatigue of the 1812 PTC). Bel C1T datasheet (Jan 2019): run continuously at no more than
# 80 % of rating at 25 C, then the temperature re-rating curve (100 % to 25 C, about 97 % at 85 C, 95 % at 125 C) [V].
# Ambient of the part itself: inside the enclosure, beside the jack.
FUSE_T = np.array([-55, 25, 85, 125])
FUSE_K = np.array([1.00, 1.00, 0.97, 0.95])
FUSE_RATING = 3.0
FUSE_USE = 0.80
FUSE_I2T = 1.64         # A2s, nominal melting at 10 In [V]


def check_input(i12t, i12w):
    hdr("4. INPUT CURRENT against the battery voltage, and F1001 (3 A time-lag fuse, 0685T3000-01) against its temperature")
    vin = np.linspace(9, 16, 71)
    # the input stage is a constant-power load above the LMR33630's dropout; the buck's efficiency improves a
    # little at low input [E], ignored (pessimistic at 16 V, slightly optimistic at 9 V)
    p_t, p_w = 12 * i12t / 1000, 12 * i12w / 1000
    it, iw = p_t / vin, p_w / vin
    temps = [25, 40, 56, 70, 85, 105, 125]
    cont = FUSE_RATING * FUSE_USE * np.interp(temps, FUSE_T, FUSE_K)
    for T, h in zip(temps, cont):
        print("  fuse at %3d C carries %.2f A continuously (board at 12 V: %.2f A typical, %.2f A worst; at 10.5 V: %.2f / %.2f A)"
              % (T, h, p_t / 12, p_w / 12, p_t / 10.5, p_w / 10.5))
    margin = float(cont[-1] / (p_w / 10.5))
    print("  worst-case load at 10.5 V against the 125 C continuous rating: %.2fx" % margin)
    RESULT["input"] = dict(p_typ_w=round(p_t, 2), p_worst_w=round(p_w, 2), fuse_rating_a=FUSE_RATING,
                           fuse_continuous_a_25c=round(float(cont[0]), 2), fuse_continuous_a_125c=round(float(cont[-1]), 2),
                           i_worst_10v5_a=round(p_w / 10.5, 3), margin_125c=round(margin, 2))
    return vin, it, iw


# ------------------------------------------------------------------------------------------------ 5. start-up
def startup(t_end=0.02, dt=1e-6, tss_lmr=4e-3, tss_tps=1.0e-3, i_nrss=6.2e-6):
    t = np.arange(0, t_end, dt)
    v = {k: np.zeros_like(t) for k in ("+12V", "+5V0", "+3V3_D", "+2V5", "+1V0", "+1V8_A", "+1V8_D", "+3V3_A", "+2V8_RF", "-3V3", "+1V2")}
    st = {"lmr": None, "3v3": None, "2v5": None, "1v0": None}
    ss = {"1V8_A": 0.0, "1V8_D": 0.0, "3V3_A": 0.0}
    c_ss = 10e-9
    for k in range(1, len(t)):
        tk = t[k]
        v12 = min(12.0, 12.0 * tk / 0.5e-3)       # LM74502 turns its FETs on, +12V rises in about 0.5 ms [E]
        v["+12V"][k] = v12
        if st["lmr"] is None and v12 > 3.9:      # LMR33630 VIN UVLO rising [V]
            st["lmr"] = tk + 0.4e-3              # internal start-up delay before the soft-start [E]
        v5 = 0.0 if st["lmr"] is None or tk < st["lmr"] else min(5.016, 5.016 * (tk - st["lmr"]) / tss_lmr)
        v5 = min(v5, max(v12 - 0.3, 0))
        v["+5V0"][k] = v5
        for key, rail, vset in (("3v3", "+3V3_D", 3.318), ("2v5", "+2V5", 2.503), ("1v0", "+1V0", 1.005)):
            if st[key] is None and v5 > 4.1:     # TPS562201 VIN UVLO wake-up 3.8-4.3 V [V]
                st[key] = tk + 0.2e-3            # EN through 10 k, internal delay [E]
            vv = 0.0 if st[key] is None or tk < st[key] else min(vset, vset * (tk - st[key]) / tss_tps)
            v[rail][k] = vv
        for key, rin, rout, vset in (("1V8_A", "+2V5", "+1V8_A", 1.85), ("1V8_D", "+3V3_D", "+1V8_D", 1.8),
                                     ("3V3_A", "+5V0", "+3V3_A", 3.3)):
            vin = v[rin][k]
            if vin > 1.4:                         # TPS7A8300 EN tied to IN, UVLO about 1.4 V [V]
                ss[key] = min(0.8, ss[key] + i_nrss * dt / c_ss)   # NR/SS: 6.2 uA into 10 nF [V]
            vout = vset * ss[key] / 0.8
            v[rout][k] = max(0.0, min(vout, vin - 0.05))
        vin = v["+3V3_D"][k]
        v["+2V8_RF"][k] = max(0.0, min(2.8, vin - 0.1)) if vin > 2.2 else 0.0   # LP5907-2.8, fast start [V]
        v["-3V3"][k] = -0.98 * v["+3V3_D"][k]
        v["+1V2"][k] = v["+2V5"][k] * 1.02 / 2.12
    return t, v


def check_startup():
    hdr("5. START-UP: every rail from the moment 12 V is applied (behavioural, nominal soft-start times)")
    worst = {}
    runs = {}
    for label, kw in (("nominal", {}), ("fast LDO, slow buck", dict(tss_tps=1.2e-3, i_nrss=9.0e-6)),
                      ("slow LDO", dict(i_nrss=4.0e-6))):
        t, v = startup(**kw)
        runs[label] = (t, v)
        d = v["+3V3_D"] - v["+1V8_D"]
        over = (d > 2.625).sum() * (t[1] - t[0])
        # time each rail reaches 90 %
        t90 = {r: float(t[np.argmax(v[r] >= 0.9 * v[r].max())]) for r in ("+1V0", "+1V8_D", "+2V5", "+3V3_D", "+1V8_A")}
        order = sorted(t90, key=t90.get)
        worst[label] = dict(vcco_minus_vccaux_over_2v625_ms=round(over * 1e3, 3), t90_ms={k: round(x * 1e3, 2) for k, x in t90.items()},
                            order=order)
        print("  %-22s order to 90 %%: %s;  VCCO(3.3) - VCCAUX > 2.625 V for %.2f ms (DS181 allows 300 ms per power cycle)"
              % (label, " -> ".join("%s %.1f ms" % (r, t90[r] * 1e3) for r in order), over * 1e3))
    RESULT["startup"] = worst
    return runs


# ------------------------------------------------------------------------------------------------ 6. transients
class TVS:
    """Bidirectional TVS: off below breakdown, a resistance above it."""
    def __init__(self, vbr, vc, ipp, ppk):
        self.vbr, self.rd, self.ppk = vbr, (vc - vbr) / ipp, ppk

    def i(self, v):
        a = abs(v) - self.vbr
        return 0.0 if a <= 0 else math.copysign(a / self.rd, v)

    def g(self, v):
        return 0.0 if abs(v) <= self.vbr else 1.0 / self.rd


def pulse(kind):
    """ISO 7637-2:2011 / ISO 16750-2 test pulses for 12 V systems: source voltage vs time, source resistance, end."""
    UA = 13.5
    if kind == "ISO 7637-2 pulse 1 (-150 V, 10 ohm, 2 ms; supply disconnected)":
        td, us, ri = 2e-3, -150.0, 10.0
        f = lambda t: (us * min(1, t / 1e-6) * math.exp(-max(t - 1e-6, 0) / (td / math.log(10))) if t >= 0 else UA)
        return f, ri, 6e-3, 20e-9, True
    if kind == "ISO 7637-2 pulse 2a (+112 V, 2 ohm, 50 us)":
        td, us, ri = 50e-6, 112.0, 2.0
        f = lambda t: UA + (us * min(1, t / 1e-6) * math.exp(-max(t - 1e-6, 0) / (td / math.log(10))) if t >= 0 else 0)
        return f, ri, 300e-6, 2e-9, False
    if kind == "ISO 7637-2 pulse 3a (-220 V, 50 ohm, 0.1 us)":
        td, us, ri = 0.1e-6, -220.0, 50.0
        f = lambda t: UA + (us * min(1, t / 5e-9) * math.exp(-max(t - 5e-9, 0) / (td / math.log(10))) if t >= 0 else 0)
        return f, ri, 2e-6, 0.2e-9, False
    if kind == "ISO 7637-2 pulse 3b (+150 V, 50 ohm, 0.1 us)":
        td, us, ri = 0.1e-6, 150.0, 50.0
        f = lambda t: UA + (us * min(1, t / 5e-9) * math.exp(-max(t - 5e-9, 0) / (td / math.log(10))) if t >= 0 else 0)
        return f, ri, 2e-6, 0.2e-9, False
    if kind == "ISO 16750-2 load dump, test B (suppressed to 35 V, 0.5 ohm, 400 ms)":
        f = lambda t: UA + (35.0 - UA) * min(1, t / 5e-3) if 0 <= t <= 0.4 else UA
        return f, 0.5, 0.45, 5e-6, False
    if kind == "ISO 16750-2 load dump, test A (87 V unsuppressed, 1 ohm, 400 ms)":
        f = lambda t: UA + (87.0 - UA) * min(1, t / 5e-3) * math.exp(-max(t - 5e-3, 0) / (0.4 / math.log(10))) if t >= 0 else UA
        return f, 1.0, 0.45, 5e-6, False
    if kind == "Jump start, 24 V for 60 s (ISO 16750-2 4.3.1.2), first 50 ms":
        f = lambda t: UA + (24.0 - UA) * min(1, t / 1e-3) if t >= 0 else UA
        return f, 0.05, 0.05, 1e-6, False
    if kind == "Reverse battery, -14 V (ISO 16750-2 4.7), first 50 ms":
        f = lambda t: -14.0 * min(1, t / 1e-3) if t >= 0 else UA
        return f, 0.05, 0.05, 1e-6, True
    if kind == "ISO 16750-2 cranking, starting profile level II (4.5 V for 15 ms, 6 V ripple, 0.05 ohm)":
        def f(t):
            if t < 0:
                return UA
            if t < 1e-3:
                return UA + (4.5 - UA) * (t / 1e-3)
            if t < 16e-3:
                return 4.5
            if t < 66e-3:
                return 6.0 + 0.5 * math.sin(2.0 * math.pi * 2.0 * (t - 16e-3))
            return min(12.5, 6.0 + (12.5 - 6.0) * (t - 66e-3) / 5e-3)
        return f, 0.05, 0.08, 5e-6, False
    raise KeyError(kind)


PULSES = ["ISO 7637-2 pulse 1 (-150 V, 10 ohm, 2 ms; supply disconnected)",
          "ISO 7637-2 pulse 2a (+112 V, 2 ohm, 50 us)",
          "ISO 7637-2 pulse 3a (-220 V, 50 ohm, 0.1 us)",
          "ISO 7637-2 pulse 3b (+150 V, 50 ohm, 0.1 us)",
          "ISO 16750-2 load dump, test B (suppressed to 35 V, 0.5 ohm, 400 ms)",
          "ISO 16750-2 load dump, test A (87 V unsuppressed, 1 ohm, 400 ms)",
          "Jump start, 24 V for 60 s (ISO 16750-2 4.3.1.2), first 50 ms",
          "Reverse battery, -14 V (ISO 16750-2 4.7), first 50 ms",
          "ISO 16750-2 cranking, starting profile level II (4.5 V for 15 ms, 6 V ripple, 0.05 ohm)"]


def _solve4(A, b):
    """Fast 4x4 linear solver A*x = b (partial pivoting, scalar Python)."""
    for col in range(4):
        piv = max(range(col, 4), key=lambda r: abs(A[r][col]))
        if piv != col:
            A[col], A[piv] = A[piv], A[col]
            b[col], b[piv] = b[piv], b[col]
        diag = A[col][col]
        if abs(diag) < 1e-18:
            diag = 1e-18
        for r in range(col + 1, 4):
            fac = A[r][col] / diag
            if fac:
                for c in range(col + 1, 4):
                    A[r][c] -= fac * A[col][c]
                b[r] -= fac * b[col]
    x = [0.0, 0.0, 0.0, 0.0]
    for r in range(3, -1, -1):
        s = b[r]
        for c in range(r + 1, 4):
            s -= A[r][c] * x[c]
        x[r] = s / (A[r][r] if abs(A[r][r]) > 1e-18 else 1e-18)
    return x


def input_stage(kind, p_load=13.4, p_kv=11.0):
    """Single-entry topology:
    Source -> Ri -> harness 1 uH + L1004 (50 nH leak, 2x8 mOhm [V/E]) -> VIN_J (C_j 10 nF [E])
      |- Adapter: F1001 (40 mOhm) -> VIN_F (C1090 100 nF, D1003 SMCJ33CA) -> LM74502 FETs (27 mOhm) -> +12V (C12, D1001)
      |- KV260:   Q1010 (13.5 mOhm) + U1010 TPS26631 (31 mOhm, OVP 14.4/13.5 V 11 us, UVLO 7.48/8.00 V, ILIM 3.0 A, RCB 0.17 us)
                  -> +12V_KV (C_kv 47 uF [E], SMAJ16A on KV260) -> constant-power load (off < 4 V).
    """
    src, ri, t_end, dt, disconnect = pulse(kind)
    d1003 = TVS(38.65, 53.3, 28.2, 1500.0)    # SMCJ33CA: VBR 36.7-40.6, VC 53.3 V at 28.2 A, 1500 W 10/1000 us [V]
    d1001 = TVS(21.05, 29.2, 20.5, 600.0)     # SMBJ18CA: VBR 20.0-22.1, VC 29.2 V at 20.5 A, 600 W [V]
    d_smaj16 = TVS(18.75, 26.0, 15.4, 400.0)  # SMAJ16A on KV260 input: VBR 17.8-19.7 V [V]
    L, r_l1004, rptc = 1.0e-6 + 50e-9, 0.016, 0.050      # F1001 0685T3000-01: 50 mOhm cold [V]
    cvinj, cin, c12, ckv = 10e-9, 100e-9, 0.5 * (47e-6 + 10e-6 + 0.22e-6), 47e-6
    ron_adp = 2 * 0.0135
    ron_kv = 0.0135 + 0.031                   # Q1010 DMT10H015LFG (13.5 mOhm) + U1010 TPS26631 (31 mOhm) [V]
    ov_on, ov_off = 18.33, 18.0               # LM74502 R1004/R1005 [V]
    kv_ov_on, kv_ov_off = 14.439, 13.500      # TPS26631 R1040=316k/R1041=24.9k/R1042=30.9k (SLVSE94G 1.200/1.122 V) [V]
    kv_uv_off, kv_uv_on = 7.476, 7.996        # TPS26631 UVLO falling/rising (SLVSE94G 1.122/1.200 V) [V]
    kv_ilim = 3.0                             # R1043 = 6.04 kOhm (2.98 A nom, 2.77..3.19 A at +-7 %) [V]

    il = (p_load + p_kv) / 13.5
    vinj = 13.5 - il * r_l1004
    vin = vinj - (p_load / 13.5) * rptc
    v12 = vin - (p_load / 13.5) * ron_adp
    vkv = vinj - (p_kv / 13.5) * ron_kv

    fet_on, ov_timer, on_timer = True, 0.0, 0.0
    kv_on, kv_ov_t, kv_uv_t, kv_rcb_t, kv_rec_t = True, 0.0, 0.0, 0.0, 0.0
    ovp_tripped, ovp_trip_us = False, None

    n = int(t_end / dt)
    rec = dict(t=[], vsrc=[], vinj=[], vin=[], v12=[], vkv=[], fet=[], kv_on=[])
    e1003 = e1001 = e_smaj16 = p1003 = p1001 = vds_max = q1010_vds_max = i2t_f1001 = if_max = 0.0
    pk = dict(vinj_max=-1e9, vinj_min=1e9, vin_max=-1e9, vin_min=1e9,
              v12_max=-1e9, v12_min=1e9, vkv_max=-1e9, vkv_min=1e9)
    keep = max(1, n // 4000)
    t0 = -20e-6
    k0 = int(-t0 / dt)
    g_ptc = 1.0 / rptc
    g_kv_nom = 1.0 / ron_kv

    for k in range(-k0, n):
        t = k * dt
        vs = src(t) if (t >= 0 or not disconnect) else 13.5
        rs = ri if t >= 0 else 0.05
        if t < 0:
            vs = 13.5

        # LM74502 OV / reverse comparator (adapter branch)
        want_off = vin > ov_on or vin < 0.5
        if fet_on and want_off:
            ov_timer += dt
            if ov_timer >= 1e-6:
                fet_on, on_timer = False, 0.0
        elif fet_on:
            ov_timer = 0.0
        elif not (vin > ov_off or vin < 3.2):
            on_timer += dt
            if on_timer >= 10e-6:
                fet_on, ov_timer = True, 0.0
        else:
            on_timer = 0.0

        # TPS26631 + Q1010 state machine (KV260 branch)
        kv_want_ov = vinj > kv_ov_on
        kv_want_uv = vinj < kv_uv_off
        kv_want_rcb = vinj < vkv - 0.05 or vinj < 0.5
        if kv_on:
            kv_ov_t = (kv_ov_t + dt) if kv_want_ov else 0.0
            kv_uv_t = (kv_uv_t + dt) if kv_want_uv else 0.0
            kv_rcb_t = (kv_rcb_t + dt) if kv_want_rcb else 0.0
            if kv_ov_t >= 11e-6:       # TPS26631 OVP_tOFF(dly) = 11 us typ [V]
                kv_on, kv_rec_t = False, 0.0
                if t >= 0 and not ovp_tripped:
                    ovp_tripped, ovp_trip_us = True, t * 1e6
            elif kv_rcb_t >= 0.17e-6:  # fast reverse current blocking 0.17 us [V]
                kv_on, kv_rec_t = False, 0.0
            elif kv_uv_t >= 2e-6:
                kv_on, kv_rec_t = False, 0.0
        else:
            ok_rec = (kv_uv_on <= vinj <= kv_ov_off) and (vinj >= vkv)
            kv_rec_t = (kv_rec_t + dt) if ok_rec else 0.0
            if kv_rec_t >= 1e-3:       # auto-retry recovery debounce [E]
                kv_on = True
                kv_ov_t = kv_uv_t = kv_rcb_t = 0.0

        gf = 1.0 / ron_adp if fet_on else 0.0
        iload = p_load / v12 if v12 > 4.0 else 0.0
        ikv_load = p_kv / vkv if vkv > 4.0 else 0.0
        # TPS26631 / Q1010 turn-off isolates +12V_KV (reverse Q1010 body diode blocks negative VIN_J)
        rcb_fwd_leak = (not kv_on) and (vinj > vkv)

        a_l = dt / L
        den = 1.0 + a_l * (rs + r_l1004)
        g_l = a_l / den
        x0, x1, x2, x3 = vinj, vin, v12, vkv

        for _ in range(8):
            il_n = (il + a_l * (vs - x0)) / den
            # TPS26631 + Q1010 current-limited conduction
            if kv_on and (x0 - x3) * g_kv_nom > kv_ilim:
                ikv = kv_ilim + 1e-3 * (x0 - x3)
                gkv = 1e-3
            elif kv_on:
                ikv = (x0 - x3) * g_kv_nom
                gkv = g_kv_nom
            else:
                ikv = 0.0
                gkv = 0.0

            f0 = cvinj * (x0 - vinj) / dt - il_n + g_ptc * (x0 - x1) + ikv
            f1 = cin * (x1 - vin) / dt - g_ptc * (x0 - x1) + d1003.i(x1) + gf * (x1 - x2)
            f2 = c12 * (x2 - v12) / dt - gf * (x1 - x2) + d1001.i(x2) + iload
            f3 = ckv * (x3 - vkv) / dt - ikv + d_smaj16.i(x3) + ikv_load

            A = [
                [cvinj / dt + g_l + g_ptc + gkv, -g_ptc, 0.0, -gkv],
                [-g_ptc, cin / dt + g_ptc + d1003.g(x1) + gf, -gf, 0.0],
                [0.0, -gf, c12 / dt + gf + d1001.g(x2), 0.0],
                [-gkv, 0.0, 0.0, ckv / dt + gkv + d_smaj16.g(x3)],
            ]
            dx0, dx1, dx2, dx3 = _solve4(A, [-f0, -f1, -f2, -f3])
            x0 += dx0; x1 += dx1; x2 += dx2; x3 += dx3
            if abs(dx0) < 1e-6 and abs(dx1) < 1e-6 and abs(dx2) < 1e-6 and abs(dx3) < 1e-6:
                break

        il = (il + a_l * (vs - x0)) / den
        vinj, vin, v12, vkv = x0, x1, x2, x3
        if t < 0:
            i_f0 = (vinj - vin) * g_ptc
            continue
        i3, i1, ismj = d1003.i(vin), d1001.i(v12), d_smaj16.i(vkv)
        e1003 += abs(vin * i3) * dt; e1001 += abs(v12 * i1) * dt; e_smaj16 += abs(vkv * ismj) * dt
        # F1001 pulse I2t: the part above the steady load current before the pulse (i_f0)
        if_max = max(if_max, abs((vinj - vin) * g_ptc))
        i2t_f1001 += max(((vinj - vin) * g_ptc) ** 2 - i_f0 ** 2, 0.0) * dt
        p1003 = max(p1003, abs(vin * i3)); p1001 = max(p1001, abs(v12 * i1))
        if not fet_on:
            vds_max = max(vds_max, abs(vin - v12))
        if not kv_on:
            q1010_vds_max = max(q1010_vds_max, abs(vinj - vkv))
        pk["vinj_max"] = max(pk["vinj_max"], vinj); pk["vinj_min"] = min(pk["vinj_min"], vinj)
        pk["vin_max"] = max(pk["vin_max"], vin); pk["vin_min"] = min(pk["vin_min"], vin)
        pk["v12_max"] = max(pk["v12_max"], v12); pk["v12_min"] = min(pk["v12_min"], v12)
        pk["vkv_max"] = max(pk["vkv_max"], vkv); pk["vkv_min"] = min(pk["vkv_min"], vkv)
        if k % keep == 0:
            rec["t"].append(t); rec["vsrc"].append(vs); rec["vinj"].append(vinj)
            rec["vin"].append(vin); rec["v12"].append(v12); rec["vkv"].append(vkv)
            rec["fet"].append(fet_on); rec["kv_on"].append(kv_on)
    arr = {k: np.array(x) for k, x in rec.items()}
    return arr, dict(vds_max=vds_max, q1010_vds_max=q1010_vds_max,
                     e1003=e1003, e1001=e1001, e_smaj16=e_smaj16,
                     p1003=p1003, p1001=p1001, i2t_f1001=i2t_f1001, if1001_max=if_max,
                     u1010_ovp_tripped=ovp_tripped,
                     u1010_ovp_time_us=(round(ovp_trip_us, 2) if ovp_trip_us is not None else None),
                     **pk)


def tvs_energy_limit(ppk, t_eff):
    """Energy a TVS rated ppk for a 10/1000 us pulse takes over an effective duration t_eff (Wunsch-Bell, P ~ t^-1/2)
    [E]: E = ppk * 1.4 ms * sqrt(t_eff / 1.4 ms)."""
    return ppk * 1.4e-3 * math.sqrt(max(t_eff, 1e-7) / 1.4e-3)


def check_transients():
    hdr("6. VEHICLE TRANSIENTS through the single-entry input stage (L1004 + adapter + KV260 branch)")
    rows, traces = [], {}
    durations = {PULSES[0]: 2e-3, PULSES[1]: 50e-6, PULSES[2]: 0.1e-6, PULSES[3]: 0.1e-6, PULSES[4]: 0.4,
                 PULSES[5]: 0.4, PULSES[6]: 60, PULSES[7]: 60, PULSES[8]: 0.08}
    for kind in PULSES:
        arr, r = input_stage(kind)
        traces[kind] = arr
        lim3 = tvs_energy_limit(1500, durations[kind] * 0.7)
        lim1 = tvs_energy_limit(600, durations[kind] * 0.7)
        # U1010 IN_SYS rating: -60 V to +67 V (+75 V <= 10 ms) [V]; KV260 SMAJ16A must not conduct (< 16 V) [V]
        in_sys_limit = 75.0 if durations[kind] <= 10e-3 else 67.0
        u1010_ok = (r["vinj_max"] < in_sys_limit and r["vinj_min"] > -60.0 and r["q1010_vds_max"] < 100.0)
        smaj16_ok = (r["vkv_max"] < 16.0 and r["e_smaj16"] < 1e-6)
        ok = (r["v12_max"] < 36 and r["vds_max"] < 100 and r["vin_max"] < 65 and r["vin_min"] > -65
              and r["e1003"] < lim3 and r["e1001"] < lim1 and u1010_ok and smaj16_ok)
        ovp_s = (f"tripped@{r['u1010_ovp_time_us']:.1f}us" if r["u1010_ovp_tripped"] else "no")
        print("  %-76s\n      VIN_J %+6.1f/%+6.1f V, VIN_F %+6.1f/%+6.1f V, +12V %5.1f..%5.1f V, +12V_KV %5.1f..%5.2f V (OVP %s), Q1010 VDS %5.1f V, D1003 %.3g/%.3g J  %s"
              % (kind, r["vinj_max"], r["vinj_min"], r["vin_max"], r["vin_min"],
                 r["v12_min"], r["v12_max"], r["vkv_min"], r["vkv_max"], ovp_s, r["q1010_vds_max"],
                 r["e1003"], lim3, "PASS" if ok else "FAIL"))
        print("      F1001 peak %.1f A, pulse I2t %.4f A2s = %.1f %% of its %.2f A2s melting I2t" % (r["if1001_max"], r["i2t_f1001"], 100 * r["i2t_f1001"] / FUSE_I2T, FUSE_I2T))
        r.update(kind=kind, ok=bool(ok), u1010_ok=bool(u1010_ok), smaj16_ok=bool(smaj16_ok),
                 d1003_limit_j=lim3, d1001_limit_j=lim1, f1001_i2t_pct=round(100 * r["i2t_f1001"] / FUSE_I2T, 2))
        rows.append({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print("  limits: LMR33630 +12V<36V; LM74502 +-65V; DMT10H015LFG 100V; U1010 IN_SYS -60..+67V (75V 10ms); KV260 SMAJ16A <16V steady [V]")

    # Steady-state dissipation in the single-entry series path
    p_u1010_092 = 0.92 ** 2 * 0.031
    p_u1010_300 = 3.00 ** 2 * 0.031
    p_u1010_319 = 3.19 ** 2 * 0.031
    p_q1010_092 = 0.92 ** 2 * 0.0135
    p_q1010_300 = 3.00 ** 2 * 0.0135
    p_q1010_319 = 3.19 ** 2 * 0.0135
    # adapter typical / worst case (section 1) plus the KV260 at idle / its 3.0 A rating / U1010's +7 % limit
    _, _, _, a_typ = chain(TYPICAL_OVERRIDE)
    _, _, _, a_wc = chain()
    i_typ, i_rat, i_max = a_typ / 1000 + 0.92, a_wc / 1000 + 3.00, a_wc / 1000 + 3.19
    p_l1004_189 = i_typ ** 2 * 0.016
    p_l1004_412 = i_rat ** 2 * 0.016
    p_l1004_431 = i_max ** 2 * 0.016
    steady = dict(
        u1010_tps26631=dict(ron_mohm=31.0, p_at_0p92a_w=round(p_u1010_092, 4), p_at_3p0a_w=round(p_u1010_300, 4), p_at_3p19a_w=round(p_u1010_319, 4)),
        q1010_dmt10h015lfg=dict(ron_mohm=13.5, p_at_0p92a_w=round(p_q1010_092, 4), p_at_3p0a_w=round(p_q1010_300, 4), p_at_3p19a_w=round(p_q1010_319, 4)),
        l1004_cm_choke=dict(r_both_mohm=16.0, i_typ_a=round(i_typ, 3), i_rated_a=round(i_rat, 3), i_max_a=round(i_max, 3), p_at_1p89a_w=round(p_l1004_189, 4), p_at_4p12a_w=round(p_l1004_412, 4), p_at_4p31a_w=round(p_l1004_431, 4)),
    )
    print("\n  steady-state dissipation (single-entry path):")
    print("    U1010 TPS26631 (31 mOhm):     %.3f W @ 0.92 A,  %.3f W @ 3.00 A,  %.3f W @ 3.19 A" % (p_u1010_092, p_u1010_300, p_u1010_319))
    print("    Q1010 DMT10H015 (13.5 mOhm):   %.3f W @ 0.92 A,  %.3f W @ 3.00 A,  %.3f W @ 3.19 A" % (p_q1010_092, p_q1010_300, p_q1010_319))
    print("    L1004 (2 x 8 mOhm = 16 mOhm):  %.3f W @ %.2f A typ, %.3f W @ %.2f A rated, %.3f W @ %.2f A max"
          % (p_l1004_189, i_typ, p_l1004_412, i_rat, p_l1004_431, i_max))

    RESULT["transients"] = rows
    RESULT["single_entry_steady"] = steady
    return traces


# ------------------------------------------------------------------------------------------------ 7. faults
def check_faults():
    hdr("7. OUTWARD SUPPLIES SHORTED: what the limiter lets through")
    rows = [
        ("Bias tee J961 shorted (5 V)", "AP22652, RLIM 210 k", "95-155 mA, then thermal cycling; fault flag to U1313 P10",
         "FB1302 rated 250 mA, L1301 170 mA [V]: both above 155 mA", True),
        ("GPS supply J1503 pin 6 shorted", "F1501 JK-SMD0805-020 (0.2 A hold, 0.4 A trip)", "trips in under a second at 1 A; +3V3_D sags briefly",
         "+3V3_D buck current limit carries the trip current; C1540 1 uF", True),
        ("Fan J1002 shorted", "F1002 SMD1206P050TF (0.5 A hold, 1 A trip)", "trips; +5V0 holds (3 A buck)", "", True),
        ("CAN bus shorted to +12-24 V (battery, jump start)", "TCAN3403-Q1: +-58 V bus fault protection [V]",
         "survives; PESD2CANFD36UT-Q clamps the transients above 36 V", "the TCAN330 (+-14 V) of the first audit would not have", True),
        ("CAN bus shorted to ground", "TCAN3403 driver current limit", "survives (rated)", "", True),
        ("USB-C host on J1501 with the board off", "LP5907 from VBUS powers only the CH340X", "1 k (R1533) into the FPGA's PMOD_SPARE1: under 3 mA", "", True),
    ]
    for a, b, c, d, ok in rows:
        print("  %-42s %-44s %s %s%s" % (a, b, c, d, "" if ok else "  <-- DAMAGE"))
    RESULT["faults"] = [dict(fault=a, limiter=b, result=c, note=d, ok=ok) for a, b, c, d, ok in rows]


# ------------------------------------------------------------------------------------------------ 8. back-powering
def check_backpower():
    hdr("8. BACK-POWERING: lines to the KV260 and the USB host when one side is unpowered")
    # LVCMOS33, 12 mA drive: about 25 ohm output resistance [E from IBIS-class data]; clamp diode 0.6 V; the
    # unpowered bank's VCCO held near 0 V by its own decoupling and loads (the worst case for current).
    r_out, vclamp = 25.0, 0.6
    rows = []
    for line, path, r_series, v in (
            ("Pmod, 8 lines, 0 ohm both ends: upper bound if a board drove into an unpowered one",
             "Artix bank 15 <-> K26 HDA bank", 0.0, 3.3),
            ("Pmod as built: gateware gates both ends: no line driven high toward an unpowered board",
             "kria_present / adapter_alive, SPARE2 open-drain", None, 0.0),
            ("PMOD_SPARE1 from the CH340X", "USB bridge -> Artix", 1000.0, 3.3),
            ("PMOD_SPARE2 to the CH340X", "Artix -> USB bridge", 1000.0, 3.3),
            ("GPS PPS to J9 pin 12 (and its copy), 330 ohm since the audit", "U1505 -> K26 HDA10", 330.0, 3.3),
            ("CAN RX to J9 pin 8, through 1.8 k / 1 k", "TCAN3403 RXD -> K26 bank 66 (1.2 V)", 1800.0 * 1000 / 2800, 1.18),
            ("IAS1 LVDS pairs", "AC-coupled (C101-C110)", None, 0.0),
            ("IAS1 HK_SCL/HK_SDA (open drain) and PROG_B (74LVC1G07, Ioff)", "carrier 1.8 V <-> bank 35", None, 0.0),
            ("IAS1 FPGA_IRQ, push-pull 1.8 V: driven only after link training", "Artix bank 35 -> K26 HPA", None, 0.0)):
        if r_series is None:
            i = 0.0
        else:
            i = max(0.0, v - vclamp) / (r_out + r_series)
        flag = "  <-- upper bound above 10 mA" if i > 0.010 else ""
        print("  %-78s %-38s %6.1f mA%s" % (line, path, i * 1e3, flag))
        rows.append(dict(line=line, path=path, i_ma=round(i * 1e3, 1)))
    RESULT["backpower"] = rows


# ------------------------------------------------------------------------------------------------ figures
def figures(lt, lw, vin, it, iw, runs, traces):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9})

    # budget bars
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    rails = ["+5V0", "+3V3_D", "+2V5", "+1V0", "+1V8_A", "+1V8_D", "+3V3_A", "+2V8_RF"]
    x = np.arange(len(rails))
    ax[0].bar(x - 0.2, [lt[r] / 1000 / RATING[r][1] * 100 for r in rails], 0.4, label="typical (25 C)", color="#2a78b5")
    ax[0].bar(x + 0.2, [lw[r] / 1000 / RATING[r][1] * 100 for r in rails], 0.4, label="worst case (70 C, max process, bias tee, CAN)", color="#c0392b")
    ax[0].axhline(80, ls="--", c="k", lw=0.8); ax[0].text(-0.4, 82, "80 %", fontsize=8)
    ax[0].set_xticks(x, [f"{r}\n{RATING[r][0]}" for r in rails], fontsize=7, rotation=35, ha="right")
    ax[0].set_ylabel("load / regulator rating (%)"); ax[0].set_title("Regulator use"); ax[0].legend(fontsize=7)
    ax[1].plot(vin, it, label="typical", c="#2a78b5"); ax[1].plot(vin, iw, label="worst case", c="#c0392b")
    for T, ls in ((25, "-"), (125, ":")):
        ic = FUSE_RATING * FUSE_USE * np.interp(T, FUSE_T, FUSE_K)
        ax[1].axhline(ic, c="k", ls=ls, lw=0.8)
        ax[1].text(15.0, ic + 0.02, f"fuse continuous (80 %) at {T} C", fontsize=7)
    ax[1].set_xlabel("input voltage (V)"); ax[1].set_ylabel("input current (A)"); ax[1].set_title("Input current against F1001's continuous rating")
    ax[1].legend(fontsize=7); ax[1].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "power_budget_ptc.png"), dpi=130); plt.close(fig)

    # start-up
    t, v = runs["nominal"]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for r, c in (("+12V", "#7f8c8d"), ("+5V0", "#8e44ad"), ("+3V3_D", "#c0392b"), ("+2V5", "#d35400"), ("+1V0", "#27ae60"),
                 ("+1V8_A", "#16a085"), ("+1V8_D", "#2980b9"), ("+3V3_A", "#e67e22"), ("+2V8_RF", "#f1c40f"), ("-3V3", "#34495e")):
        ax.plot(t * 1e3, v[r], label=r, c=c, lw=1.2)
    ax.plot(t * 1e3, v["+3V3_D"] - v["+1V8_D"], c="k", ls="--", lw=0.9, label="VCCO(3.3) - VCCAUX")
    ax.axhline(2.625, c="k", ls=":", lw=0.8); ax.text(0.2, 2.7, "2.625 V (DS181: at most 300 ms)", fontsize=7)
    ax.set_xlabel("time from 12 V applied (ms)"); ax.set_ylabel("V"); ax.set_xlim(0, 12); ax.grid(alpha=0.3)
    ax.set_title("Power-up, behavioural model (nominal soft-starts)"); ax.legend(ncol=4, fontsize=7, loc="center right", bbox_to_anchor=(1.0, 0.68))
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "power_startup.png"), dpi=130); plt.close(fig)

    # transients (3 x 3 covering all 9 pulses including cranking and single-entry +12V_KV)
    fig, axs = plt.subplots(3, 3, figsize=(13, 8.2))
    for ax, kind in zip(axs.flat, PULSES):
        a = traces[kind]
        sc = 1e3 if a["t"][-1] > 1e-3 else 1e6
        un = "ms" if sc == 1e3 else "us"
        ax.plot(a["t"] * sc, a["vsrc"], c="#bdc3c7", lw=0.9, label="source (open circuit)")
        ax.plot(a["t"] * sc, a["vinj"], c="#8e44ad", lw=1.0, ls="--", label="VIN_J (U1010 IN_SYS)")
        ax.plot(a["t"] * sc, a["vin"], c="#c0392b", lw=1.1, label="VIN_F (D1003)")
        ax.plot(a["t"] * sc, a["v12"], c="#2980b9", lw=1.2, label="+12V (LMR33630)")
        ax.plot(a["t"] * sc, a["vkv"], c="#27ae60", lw=1.3, label="+12V_KV (KV260)")
        ax.axhline(36, c="k", ls=":", lw=0.7)
        ax.axhline(16, c="#27ae60", ls=":", lw=0.7)
        ax.set_title(kind.split("(")[0].replace("ISO ", ""), fontsize=8); ax.set_xlabel(un, fontsize=7); ax.grid(alpha=0.3)
        lo = min(-20, a["vinj"].min() * 1.1); hi = max(40, min(max(a["vsrc"].max(), a["vinj"].max()), 120) * 1.05)
        ax.set_ylim(lo, hi)
    axs[0, 0].legend(fontsize=6)
    fig.suptitle("Single-entry input stage under vehicle transients (dotted: 16 V SMAJ16A, 36 V LMR33630)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "power_transients.png"), dpi=130); plt.close(fig)


def main():
    lt, lw, i12t, i12w = check_budget()
    check_windows()
    check_headroom()
    vin, it, iw = check_input(i12t, i12w)
    runs = check_startup()
    traces = check_transients()
    check_faults()
    check_backpower()
    if "--no-plots" not in sys.argv:
        figures(lt, lw, vin, it, iw, runs, traces)
    with open(os.path.join(OUT, "power_audit.json"), "w", encoding="utf-8") as f:
        json.dump(RESULT, f, indent=1, default=float)
    print("\nwrote docs/sim/power_audit.json and power_budget_ptc.png, power_startup.png, power_transients.png")


if __name__ == "__main__":
    main()
