# PSU board: vehicle and bench power for the adapter and the KV260

A separate 110 x 70 mm board that takes the car's battery, or any 6 to 36 V bench supply, and feeds both boards of
the module: the adapter through its `J1001`, the KV260 through its `J12`, each by its own cable from one ground.
It replaces the regulated DC-DC converter that [POWER_SPEC](POWER_SPEC.md) section 1.4 asked for in a vehicle: no
module on the market met that specification (section 9), so this board does.

Every number below comes from the scripts in `_work/psu/` and their outputs in `docs/sim/psu_*.json`. `[V]` marks a
data-sheet or standard figure, `[E]` an estimate; where an input can only be estimated, the result is also given at
its bound.

## 1. What it does

| | |
|---|---|
| Input | `J1` (XT30), 6.0 V to start, runs from 2.9 to 48 V (the surge clamp), 60 V on the converter |
| Output | 12.0 V (11.68 to 12.36 V worst case), 5.3 A at most: the adapter's 2.0 A eFuse plus the KV260's 3.0 A one |
| To the adapter | `J2` (JST VH): 2.0 A limit (1.84 to 2.12 A), OVP 14.4 V, UVLO 8.0 V, to its `J1001` |
| To the KV260 | `J3` (JST VH): 3.0 A limit (2.77 to 3.19 A), OVP 14.4 V, UVLO 8.0 V, to its `J12` |
| Efficiency | 96.8 % (typical load) to 97.3 % (worst) at 13.5 V; 92 to 94 % at 6 V |
| Vehicle events | Runs through ISO 7637-2 pulses 2a, 3a, 3b, ISO 16750-2 Load Dump A (87 V) and B, jump start, cranking Levels I, II and IV (section 5) |
| Board | 4 layers, 1.6 mm, 2 oz outer, 110 x 70 mm, all three connectors on one edge |

```
J1 -> D1 SMCJ100A + D2 SMCJ24A (in series, opposed: +111 V / -27 V clamp)
   -> U1 LTC4364-2: Q1 IPB048N15N5 (150 V pass FET, clamps B0 at 48 V), Q2 BSC040N10NS5 (ideal diode)
   -> B0 (47 uF + 2 x 4.7 uF) -> L3 0.47 uH -> B (2 x 4.7 uF) -> L2 1.0 uH -> R2 || R30 3 mOhm (input current limit)
   -> VIN (4 x 4.7 uF + 2 x 100 uF, the filter's damping)
   -> U2 LM5177 four-switch buck-boost: Q3/Q4 BSC0805LS, R1 2 mOhm, L1 2.2 uH, Q5/Q6 BSC026N04LS -> +12V
   -> U3 TPS26631 (2.0 A) -> J2 -> the adapter's J1001
   -> U4 TPS26631 (3.0 A) -> J3 -> the KV260's J12
```

## 2. Why it feeds both boards by their own cables

The adapter's own single entry (KVPWR, [POWER_SPEC](POWER_SPEC.md) section 1.4) sends the KV260's whole return
current across the BM20 ground contacts, because the link (1.3 mOhm) is far lower than the jumper (33 mOhm). With
two cables from this board, both returns meet on its ground and each cable carries its own board's return; the BM20
link carries only the difference of the two cables' drops (`_work/power/ground_offset.py`, `vfe_two_cables`):

| Case, worst currents (adapter 1.13 A, KV260 3.19 A) | Per BM20 contact | Against 0.3 A |
|---|---|---|
| Cables 0.5 m / 0.5 m | 36 mA | Pass |
| Cables 1.0 m / 1.0 m | 38 mA | Pass |
| Cables 0.3 m to the adapter, 2.0 m to the KV260 | 66 mA | Pass |
| The same, one contact at a third of the others' resistance | 178 mA | Pass |
| The KV260 cable's ground open (all its return across the link) | 138 mA | Pass |
| The adapter cable's ground open | 48 mA | Pass |
| At home, an earthed monitor on DisplayPort, 1 V between the earths | 71 mA | Pass |

The single entry through the adapter gave 132 mA in the first case, 352 mA with one contact at a third and 189 mA
with the earthed monitor ([AUDIT_Rev08](AUDIT_Rev08.md) section 6.3). With this board, the adapter's KV260 branch
(`U1010`, `J1004` and their parts) is not needed: section 8.

