#!/usr/bin/env python3
"""
PSU board: LTspice transient verification of the U1 (LTC4364-2) surge stopper, input TVS clamp,
Q1/Q2 pass/ideal-diode MOSFETs, input filter, and R4/D5 VCC clamp across ISO 16750-2 and
ISO 7637-2 vehicle events.

Uses ADI's built-in LTC4364-2.sub macromodel in LTspice batch mode (-b).
Writes docs/sim/psu_ltc4364.json and docs/sim/psu_ltc4364.png.

Usage:  py _work/psu/psu_ltc4364_ltspice.py
"""
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_JSON = os.path.join(ROOT, "docs", "sim", "psu_ltc4364.json")
OUT_PNG = os.path.join(ROOT, "docs", "sim", "psu_ltc4364.png")

T_EVENT = 0.020  # 20 ms pre-settle before transient starts

# Input power seen by LM5177 from PSU_SPEC section 4.1 (52.1 W / 0.953 worst, 22.8 W / 0.96 typ)
P_IN_MAX = 54.7
P_IN_TYP = 23.8


def find_ltspice():
    """Locate LTspice.exe in standard ADI installation paths or PATH."""
    candidates = [
        shutil.which("LTspice.exe"),
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "ADI", "LTspice", "LTspice.exe"),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "ADI", "LTspice", "LTspice.exe"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    raise FileNotFoundError("LTspice.exe not found in PATH or standard ADI install directories")


def parse_ltspice_raw(raw_path):
    """Parse LTspice binary .raw file (UTF-16LE or ASCII header, float64 time + float32 data)."""
    with open(raw_path, "rb") as fh:
        blob = fh.read()

    # Detect UTF-16LE header vs ASCII header
    marker_utf16 = "Binary:\n".encode("utf-16-le")
    idx = blob.find(marker_utf16)
    if idx != -1:
        header_bytes = blob[:idx]
        # Advance past UTF-16LE "Binary:\n" (and optional CR)
        hdr_text = header_bytes.decode("utf-16-le", errors="replace")
        data_offset = idx + len(marker_utf16)
        # Some LTspice builds write Binary:\r\n in UTF-16LE
        marker_crlf = "Binary:\r\n".encode("utf-16-le")
        idx_cr = blob.find(marker_crlf)
        if idx_cr != -1 and idx_cr <= idx:
            hdr_text = blob[:idx_cr].decode("utf-16-le", errors="replace")
            data_offset = idx_cr + len(marker_crlf)
    else:
        marker_asc = b"Binary:\n"
        idx = blob.find(marker_asc)
        if idx == -1:
            raise ValueError(f"Binary marker not found in {raw_path}")
        hdr_text = blob[:idx].decode("ascii", errors="replace")
        data_offset = idx + len(marker_asc)

    n_vars = 0
    n_pts = 0
    in_vars = False
    var_names = []
    for raw_line in hdr_text.splitlines():
        line = raw_line.strip()
        if line.startswith("No. Variables:"):
            n_vars = int(line.split(":", 1)[1].strip())
        elif line.startswith("No. Points:"):
            n_pts = int(line.split(":", 1)[1].strip())
        elif line == "Variables:":
            in_vars = True
        elif in_vars:
            parts = line.split()
            if len(parts) >= 2 and parts[0].isdigit():
                var_names.append(parts[1])
            if len(var_names) >= n_vars:
                in_vars = False

    if n_vars == 0 or n_pts == 0 or len(var_names) != n_vars:
        raise ValueError(f"Invalid RAW header in {raw_path}: vars={n_vars} pts={n_pts} parsed={len(var_names)}")

    rec_fmt = "<d" + "f" * (n_vars - 1)
    rec_size = struct.calcsize(rec_fmt)
    payload = blob[data_offset:]
    expected = n_pts * rec_size
    if len(payload) < expected:
        n_pts = len(payload) // rec_size
    if n_pts == 0:
        raise ValueError(f"Empty binary payload in {raw_path}")

    arr = np.frombuffer(payload[: n_pts * rec_size], dtype=np.dtype([
        ("t", "<f8"),
        *[(f"v{i}", "<f4") for i in range(1, n_vars)],
    ]))
    out = {var_names[0].lower(): np.abs(arr["t"].astype(np.float64))}
    for i in range(1, n_vars):
        out[var_names[i].lower()] = arr[f"v{i}"].astype(np.float64)
    return out


