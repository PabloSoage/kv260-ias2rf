#!/usr/bin/env python3
"""
PSU board: small-signal stability of the LM5177 voltage loop, component-tolerance corners,
closed-loop load-step transient response, and input filter (Middlebrook).

1. Voltage loop, peak current mode (Ridley's model, as TI's own design equations assume: SNVSBU4F eq. 3-10):
     buck:  Gvc = (Ro / Ri) (1 + s/wz) / (1 + s/wp) Fh(s),                       wp = 1/(Ro C)
     boost: Gvc = (Ro (1-D) / (2 Ri)) (1 + s/wz)(1 - s/wrhp) / (1 + s/wp) Fh(s),  wp = 2/(Ro C),
            wrhp = Ro (1-D)^2 / L
     Fh = 1 / (1 + s/(wn Qp) + s^2/wn^2), wn = pi fsw, Qp = 1 / (pi (mc (1 - D') - 0.5)); Ri = A_CS R_CS
     compensator: gm (R_FBB / (R_FBB + R_FBT)) [(R_COMP + 1/(s C_COMP)) || 1/(s C_PCOMP)]
   at every input voltage (4.3 to 48 V) and load (1 W to the maximum): crossover, phase and gain margin,
   plus tolerance corners (L +-20%, COUT_EFF +-20%, COUT_ESR x1/x2).
2. Closed-loop load-step response via Z_cl(s) = Z_ol(s) / (1 + T(s)) and causal IFFT.
3. Input filter (Middlebrook): the filter's output impedance seen by the converter (L2 with the bulk on node B,
   its 0.1 ohm ESR the damping, and the harness) against the converter's negative input impedance V^2 / P.

Writes docs/sim/psu_loop.json, docs/sim/psu_loop.png, and docs/sim/psu_load_step.png.

Usage:  py _work/psu/psu_loop.py
"""
import json
import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import psu_params as P                                    # noqa: E402
import psu_design as D                                    # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_JSON = os.path.join(ROOT, "docs", "sim", "psu_loop.json")
OUT_PNG = os.path.join(ROOT, "docs", "sim", "psu_loop.png")
OUT_STEP_PNG = os.path.join(ROOT, "docs", "sim", "psu_load_step.png")
F = np.logspace(1, np.log10(2e5), 1500)


def loop_tf(vin, pout, v, comp, freqs, L=None, c_eff=None, esr=None):
    """Return (mode, t_complex, z_ol_complex, dc_slope_coeff) over freqs (Hz)."""
    s = 2j * math.pi * freqs
    vout = P.VOUT
    ro = vout ** 2 / pout
    l_val = v["L"] if L is None else L
    c = D.COUT_EFF if c_eff is None else c_eff
    esr_val = D.COUT_ESR if esr is None else esr
    ri = P.LM5177["a_cs"] * v["R_CS"]
    fsw = v["fsw"]
    wn = math.pi * fsw
    mode = D.mode_of(vin, vout)
    wz = 1 / (esr_val * c)
    # slope compensation: the eq. 11 resistor gives half the dead-beat ramp; dead-beat is Se = Sf (falling slope)
    if mode == "boost" or mode == "buck-boost":
        d = max(1 - vin / vout, 0.05)
        sn = vin / l_val
    else:
        d = vout / vin
        sn = (vin - vout) / l_val
    se = 0.5 * vout / l_val                       # [E] a fixed ramp: half the buck dead-beat slope at 12 V
    mc = 1 + se / sn
    dp = (1 - d)
    qp = 1 / (math.pi * (mc * dp - 0.5)) if mc * dp > 0.5 else 10.0
    fh = 1 / (1 + s / (wn * qp) + (s / wn) ** 2)
    if mode == "buck":
        gvc = (ro / ri) * (1 + s / wz) / (1 + s * ro * c) * fh
        ro_eff = ro
        gvc_dc = ro / ri
    else:
        wrhp = ro * (1 - d) ** 2 / l_val
        gvc = (ro * (1 - d) / (2 * ri)) * (1 + s / wz) * (1 - s / wrhp) / (1 + s * ro * c / 2) * fh
        ro_eff = ro / 2.0
        gvc_dc = ro * (1 - d) / (2 * ri)
    k = v["R_FBB"] / (v["R_FBB"] + v["R_FBT"])
    zc1 = comp["R_COMP"] + 1 / (s * comp["C_COMP"])
    zc = 1 / (1 / zc1 + s * comp["C_PCOMP"])
    t = P.LM5177["gm_ea"] * k * zc * gvc
    z_ol = 1.0 / (1.0 / ro_eff + 1.0 / (esr_val + 1.0 / (s * c)))
    # lim_{s->0} Z_cl(s) / s = Ro_eff / (gm_ea * k * gvc_dc / (C_COMP + C_PCOMP))
    zcl_over_s_dc = ro_eff * (comp["C_COMP"] + comp["C_PCOMP"]) / (P.LM5177["gm_ea"] * k * gvc_dc)
    return mode, qp, t, z_ol, zcl_over_s_dc