## 3. Parts, and why each one

| Ref | Part (LCSC) | Why |
|---|---|---|
| `U2` | TI LM5177DCPR (C7425536) | Four-switch buck-boost, 3.5 to 60 V, down to 2.8 V once its BIAS runs from the output, 85 V absolute; 2 A drivers; input average current limiter |
| `Q3`, `Q4` | Infineon BSC0805LS (C534374) | Input half bridge: 100 V, 8.5 mOhm at 4.5 V gate drive (the LM5177 drives at 5 V) |
| `Q5`, `Q6` | Infineon BSC026N04LS (C3039672) | Output half bridge: 40 V, 3.6 mOhm at 4.5 V |
| `L1` | KOHERelec MDA1870-2R2M (C3015590) | 2.2 uH, saturation 35 A against a 29.3 A worst peak limit, 1.8 mOhm, AEC-Q200 |
| `R1` | Ralec RLPL12FEGMR002 (C7463342) | 2 mOhm 1 %, 1225 wide terminal, 3 W: peak current 19.3 / 25 / 29.3 A. Rev09 G6: replaces a 2512 that reached 12.0 years at 1 % failure in the solder-joint fatigue analysis (15-year cold-start collective); 170 years now `[V]`; the Kelvin taps (`CSA`, `CSB` filters) meet its long pads at their inner edges |
| `R2`, `R30` | 2 x Vishay WSLP12066L000FEA (C2090290) in parallel | 6 mOhm 1 %, 1206, 1 W at 70 C each: 3 mOhm, input current 16.3 / 16.7 / 17.2 A. Rev09 G6: replaces a 3 mOhm 2512 (12.0 years); 40.1 years each now `[V]` (routed board rev09 1f8da3b; no part of the board under 15 years, the lowest the 1210 capacitors at 26.5). No 3 mOhm wide-terminal part is stocked at LCSC. Mirrored side by side between `L2` and `C18` (moved 0.6 mm right), the `B2` sense via at equal distance from both |
| `U1` | Analog Devices LTC4364HMS-2 (C580875) | Surge stopper with ideal diode: 4 to 80 V, -40 V reverse, regulates its output during a load dump instead of absorbing it |
| `Q1` | Infineon IPB048N15N5 (C536509) | 150 V, 4.8 mOhm, D2PAK: the pass device; SOA at 40 V about 2.5 A DC at 25 C case [V] |
| `Q2` | Infineon BSC040N10NS5 (C534334) | 100 V, 4 mOhm: reverse input and no back-feed while cranking |
| `D1`, `D2` | SMCJ100A, SMCJ24A (C42371542, C310039) | In series and opposed (as TI's TIDA-01179): clamp at +111 V and -27 V, so the load dump (87 V) is not absorbed and the reverse battery (-14 V) does not conduct |
| `U3`, `U4` | TI TPS26631RGER (C1850273) | Per-output eFuse, 60 V: a converter fault cannot reach either board; same settings as the adapter's own `U1010` |
| `C17`, `C18` | Panasonic EEE-FK1J101P (C128460) | 100 uF 63 V, 0.35 ohm at 100 kHz: the damping that keeps the input filter stable (section 4.3) |

Values from the LM5177 data sheet's own equations (SNVSBU4F section 8.2.2): RT 75 kOhm (400.8 kHz), FB 71.5 k /
6.49 k (12.02 V), SLOPE 54.9 k (eq. 11), CFG 3.83 k (spread spectrum on, hiccup off, current limit on), soft start
47 nF (4.7 ms), EN/UVLO 576 k / 383 k (on at 6.0 V, 5.4 to 6.7 V; off at 3.0 V, 2.9 to 3.1 V), compensation
15.8 k, 15 nF, 120 pF (eq. 3 to 5: 8.6 kHz target against a 25.7 kHz right half plane zero), CSA/CSB filter
2 x 10 ohm and 150 pF (eq. 15). LTC4364: output clamp 374 k / 10 k (48.0 V), UV 140 k / 100 k (3.0 V), timer 4.7 uF.
U3 / U4: ILIM 9.09 k and 6.04 k, UVLO/OVP 316 k / 24.9 k / 30.9 k, dVdT 22 nF.

## 4. Electrical simulations

### 4.1 Steady state (`psu_design.py`, `docs/sim/psu_design.png`)

| VIN | Mode | Worst load 52.1 W: efficiency, loss | Input current | Inductor peak |
|---|---|---|---|---|
| 6.0 V | boost | 91.7 %, 4.71 W | 9.46 A | 11.2 A |
| 9.0 V | boost | 95.5 %, 2.43 W | 6.06 A | 7.3 A |
| 12.0 V | buck-boost | 95.8 %, 2.27 W | 4.53 A | 7.9 A |
| 13.5 V | buck | 97.3 %, 1.46 W | 3.97 A | 5.1 A |
| 24 V | buck | 96.8 %, 1.70 W | 2.24 A | 7.7 A |
| 36 V | buck | 96.1 %, 2.10 W | 1.51 A | 8.9 A |
| 48 V (load dump clamp) | buck | 95.3 %, 2.55 W | 1.09 A | 9.5 A |

Output ripple 2.6 mV at 13.5 V, 26 mV at 6 V (boost). Cranking at the board, with 1 m of 16 AWG each way and the
input path's resistance: Level I (8.0 V) 7.6 V and 7.7 A at the worst load; Level II (4.5 V) 3.7 V and 15.8 A
(under the 16.3 A limit); Level IV (6.0 V) 5.5 V and 10.8 A; Level III (3.0 V) leaves 2.5 V, under the LM5177's
2.9 V floor.

### 4.2 Loop stability and load-step response (`psu_loop.py`, `docs/sim/psu_loop.png`, `docs/sim/psu_load_step.png`)

Peak current mode, Ridley's model as TI's design equations use it, at 4.3 to 48 V and 1 W to the worst load `[V]`/`[E]`: the
lowest nominal phase margin is 57.7 degrees (9.0 V, boost, worst load) and the lowest nominal gain margin is 8.5 dB
(4.3 V, boost, worst load). Crossover 8.6 to 17.6 kHz in boost, 23.2 to 23.4 kHz in buck. Over component-tolerance
corners (`L` +-20 % `[V]`, `COUT_EFF` +-20 % `[E]`, `COUT_ESR` x1/x2 `[E]`), the worst corner (`L` +20 %, `COUT_EFF`
-20 %, `4.3 V` boost, worst load) holds 48.0 degrees phase margin and 5.1 dB gain margin at 12.2 kHz crossover. The
slope ramp is modelled as half the buck dead-beat slope `[E]`; the transition region near VIN = VOUT is the LM5177's
own and is not modelled.

Closed-loop load-step response (`Z_cl(s) = Z_ol(s) / (1 + T(s))`, 10 us edge `[E]`):

| Input | 1 W -> max (0.08 -> 4.34 A): min, 1 % settle | typ -> max (1.90 -> 4.34 A): min, 1 % settle | max -> 1 W (4.34 -> 0.08 A): max, 1 % settle |
|---|---|---|---|
| 4.3 V (boost) | 11.723 V (-277 mV), 0.234 ms | 11.841 V (-159 mV), 0.106 ms | 12.266 V (+266 mV), 0.242 ms |
| 13.5 V (buck) | 11.899 V (-101 mV), < 0.01 ms | 11.942 V (-58 mV), < 0.01 ms | 12.102 V (+102 mV), < 0.01 ms |
| 24.0 V (buck) | 11.898 V (-102 mV), < 0.01 ms | 11.941 V (-59 mV), < 0.01 ms | 12.103 V (+103 mV), < 0.01 ms |
| 48.0 V (buck) | 11.897 V (-103 mV), < 0.01 ms | 11.941 V (-59 mV), < 0.01 ms | 12.104 V (+104 mV), < 0.01 ms |

Worst unload peak (`12.266 V` at 4.3 V) stays below the `12.4 V` transient overshoot limit in [POWER_SPEC.md](POWER_SPEC.md)
and the KV260's `13.2 V` `MP5016` cut-off `[V]`.

![LM5177 load-step response](sim/psu_load_step.png)

### 4.3 Input filter (Middlebrook)

The filter's output impedance seen by the converter peaks at 0.148 ohm (8.7 kHz, the harness and L3 + L2 against the
input capacitors, damped by `C17`/`C18`). The converter's negative input impedance, V^2 / P, is 0.32 ohm at 4.3 V
and the worst load: 6.7 dB of margin there, 12.5 dB at 6 V, 26.6 dB at 13.5 V. Without the two 100 uF dampers the
first layout had -7 dB at 4.3 V (an oscillator during cranking).