def case_definitions():
    """Return list of (name, title, p_load, t_stop, v0, source_spice_lines)."""
    te = T_EVENT
    # Load Dump A: 13.5 V -> 87 V (5 ms rise), exponential decay tau = 400 ms / ln(10) = 0.173718 s
    # Ri = 1.0 ohm while V_alt > 20 V (about 0.453 s from peak), 10 mohm before/after
    tau_lda = 0.400 / math.log(10.0)
    lda_src = [
        f"B_VS VS_SRC 0 V = (time < {te}) ? 13.5 : ((time < {te + 0.005}) ? (13.5 + (87.0 - 13.5)*(time - {te})/0.005) : (13.5 + (87.0 - 13.5)*exp(-(time - {te + 0.005})/{tau_lda:.6f})))",
        f"R_RI VS_SRC V_HARN R = (time >= {te} & time <= {te + 0.453}) ? 1.0 : 0.01",
    ]
    # Load Dump B: 13.5 V -> 35 V clamped (5 ms rise), held 400 ms, Ri = 0.5 ohm during dump
    ldb_src = [
        f"V_VS VS_SRC 0 PWL(0 13.5 {te} 13.5 {te + 0.005} 35.0 {te + 0.405} 35.0 {te + 0.410} 13.5)",
        f"R_RI VS_SRC V_HARN R = (time >= {te} & time <= {te + 0.410}) ? 0.5 : 0.01",
    ]
    # ISO 7637-2 Pulse 2a: +112 V, td = 50 us, tr = 1 us, Ri = 2.0 ohm during pulse
    tau_2a = 50e-6 / math.log(10.0)
    p2a_src = [
        f"B_VS VS_SRC 0 V = (time < {te}) ? 13.5 : ((time < {te + 1e-6}) ? (13.5 + 112.0*(time - {te})/1e-6) : (13.5 + 112.0*exp(-(time - {te + 1e-6})/{tau_2a:.9e})))",
        f"R_RI VS_SRC V_HARN R = (time >= {te} & time <= {te + 250e-6}) ? 2.0 : 0.01",
    ]
    # ISO 7637-2 Pulse 1: -150 V, td = 2 ms, tr = 1 us, Ri = 10 ohm during pulse, then disconnected 200 ms
    tau_p1 = 2e-3 / math.log(10.0)
    p1_src = [
        f"B_VS VS_SRC 0 V = (time < {te}) ? 13.5 : ((time < {te + 1e-6}) ? (-150.0*(time - {te})/1e-6) : ((time < {te + 0.010}) ? (-150.0*exp(-(time - {te + 1e-6})/{tau_p1:.9e})) : ((time < {te + 0.200}) ? 0.0 : 13.5)))",
        f"R_RI VS_SRC V_HARN R = (time < {te}) ? 0.01 : ((time <= {te + 0.010}) ? 10.0 : ((time < {te + 0.200}) ? 1e6 : 0.01))",
    ]
    # Hot reverse battery: +13.5 V -> -14.0 V in 1 ms, Ri = 0.05 ohm
    rev_hot_src = [
        f"V_VS VS_SRC 0 PWL(0 13.5 {te} 13.5 {te + 0.001} -14.0)",
        "R_RI VS_SRC V_HARN 0.05",
    ]
    # Cold reverse battery: 0 V -> -14.0 V in 1 ms, Ri = 0.05 ohm
    rev_cold_src = [
        f"V_VS VS_SRC 0 PWL(0 0.0 {te} 0.0 {te + 0.001} -14.0)",
        "R_RI VS_SRC V_HARN 0.05",
    ]

    return [
        ("load_dump_a_max", "Load Dump A (87 V, worst)", P_IN_MAX, te + 0.500, 13.5, lda_src),
        ("load_dump_a_typ", "Load Dump A (87 V, typ)", P_IN_TYP, te + 0.500, 13.5, lda_src),
        ("load_dump_b_max", "Load Dump B (35 V, worst)", P_IN_MAX, te + 0.450, 13.5, ldb_src),
        ("pulse2a_max", "ISO 7637-2 Pulse 2a (+112 V)", P_IN_MAX, te + 0.005, 13.5, p2a_src),
        ("pulse1_max", "ISO 7637-2 Pulse 1 (-150 V)", P_IN_MAX, te + 0.220, 13.5, p1_src),
        ("reverse_hot_max", "Reverse battery (+13.5 -> -14 V)", P_IN_MAX, te + 0.040, 13.5, rev_hot_src),
        ("reverse_cold", "Cold reverse battery (0 -> -14 V)", 0.0, te + 0.040, 0.0, rev_cold_src),
    ]


