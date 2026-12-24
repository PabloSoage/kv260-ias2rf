#!/usr/bin/env python3
"""
Figures of the Rev09 simulations (docs/SIGNAL_INTEGRITY.md sections 9.11 to 9.16), drawn from the tables in
docs/sim/rev09/*.csv. The tables are the results of the full-wave, circuit, thermal and conducted-noise runs on
the routed Rev09 board; nothing is computed here beyond minima and maxima.

Usage:  python _work/rev09_figures.py [name ...]        (all when none; writes docs/sim/rev09/<name>.png)
"""
import csv
import os
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                    # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "docs", "sim", "rev09")
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, SOFT, GRID, LIMIT = "#191919", "#666666", "#e4e4e4", "#b3261e"
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.edgecolor": "#bbbbbb", "axes.labelcolor": SOFT,
                     "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True, "legend.frameon": False, "lines.linewidth": 2, "axes.titlesize": 11,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})


def rows(name):
    with open(os.path.join(D, name + ".csv"), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(v):
    return float(v) if v not in ("", None) else None


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(D, name + ".png"), dpi=130, facecolor="white")
    plt.close(fig)
    print("written", name + ".png")


def mhz(ax, ticks):
    ax.set_xscale("log")
    ax.set_xticks(ticks, [f"{t:g}" if t < 1000 else f"{t / 1000:g}k" for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel("Frequency, MHz")


def emissions():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    data = rows("emissions_can")
    for ax, g, title in zip(axs, ("local", "remote"), ("Housing grounded at the unit (30 to 200 MHz)",
                                                       "Ground at the far end of the harness (30 to 950 MHz)")):
        r = [x for x in data if x["ground"] == g]
        f = [num(x["f_mhz"]) for x in r]
        ax.plot(f, [num(x["can_500k_dbuv_m"]) for x in r], "o", color=BLUE, ms=8, mec="white", label="CAN at 500 kbit/s")
        ax.plot(f, [num(x["can_1m_dbuv_m"]) for x in r], "s", color=ORANGE, ms=7, mec="white", label="CAN at 1 Mbit/s")
        s = [(a, num(x["supply_2pf_dbuv_m"])) for a, x in zip(f, r) if x["supply_2pf_dbuv_m"]]
        ax.plot(*zip(*s), "^", color=AQUA, ms=8, mec="white", label="12 V supply lines, 2 pF of stray capacitance")
        for k, (a, b, lim) in enumerate(((30, 54, 12), (76, 108, 8), (174, 240, 12), (380, 512, 19), (806, 960, 27))):
            if a < max(f) + 60:
                ax.hlines(lim, a, b, color=LIMIT, lw=3, label="CISPR 25 class 5, average" if k == 0 else None)
        ax.set_title(title)
        mhz(ax, [30, 50, 100, 200] + ([500, 950] if g == "remote" else []))
    axs[0].set_ylabel("Field at 1 m, dBµV/m")
    h, lab = axs[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=4, fontsize=9)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(D, "emissions_can.png"), dpi=130, facecolor="white")
    plt.close(fig)
    print("written emissions_can.png")


def conducted():
    fig, ax = plt.subplots(figsize=(11, 4.4))
    data = rows("emissions_conducted")
    for c, col, lab in (("2.0", ORANGE, "2 pF from the switching node to the chassis"), ("0.5", BLUE, "0.5 pF")):
        r = [x for x in data if float(x["c_par_pf"]) == float(c)]
        ax.plot([num(x["f_mhz"]) for x in r], [num(x["peak_dbuv"]) for x in r], color=col, lw=1.2, label=lab)
    first = True
    for x in rows("cispr25_class5_conducted"):
        if x["detector"] == "PK":
            ax.hlines(num(x["limit_dbuv"]), num(x["f_start_mhz"]), num(x["f_stop_mhz"]), color=LIMIT, lw=3,
                      label="CISPR 25 class 5, peak" if first else None)
            first = False
    mhz(ax, [0.15, 0.5, 1, 2, 5, 10, 30, 108])
    ax.set_ylim(0, 85)
    ax.set_ylabel("Peak voltage at the network, dBµV")
    ax.set_title("Conducted noise of the whole unit on its 12 V input, 13.5 V")
    ax.legend(fontsize=9, loc="upper right")
    save(fig, "emissions_conducted")


def bci():
    fig, ax = plt.subplots(figsize=(11, 4.2))
    data = rows("bci_can")
    names = (("24 V diode (before the change)", "Before: 24 V diode", ORANGE),
             ("36 V diode, 22 pF", "As built: 36 V diode and 22 pF", BLUE),
             ("36 V diode, 2 x 2.2 kohm, 22 pF", "With the spare resistors fitted", AQUA))
    for i, pos in enumerate((150, 450, 750)):
        for k, (key, lab, col) in enumerate(names):
            v = [num(x["tolerated_ma"]) for x in data if num(x["clamp_mm"]) == pos and x["protection"] == key]
            y = i + (k - 1) * 0.24
            ax.plot([min(v), max(v)], [y, y], color=col, lw=5, solid_capstyle="round", label=lab if i == 0 else None)
            ax.text(max(v) + 1.5, y, f"{min(v):.0f} to {max(v):.0f}", va="center", fontsize=9)
    ax.axvline(100, color=LIMIT, lw=2)
    ax.text(100.6, -0.62, "Target, 100 mA", color=INK, fontsize=9, va="center")
    ax.set_yticks(range(3), ["150 mm", "450 mm", "750 mm"])
    ax.set_ylim(2.6, -0.8)
    ax.set_xlim(80, 160)
    ax.set_ylabel("Clamp to connector")
    ax.set_xlabel("Injected current the CAN port tolerates, mA (range over 10 to 40 pF of transceiver input)")
    ax.set_title("Bulk current injection on the CAN port, equal lines")
    ax.legend(fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    save(fig, "bci_can")


def shielding():
    fig, ax = plt.subplots(figsize=(11, 4.4))
    data = rows("housing_shielding")
    for key, lab, col in (("aluminium_bonded", "Aluminium, seams bonded every 57 mm or less", BLUE),
                          ("aluminium_gasket", "Aluminium, seams on the gasket only", ORANGE), ("printed", "Printed, uncoated", AQUA)):
        g = defaultdict(list)
        for x in data:
            if x["housing"] == key:
                g[num(x["f_mhz"])].append(num(x["se_db"]))
        f = sorted(g)
        ax.fill_between(f, [min(g[a]) for a in f], [max(g[a]) for a in f], color=col, alpha=0.18, lw=0)
        ax.plot(f, [min(g[a]) for a in f], "o-", color=col, ms=5, label=lab)
    ax.axhline(0, color=SOFT, lw=1)
    mhz(ax, [30, 100, 200, 500, 1000, 2000, 6000])
    ax.set_ylabel("Shielding, dB")
    ax.set_title("Empty housing: lowest of three points (line) and their spread (band)")
    ax.legend(fontsize=9, loc="upper right")
    save(fig, "housing_shielding")


def pdn():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    z = defaultdict(list)
    for x in rows("pdn_impedance"):
        z[x["port"]].append((num(x["f_mhz"]), num(x["z_mohm"])))
    t = {x["port"]: num(x["target_mohm"]) for x in rows("pdn_targets")}
    groups = ((("P_U1101_1V0", "+1V0", BLUE), ("P_U1101_1V8_D", "+1V8_D", ORANGE), ("P_U1101_2V5", "+2V5", AQUA), ("P_U1101_3V3_D", "+3V3_D", YELLOW)),
              (("P_U501_1V8_ADCR_A", "AD9484 analog", BLUE), ("P_U501_1V8_ADCR_D", "AD9484 digital", ORANGE),
               ("P_U601_1V8_ADCS_A", "AD9253 analog", AQUA), ("P_U601_1V8_ADCS_D", "AD9253 digital", YELLOW)))
    for ax, gr, title in zip(axs, groups, ("FPGA rails at the balls", "Converter rails at the pins")):
        ax.axvspan(0.1, 10, color="#f3f5f8", lw=0)
        for p, lab, col in gr:
            ax.plot(*zip(*z[p]), color=col, label=f"{lab} (target {t[p]:g} mΩ)")
            ax.hlines(t[p], 0.1, 100, color=col, lw=1.2, ls=(0, (4, 3)))
        ax.set_yscale("log")
        ax.set_ylim(1, 1e6)
        ax.set_title(title)
        mhz(ax, [0.1, 1, 10, 100, 1000])
        ax.set_xlim(0.09, 1100)
        ax.legend(fontsize=9, loc="upper left")
    axs[0].set_ylabel("Impedance, mΩ")
    axs[0].text(0.11, 1.25, "The board's band, 0.1 to 10 MHz", fontsize=8.5, color=SOFT)
    save(fig, "pdn_impedance")


def eyes():
    data = [x for x in rows("eyes")]
    g = defaultdict(dict)
    for x in data:
        rate = num(x["rate_mbps"])
        if x["pair"].startswith("ADCS") and rate != 875:
            continue                                               # the converter runs at 875 Mb/s
        g[(x["pair"], rate)][x["corner"]] = (num(x["width_ps"]) * rate / 1e4, num(x["height_mv"]))
    keys = sorted(g, key=lambda k: (["LINK", "ETH_", "ADCS", "ADCR"].index(k[0][:4]), k[0]))
    fig, axs = plt.subplots(1, 2, figsize=(11, 0.27 * len(keys) + 1.5), sharey=True)
    cols = {"LINK": BLUE, "ETH_": ORANGE, "ADCS": AQUA, "ADCR": YELLOW}
    for i, k in enumerate(keys):
        for ax, n in zip(axs, (0, 1)):
            v = [c[n] for c in g[k].values()]
            ax.plot([min(v), max(v)], [i, i], color=cols[k[0][:4]], lw=4, solid_capstyle="round")
            ax.plot(g[k]["typ"][n], i, "o", color=INK, ms=4, label="Typical corner" if i == 0 else None)
    axs[1].axvline(100, color=LIMIT, lw=2, label="Receiver threshold")
    axs[0].set_yticks(range(len(keys)), [f"{k[0]}  {k[1]:g} Mb/s" for k in keys], fontsize=8.5)
    axs[0].set_ylim(len(keys) - 0.4, -0.6)
    axs[0].set_xlim(0, 100)
    axs[1].set_xlim(0, 1000)
    axs[0].set_xlabel("Eye width, % of the bit")
    axs[1].set_xlabel("Eye height, mV differential")
    axs[0].set_title("Width over the three corners")
    axs[1].set_title("Height over the three corners")
    axs[1].legend(fontsize=9, loc="lower right")
    save(fig, "eyes")


def crosstalk():
    best = {}
    for x in rows("crosstalk_lvds"):
        k = tuple(sorted((x["aggressor"], x["victim"])))
        best[k] = max(best.get(k, 0), num(x["near_end_percent"]))
    it = sorted(best.items(), key=lambda q: q[1])
    fig, ax = plt.subplots(figsize=(11, 3.6))
    ax.barh(range(len(it)), [v for _, v in it], height=0.55, color=BLUE)
    for i, (_, v) in enumerate(it):
        ax.text(v + 0.015, i, f"{v:.2f} %" if v else "under 0.01 %", va="center", fontsize=9)
    ax.set_yticks(range(len(it)), [" / ".join(n.replace("F_", "") for n in k) for k, _ in it], fontsize=9)
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 1.45)
    ax.set_xlabel("Near-end crosstalk, % of the aggressor's swing")
    ax.set_title("LVDS pairs that run side by side")
    save(fig, "crosstalk_lvds")


def launch():
    g = defaultdict(list)
    for x in rows("connector_launch"):
        g[x["port"]].append((num(x["f_ghz"]), num(x["s11_db"])))
    fig, ax = plt.subplots(figsize=(11, 4.2))
    for p, lab, col, mk in (("J961", "J961, VHF/UHF antenna", BLUE, "o"), ("J901_1", "J901 port 1", ORANGE, "s"),
                            ("J901_2", "J901 port 2", AQUA, "^"), ("J903_2", "J903 port 2", YELLOW, "D")):
        ax.plot(*zip(*g[p]), marker=mk, ms=7, mec="white", color=col, label=lab)
    ax.axhline(-14, color=LIMIT, lw=1.5)
    ax.text(0.42, -13.4, "Design target, −14 dB", fontsize=9)
    ax.set_xlim(0.4, 3.2)
    ax.set_xlabel("Frequency, GHz")
    ax.set_ylabel("Reflection S11, dB")
    ax.set_title("HFM connector and its board leg")
    ax.legend(fontsize=9, loc="lower right")
    save(fig, "connector_launch")


def thermal():
    r = rows("thermal_g4")[::-1]
    fig, ax = plt.subplots(figsize=(11, 3.6))
    for i, x in enumerate(r):
        ax.barh(i, num(x["worst_c"]) - 56, left=56, height=0.55, color=BLUE)
        ax.text(num(x["worst_c"]) + (1.0 if x["limit_c"] else 0.4), i, f"{num(x['worst_c']):.1f} °C", va="center", fontsize=9)
        if x["limit_c"]:
            ax.plot([num(x["limit_c"])] * 2, [i - 0.38, i + 0.38], color=LIMIT, lw=3, label="Junction limit" if x["part"].startswith("K26") else None)
    ax.set_yticks(range(len(r)), [x["part"] for x in r])
    ax.grid(axis="y", visible=False)
    ax.set_xlim(56, 106)
    ax.set_xlabel("Temperature, °C (the axis starts at the 56 °C outside the housing)")
    ax.set_title("Sealed aluminium housing, no fan, worst-case power, K26 tied to the lid")
    ax.legend(fontsize=9, loc="lower right")
    save(fig, "thermal_g4")


FIGURES = {"emissions_can": emissions, "emissions_conducted": conducted, "bci_can": bci, "housing_shielding": shielding,
           "pdn_impedance": pdn, "eyes": eyes, "crosstalk_lvds": crosstalk, "connector_launch": launch, "thermal_g4": thermal}

if __name__ == "__main__":
    for n in sys.argv[1:] or FIGURES:
        FIGURES[n]()