### 4.4 Vehicle events (`psu_transient.py`, `docs/sim/psu_transient.png`)

Averaged time-domain model of the whole chain, both boards as constant-power loads that stop below their own
cut-off (the adapter 5.59 V, the KV260 5.48 V), each standard's own waveform and source resistance
(`_work/power/ride_through.py`). A board "runs" (functional status A) if its input never fell below that.

| Event | Typical load: KV260 / adapter | Worst load: KV260 / adapter | Input (A) min..max | After U1 max | +12V min..max | Stress (worst load) |
|---|---|---|---|---|---|---|
| ISO 7637-2 pulse 1 (-150 V, 10 ohm, then 200 ms disconnected) | resets / resets | resets / resets | -30.6..13.9 V | 13.7 V | 7.41..12.03 V | D1+D2 365 W, 0.19 J |
| ISO 7637-2 pulse 2a (+112 V, 2 ohm, 50 us) | runs / runs | runs / runs | 13.2..23.2 V | 22.6 V | 12.00..12.03 V | none |
| ISO 7637-2 pulse 3a (-220 V, 50 ohm, 0.1 us) | runs / runs | runs / runs | 12.8..13.3 V | 13.3 V | 12.00..12.03 V | none |
| ISO 7637-2 pulse 3b (+150 V, 50 ohm, 0.1 us) | runs / runs | runs / runs | 12.8..13.3 V | 13.3 V | 12.00..12.03 V | none |
| ISO 16750-2 Load Dump A (87 V, 1 ohm, 400 ms) | runs / runs | runs / runs | 12.0..85.8 V | 48.2 V | 12.00..12.03 V | Q1 42 W, 2.5 J; timer 0.23 of 1.35 V |
| ISO 16750-2 Load Dump B (35 V suppressed) | runs / runs | runs / runs | 12.2..34.2 V | 34.1 V | 12.00..12.03 V | none |
| Jump start (24 V) | runs / runs | runs / runs | 13.2..23.8 V | 23.8 V | 12.00..12.03 V | none |
| Reverse battery (-14 V) | resets / resets | resets / resets | -14.0..13.2 V | 13.2 V | 7.48..12.03 V | none |
| Cranking Level I (8.0 V) | runs / runs | runs / runs | 7.4..11.6 V | 11.6 V | 12.00..12.03 V | Q1 1 W, 0.5 J |
| Cranking Level II (4.5 V, then 6.5 V for 10 s) | runs / runs | resets / resets | 3.5..11.6 V | 11.6 V | 7.43..12.03 V | Q1 4 W, 18.9 J |
| Cranking Level III (3.0 V) | resets / resets | resets / resets | 3.0..11.6 V | 11.6 V | 7.32..12.03 V | Q1 4 W, 3.3 J |
| Cranking Level IV (6.0 V, 6.5 V for 10 s) | runs / runs | runs / runs | 5.0..11.6 V | 11.6 V | 12.00..12.03 V | Q1 2 W, 11.7 J |
| A short on the KV260 output (`J3`) | resets / runs | resets / runs | 13.3..13.3 V | 13.3 V | 12.00..12.01 V | none |