def build_netlist(name, p_load, t_stop, v0, source_lines):
    """Build complete LTspice netlist matching psu_spec.py / psu_params.py."""
    ic_line = f".ic V(VBAT)={v0} V(VS)={v0} V(B0)={v0} V(B)={v0} V(VIN)={v0} V(VCC_LTC)={max(v0 - 0.5, 0.0)} V(V12)={12.0 if v0 > 6.0 else 0.0}"
    if v0 == 0.0:
        ic_line = ".ic V(VBAT)=0 V(VS)=0 V(B0)=0 V(B)=0 V(VIN)=0 V(VCC_LTC)=0 V(V12)=0"

    lines = [
        f"* PSU C6 verification: {name}",
        ".lib LTC4364-2.sub",
        "",
        "* Models from psu_spec.py / psu_params.py",
        ".model IPB048N15N5_FIT VDMOS(Vto=3.4 Rd=2.4m Rs=2.4m Kp=120 Cgs=4.5n Cgdmax=1.5n Cgdmin=50p Cjo=1.2n Rb=2m)",
        ".model BSC040N10NS5_FIT VDMOS(Vto=3.0 Rd=2.0m Rs=2.0m Kp=140 Cgs=4.0n Cgdmax=1.2n Cgdmin=40p Cjo=1.0n Rb=2m)",
        ".model SMCJ100A_MOD D(Is=1n Rs=0.10 N=1.5 Bv=111.0 Ibv=1m)",
        ".model SMCJ24A_MOD D(Is=1n Rs=0.25 N=1.5 Bv=26.7 Ibv=1m)",
        ".model SMAJ51A_MOD D(Is=1n Rs=1.0 N=1.5 Bv=56.7 Ibv=1m)",
        ".model BZT52C15_MOD D(Is=1n Rs=15.0 N=1.5 Bv=15.0 Ibv=5m)",
        ".model BAS21_MOD D(Is=83.5p N=1.29 Rs=0.562 Cjo=2.5p Bv=250 Ibv=100u)",
        "",
        "* Source and vehicle harness (1 m 16 AWG each way + XT30)",
        *source_lines,
        "L_HARN V_HARN VBAT 2u Rser=28.4m",
        "",
        "* Input TVS clamp D1 + D2 (opposed) and fast pulse caps C4 || C5",
        "D1 TVS_MID VBAT SMCJ100A_MOD",
        "D2 TVS_MID 0 SMCJ24A_MOD",
        "C45 VBAT 0 200n",
        "",
        "* U1 LTC4364-2 pass FET Q1 (HGATE) and ideal-diode FET Q2 (DGATE)",
        "MQ1 VBAT HG VS VS IPB048N15N5_FIT",
        "MQ2 B0 DG VS VS BSC040N10NS5_FIT",
        "D6 VS HG BZT52C15_MOD",
        "D7 VS DG BZT52C15_MOD",
        "C3 HG 0 10n",
        "",
        "* LTC4364-2 VCC ORing (D3 from VBAT, D4 from +12V), R4 surge resistor, D5 clamp, C1",
        "D3 VBAT VCC_OR BAS21_MOD",
        "D4 V12 VCC_OR BAS21_MOD",
        "R4 VCC_OR VCC_LTC 1k",
        "D5 0 VCC_LTC SMAJ51A_MOD",
        "C1 VCC_LTC 0 100n",
        "",
        "* Dividers, fault timer, and FLT pull-up",
        "R5 VBAT UV 140k",
        "R6 UV 0 100k",
        "R7 B0 FB_LTC 374k",
        "R8 FB_LTC 0 10k",
        "C2 TMR 0 4.7u",
        "R9 V12 FLT_LTC 2.2k",
        "",
        "* LTC4364-2 instance (pin order from LTC4364-2.asy)",
        "* OUT SENSE DGATE SOURCE HGATE VCC _SHDN UV OV GND _FLT ENOUT TMR FB",
        "XU1 B0 B0 DG VS HG VCC_LTC SHDN_NC UV 0 0 FLT_LTC ENOUT_NC TMR FB_LTC LTC4364-2",
        "R_SHDN SHDN_NC 0 100Meg",
        "R_ENOUT ENOUT_NC 0 100Meg",
        "",
        "* Input filter: B0 -> L3 -> B -> L2 -> R2 -> VIN",
        "C6 B0 0 47u Rser=0.65",
        "C78 B0 0 6.58u",
        "C910 B0 0 200n",
        "L3 B0 B 0.47u Rser=0.88m",
        "C1112 B 0 6.58u",
        "L2 B B2 1.0u Rser=1.5m",
        "R2 B2 VIN 3m",
        "C1316 VIN 0 13.16u",
        "C1718 VIN 0 200u Rser=0.175",
        "C19 VIN 0 100n",
        "",
        "* Downstream LM5177 constant-power input load + 12V BIAS/OR rail (UVLO 3.0 V)",
        f"B_LOAD VIN 0 I = ({p_load:.4f} / max(V(VIN), 2.5)) * 0.5*(1 + tanh((V(VIN) - 3.0)/0.15))",
        "B_V12 V12 0 V = 12.0 * 0.5*(1 + tanh((V(VIN) - 3.0)/0.15))",
        "C_V12 V12 0 1u",
        "",
        ic_line,
        ".options plotwinsize=0 reltol=1e-3 abstol=1e-9 vntol=1e-5",
        f".tran 0 {t_stop:.6f} 0 50u",
        ".save V(VBAT) V(VS) V(B0) V(VIN) V(VCC_LTC) V(TMR) V(FLT_LTC) V(HG) V(DG) I(L_HARN) I(L3) I(R4) I(D1) I(D5)",
        ".end",
    ]
    return "\n".join(lines) + "\n"