def loop(vin, pout, v, comp, L=None, c_eff=None, esr=None):
    mode, qp, t, _, _ = loop_tf(vin, pout, v, comp, F, L=L, c_eff=c_eff, esr=esr)
    mag = 20 * np.log10(np.abs(t))
    ph = np.unwrap(np.angle(t)) * 180 / math.pi
    i = np.where(np.diff(np.sign(mag)) < 0)[0]
    fc = float(F[i[0]]) if len(i) else None
    pm = float(180 + ph[i[0]]) if len(i) else None
    j = np.where(np.diff(np.sign(ph + 180)) < 0)[0]
    gm_db = float(-mag[j[0]]) if len(j) else None
    return {"mode": mode, "fc_Hz": fc, "phase_margin_deg": pm, "gain_margin_dB": gm_db, "Qp": qp}, mag, ph


def load_step_response(vin, i_lo, i_hi, v, comp, tr_us=10.0):
    """Closed-loop Vout(t) response to a current step i_lo -> i_hi (10-90% rise time tr_us)."""
    p_hi = P.VOUT * i_hi
    di = i_hi - i_lo
    dt = 1e-6
    n = 16384
    freqs = np.fft.rfftfreq(n, d=dt)
    t_axis = np.arange(n) * dt
    # Finite-risetime step: i(t) = di * (1 - exp(-t/tau)), tau = tr / ln(9) (~10-90% = tr)
    tau = (tr_us * 1e-6) / math.log(9.0)

    f_pos = freqs[1:]
    mode, _, t_pos, z_ol_pos, zcl_over_s_dc = loop_tf(vin, p_hi, v, comp, f_pos)
    z_cl_pos = z_ol_pos / (1.0 + t_pos)
    s_pos = 2j * math.pi * f_pos
    i_step_pos = di * (1.0 / tau) / (s_pos * (s_pos + 1.0 / tau))

    spec = np.zeros(len(freqs), dtype=np.complex128)
    spec[0] = -di * zcl_over_s_dc
    spec[1:] = -z_cl_pos * i_step_pos

    dv = np.fft.irfft(spec, n=n) * (1.0 / dt)
    vout_t = P.VOUT + dv
    # Keep first 4 ms (causal window; settles well before 16.384 ms)
    n_win = int(4e-3 / dt)
    t_win = t_axis[:n_win] * 1e3
    v_win = vout_t[:n_win]
    dv_win = dv[:n_win]

    vmin = float(v_win.min())
    vmax = float(v_win.max())
    undershoot_mv = float(max(0.0, (P.VOUT - vmin) * 1e3))
    overshoot_mv = float(max(0.0, (vmax - P.VOUT) * 1e3))
    tol_v = 0.01 * P.VOUT  # 1% settling band (120 mV)
    outside = np.where(np.abs(dv_win) > tol_v)[0]
    t_settle_ms = float(t_win[outside[-1]]) if len(outside) else 0.0
    return {
        "mode": mode,
        "i_lo_A": float(i_lo),
        "i_hi_A": float(i_hi),
        "di_A": float(di),
        "vout_min_V": vmin,
        "vout_max_V": vmax,
        "undershoot_mV": undershoot_mv,
        "overshoot_mV": overshoot_mv,
        "settle_1pct_ms": t_settle_ms,
    }, t_win, v_win


def input_filter(vin, pout):
    """Output impedance of the input network seen from the LM5177's VIN (node C), and |Zin| = V^2 / P."""
    s = 2j * math.pi * F
    import psu_transient as T
    z_src = P.R_HARNESS + T.R_M + s * T.L_H
    z_b = 1 / (s * T.C_BC + 1 / (T.ESR_E + 1 / (s * T.C_E)) + 1 / z_src)
    z_l2 = T.R_L2 + s * T.L2
    z_out = 1 / (s * T.C_C + 1 / (T.ESR_EC + 1 / (s * T.C_EC)) + 1 / (z_b + z_l2))
    zin = vin ** 2 / pout
    return np.abs(z_out), zin