Notes: ISO 7637-2's generator resistance (Ri) is applied while its pulse lasts; the supply's own (10 mOhm) outside
it. For Load Dump A the alternator's 1 ohm is applied while the dump is above 20 V: a 55 W load cannot be fed through
1 ohm from 13.5 V at all (13.5^2 / 4 = 45 W at best), in any design. Cranking Level II at the worst load resets
both boards because the input current limit (16.3 A) then leaves about 46 W; at the typical load (22.8 W) they run.

### 4.5 Surge stopper SPICE verification (`psu_ltc4364_ltspice.py`, `docs/sim/psu_ltc4364.png`, `docs/sim/psu_ltc4364.json`)

Batch LTspice 26.2.1 check using Analog Devices' `LTC4364-2.sub` macromodel, the board's `D1`+`D2` (`SMCJ100A`+`SMCJ24A`)
clamp, `R4`/`D5` (`SMAJ51A`) `VCC` clamp, `R5`/`R6` `UV`, `R7`/`R8` `FB`, `C2` `4.7 uF` `TMR`, `L3`/`L2` input filter,
fitted `IPB048N15N5` (`Q1`) / `BSC040N10NS5` (`Q2`) VDMOS models `[E]`, and a constant-power `LM5177` load (`54.7 W`
worst, `23.8 W` typical `[V]`):