def run_case(ltspice_exe, work_dir, name, title, p_load, t_stop, v0, source_lines):
    cir_path = os.path.join(work_dir, f"{name}.cir")
    raw_path = os.path.join(work_dir, f"{name}.raw")
    log_path = os.path.join(work_dir, f"{name}.log")
    with open(cir_path, "w", encoding="ascii") as fh:
        fh.write(build_netlist(name, p_load, t_stop, v0, source_lines))

    proc = subprocess.run([ltspice_exe, "-b", cir_path], cwd=work_dir, capture_output=True, text=True, timeout=180)
    if proc.returncode != 0 or not os.path.isfile(raw_path):
        log_tail = ""
        if os.path.isfile(log_path):
            log_tail = open(log_path, encoding="latin-1", errors="replace").read()[-1200:]
        raise RuntimeError(f"LTspice failed for {name} (rc={proc.returncode}):\n{log_tail}")

    raw = parse_ltspice_raw(raw_path)
    t = raw["time"]
    vbat = raw["v(vbat)"]
    b0 = raw["v(b0)"]
    vin = raw["v(vin)"]
    vcc = raw["v(vcc_ltc)"]
    tmr = raw["v(tmr)"]
    flt = raw["v(flt_ltc)"]
    ih = raw["i(l_harn)"]
    il3 = raw["i(l3)"]
    ir4 = raw["i(r4)"]
    id1 = raw["i(d1)"]

    # Compute component stresses during the event window (t >= T_EVENT)
    mask = t >= T_EVENT
    te = t[mask]
    dt = np.diff(te)
    # Current through Q1 is i(L3) + i_C(B0) ~ ih - i(D1) - i_C45 - i_div; use ih - id1
    iq1 = ih - id1
    pq1 = np.maximum(0.0, (vbat - raw["v(vs)"]) * iq1)
    pr4 = (ir4 ** 2) * 1000.0
    ptvs = np.abs(vbat * id1)

    q1_e = float(np.sum(0.5 * (pq1[mask][1:] + pq1[mask][:-1]) * dt))
    r4_e = float(np.sum(0.5 * (pr4[mask][1:] + pr4[mask][:-1]) * dt))
    tvs_e = float(np.sum(0.5 * (ptvs[mask][1:] + ptvs[mask][:-1]) * dt))

    # 1 ms sliding window average Q1 power for SOA comparison
    q1_1ms_avg = float(pq1[mask].max())
    if len(te) > 2 and (te[-1] - te[0]) > 1e-3:
        grid = np.arange(te[0], te[-1], 1e-3)
        if len(grid) > 2:
            cum = np.concatenate([[0.0], np.cumsum(0.5 * (pq1[mask][1:] + pq1[mask][:-1]) * dt)])
            e_grid = np.interp(grid, te, cum)
            q1_1ms_avg = float(np.max(np.diff(e_grid)) / 1e-3)

    # Reverse current into input during negative events
    q2_rev_min_ma = float(np.min(il3[mask]) * 1e3)

    # Ratings check
    issues = []
    if float(vbat[mask].max()) > 150.0:
        issues.append("Q1_VDS")
    if float(vcc[mask].max()) > 100.0 or float(vbat[mask].min()) < -40.0:
        issues.append("LTC4364_ABS")
    if float(b0[mask].max()) > 60.0:
        issues.append("LM5177_VIN")
    if "load_dump_a" in name and float(tmr[mask].max()) >= 1.25:
        issues.append("TMR_TRIP")
    if "reverse" in name and float(b0[mask].min()) < -0.3:
        issues.append("REV_LEAK")
    if float(ptvs[mask].max()) > 1500.0:
        issues.append("TVS_PEAK")

    summary = {
        "title": title,
        "p_load_W": p_load,
        "vbat_min_V": round(float(vbat[mask].min()), 3),
        "vbat_max_V": round(float(vbat[mask].max()), 3),
        "b0_min_V": round(float(b0[mask].min()), 3),
        "b0_max_V": round(float(b0[mask].max()), 3),
        "vin_min_V": round(float(vin[mask].min()), 3),
        "vin_max_V": round(float(vin[mask].max()), 3),
        "vcc_max_V": round(float(vcc[mask].max()), 3),
        "tmr_max_V": round(float(tmr[mask].max()), 4),
        "flt_min_V": round(float(flt[mask].min()), 3),
        "q1_peak_W": round(float(pq1[mask].max()), 2),
        "q1_1ms_avg_W": round(q1_1ms_avg, 2),
        "q1_energy_J": round(q1_e, 3),
        "r4_peak_W": round(float(pr4[mask].max()), 3),
        "r4_energy_mJ": round(r4_e * 1e3, 2),
        "tvs_peak_W": round(float(ptvs[mask].max()), 2),
        "tvs_energy_mJ": round(tvs_e * 1e3, 2),
        "q2_rev_min_mA": round(q2_rev_min_ma, 2),
        "issues": issues,
        "status": "FAIL" if issues else "PASS",
    }
    trace = {
        "t_ms": (t - T_EVENT) * 1e3,
        "vbat": vbat,
        "b0": b0,
        "vcc": vcc,
        "tmr": tmr,
        "pq1": pq1,
    }
    return summary, trace