def main():
    v = D.values()
    comp = D.compensation(v)
    res = {"compensation": comp, "cases": {}, "corners": {}, "load_steps": {}}
    loads = {"1 W": 1.0, "typ": D.P.P_ADAPTER["typ"] + D.P.P_KV260["typ"],
             "max": P.VOUT * (P.I_ADAPTER_MAX + P.I_KV_LIMIT)}
    fig, ax = plt.subplots(1, 3, figsize=(17, 5))
    worst_pm = 999.0
    worst_gm = 999.0
    for vin in (4.3, 6.0, 9.0, 13.5, 16.0, 24.0, 36.0, 48.0):
        for ln, p in loads.items():
            r, mag, ph = loop(vin, p, v, comp)
            res["cases"][f"{vin} V {ln}"] = r
            if r["phase_margin_deg"] is not None:
                worst_pm = min(worst_pm, r["phase_margin_deg"])
            if r["gain_margin_dB"] is not None:
                worst_gm = min(worst_gm, r["gain_margin_dB"])
            if ln == "max" and vin in (4.3, 13.5, 48.0):
                ax[0].semilogx(F, mag, lw=1.6, label=f"{vin} V, {p:.0f} W ({r['mode']})")
                ax[1].semilogx(F, ph + 180, lw=1.6, label=f"{vin} V")
    res["worst_phase_margin_deg"] = worst_pm
    res["worst_gain_margin_dB"] = worst_gm

    # Component tolerance corner sweep: L +-20% [V], COUT_EFF +-20% [E], COUT_ESR x1/x2 [E]
    corner_worst_pm = {"pm_deg": 999.0}
    corner_worst_gm = {"gm_dB": 999.0}
    for l_fac in (0.8, 1.0, 1.2):
        for c_fac in (0.8, 1.0, 1.2):
            for esr_fac in (1.0, 2.0):
                for vin in (4.3, 6.0, 9.0, 13.5, 16.0, 24.0, 36.0, 48.0):
                    for ln, p in loads.items():
                        r, _, _ = loop(vin, p, v, comp,
                                       L=v["L"] * l_fac,
                                       c_eff=D.COUT_EFF * c_fac,
                                       esr=D.COUT_ESR * esr_fac)
                        pm = r["phase_margin_deg"]
                        gm = r["gain_margin_dB"]
                        if pm is not None and pm < corner_worst_pm["pm_deg"]:
                            corner_worst_pm = {
                                "pm_deg": pm, "gm_dB": gm, "fc_Hz": r["fc_Hz"],
                                "vin_V": vin, "load": ln, "mode": r["mode"],
                                "L_fac": l_fac, "C_fac": c_fac, "ESR_fac": esr_fac,
                            }
                        if gm is not None and gm < corner_worst_gm["gm_dB"]:
                            corner_worst_gm = {
                                "gm_dB": gm, "pm_deg": pm, "fc_Hz": r["fc_Hz"],
                                "vin_V": vin, "load": ln, "mode": r["mode"],
                                "L_fac": l_fac, "C_fac": c_fac, "ESR_fac": esr_fac,
                            }
    res["corners"] = {
        "worst_phase_margin": corner_worst_pm,
        "worst_gain_margin": corner_worst_gm,
    }

    # Closed-loop load-step transient responses
    i_1w = 1.0 / P.VOUT
    i_typ = loads["typ"] / P.VOUT
    i_max = loads["max"] / P.VOUT
    fig_s, ax_s = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for vin in (4.3, 13.5, 24.0, 48.0):
        s_up, t_w, v_up = load_step_response(vin, i_1w, i_max, v, comp)
        s_tm, _, _ = load_step_response(vin, i_typ, i_max, v, comp)
        s_dn, _, v_dn = load_step_response(vin, i_max, i_1w, v, comp)
        res["load_steps"][f"{vin} V 1W->max"] = s_up
        res["load_steps"][f"{vin} V typ->max"] = s_tm
        res["load_steps"][f"{vin} V max->1W"] = s_dn
        ax_s[0].plot(t_w, v_up, lw=1.5, label=f"{vin} V ({s_up['mode']})")
        ax_s[1].plot(t_w, v_dn, lw=1.5, label=f"{vin} V ({s_dn['mode']})")
    for a, title in ((ax_s[0], f"Load step: {i_1w:.2f} A -> {i_max:.2f} A (10 us rise)"),
                     (ax_s[1], f"Unload step: {i_max:.2f} A -> {i_1w:.2f} A (10 us fall)")):
        a.axhline(12.0, color="k", lw=0.8, ls=":")
        a.axhline(12.4, color="r", lw=0.9, ls="--", label="12.4 V overshoot limit")
        a.set_xlim(0, 2.0)
        a.set_xlabel("Time (ms)")
        a.set_title(title)
        a.grid(alpha=0.3)
        a.legend(fontsize=8)
    ax_s[0].set_ylabel("Vout (V)")
    fig_s.suptitle("PSU board, LM5177: closed-loop load-step response (psu_loop.py)")
    fig_s.tight_layout()
    fig_s.savefig(OUT_STEP_PNG, dpi=140)
    plt.close(fig_s)

    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].set_ylim(-60, 80)
    ax[0].set_title("Voltage loop gain")
    ax[0].set_ylabel("dB")
    ax[1].axhline(45, color="k", lw=0.8, ls="--")
    ax[1].set_ylim(-90, 200)
    ax[1].set_title("Phase + 180 (the margin at crossover)")
    ax[1].set_ylabel("degrees")
    for a in ax[:2]:
        a.set_xlabel("Hz")
        a.grid(alpha=0.3, which="both")
        a.legend(fontsize=8)
    # Middlebrook
    filt = {}
    for vin, p in ((4.3, loads["max"]), (6.0, loads["max"]), (13.5, loads["max"]), (13.5, loads["typ"])):
        zo, zin = input_filter(vin, p / 0.9)
        k = f"{vin} V {p:.0f} W"
        filt[k] = {"zin_ohm": zin, "zout_peak_ohm": float(zo.max()), "f_peak_Hz": float(F[zo.argmax()]),
                   "margin_dB": float(20 * math.log10(zin / zo.max()))}
        ax[2].loglog(F, zo, lw=1.6, label=f"|Zout| filter")
        ax[2].axhline(zin, ls="--", lw=1, color=ax[2].lines[-1].get_color(), label=f"|Zin| conv, {k}")
        break
    for vin, p in ((6.0, loads["max"]), (13.5, loads["max"]), (13.5, loads["typ"])):
        zo, zin = input_filter(vin, p / 0.9)
        k = f"{vin} V {p:.0f} W"
        filt[k] = {"zin_ohm": zin, "zout_peak_ohm": float(zo.max()), "f_peak_Hz": float(F[zo.argmax()]),
                   "margin_dB": float(20 * math.log10(zin / zo.max()))}
        ax[2].axhline(zin, ls="--", lw=1, label=f"|Zin| conv, {k}")
    res["input_filter"] = filt
    ax[2].set_title("Input filter: |Zout| against the converter's |Zin| (Middlebrook)")
    ax[2].set_xlabel("Hz")
    ax[2].set_ylabel("ohm")
    ax[2].grid(alpha=0.3, which="both")
    ax[2].legend(fontsize=7)
    fig.suptitle("PSU board, LM5177: loop stability (psu_loop.py)")
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=140)
    plt.close(fig)
    with open(OUT_JSON, "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    for k, r in res["cases"].items():
        print(f"{k:14s} {r['mode']:10s} fc {r['fc_Hz'] and round(r['fc_Hz'])!s:>6} Hz  PM "
              f"{r['phase_margin_deg'] and round(r['phase_margin_deg'], 1)!s:>6}  GM {r['gain_margin_dB'] and round(r['gain_margin_dB'], 1)!s:>6} dB  Qp {r['Qp']:.2f}")
    print("worst nominal PM", round(worst_pm, 2), "GM", round(worst_gm, 2))
    print("worst corner PM", corner_worst_pm)
    print("worst corner GM", corner_worst_gm)
    for k, s in res["load_steps"].items():
        print(f"step {k:14s} min={s['vout_min_V']:.3f}V max={s['vout_max_V']:.3f}V settle1%={s['settle_1pct_ms']:.3f}ms")


if __name__ == "__main__":
    main()