| Event | `VBAT` min..max | `B0` min..max | `VCC_LTC` max | `TMR` max | `Q1` peak / energy | `TVS` peak / energy | Result |
|---|---|---|---|---|---|---|---|
| Load Dump A (87 V, worst) | 12.0..84.8 V | 11.91..48.04 V | 56.81 V | 0.157 V | 105.7 W / 2.89 J | 0 / 0 | Pass `[V]` |
| Load Dump A (87 V, typ) | 13.1..85.8 V | 13.08..48.04 V | 56.81 V | 0.163 V | 59.9 W / 1.40 J | 0 / 0 | Pass `[V]` |
| Load Dump B (35 V, worst) | 11.8..34.2 V | 11.74..34.11 V | 33.26 V | 0.000 V | 0.6 W / 0.01 J | 0 / 0 | Pass `[V]` |
| ISO 7637-2 pulse 2a (+112 V) | 13.2..22.6 V | 13.20..22.09 V | 14.41 V | 0.000 V | 15.5 W / 0.00 J | 0 / 0 | Pass `[V]` |
| ISO 7637-2 pulse 1 (-150 V) | -32.1..26.6 V | 2.08..13.32 V | 12.60 V | 0.000 V | 144.3 W / 0.26 J | 388.6 W / 0.19 J | Pass `[V]` |
| Reverse battery (+13.5 -> -14 V) | -14.0..13.2 V | 2.20..13.12 V | 12.28 V | 0.000 V | 0.3 W / 0.00 J | 0 / 0 | Pass `[V]` |
| Cold reverse battery (0 -> -14 V) | -14.0..0.0 V | 0.00..0.00 V | 0.00 V | 0.000 V | 0.0 W / 0.00 J | 0 / 0 | Pass `[V]` |

Cross-check against section 4.4 and section 10: `B0` clamps cleanly at `48.04 V` in Load Dump A (`48.2 V` in section
4.4); `TMR` reaches `0.157 V` (`0.163 V` typ) against the `1.25 V` fault threshold; `R4` peaks at `0.799 W` and `21.9 mJ`
(`0.88 W` / `23.5 mJ` in section 10); the TVS pair takes `388.6 W` / `0.19 J` in Pulse 1 (`365 W` / `0.19 J` in section
4.4); and `Q2` blocks reverse battery (`B0 >= 2.20 V` hot, `0.00 V` cold).

![LTC4364-2 LTspice verification](sim/psu_ltc4364.png)

## 5. Thermal (`psu_thermal.py`, `docs/sim/psu_thermal.png`)

The board as placed, a 2-D plate with its copper's conductance, convection and radiation from both faces to 70 C
case air (the hot car), each part's loss over its pads and its data-sheet junction-to-board resistance:

| Case | Loss | Hottest parts (limit) |
|---|---|---|
| 13.5 V, worst load, continuous | 2.0 W | U4 88 C (125), U2 87 C (125), Q3 86 C (150) |
| 24 V jump start, worst load, continuous | 2.2 W | Q3 90 C, U2 89 C, Q4 88 C |
| 6.0 V weak battery, worst load, continuous | 5.2 W | Q3 106 C (150), U2 103 C (125), Q5 and Q6 100 C |
| Cranking Level IV, 10 s at 6.5 V from 13.5 V | 4.6 W | Q3 90 C, U2 88 C |

These are for 70 C air around the board. In its enclosure ([PSU_ENCLOSURE.md](PSU_ENCLOSURE.md)) at 70 C ambient the
board warms its own air: 82 C seen by the board at 13.5 V (U2 99 C, Q3 98 C, C17 92 C), 97 C at 6.0 V (U2 130 C,
over its 125 C). The vented case holds U2 to 125 C at 6.0 V and the worst load up to 65 C ambient; the car
running (13.5 V) stays within every rating to 85 C ambient.