def make_plot(results, traces):
    plot_keys = [
        "load_dump_a_max",
        "load_dump_b_max",
        "pulse2a_max",
        "pulse1_max",
        "reverse_hot_max",
        "reverse_cold",
    ]
    fig, axs = plt.subplots(2, 3, figsize=(16, 8.2))
    for ax, key in zip(axs.flat, plot_keys):
        tr = traces[key]
        sm = results[key]
        m = tr["t_ms"] >= -2.0
        tm = tr["t_ms"][m]
        ax.plot(tm, tr["vbat"][m], color="#888888", lw=1.1, label="VBAT (input)")
        ax.plot(tm, tr["b0"][m], color="#d6604d", lw=1.5, label="B0 (after U1)")
        ax.plot(tm, tr["vcc"][m], color="#2166ac", lw=1.1, ls="--", label="VCC_LTC (D5 clamp)")
        ax.set_title(f"{sm['title']} [{sm['status']}]", fontsize=9.5)
        ax.set_xlabel("Time from event (ms)")
        ax.set_ylabel("Voltage (V)")
        ax.grid(alpha=0.3)

        ax2 = ax.twinx()
        ax2.plot(tm, tr["tmr"][m], color="#1b7837", lw=1.0, ls=":", label="TMR (V)")
        ax2.set_ylabel("TMR (V)", color="#1b7837", fontsize=8.5)
        ax2.set_ylim(-0.05, 1.45)
        ax2.tick_params(axis="y", colors="#1b7837", labelsize=8)

    axs.flat[0].legend(fontsize=7.5, loc="upper right")
    fig.suptitle("PSU C6: LTC4364-2 LTspice 26.2.1 verification (ADI macromodel, worst load)", fontsize=12)
    fig.tight_layout()
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    fig.savefig(OUT_PNG, dpi=140)
    plt.close(fig)