**The input electrolytics `C17`/`C18` stay 105 C parts, with their life derated.** The Rev09 3-D enclosure model
puts them at 100.0 and 101.7 C at 70 C ambient and the 5.2 W weak-battery load (`[E]`), 3 to 5 K under their
rating. At 10 K per halving, the EEE-FK1J101P's 5,000 h at 105 C becomes about 6,300 h held at that worst point,
and about 12,000 h at 92 C (13.5 V, 70 C ambient). Both are far beyond the hours a unit spends at 70 C ambient.
A 125 C part of the same 10 x 10 footprint and height (EEE-TG1J101UP) was rejected: its 0.8 ohm ESR, against 0.35,
is the filter's damping resistor, and it cuts the Middlebrook margin at 4.3 V from 6.7 dB to 1.3 dB (section 4.3).
Hybrid-polymer parts fail the other way (20 to 30 mohm, no damping). Taller parts do not clear the lid.

## 6. Conducted noise (`psu_emi.py`, `docs/sim/psu_emi.png`)

Into the vehicle harness, CISPR 25 voltage method, Class 5 peak limits as TI SLLA569B (April 2025) Table 3 gives
them (check them against the edition the vehicle maker asks for), with the LM5177's spread spectrum:

| Band | 13.5 V in: level, margin | 24 V in: level, margin |
|---|---|---|
| MW 0.53 to 1.8 MHz (54 dBuV) | 34.2 dBuV, 19.8 dB | 40.5 dBuV, 13.5 dB |
| SW 5.9 to 6.2 MHz (53) | 27.2, 25.8 dB | 33.4, 19.6 dB |
| CB 26 to 28 MHz (44) | 21.2, 22.8 dB | 26.5, 17.5 dB |
| VHF 30 to 54 MHz (44) | 31.7, 12.3 dB | 36.9, 7.1 dB |
| VHF 68 to 87 MHz (38) | 23.8, 14.2 dB | 29.3, 8.7 dB |
| FM 76 to 108 MHz (38) | 22.1, 15.9 dB | 27.4, 10.6 dB |

Above 30 MHz the common mode dominates: the switch nodes' capacitance to the test bench's ground plane, 0.5 pF [E].
At 2 pF it reaches 43.7 / 48.9 dBuV, at the 44 dBuV line. The average limits (about 20 dB below the peak ones) are
not assured: in the MW band this peak estimate sits on the average line (34 dBuV) before any credit for the spread
spectrum, and above 30 MHz it is over it. That needs the bench. `R13` to `R16` (0 ohm) slow the switching edges if it
asks for it.

Onto the two boards' supply: the switching ripple at the adapter's and the KV260's input is 42.9 dBuV (140 uV) at
400 kHz from 13.5 V and 56.7 dBuV at 6 V (boost); in the HF band (3 to 30 MHz, the adapter's `J951` input) its
harmonics are under -29 dBuV from 13.5 V and under 6.5 dBuV (2 uV) from 6 V, far below what the adapter's own
regulators make.

## 7. The board (`psu/`, `_work/psu/psu_pcb.py`)

Schematic: [KV260-IAS2RF_PSU_schematic.pdf](https://github.com/PabloSoage/kv260-ias2rf/releases/download/rev08.1/KV260-IAS2RF_PSU_schematic.pdf) (vector, one A1 sheet); layout: [KV260-IAS2RF_PSU_layout.pdf](https://github.com/PabloSoage/kv260-ias2rf/releases/download/rev08.1/KV260-IAS2RF_PSU_layout.pdf) (vector, the four copper layers and their overlay). Both are assets of the release.

4 layers: F.Cu the parts and the power pours, In1.Cu ground, In2.Cu the +12V plane, B.Cu ground and short signal
links. The power runs in a U: `J1` top left, protection and filter along the top, the power stage along the bottom
from right to left, the outputs bottom left, so the three cables leave one edge. The input loop (VIN capacitors, `Q3`,
`Q4`) is closed within 10 mm, the output loop (`Q6`, the output capacitors, `Q5`) likewise; the gate drives run
15 to 20 mm from `U2`. The three connectors open on the left edge: `J1`'s XT30 and the two VH sockets, whose plugs
(`VHR-2N`) leave the board edge-on.

DRC with the zones refilled and schematic parity: 0 errors, 0 unconnected (the warnings left are silkscreen
clipped at the edge and the mounting holes' library copy). ERC 0. Fabrication: `_work/psu/psu_fab.py` (Gerbers,
drill, BOM of 65 lines and 103 parts, every one with an LCSC code, CPL) into `fab/`.

3-D bodies: KiCad's own where its library ships them. `J1` is a stand-in built from its footprint's outline
(`_work/mech/xt30pw_model.py`), `J2`/`J3` the adapter's VH model, and the SON-8 MOSFETs and the electrolytics use
copies of KiCad's models with their near-white metal toned to grey (`psu_pcb.py`, `tone_models`).

Reference designators are on the top silkscreen, placed clear of every pad and courtyard by
`_work/psu/psu_silk.py` (C27 and R12 have no room and stay on the assembly drawing); the solder mask is a green that
lets the pours show through. `_work/psu/psu_render.py` renders these views from a refilled copy, and
`_work/psu/psu_site.py` puts the board, its nets and its analysis in the site's 3-D explorer.

![PSU board](img/psu/psu_iso.png)

![PSU board, top](img/psu/psu_top.png)

![PSU board, bottom](img/psu/psu_bottom.png)

## 8. Installation

![The two ways to power the boards](img/power_options.png)

- **Vehicle:** `J1` to the battery by 16 AWG, a 20 A fuse at the battery, the ground to the same chassis point as the
  CAN cable's ground (`J1503`). `J2` to the adapter's `J1001` and `J3` to the KV260's `J12`, each by its own 18 AWG
  cable (1 m or less, the two about the same length), nothing else on `J12`.
- **Bench:** any 12 to 24 V supply of 60 W on `J1`, preferably two-prong (Class II); the same two cables.
- **Enclosure:** the printed ASA case in [PSU_ENCLOSURE.md](PSU_ENCLOSURE.md): four M3 x 25 screws hold the board and
  close it, four ears with M5 slots mount it floor down, so the vents in its long walls stay vertical.
- **The adapter's KV260 branch** (`U1010`, `Q1010`, `Q1011`, `R1040` to `R1043`, `C1093` to `C1095`, `D1004`,
  `J1004`) is not needed with this board and can be left unfitted. It stays on the board for use with a plain brick
  and the jumper. `U1010` is TPS26631PWPR (LCSC C2866319); the same part on a 250-piece reel, TPS26631PWPT
  (C2832195), is the drop-in alternative. Both showed no stock at LCSC on 19 November 2026; the RGE (VQFN) version
  this board uses (C1850273) had 314.

## 9. Limits, said plainly

- In the vented enclosure, a battery held at 6.0 V with both boards at their worst draw takes U2 past its 125 C at
  ambients above 65 C (53 C sealed). At 13.5 V the limit is not reached below 85 C; the input electrolytics' life
  is then the measure: 2.5 times their rating at 70 C ambient, 0.9 times at 85 C ([PSU_ENCLOSURE.md](PSU_ENCLOSURE.md)).
- Disconnecting the battery (ISO 7637-2 pulse 1, 200 ms), a reverse battery and cranking Level III (3.0 V) still
  reset both boards: there is nothing to run from. Nothing is damaged.
- Cranking Level II at both boards' worst draw at once resets them (section 4.4); the typical load runs.
- Held below 4.4 V at the worst load and 70 C air, the hottest MOSFET passes its 150 C rating (156 C at 4.3 V, from
  `psu_design.py`'s steady-state model; 122 C at 5.0 V, 101 C at 6.0 V). Cranking is that low for milliseconds
  (Level II holds 4.5 V for 15 ms), far shorter than the parts' thermal time constants; a battery that stays that
  low does not start the car.
- The averaged models do not show the switching ripple, the LM5177's transition region or the parasitics of the
  layout. The loop compensation and the IMON loop (`R25`/`C29`) are the data sheet's starting values, to be checked
  on the bench; so are the emissions above 30 MHz.
- Off-the-shelf modules checked before this board: Bicker DC160WS (6 to 36 V), Mini-Box DCDC-USB-200 (6 to 34 V),
  DFRobot 5 A buck-boost (6 to 35 V), Analog Devices DC1198B-B (6 to 36 V as built); none starts below 6 V, so none
  holds the module through cranking Level II.

## 10. Audit (`psu_audit.py`, `docs/sim/psu_audit.json`)

Checked on 19 November 2026, against the data sheets and the simulated extremes:

- **Every IC pin against its data sheet's pin table** (93 pins: LTC4364-2 MS16, LM5177 HTSSOP-38, two TPS26631
  VQFN-24). Each pin left open is one its data sheet allows open: the LM5177's `HO1_LL`/`HO2_LL` ("make no external
  connection"), the TPS26631s' `B_GATE`, `DRV`, `IMON`, `FLT` and `PGOOD`, their `SHDN` (open-circuit 2.48 to 3.3 V,
  above its 2 V threshold), the LTC4364's `ENOUT` and `SHDN` (an internal current source to a 4 V clamp; the board's
  leakage there must stay under 1 uA, so keep it clean of flux). The pins that must not float are tied as their data
  sheets say: `DTRK` to ground, `SYNC` and `MODE` (forced PWM) to `VCC`, `OV` to ground (the OV comparator unused),
  `IN_SYS` to `IN`.