def main():
    ltspice_exe = find_ltspice()
    ver_note = "LTspice batch (-b), ADI LTC4364-2.sub macromodel"
    results = {}
    traces = {}
    with tempfile.TemporaryDirectory(prefix="psu_c6_") as work_dir:
        for name, title, p_load, t_stop, v0, source_lines in case_definitions():
            summary, trace = run_case(ltspice_exe, work_dir, name, title, p_load, t_stop, v0, source_lines)
            results[name] = summary
            traces[name] = trace
            print(
                f"{name:16s} [{summary['status']}] "
                f"VBAT {summary['vbat_min_V']:6.1f}..{summary['vbat_max_V']:5.1f} V | "
                f"B0 {summary['b0_min_V']:5.2f}..{summary['b0_max_V']:5.2f} V | "
                f"VCC_max {summary['vcc_max_V']:5.2f} V | "
                f"TMR_max {summary['tmr_max_V']:5.3f} V | "
                f"Q1 {summary['q1_peak_W']:5.1f} W / {summary['q1_energy_J']:4.2f} J | "
                f"R4 {summary['r4_peak_W']:5.3f} W / {summary['r4_energy_mJ']:5.1f} mJ | "
                f"TVS {summary['tvs_peak_W']:6.1f} W / {summary['tvs_energy_mJ']:5.1f} mJ"
            )

    payload = {
        "model": ver_note,
        "p_in_max_W": P_IN_MAX,
        "p_in_typ_W": P_IN_TYP,
        "cases": results,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
    make_plot(results, traces)
    print(f"Wrote {OUT_JSON} and {OUT_PNG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