- **Every pin's absolute maximum against its net's worst voltage**: the LTC4364's `VCC` (100 V) sees at most D5's
  62.7 V breakdown; its `SOURCE` and `OUT` the 48 V clamp (52 V with tolerances); the LM5177's `VIN`, `SW1`, `CSA`/`CSB`
  (85 V) the same 52 V, its `BIAS` (50 V) 14.4 V; the TPS26631s' `IN` and `OUT` (67 V) 14.4 V.
- **Every part's voltage against its rating** (ceramics at 80 %, electrolytics at 85 %): the highest are `C6`, `C17`,
  `C18` (63 V electrolytics, 52 V for the 400 ms of a load dump: 83 %), `C1` and `C3` (100 V, 63 %), `Q1` (150 V,
  77 V across it in the clamp: 51 %), `Q2` (100 V, 54 V in a negative pulse: 54 %).
- **Every resistor's dissipation**: the shunt `R1` (3 W part) 0.43 W at its worst current; `R2` and `R30` 0.49 W each at
  the 17.2 A limit (half the current plus 5 % for unequal sharing [E]), against 1 W and against 0.75 W derated to a
  95 C board (Vishay: linear from 70 to 170 C [V]); at the hottest steady case (6.0 V weak battery, 97 C) 0.13 W
  each. The dividers under 40 mW.
- **Input current limit with two shunts.** The sense voltage is taken across the pair, so the limit follows their
  parallel value: 1 % parts keep 3 mOhm within 1 %. Unequal copper to the two parts moves the effective value by a
  few percent [E], widening the 16.3 to 17.2 A limit to roughly 16.0 to 17.6 A, still under the 20 A fuse at the battery (`J1`).
- **The simulation** (section 4.4): after `U1` the bus never passes 48.2 V; `Q1` takes at most 18.9 J (cranking
  Level II, within its SOA averaged over 1 ms); the TVS pair at most 0.19 J (rated 1500 W for 1 ms); no part is
  overstressed in any event.

Changed by this audit:

- **`R4`** (`U1`'s `VCC` feed): in Load Dump A, `D5` clamps `VCC` and `R4` takes 0.88 W at the peak, 23.5 mJ over
  92 ms, over a plain 1206's 0.25 W. It is now an anti-surge 1206, Panasonic ERJ-P08F1001V (0.66 W, LCSC C4261071).
  It stays 1 kohm: more would stop `U1` starting from 6 V (its `VCC` needs 4 V at 750 uA).
- **`J2`, `J3`**: turned so that their openings face the board edge, with the plugs leaving edge-on (they first faced
  inwards; the 3-D render showed it).

Left for the bench: the loop with the real layout, the `IMONOUT` compensation (`R25`, `C29`), conducted emissions
above 30 MHz and the CISPR 25 average limits, and the switching nodes' ringing (`R13` to `R16` are there to slow
them).
