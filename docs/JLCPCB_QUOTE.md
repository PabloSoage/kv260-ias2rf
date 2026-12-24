# JLCPCB order: quote

*10 November 2026, bare boards re-quoted on 8 layers on 12 November, parts, assembly and bare boards for the Ethernet option (140 × 132 mm) on 13 November, parts and assembly for Rev08 on 17 November, re-priced on 18 November and on 19 November for the single power entry, parts for Rev09 on 23 December · board KV260-IAS2RF · not ordered yet*

What ordering the board from JLCPCB, made and assembled, would cost today. This is a budget, not an
order: nothing was uploaded and no cart was created. How to enter the order is in
[FABRICATION.md](FABRICATION.md); the files come from `python _work/fab/make_fab.py`.

**Prices are in US dollars, before VAT.** Stock and prices change daily: run
`python _work/fab/quote.py` again before ordering. It refreshes `_work/fab/quote.csv` and the parts
table in §4.

---

## 1. Summary

| | 2 assembled boards | 5 assembled boards | Source |
|---|---|---|---|
| Bare boards, 8 layers, 140 × 132 mm (5 made either way) | 287.96 | 287.96 | JLCPCB's quote page, §2 (13 Nov; same outline and stack since) |
| Assembly fees | 445.49 | 482.44 | JLCPCB's price page, §3 (17 Nov counts + 12 audit + 10 single-entry + 2 RJ45 shield RC feeders, +2 hand joints, +53 SMT joints, +2 X-ray parts) |
| Parts (209 LCSC codes, 19 Nov, single power entry + RJ45 shield RC) | 1,638.38 | 3,878.89 | JLCPCB's parts search, §4 |
| Si549 oscillator and TC1-1-13M+ balun, bought apart and consigned | ~45 `[E]` | ~110 `[E]` | No usable LCSC code, §5 |
| Shipping, UPS Express Saver, duties paid (DDP) | 26.08 | 26.08 | Quote page, for the bare boards' 0.50 kg; more for assembled ones |
| **Total** | **≈ 2,443** | **≈ 4,785** | |
| Per board | ≈ 1,221 | ≈ 957 | |

**Rev09 (4 December, branch `rev09`, re-priced with `lcsc_select.py` and `quote.py`):** 239 BOM lines, 789 parts, 225
distinct LCSC codes. The table above is still Rev08.1. Parts come to **$1,680.47 for two boards and $3,975.22 for
five**, against $1,638.38 and $3,878.89. That includes the G2 change from X5R (85 C) to X7R, X7S and X6S
capacitors on every line (C1006 to C1009 in 1206), and the automotive grades for the board-ID EEPROM (M24C02-A125)
and the PHY's crystal (ABM8AIG, -40 to +125 C). The ten edge SMAs ($124 for two boards), the RTL8211FSI, the RJ45 and the
barrel jack leave. In come the DP83TG720S-Q1 ($39 for two), its buck and 1.0 V parts, the common-mode choke, the
U.FLs, the Molex MX150 and Micro-Fit headers, the Harwin Gecko for the CAN board, and automotive passives. Not in that figure: the three HFM
quads, the HFM single and the H-MTD jack. Rosenberger parts are not on LCSC: they are bought apart and consigned, like
the Si549 [E: price at ordering]. Out of stock today, to watch or consign: BLM18HE102SN1 (7), MX150 0759000421 (0),
DFE201612PD-R47M=P2 (0), the Harwin Gecko G125-MS10605L3P (2: consigned from Digi-Key or Mouser), and the Rev08 parts TL3342, ADT2-1T+, ADCLK948, AD9484, AD8352, AD9708, LM74502-Q1 and
TPS26631. Assembly is not re-quoted: 217 codes at $1.53 of feeder loading.

**Rev09 G6 protection (15 December, re-run of `quote.py`):** 241 BOM lines, 818 parts, 220 distinct LCSC codes. The 29
new parts are the PESD2ETH1GT-Q on the 1000BASE-T1 pair (C20235764), 14 PESD3V3L1UL (C282557) and 14 more 33 ohm
0402 (C25105, now 18 per board) on the J1103 lines that leave the housing. The GPS PPS clamp D1530 moves to the same
PESD3V3L1UL, 15 per board. Parts come to
**$1,658.80 for two boards and $3,959.02 for five**: today's prices more than offset the new parts. Out of stock today:
MX150 0759000421, DFE201612PD-R47M=P2, TPS7A8300RGRR (1), and the Rev08 parts ADT2-1T+, ADCLK948, AD9484, AD8352 (6),
AD9708, LM74502-Q1 and TPS26631. Feeder loading is 220 codes at $1.53 = $336.60.

**Rev09 G6 solder fatigue (16 December, re-run of `quote.py`):** `F1001` changes from the 1812 PTC (mSMD200-24V,
C143954) to a 1206 time-lag fuse, Bel 0685T3000-01 (C5456894, extended, 5,134 in stock). Parts come to **$1,667.26 for
two boards and $3,967.42 for five**, with today's prices; the code count stays at 220.

**Rev09, fabrication files (23 December, re-run of `quote.py` after the CAN port change):** 242 BOM lines, 822 parts, 235 lines
with a code, 221 distinct codes to load. Parts come to **$1,673.31 for two boards and $3,971.73 for five**. Seven lines are bought apart and
consigned: the four HFM jacks, the H-MTD jack, the TC1-1-13M+ and the Si549. Short today for two boards: the `CL32X107MQVNNNE`,
MX150 0759000421, Gecko G125-MS10605L3P, DFE201612PD-R47M=P2, ADT2-1T+, ADCLK948, AD9484, AD9253, AD9708,
LM74502-Q1 and TPS26631 (none), TPS7A8300RGRR (1), AD8352 (3) and M3SWA2-34DR+ (4).

**Rev08 (17 November), re-priced with `lcsc_select.py` on live stock and `quote.py`:** 214 BOM lines, 739 parts, 212
lines with a code and 187 distinct codes (+72 since Rev06): the VHF/UHF front end, the 14 LEDs, the USB bridge and the
IAS0 receptacle. Parts rise by about $64 a board, most of it the RFFC5072 ($14.64), the two PE42442 and two SKY13418
switches, the SPF5043Z amplifiers, the PE4312 and the thirteenth SMA. **Feeder loading is now the largest assembly
fee, $286** (187 × $1.53), against $174 for Rev06: the front end's filters use many distinct C0G and wirewound values.
The rows below are the history of this quote.

**18 November, before the tag:** 219 lines, 751 parts, 217 lines with a code, 192 distinct codes. New: the HRO
TYPE-C-31-E-17 in place of the HX vertical USB-C (LAYOUT 6.8), the GPS PPS block (the XUNPU 15-way FPC receptacle,
the JST-SH header, an SN74LVC1G17, a 0.2 A PTC and seven passives). Five new codes add $7.65 of feeder loading. The parts
total is lower than on 17 November, by $52 for two boards, because the XC7A50T-2FTG256I's price fell overnight ($56.54 less for the
two boards' units); the new parts themselves cost about $1.50 a board. The 15-way FFC to the
KV260 is not assembled: it is on the shopping list.

**19 November (single power entry `KVPWR` + RJ45 shield RC):** 236 lines, 785 parts, 234 lines with a code, 209 distinct codes. Fifteen parts are added: thirteen on `KVPWR` (three reuse existing codes: `DMT10H015LFG-7` `C5245407` extended qty +1, `2N7002` `C8545` basic qty +1, `10u 25V 1206` `C13585` basic qty +1; ten add new codes: `ZEGMCM9070-501T` `C53154905` extended `$0.54` stock `1,400`, `TPS26631PWPR` `C2866319` extended `$5.52` **stock `0`** global sourcing/consignment, `SS34` `C8678` basic `$0.035`, `B2PS-VH` `C158007` extended `$0.152`, `316k` 0603 `C25814` extended, `24.9k` 0603 `C137761` extended, `30.9k` 0603 `C2930090` extended, `6.04k` 0603 `C25977` extended stock `85,053` `$0.0017` setting the `3.0 A` limit, `22n` 0603 `C21122` basic, `1u 100V` 1206 X7R `C13832` extended -> **4 basic / 9 extended** across the 13 `KVPWR` parts, 2 new basic / 8 new extended) plus two on `J1201`'s shield RC (`C1223` `1n 2kV` 1206 X7R `C23631` extended stock `1,130,950` `$0.0179`, and `R1218` `1M` 0603 1% `C22935` basic stock `5,150,785` `$0.0018`). Live quote rises over the 18 Nov audit total by **+$29.45** on parts (`$1,608.93 -> $1,638.38`; `+$53.68` for 5 boards) and **+$21.88** on assembly (12 new feeders `+$18.36`, `J1004` +2 hand joints `+$0.07`, ~53 SMT joints `+$0.17`, `U1010`/`Q1010` +2 X-ray `+$3.28`), shifting two boards by **+$51** (`≈ $2,392 -> ≈ $2,443`) and five boards by **+$77** (`≈ $4,708 -> ≈ $4,785`). The off-board `J1004`-to-`J12` jumper (`VHR-2N` + `2 × SVH-21T-P1.1`, 18 AWG, `5.5 × 2.5 mm` plug) and `5 A` fuse are on the [shopping list](SHOPPING_LIST.md).

**18 November, after the RF and power audit ([AUDIT_Rev08.md](AUDIT_Rev08.md)):** 224 lines, 770 parts, 222 lines with
a code, 199 distinct codes. New or changed: the TCAN3403DDFRQ1 (C35926232) for the TCAN330, the TPS563201DDCR (C116592)
for one TPS562201, the LP5907MFX-2.8 (C186700) for the -3.0, the mSMD200-24V PTC (C143954) for the 1.5 A one, the
LQW15AN24NG00D (C167472) of the new 300 MHz high-pass (its six other parts reuse codes already on the board), 3.24 k and 330 ohm
values. Parts rise by $8.56 for two boards, assembly by about $11 of feeder loading (7 new codes).

On 6 layers the bare boards were $236.88, so the move to 8 layers adds **$46.04 to the order**,
2 % of the total for two boards. The parts list grew by two 0402 resistors (R105, R106), a few cents.

**The Ethernet option (13 November, CONTROL_SPEC §7) adds about $46 to two boards:** $25 of parts
(the PHY and the RJ45 are most of it) and $21 of assembly, mostly the 12 new feeders. Its four
DNP capacitors are not in the BOM. **The bare boards, re-quoted for the tab's 140 × 132 mm bounding
box, cost $5.04 more** ($287.96 against $282.92): the board line $15.30 against $11.90, the rest a
few cents up since 12 Nov (§2).

**Rev06 (14 November, branch `rev06`), re-priced the same way:** parts $1,523.80 for two boards and $3,644.36 for
five (115 LCSC codes; +$20 and +$41), feeder loading 114 × $1.53 = $174.42 (+$12). The difference is the Rev05 input
protection, now with codes (LM74502-Q1, two DMT10H015LFG, SMCJ33CA, SMBJ18CA), the fan header with its PTC, and the
SGMII bias network; C1218–C1221 are now fitted. Two boards come to **≈ $2,156**, five to **≈ $4,361**.

**Rev07 (15 November):** the HF input's anti-alias low-pass (SIGNAL_INTEGRITY §9.9) adds ten parts and nine LCSC
codes, all extended and in stock (`_work/fab/lcsc_parts.csv`): six C0G 0402 capacitors and three 0805 wirewound
inductors (LQW2BASR22J00L, SDWL2012CR27GSTF, LQW2BASR33G00L, the scarcest at 949 in stock). Estimated, not
re-quoted: 9 × $1.53 of feeder loading and about $1 of parts per board, so **≈ $2,172** for two boards and
**≈ $4,385** for five. Run `quote.py` before ordering. The same
eight parts are short (plus TPD4E05U06DQAR, 71 in stock for 80): see below.

**Parts are two thirds of the cost,** and eight lines are 80 % of the parts (about $659 of $826 per board, 17 Nov):

| Part | Each | ×/board | Per board |
|---|---|---|---|
| M3SWA2-34DR+ (RF switch) | 45.76 | 4 | 183.03 |
| AD9253BCPZ-125 (ADC) | 97.38 | 1 | 97.38 |
| AD9484BCPZ-500 (ADC) | 97.29 | 1 | 97.29 |
| XC7A50T-2FTG256I (FPGA) | 93.47 | 1 | 93.47 |
| AD8352ACPZ (ADC driver) | 20.87 | 4 | 83.47 |
| SMA edge connectors | 4.77 | 13 | 62.03 |
| ADT2-1T+ (balun) | 7.23 | 3 | 21.70 |
| ADCLK948BCPZ (clock) | 20.79 | 1 | 20.79 |

Prices from LCSC, at the tier for two boards' quantity.

**Nine parts are short of stock** for even two boards (17 November): ADCLK948, AD9484, AD9253, AD9708 and
M3SWA2-34DR+ have none, AD8352 has 7 of 8, ADT2-1T+ 1 of 6, TMP1075DR 1 of 2, and **the SMA, SMA-J-P-H-ST-EM1, 5 of
26** (905 on 2 October). The Rev08 parts are all in stock for five boards; the scarcest are the RFFC5072 (61), the
TA1090EC SAW filter (149) and the PE42442 (245). JLCPCB's "global sourcing" buys them
in and its price can differ from LCSC's list price above. The other choice is to buy them from a
distributor and consign them. The ADI parts and the Mini-Circuits switches are sold at Digi-Key and
Mouser, often for less than the LCSC list price.

---

## 2. Bare boards: $287.96 for 5

Entered on [jlcpcb.com/quote](https://cart.jlcpcb.com/quote) on 12 Nov 2026 with the values of
FABRICATION §2 (8 layers); the 6-layer column is the same page on 10 Nov. Nothing was uploaded: the
page prices from the dimensions.

| Field | Value | 6 layers (2116A) | 8 layers (2116C) | 8 layers, 140 × 132 (13 Nov) |
|---|---|---|---|---|
| Layers, size, quantity | 119 × 120 mm, 5 (140 × 132 on 13 Nov) | Board **9.30** | Board **11.90** | Board **15.30** |
| Thickness, finish | 1.6 mm (2116C is 1.52 mm actual), ENIG 1 µ" | Surface finish **18.20** | **18.20** | **18.70** |
| Material | FR4 TG155 | **3.66** | 0.00 | 0.00 |
| Copper | 1 oz outer, 0.5 oz inner | n/a | n/a | n/a |
| **Stack** | JLC06161H-2116A / **JLC08161H-2116C** | Stack-up fee **102.79** | **83.89** | **84.24** |
| Impedance control | ±10 % | **33.08** | **33.08** | **33.08** |
| Via covering | Epoxy filled & capped (POFV) | 0.00 | 0.00 | 0.00 |
| Min via | 0.2 mm hole (the board's 0.20 / 0.45 mm vias) | **18.31** | **18.31** | **18.83** |
| 4-wire Kelvin test | Forced on by the 0.2 mm vias | **17.49** | **17.49** | **17.76** |
| Confirm production file | Forced on by the specified stack | **1.05** | **1.05** | **1.05** |
| Engineering fee | | **33.00** | **99.00** | **99.00** |
| Build time | 7–8 days | 0.00 | 0.00 | 0.00 |
| **Total** | | **236.88** | **282.92** (desktop app: 277.92) | **287.96** (desktop app: 282.96) |

The difference is the engineering fee ($99 on 8 layers against $33) and the board itself; the
2116C stack-up fee is lower than 2116A's. The page warns that 2116C is 1.5216 mm thick, not 1.6 mm
(within the ±10 % tolerance); the board has nothing that depends on its thickness.

**The specified stack costs $83.89 on its own** ($102.79 for 2116A on 6 layers), and it rules out JLCPCB's Economic assembly. The page
says the stack "doesn't support economic PCB assembly". Both are the price of the impedances:
POWER_AND_STACKUP §2.6 explains why the board uses this stack and not the default 3313.

**The 0.2 mm vias cost $35.80** (via size and Kelvin test). The fan-out of the 1.0 mm BGA needs them.

---

## 3. Assembly fees: Standard PCBA

The 2116C stack, like 2116A, allows only **Standard** PCBA. Its fees, from JLCPCB's
[price page](https://jlcpcb.com/help/article/pcb-assembly-price) (last updated 22 Oct 2026). The
assembly quote itself needs the Gerbers uploaded, so it was not run:

| Fee | Rate | 2 boards | 5 boards |
|---|---|---|---|
| Setup, **both sides** | 51.12 | 51.12 | 51.12 |
| Stencil, both sides | 16.42 | 16.42 | 16.42 |
| SMT joints (2,685 per board, the SMD pads of the 739 fitted parts) | 0.0016 / joint | 8.59 | 21.48 |
| Hand-soldered joints (87 per board: J1001, J1002, J1101, J1102, J1103, J1201) | 0.0164 / joint | 2.85 | 7.13 |
| Hand-soldering labour | 3.58 / order | 3.58 | 3.58 |
| Feeder loading: every part on Standard, basic or extended | 1.53 × 187 parts | 286.11 | 286.11 |
| X-ray, 22 parts per board with hidden joints (FPGA, QFNs, LFCSPs; Rev08 adds the two PE42442, two SKY13418, the PE4312, the RFFC5072 and the two TCA6416A) | 0.82 / 0.49 per part | 36.08 | 53.90 |
| Packing | 0.50 + area | 0.50 | 0.50 |
| **Total** | | **405.25** | **440.24** |

Counted on 17 November from the board file and the BOM (19 Nov single power entry + RJ45 shield RC add 12 feeders `+$18.36`, 2 hand joints on `J1004`, ~53 SMT joints and 2 X-ray parts `U1010`/`Q1010`, reflected in §1; Rev06: 1,930 joints, 85 by hand, 106 feeders, 14 X-ray parts; $265.73 and $290.51).

**The setup and stencil are double-sided because of two parts:** J101 and J102, the KV260 connectors,
sit on the bottom face. Their 0.4 mm pitch rules out hand-fitting them.

The **feeder loading** ($162) is the largest assembly fee. On Standard PCBA every part is loaded,
basic or not; fewer distinct values would lower it.

Not counted: a possible fixture fee for the hand-soldered parts ($16.42 for 1–29 boards, if JLCPCB
applies it), and the Si549's consignment handling.

**The FAQ page gives other figures** (setup $8, stencil $1.50, $3 per extended part). The price page
is newer and has the Standard column. The live quote, once the files are uploaded, is the final word.

---

## 4. Parts, line by line

Each line is one LCSC code. **Buy** is what JLCPCB would purchase: the boards' need plus its
attrition, at least its minimum. Links go to JLCPCB's part page (code) and LCSC's (part). Stock in
**bold** is short of the two-board need.

<!-- parts:begin -->
*Searched 2026-12-23 by `_work/fab/quote.py`; prices in USD, JLCPCB's tier for the quantity bought.*

| LCSC | Part | Maker | Value | Lib | Per board | Stock | Buy 2 / unit / cost | Buy 5 / unit / cost |
|---|---|---|---|---|---|---|---|---|
| [C33062043](https://jlcpcb.com/partdetail/MiniCircuits-M3SWA2_34DR/C33062043) | [M3SWA2-34DR+](https://lcsc.com/product-detail/rf-switches_mini-circuits-m3swa2-34dr_C33062043.html) | Mini-Circuits | M3SWA2-34DR+ | extended | 4 | **4** | 8 / 42.62 / 341.00 | 20 / 41.25 / 824.96 |
| [C514282](https://jlcpcb.com/partdetail/AnalogDevices-AD9253BCPZ125/C514282) | [AD9253BCPZ-125](https://www.lcsc.com/product-detail/analog-to-digital-converters-adc_analog-devices-ad9253bcpz-125_C514282.html) | Analog Devices | AD9253BCPZ-125 | extended | 1 | **0** | 2 / 160 / 320.01 | 5 / 160 / 800.03 |
| [C653480](https://jlcpcb.com/partdetail/AnalogDevices-AD9484BCPZ500/C653480) | [AD9484BCPZ-500](https://www.lcsc.com/product-detail/analog-to-digital-converters-adc_analog-devices-ad9484bcpz-500_C653480.html) | Analog Devices | AD9484BCPZ-500 | extended | 1 | **0** | 2 / 96.67 / 193.33 | 5 / 96.67 / 483.33 |
| [C578707](https://jlcpcb.com/partdetail/AnalogDevices-AD8352ACPZR7/C578707) | [AD8352ACPZ-R7](https://www.lcsc.com/product-detail/rf-amplifiers_analog-devices-ad8352acpz-r7_C578707.html) | Analog Devices | AD8352ACPZ | extended | 4 | **3** | 8 / 19.28 / 154.27 | 20 / 18.41 / 368.16 |
| [C2976033](https://jlcpcb.com/partdetail/AMDXILINX-XC7A50T2FTG256I/C2976033) | [XC7A50T-2FTG256I](https://www.lcsc.com/product-detail/programmable-logic-device-cplds-fpgas_amd-xilinx-xc7a50t-2ftg256i_C2976033.html) | AMD/XILINX | XC7A50T-2FTG256I | extended | 1 | 20 | 2 / 64.8 / 129.60 | 5 / 64.8 / 323.99 |
| [C5223988](https://jlcpcb.com/partdetail/MiniCircuits-ADT2_1T/C5223988) | [ADT2-1T+](https://www.lcsc.com/product-detail/balun_mini-circuits-adt2-1t_C5223988.html) | Mini-Circuits | ADT2-1T+ | extended | 3 | **0** | 6 / 7.186 / 43.12 | 15 / 6.228 / 93.42 |
| [C578960](https://jlcpcb.com/partdetail/AnalogDevices-ADCLK948BCPZ/C578960) | [ADCLK948BCPZ](https://www.lcsc.com/product-detail/clock-buffers-drivers-distributors_analog-devices-adclk948bcpz_C578960.html) | Analog Devices | ADCLK948BCPZ | extended | 1 | **0** | 2 / 20.65 / 41.31 | 5 / 20.65 / 103.27 |
| [C3225809](https://jlcpcb.com/partdetail/TexasInstruments-DP83TG720SWRHATQ1/C3225809) | [DP83TG720SWRHATQ1](https://www.lcsc.com/product-detail/ethernet-transceivers_texas-instruments-dp83tg720swrhatq1_C3225809.html) | Texas Instruments | DP83TG720S-Q1 | extended | 1 | 11 | 2 / 19.54 / 39.09 | 5 / 19.54 / 97.72 |
| [C653734](https://jlcpcb.com/partdetail/AnalogDevices-AD9708ARZ/C653734) | [AD9708ARZ](https://www.lcsc.com/product-detail/digital-to-analog-converters-dac_analog-devices-ad9708arz_C653734.html) | Analog Devices | AD9708AR | extended | 1 | **0** | 2 / 16.74 / 33.49 | 5 / 16.74 / 83.72 |
| [C3034742](https://jlcpcb.com/partdetail/Qorvo-RFFC5072TR13/C3034742) | [RFFC5072TR13](https://www.lcsc.com/product-detail/pre-ordered-chips_qorvo-rffc5072tr13_C3034742.html) | Qorvo | RFFC5072 | extended | 1 | 132 | 2 / 14.55 / 29.11 | 5 / 14.55 / 72.77 |
| [C653820](https://jlcpcb.com/partdetail/AnalogDevices-AD9767ASTZRL/C653820) | [AD9767ASTZRL](https://www.lcsc.com/product-detail/digital-to-analog-converters-dac_analog-devices-ad9767astzrl_C653820.html) | Analog Devices | AD9767ASTZ | extended | 1 | 58 | 2 / 13.87 / 27.75 | 5 / 13.87 / 69.37 |
| [C41359590](https://jlcpcb.com/partdetail/MicronTech-MT25QL128ABA1ESE0SIT/C41359590) | [MT25QL128ABA1ESE-0SIT](https://www.lcsc.com/product-detail/nor-flash_micron-tech-mt25ql128aba1ese-0sit_C41359590.html) | Micron Tech | MT25QL128ABA1ESE | extended | 1 | 2603 | 2 / 13.27 / 26.55 | 5 / 13.27 / 66.37 |
| [C470913](https://jlcpcb.com/partdetail/pSemi-PE42442AZ/C470913) | [PE42442A-Z](https://www.lcsc.com/product-detail/rf-switches_psemi-pe42442a-z_C470913.html) | pSemi | PE42442 | extended | 2 | 314 | 4 / 5.091 / 20.37 | 10 / 4.379 / 43.79 |
| [C544500](https://jlcpcb.com/partdetail/TexasInstruments-TPS7A8300RGRR/C544500) | [TPS7A8300RGRR](https://www.lcsc.com/product-detail/voltage-regulators-linear-low-drop-out-ldo-regulators_texas-instruments-tps7a8300rgrr_C544500.html) | Texas Instruments | TPS7A8300RGR | extended | 3 | **1** | 6 / 3.207 / 19.24 | 15 / 2.767 / 41.51 |
| [C5245407](https://jlcpcb.com/partdetail/DiodesIncorporated-DMT10H015LFG7/C5245407) | [DMT10H015LFG-7](https://www.lcsc.com/product-detail/mosfets_diodes-incorporated-dmt10h015lfg-7_C5245407.html) | Diodes Incorporated | DMT10H015LFG | extended | 3 | 65 | 6 / 3.19 / 19.14 | 15 / 2.782 / 41.73 |
| [C17685226](https://jlcpcb.com/partdetail/Harwin-G125MS10605L3P/C17685226) | [G125-MS10605L3P](https://www.lcsc.com/product-detail/wire-to-board-connector_harwin-g125-ms10605l3p_C17685226.html) | Harwin | G125-MS10605L3P | extended | 1 | **0** | 2 / 8.661 / 17.32 | 5 / 8.661 / 43.31 |
| [C470902](https://jlcpcb.com/partdetail/Qorvo-SPF5043Z/C470902) | [SPF5043Z](https://www.lcsc.com/product-detail/rf-amplifiers_qorvo-spf5043z_C470902.html) | Qorvo | SPF5043Z | extended | 2 | 5446 | 4 / 3.431 / 13.73 | 10 / 3.039 / 30.39 |
| [C2866319](https://jlcpcb.com/partdetail/TexasInstruments-TPS26631PWPR/C2866319) | [TPS26631PWPR](https://www.lcsc.com/product-detail/surge-protection-devices-spds_texas-instruments-tps26631pwpr_C2866319.html) | Texas Instruments | TPS26631PWPR | extended | 1 | **0** | 3 / 4.03 / 12.09 | 5 / 4.03 / 20.15 |
| [C2878381](https://jlcpcb.com/partdetail/TexasInstruments-TMP1075DR/C2878381) | [TMP1075DR](https://www.lcsc.com/product-detail/temperature-sensors_texas-instruments-tmp1075dr_C2878381.html) | Texas Instruments | TMP1075DR | extended | 1 | 4847 | 2 / 5.305 / 10.61 | 5 / 5.305 / 26.52 |
| [C5219206](https://jlcpcb.com/partdetail/TexasInstruments-LM74502QDDFRQ1/C5219206) | [LM74502QDDFRQ1](https://www.lcsc.com/product-detail/power-distribution-switches_texas-instruments-lm74502qddfrq1_C5219206.html) | Texas Instruments | LM74502-Q1 | extended | 1 | **0** | 10 / 0.9604 / 9.60 | 10 / 0.9604 / 9.60 |
| [C3039693](https://jlcpcb.com/partdetail/3595086-CL32X107MQVNNNE/C3039693) | [CL32X107MQVNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl32x107mqvnnne_C3039693.html) | Samsung Electro-Mechanics | 100u | extended | 1 | **0** | 42 / 0.2175 / 9.13 | 42 / 0.2175 / 9.13 |
| [C19134017](https://jlcpcb.com/partdetail/MOLEX-0759000421/C19134017) | [0759000421](https://www.lcsc.com/product-detail/pin-headers_molex-0759000421_C19134017.html) | MOLEX | 75900-0421 | extended | 1 | **0** | 57 / 0.1597 / 9.10 | 57 / 0.1597 / 9.10 |
| [C710559](https://jlcpcb.com/partdetail/MurataElectronics-DFE201612PDR47MP2/C710559) | [DFE201612PD-R47MP2](https://lcsc.comhttps://lcsc.com/product-detail/Pre-ordered-RLCs_Murata-Electronics-DFE201612PD-R47MP2_C710559.html) | Murata Electronics | 0.47u DFE201612PD-R47M=P2 | extended | 1 | **0** | 443 / 0.0204 / 9.04 | 443 / 0.0204 / 9.04 |
| [C470892](https://jlcpcb.com/partdetail/pSemi-PE425963/C470892) | [PE4259-63](https://www.lcsc.com/product-detail/rf-switches_psemi-pe4259-63_C470892.html) | pSemi | PE4259 | extended | 4 | 46982 | 8 / 1.012 / 8.10 | 20 / 0.8725 / 17.45 |
| [C4990147](https://jlcpcb.com/partdetail/MiniCircuits-HFCN_1000/C4990147) | [HFCN-1000+](https://www.lcsc.com/product-detail/ceramic-filters_mini-circuits-hfcn-1000_C4990147.html) | Mini-Circuits | HFCN-1000+ | extended | 1 | 249 | 2 / 3.06 / 6.12 | 5 / 3.06 / 15.30 |
| [C2836032](https://jlcpcb.com/partdetail/3001276-CL32B476MPJNNNE/C2836032) | [CL32B476MPJNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl32b476mpjnnne_C2836032.html) | Samsung Electro-Mechanics | 47u | extended | 5 | 1025 | 10 / 0.5453 / 5.45 | 25 / 0.5453 / 13.63 |
| [C5476329](https://jlcpcb.com/partdetail/WurthElektronik-150040VS73240/C5476329) | [150040VS73240](https://www.lcsc.com/product-detail/light-emitting-diodes-led_wurth-elektronik-150040vs73240_C5476329.html) | Wurth Elektronik | CFG green / LINK green / LO green / +12V green / +5V0 green / +3V3_D green / +1V8_D green / +1V0 green | extended | 8 | 4304 | 16 / 0.3142 / 5.03 | 40 / 0.2784 / 11.14 |
| [C544380](https://jlcpcb.com/partdetail/TexasInstruments-LM2663MNOPB/C544380) | [LM2663M/NOPB](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-lm2663m-nopb_C544380.html) | Texas Instruments | LM2663M | extended | 1 | 5601 | 2 / 2.453 / 4.91 | 5 / 2.453 / 12.26 |
| [C20415295](https://jlcpcb.com/partdetail/TST-TA1090EC/C20415295) | TA1090EC | TST | TA1090EC | extended | 1 | 87 | 2 / 2.154 / 4.31 | 5 / 2.154 / 10.77 |
| [C500480](https://jlcpcb.com/partdetail/pSemi-PE4312CZ/C500480) | [PE4312C-Z](https://www.lcsc.com/product-detail/rf-attenuators_psemi-pe4312c-z_C500480.html) | pSemi | PE4312 | extended | 1 | 2187 | 2 / 2.144 / 4.29 | 5 / 2.144 / 10.72 |
| [C150871](https://jlcpcb.com/partdetail/SkyworksSolutions-SKY13418485LF/C150871) | [SKY13418-485LF](https://www.lcsc.com/product-detail/rf-switches_skyworks-solutions-sky13418-485lf_C150871.html) | Skyworks Solutions | SKY13418-485LF | extended | 2 | 3848 | 4 / 1.014 / 4.06 | 10 / 0.8318 / 8.32 |
| [C879868](https://jlcpcb.com/partdetail/MiniCircuits-LFCN_1000/C879868) | [LFCN-1000+](https://www.lcsc.com/product-detail/rf-filters_mini-circuits-lfcn-1000_C879868.html) | Mini-Circuits | LFCN-1000+ | extended | 1 | 1342 | 2 / 1.97 / 3.94 | 5 / 1.97 / 9.85 |
| [C2041815](https://jlcpcb.com/partdetail/BOURNS-SRP7028A8R2M/C2041815) | [SRP7028A-8R2M](https://www.lcsc.com/product-detail/power-inductors_bourns-srp7028a-8r2m_C2041815.html) | BOURNS | SRP7028A-8R2M | extended | 1 | 97 | 2 / 1.812 / 3.62 | 5 / 1.812 / 9.06 |
| [C464962](https://jlcpcb.com/partdetail/470054-GRM31CC81A476ME44L/C464962) | [GRM31CC81A476ME44L](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-grm31cc81a476me44l_C464962.html) | Murata Electronics | 47u | extended | 2 | 1199 | 4 / 0.8839 / 3.54 | 10 / 0.7097 / 7.10 |
| [C182336](https://jlcpcb.com/partdetail/TexasInstruments-TCA6416ARTWR/C182336) | [TCA6416ARTWR](https://www.lcsc.com/product-detail/i-o-expanders_texas-instruments-tca6416artwr_C182336.html) | Texas Instruments | TCA6416ARTWR | extended | 2 | 24254 | 4 / 0.8383 / 3.35 | 10 / 0.6902 / 6.90 |
| [C7424785](https://jlcpcb.com/partdetail/Korean_HropartsElec-TYPE_C_31_E17/C7424785) | [TYPE-C-31-E-17](https://www.lcsc.com/product-detail/usb-connectors_korean-hroparts-elec-type-c-31-e-17_C7424785.html) | Korean Hroparts Elec | TYPE-C-31-E-17 | extended | 1 | 970 | 2 / 1.419 / 2.84 | 5 / 1.419 / 7.10 |
| [C492354](https://jlcpcb.com/partdetail/MOLEX-878321420/C492354) | [878321420](https://www.lcsc.com/product-detail/wire-to-board-connector_molex-878321420_C492354.html) | MOLEX | JTAG 2x7 2mm | extended | 1 | 1241 | 2 / 1.369 / 2.74 | 5 / 1.369 / 6.84 |
| [C2935101](https://jlcpcb.com/partdetail/MurataElectronics-DLW32MH101XT2L/C2935101) | [DLW32MH101XT2L](https://www.lcsc.com/product-detail/common-mode-filters_murata-electronics-dlw32mh101xt2l_C2935101.html) | Murata Electronics | DLW32MH101XT2L | extended | 1 | 662 | 2 / 1.336 / 2.67 | 5 / 1.336 / 6.68 |
| [C3193220](https://jlcpcb.com/partdetail/TexasInstruments-TPS628501QDRLRQ1/C3193220) | [TPS628501QDRLRQ1](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-tps628501qdrlrq1_C3193220.html) | Texas Instruments | TPS628501-Q1 | extended | 1 | 117 | 2 / 1.335 / 2.67 | 5 / 1.335 / 6.67 |
| [C5456894](https://jlcpcb.com/partdetail/BelFuse-0685T300001/C5456894) | 0685T3000-01 | Bel Fuse | 3A T 63V | extended | 1 | 2842 | 6 / 0.4428 / 2.66 | 9 / 0.4428 / 3.99 |
| [C136150](https://jlcpcb.com/partdetail/KEMET-T520V337M006ATE025/C136150) | [T520V337M006ATE025](https://www.lcsc.com/product-detail/tantalum-capacitors_kemet-t520v337m006ate025_C136150.html) | KEMET | 330u | extended | 1 | 915 | 2 / 1.286 / 2.57 | 5 / 1.286 / 6.43 |
| [C879855](https://jlcpcb.com/partdetail/MiniCircuits-TC4_1W/C879855) | [TC4-1W+](https://www.lcsc.com/product-detail/rf-misc-ics-and-modules_mini-circuits-tc4-1w_C879855.html) | Mini-Circuits | TC4-1W+ | extended | 1 | 1959 | 2 / 1.273 / 2.55 | 5 / 1.273 / 6.36 |
| [C913186](https://jlcpcb.com/partdetail/BOURNS-SRP7028A3R3M/C913186) | [SRP7028A-3R3M](https://www.lcsc.com/product-detail/power-inductors_bourns-srp7028a-3r3m_C913186.html) | BOURNS | SRP7028A-3R3M | extended | 2 | 626 | 4 / 0.5893 / 2.36 | 10 / 0.4688 / 4.69 |
| [C35926232](https://jlcpcb.com/partdetail/TexasInstruments-TCAN3403DDFRQ1/C35926232) | [TCAN3403DDFRQ1](https://www.lcsc.com/product-detail/can-transceivers_texas-instruments-tcan3403ddfrq1_C35926232.html) | Texas Instruments | TCAN3403DDFRQ1 | extended | 1 | 1263 | 2 / 1.159 / 2.32 | 5 / 1.159 / 5.79 |
| [C3039641](https://jlcpcb.com/partdetail/3594365-GCM188D70J106ME36D/C3039641) | [GCM188D70J106ME36D](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gcm188d70j106me36d_C3039641.html) | Murata Electronics | 10u 6.3V X7T | extended | 4 | 14501 | 10 / 0.2312 / 2.31 | 22 / 0.2312 / 5.09 |
| [C45961](https://jlcpcb.com/partdetail/Nexperia-PESD5V0F1BL315/C45961) | [PESD5V0F1BL,315](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_nexperia-pesd5v0f1bl-315_C45961.html) | Nexperia | PESD5V0F1BL | extended | 13 | 36371 | 34 / 0.0661 / 2.25 | 73 / 0.0661 / 4.83 |
| [C478862](https://jlcpcb.com/partdetail/486431-CL31X226KAHN3NE/C478862) | [CL31X226KAHN3NE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl31x226kahn3ne_C478862.html) | Samsung Electro-Mechanics | 22u 25V | extended | 1 | 10941 | 5 / 0.4379 / 2.19 | 7 / 0.4379 / 3.07 |
| [C1985412](https://jlcpcb.com/partdetail/2076956-ABM8AIG_25_000MHZ_12_2ZT3/C1985412) | [ABM8AIG-25.000MHZ-12-2Z-T3](https://www.lcsc.com/product-detail/crystals_abracon-llc-abm8aig-25-000mhz-12-2z-t3_C1985412.html) | Abracon LLC | 25MHz | extended | 1 | 6091 | 2 / 1.024 / 2.05 | 5 / 1.024 / 5.12 |
| [C186700](https://jlcpcb.com/partdetail/TexasInstruments-LP5907MFX_2_8NOPB/C186700) | [LP5907MFX-2.8/NOPB](https://www.lcsc.com/product-detail/voltage-regulators-linear-low-drop-out-ldo-regulators_texas-instruments-lp5907mfx-2-8-nopb_C186700.html) | Texas Instruments | LP5907MFX-2.8 | extended | 1 | 5806 | 5 / 0.3533 / 1.77 | 5 / 0.3533 / 1.77 |
| [C2886894](https://jlcpcb.com/partdetail/ESwitch-TL3342F260QG/C2886894) | [TL3342F260QG](https://www.lcsc.com/product-detail/tactile-switches_e-switch-tl3342f260qg_C2886894.html) | E-Switch | PROG | extended | 1 | 2207 | 2 / 0.8513 / 1.70 | 5 / 0.8513 / 4.26 |
| [C95841](https://jlcpcb.com/partdetail/97045-CL21B106KOQNNNE/C95841) | [CL21B106KOQNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21b106koqnnne_C95841.html) | Samsung Electro-Mechanics | 10u / 10u 10V | extended | 18 | 563939 | 44 / 0.0377 / 1.66 | 98 / 0.0377 / 3.69 |
| [C2158038](https://jlcpcb.com/partdetail/DiodesIncorporated-AP22652W67/C2158038) | [AP22652W6-7](https://www.lcsc.com/product-detail/power-distribution-switches_diodes-incorporated-ap22652w6-7_C2158038.html) | Diodes Incorporated | AP22652W6-7 | extended | 1 | 2264 | 5 / 0.3166 / 1.58 | 5 / 0.3166 / 1.58 |
| [C98092](https://jlcpcb.com/partdetail/MurataElectronics-LQW18ANR27G00D/C98092) | [LQW18ANR27G00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw18anr27g00d_C98092.html) | Murata Electronics | 270n | extended | 12 | 7249 | 28 / 0.0473 / 1.32 | 64 / 0.0473 / 3.03 |
| [C3035748](https://jlcpcb.com/partdetail/WCH_Jiangsu_Qin_Heng-CH340X/C3035748) | [CH340X](https://www.lcsc.com/product-detail/usb-converters_wch-jiangsu-qin-heng-ch340x_C3035748.html) | WCH(Jiangsu Qin Heng) | CH340X | extended | 1 | 69781 | 2 / 0.6511 / 1.30 | 5 / 0.6511 / 3.26 |
| [C167487](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN82NG00D/C167487) | [LQW15AN82NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an82ng00d_C167487.html) | Murata Electronics | 82n | extended | 1 | 14396 | 20 / 0.0634 / 1.27 | 20 / 0.0634 / 1.27 |
| [C841384](https://jlcpcb.com/partdetail/TexasInstruments-LMR33630ADDAR/C841384) | [LMR33630ADDAR](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-lmr33630addar_C841384.html) | Texas Instruments | LMR33630ADDA | extended | 1 | 11747 | 2 / 0.6088 / 1.22 | 5 / 0.6088 / 3.04 |
| [C192562](https://jlcpcb.com/partdetail/MOLEX-436500200/C192562) | [436500200](https://www.lcsc.com/product-detail/wire-to-board-connector_molex-436500200_C192562.html) | MOLEX | Micro-Fit 43650-0200 | extended | 1 | 3741 | 2 / 0.5925 / 1.19 | 5 / 0.5925 / 2.96 |
| [C135223](https://jlcpcb.com/partdetail/KDSDaishinku-1XXD26000MAA/C135223) | [1XXD26000MAA](https://www.lcsc.com/product-detail/temperature-compensated-crystal-oscillators-tcxo_kds-daishinku-1xxd26000maa_C135223.html) | KDS Daishinku | 26MHz 1XXD26000MAA | extended | 1 | 15030 | 2 / 0.5828 / 1.17 | 5 / 0.5828 / 2.91 |
| [C710379](https://jlcpcb.com/partdetail/MurataElectronics-BLM18KG601SH1D/C710379) | [BLM18KG601SH1D](https://www.lcsc.com/product-detail/ferrite-beads_murata-electronics-blm18kg601sh1d_C710379.html) | Murata Electronics | BLM18KG601SH1 | extended | 1 | 18775 | 20 / 0.0578 / 1.16 | 20 / 0.0578 / 1.16 |
| [C424540](https://jlcpcb.com/partdetail/HRS_Hirose-BM20B_0_8_34DP_0_4V_51/C424540) | [BM20B(0.8)-34DP-0.4V(51)](https://www.lcsc.com/product-detail/board-to-board-and-backplane-connector_hrs-hirose-bm20b-0-8-34dp-0-4v-51_C424540.html) | HRS(Hirose) | BM20B(0.8)-34DP | extended | 2 | 24407 | 6 / 0.1887 / 1.13 | 12 / 0.1887 / 2.26 |
| [C1329579](https://jlcpcb.com/partdetail/BOURNS-SRP7028A2R2M/C1329579) | [SRP7028A-2R2M](https://www.lcsc.com/product-detail/power-inductors_bourns-srp7028a-2r2m_C1329579.html) | BOURNS | SRP7028A-2R2M | extended | 1 | 468 | 2 / 0.5567 / 1.11 | 5 / 0.5567 / 2.78 |
| [C53154905](https://jlcpcb.com/partdetail/ZE-ZEGMCM9070501T/C53154905) | ZEGMCM9070-501T | ZE | ZEGMCM9070-501T | extended | 1 | 1389 | 2 / 0.5323 / 1.06 | 5 / 0.5323 / 2.66 |
| [C20235764](https://jlcpcb.com/partdetail/Nexperia-PESD2ETH1GTQR/C20235764) | [PESD2ETH1GT-QR](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_nexperia-pesd2eth1gt-qr_C20235764.html) | Nexperia | PESD2ETH1GT-Q | extended | 1 | 12075 | 5 / 0.2034 / 1.02 | 5 / 0.2034 / 1.02 |
| [C307562](https://jlcpcb.com/partdetail/291236-CL21X226MQQNNNE/C307562) | [CL21X226MQQNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21x226mqqnnne_C307562.html) | Samsung Electro-Mechanics | 22u 6.3V | extended | 9 | 62395 | 26 / 0.0386 / 1.00 | 53 / 0.0386 / 2.05 |
| [C1525](https://jlcpcb.com/partdetail/1877-CL05B104KO5NNNC/C1525) | [CL05B104KO5NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b104ko5nnnc_C1525.html) | Samsung Electro-Mechanics | 100n | basic | 140 | 26051350 | 295 / 0.0033 / 0.97 | 715 / 0.0033 / 2.36 |
| [C14860](https://jlcpcb.com/partdetail/15532-CL31B106KAHNNNE/C14860) | [CL31B106KAHNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl31b106kahnnne_C14860.html) | Samsung Electro-Mechanics | 10u 25V | extended | 1 | 971736 | 15 / 0.0639 / 0.96 | 15 / 0.0639 / 0.96 |
| [C132439](https://jlcpcb.com/partdetail/143738-B_3000S40P0110/C132439) | [B-3000S40P-0110](https://www.lcsc.com/product-detail/idc-connectors_ckmtw-shenzhen-cankemeng-b-3000s40p-0110_C132439.html) | Ckmtw(Shenzhen Cankemeng) | AERIS ADAR | extended | 1 | 477 | 2 / 0.446 / 0.89 | 5 / 0.446 / 2.23 |
| [C13832](https://jlcpcb.com/partdetail/14487-CL31B105KCHNNNE/C13832) | [CL31B105KCHNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl31b105kchnnne_C13832.html) | Samsung Electro-Mechanics | 1u 100V | extended | 1 | 289358 | 15 / 0.0582 / 0.87 | 15 / 0.0582 / 0.87 |
| [C107365](https://jlcpcb.com/partdetail/108584-CL21B475KOFNNNE/C107365) | [CL21B475KOFNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl21b475kofnnne_C107365.html) | Samsung Electro-Mechanics | 4.7u | extended | 13 | 117800 | 34 / 0.0241 / 0.82 | 73 / 0.0241 / 1.76 |
| [C282557](https://jlcpcb.com/partdetail/Nexperia-PESD3V3L1UL315/C282557) | [PESD3V3L1UL,315](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_nexperia-pesd3v3l1ul-315_C282557.html) | Nexperia | PESD3V3L1UL | extended | 15 | 118398 | 38 / 0.0212 / 0.81 | 83 / 0.0212 / 1.76 |
| [C88374](https://jlcpcb.com/partdetail/HRS_Hirose-U_FL_R_SMT_1_80/C88374) | [U.FL-R-SMT-1(80)](https://www.lcsc.com/product-detail/coaxial-connectors-rf_hrs-hirose-u-fl-r-smt-1-80_C88374.html) | HRS(Hirose) | U.FL | extended | 2 | 206655 | 8 / 0.1 / 0.80 | 14 / 0.1 / 1.40 |
| [C309062](https://jlcpcb.com/partdetail/292813-CL32B226KAJNNNE/C309062) | [CL32B226KAJNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl32b226kajnnne_C309062.html) | Samsung Electro-Mechanics | 22u 25V | extended | 1 | 151622 | 5 / 0.157 / 0.79 | 7 / 0.157 / 1.10 |
| [C87996](https://jlcpcb.com/partdetail/89174-CL31B226KPHNNNE/C87996) | [CL31B226KPHNNNE](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl31b226kphnnne_C87996.html) | Samsung Electro-Mechanics | 22u 10V | extended | 4 | 233851 | 12 / 0.066 / 0.79 | 24 / 0.066 / 1.58 |
| [C2061245](https://jlcpcb.com/partdetail/STMicroelectronics-M24C02_DRMN3TPK/C2061245) | [M24C02-DRMN3TP/K](https://www.lcsc.com/product-detail/eeprom_stmicroelectronics-m24c02-drmn3tp-k_C2061245.html) | STMicroelectronics | M24C02-DRMN3TP/K | extended | 1 | 3295 | 2 / 0.3858 / 0.77 | 5 / 0.3858 / 1.93 |
| [C370392](https://jlcpcb.com/partdetail/Sunlord-SDWL2012CR27GSTF/C370392) | [SDWL2012CR27GSTF](https://www.lcsc.com/product-detail/inductors-smd_sunlord-sdwl2012cr27gstf_C370392.html) | Sunlord | 270n | extended | 1 | 849 | 5 / 0.1513 / 0.76 | 7 / 0.1513 / 1.06 |
| [C10425](https://jlcpcb.com/partdetail/TexasInstruments-SN74LVC1G17DCKR/C10425) | [SN74LVC1G17DCKR](https://www.lcsc.com/product-detail/buffers-drivers-receivers-transceivers_texas-instruments-sn74lvc1g17dckr_C10425.html) | Texas Instruments | SN74LVC1G17DCKR | extended | 1 | 10409 | 6 / 0.1239 / 0.74 | 9 / 0.1239 / 1.12 |
| [C424541](https://jlcpcb.com/partdetail/HRS_Hirose-BM20B_0_8_34DS_0_4V_51/C424541) | [BM20B(0.8)-34DS-0.4V(51)](https://www.lcsc.com/product-detail/board-to-board-and-backplane-connector_hrs-hirose-bm20b-0-8-34ds-0-4v-51_C424541.html) | HRS(Hirose) | BM20B(0.8)-34DS-0.4V(51) | extended | 1 | 15440 | 4 / 0.1825 / 0.73 | 7 / 0.1825 / 1.28 |
| [C333860](https://jlcpcb.com/partdetail/MurataElectronics-LQW2BAS1R0J00L/C333860) | [LQW2BAS1R0J00L](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw2bas1r0j00l_C333860.html) | Murata Electronics | 1u | extended | 1 | 2368 | 5 / 0.1459 / 0.73 | 5 / 0.1459 / 0.73 |
| [C524641](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN22NG80D/C524641) | [LQW15AN22NG80D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an22ng80d_C524641.html) | Murata Electronics | 22n | extended | 3 | 17032 | 10 / 0.0728 / 0.73 | 19 / 0.0728 / 1.38 |
| [C337958](https://jlcpcb.com/partdetail/MurataElectronics-LQW2BASR22J00L/C337958) | [LQW2BASR22J00L](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw2basr22j00l_C337958.html) | Murata Electronics | 220n | extended | 1 | 6731 | 5 / 0.1392 / 0.70 | 7 / 0.1392 / 0.97 |
| [C23380874](https://jlcpcb.com/partdetail/TECHPUBLIC-LP5907MFX_33/C23380874) | [LP5907MFX-3.3](https://www.lcsc.com/product-detail/voltage-regulators-linear-low-drop-out-ldo-regulators_tech-public-lp5907mfx-3-3_C23380874.html) | TECH PUBLIC | LP5907MFX-3.3 | extended | 1 | 23285 | 5 / 0.1348 / 0.67 | 7 / 0.1348 / 0.94 |
| [C516070](https://jlcpcb.com/partdetail/531919-JK_SMD0805_02030/C516070) | [JK-SMD0805-020-30V](https://www.lcsc.com/product-detail/resettable-fuses_jinrui-electronic-materials-co-jk-smd0805-020-30v_C516070.html) | Jinrui Electronic Materials Co. | PTC 0.2A hold | extended | 1 | 448818 | 20 / 0.031 / 0.62 | 20 / 0.031 / 0.62 |
| [C703717](https://jlcpcb.com/partdetail/MurataElectronics-LQW2BASR33G00L/C703717) | [LQW2BASR33G00L](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw2basr33g00l_C703717.html) | Murata Electronics | 330n | extended | 1 | 1162 | 5 / 0.1221 / 0.61 | 7 / 0.1221 / 0.85 |
| [C2228109](https://jlcpcb.com/partdetail/YAGEO-CQ0402ARNPO9BNR40/C2228109) | [CQ0402ARNPO9BNR40](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cq0402arnpo9bnr40_C2228109.html) | YAGEO | 0.4p | extended | 1 | 2501 | 20 / 0.0293 / 0.59 | 20 / 0.0293 / 0.59 |
| [C2041663](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN27NG8ZD/C2041663) | [LQW15AN27NG8ZD](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an27ng8zd_C2041663.html) | Murata Electronics | 27n | extended | 1 | 20144 | 5 / 0.115 / 0.58 | 7 / 0.115 / 0.81 |
| [C22390021](https://jlcpcb.com/partdetail/DOWO-TPD4E05U06DQAR/C22390021) | [TPD4E05U06DQAR](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_dowo-tpd4e05u06dqar_C22390021.html) | DOWO | TPD4E05U06DQAR | extended | 3 | 64312 | 20 / 0.0287 / 0.57 | 21 / 0.0287 / 0.60 |
| [C1855147](https://jlcpcb.com/partdetail/YAGEO-CQ0402ARNPO0BNR30/C1855147) | [CQ0402ARNPO0BNR30](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cq0402arnpo0bnr30_C1855147.html) | YAGEO | 0.3p | extended | 2 | 5064 | 20 / 0.0279 / 0.56 | 20 / 0.0279 / 0.56 |
| [C7829](https://jlcpcb.com/partdetail/TexasInstruments-SN74LVC1G07DBVR/C7829) | [SN74LVC1G07DBVR](https://www.lcsc.com/product-detail/buffers-drivers-receivers-transceivers_texas-instruments-sn74lvc1g07dbvr_C7829.html) | Texas Instruments | 74LVC1G07 | extended | 1 | 38821 | 6 / 0.0891 / 0.53 | 9 / 0.0891 / 0.80 |
| [C1623](https://jlcpcb.com/partdetail/1975-CL10B474KA8NNNC/C1623) | [CL10B474KA8NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10b474ka8nnnc_C1623.html) | Samsung Electro-Mechanics | 0.47u / 470n | basic | 26 | 799520 | 62 / 0.0083 / 0.51 | 140 / 0.0083 / 1.16 |
| [C7508761](https://jlcpcb.com/partdetail/Nexperia-PESD2CANFD36UTQR/C7508761) | PESD2CANFD36UT-QR | Nexperia | PESD2CANFD36UT-Q | extended | 1 | 34744 | 5 / 0.0992 / 0.50 | 7 / 0.0992 / 0.69 |
| [C20799](https://jlcpcb.com/partdetail/21511-SMD1206P050TF/C20799) | [SMD1206P050TF](https://www.lcsc.com/product-detail/resettable-fuses_ruilon-shenzhen-ruilongyuan-elec-smd1206p050tf_C20799.html) | RUILON(Shenzhen Ruilongyuan Elec) | PTC 0.5A hold | extended | 1 | 11617 | 6 / 0.0818 / 0.49 | 9 / 0.0818 / 0.74 |
| [C2895720](https://jlcpcb.com/partdetail/3137035-CL05B474KP5NNNC/C2895720) | [CL05B474KP5NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b474kp5nnnc_C2895720.html) | Samsung Electro-Mechanics | 0.47u | extended | 4 | 2789 | 12 / 0.0399 / 0.48 | 24 / 0.0399 / 0.96 |
| [C577389](https://jlcpcb.com/partdetail/YAGEO-CQ0402BRNPO9BNR60/C577389) | [CQ0402BRNPO9BNR60](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cq0402brnpo9bnr60_C577389.html) | YAGEO | 0.6p | extended | 1 | 25284 | 20 / 0.0222 / 0.44 | 20 / 0.0222 / 0.44 |
| [C341787](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN75NG00D/C341787) | [LQW15AN75NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an75ng00d_C341787.html) | Murata Electronics | 75n | extended | 1 | 8318 | 6 / 0.0735 / 0.44 | 9 / 0.0735 / 0.66 |
| [C108965](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN68NG00D/C108965) | [LQW15AN68NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an68ng00d_C108965.html) | Murata Electronics | 68n | extended | 1 | 9643 | 6 / 0.071 / 0.43 | 9 / 0.071 / 0.64 |
| [C90061](https://jlcpcb.com/partdetail/TexasInstruments-TPS562201DDCR/C90061) | [TPS562201DDCR](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-tps562201ddcr_C90061.html) | Texas Instruments | TPS562201 | extended | 2 | 620167 | 8 / 0.0543 / 0.43 | 14 / 0.0543 / 0.76 |
| [C19077423](https://jlcpcb.com/partdetail/hongjiacheng-MMSZ5232B/C19077423) | [MMSZ5232B](https://www.lcsc.com/product-detail/zener-diodes_hongjiacheng-mmsz5232b_C19077423.html) | hongjiacheng | 5.6V | preferred | 8 | 19096 | 20 / 0.0204 / 0.41 | 44 / 0.0204 / 0.90 |
| [C167472](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN24NG00D/C167472) | [LQW15AN24NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an24ng00d_C167472.html) | Murata Electronics | 24n | extended | 1 | 12861 | 6 / 0.0676 / 0.41 | 9 / 0.0676 / 0.61 |
| [C2169896](https://jlcpcb.com/partdetail/2261961-GCM1885C2A220FA16D/C2169896) | [GCM1885C2A220FA16D](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_murata-electronics-gcm1885c2a220fa16d_C2169896.html) | Murata Electronics | 22p 1% 100V | extended | 2 | 1620 | 8 / 0.0503 / 0.40 | 14 / 0.0503 / 0.70 |
| [C85828](https://jlcpcb.com/partdetail/MurataElectronics-BLM18HE102SN1D/C85828) | [BLM18HE102SN1D](https://www.lcsc.com/product-detail/ferrite-beads_murata-electronics-blm18he102sn1d_C85828.html) | Murata Electronics | BLM18HE102SN1 | extended | 1 | 32872 | 6 / 0.0674 / 0.40 | 9 / 0.0674 / 0.61 |
| [C310048](https://jlcpcb.com/partdetail/Brightking-SMCJ33CATR13/C310048) | [SMCJ33CA/TR13](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_brightking-smcj33ca-tr13_C310048.html) | Brightking | SMCJ33CA | extended | 1 | 71259 | 3 / 0.1254 / 0.38 | 6 / 0.1254 / 0.75 |
| [C19269358](https://jlcpcb.com/partdetail/XUNPU-FPC_1_0FX_15PWCRH20/C19269358) | [FPC-1.0FX-15PWCR-H20](https://www.lcsc.com/product-detail/ffc-fpc-flat-flexible-connector-assemblies_xunpu-fpc-1-0fx-15pwcr-h20_C19269358.html) | XUNPU | FPC-1.0FX-15PWCR-H20 | extended | 1 | 2271 | 2 / 0.1908 / 0.38 | 5 / 0.1908 / 0.95 |
| [C116592](https://jlcpcb.com/partdetail/TexasInstruments-TPS563201DDCR/C116592) | [TPS563201DDCR](https://www.lcsc.com/product-detail/dc-dc-converters_texas-instruments-tps563201ddcr_C116592.html) | Texas Instruments | TPS563201 | extended | 1 | 10841 | 6 / 0.0632 / 0.38 | 9 / 0.0632 / 0.57 |
| [C3039696](https://jlcpcb.com/partdetail/3595089-CL05X475MQ5NUNC/C3039696) | [CL05X475MQ5NUNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05x475mq5nunc_C3039696.html) | Samsung Electro-Mechanics | 4.7u | extended | 1 | 4258 | 10 / 0.036 / 0.36 | 13 / 0.036 / 0.47 |
| [C21516](https://jlcpcb.com/partdetail/MurataElectronics-BLM15HD102SN1D/C21516) | [BLM15HD102SN1D](https://www.lcsc.com/product-detail/ferrite-beads_murata-electronics-blm15hd102sn1d_C21516.html) | Murata Electronics | BLM15HD102SN1 | extended | 2 | 100798 | 20 / 0.0173 / 0.35 | 20 / 0.0173 / 0.35 |
| [C8678](https://jlcpcb.com/partdetail/MDD_Microdiode_Semiconductor-SS34/C8678) | [SS34](https://www.lcsc.com/product-detail/schottky-diodes_mdd-microdiode-semiconductor-ss34_C8678.html) | MDD(Microdiode Semiconductor) | SS34 | basic | 1 | 3565959 | 10 / 0.0342 / 0.34 | 13 / 0.0342 / 0.44 |
| [C113110](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN16NG00D/C113110) | [LQW15AN16NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an16ng00d_C113110.html) | Murata Electronics | 16n | extended | 2 | 8805 | 8 / 0.0425 / 0.34 | 14 / 0.0425 / 0.60 |
| [C6364703](https://jlcpcb.com/partdetail/APV-AHW1608F1R0KTF/C6364703) | [AHW1608F-1R0KTF](https://www.lcsc.com/product-detail/inductors-smd_apv-ahw1608f-1r0ktf_C6364703.html) | APV | 1u | extended | 2 | 16796 | 8 / 0.0416 / 0.33 | 14 / 0.0416 / 0.58 |
| [C78413](https://jlcpcb.com/partdetail/Brightking-SMBJ18CATR13/C78413) | [SMBJ18CA/TR13](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_brightking-smbj18ca-tr13_C78413.html) | Brightking | SMBJ18CA | extended | 1 | 453023 | 6 / 0.0516 / 0.31 | 9 / 0.0516 / 0.46 |
| [C86130](https://jlcpcb.com/partdetail/MurataElectronics-LQW15ANR10J00D/C86130) | [LQW15ANR10J00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15anr10j00d_C86130.html) | Murata Electronics | 100n | extended | 1 | 31505 | 6 / 0.0513 / 0.31 | 9 / 0.0513 / 0.46 |
| [C1855077](https://jlcpcb.com/partdetail/YAGEO-CQ0402BRNPO9BNR20/C1855077) | [CQ0402BRNPO9BNR20](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cq0402brnpo9bnr20_C1855077.html) | YAGEO | 0.2p | extended | 1 | 2995 | 20 / 0.0151 / 0.30 | 20 / 0.0151 / 0.30 |
| [C434447](https://jlcpcb.com/partdetail/YongyuPhotoelectric-SZYY0402B/C434447) | [SZYY0402B](https://www.lcsc.com/product-detail/led-indication-discrete_yongyu-photoelectric-szyy0402b_C434447.html) | Yongyu Photoelectric | HB blue | extended | 1 | 406618 | 20 / 0.0148 / 0.30 | 20 / 0.0148 / 0.30 |
| [C100082](https://jlcpcb.com/partdetail/101296-CL10B225KP8NNNC/C100082) | [CL10B225KP8NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10b225kp8nnnc_C100082.html) | Samsung Electro-Mechanics | 2.2u | extended | 4 | 7316 | 20 / 0.0147 / 0.29 | 28 / 0.0147 / 0.41 |
| [C86139](https://jlcpcb.com/partdetail/MurataElectronics-LQW18ANR22G00D/C86139) | [LQW18ANR22G00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw18anr22g00d_C86139.html) | Murata Electronics | 220n | extended | 1 | 32096 | 6 / 0.0484 / 0.29 | 9 / 0.0484 / 0.44 |
| [C98095](https://jlcpcb.com/partdetail/MurataElectronics-LQW18ANR39G00D/C98095) | [LQW18ANR39G00D](https://www.lcsc.com/product-detail/inductors-smd_murata-electronics-lqw18anr39g00d_C98095.html) | Murata Electronics | 390n | extended | 1 | 18347 | 6 / 0.049 / 0.29 | 9 / 0.049 / 0.44 |
| [C167482](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN56NG00D/C167482) | [LQW15AN56NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an56ng00d_C167482.html) | Murata Electronics | 56n | extended | 1 | 97756 | 6 / 0.0456 / 0.27 | 9 / 0.0456 / 0.41 |
| [C2827654](https://jlcpcb.com/partdetail/TECHPUBLIC-USBLC62SC6/C2827654) | [USBLC6-2SC6](https://www.lcsc.com/product-detail/esd-and-surge-protection-tvs-esd_tech-public-usblc6-2sc6_C2827654.html) | TECH PUBLIC | USBLC6-2SC6 | extended | 1 | 205368 | 6 / 0.0446 / 0.27 | 9 / 0.0446 / 0.40 |
| [C307454](https://jlcpcb.com/partdetail/291128-CL05X105KA5NQNC/C307454) | [CL05X105KA5NQNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05x105ka5nqnc_C307454.html) | Samsung Electro-Mechanics | 1u | extended | 11 | 179422 | 32 / 0.008 / 0.26 | 65 / 0.008 / 0.52 |
| [C25503856](https://jlcpcb.com/partdetail/XINGLIGHT-XL1005UYC/C25503856) | [XL-1005UYC](https://www.lcsc.com/product-detail/led-indication-discrete_xinglight-xl-1005uyc_C25503856.html) | XINGLIGHT | CLK yellow | extended | 1 | 132345 | 20 / 0.0132 / 0.26 | 20 / 0.0132 / 0.26 |
| [C167485](https://jlcpcb.com/partdetail/MurataElectronics-LQW15AN62NG00D/C167485) | [LQW15AN62NG00D](https://www.lcsc.com/product-detail/power-inductors_murata-electronics-lqw15an62ng00d_C167485.html) | Murata Electronics | 62n | extended | 1 | 10178 | 6 / 0.0412 / 0.25 | 9 / 0.0412 / 0.37 |
| [C12624](https://jlcpcb.com/partdetail/Hubei_KENTOElec-KT0603G/C12624) | [KT-0603G](https://www.lcsc.com/product-detail/led-indication-discrete_hubei-kento-elec-kt-0603g_C12624.html) | Hubei KENTO Elec | green | extended | 1 | 322509 | 20 / 0.0118 / 0.24 | 21 / 0.0118 / 0.25 |
| [C304314](https://jlcpcb.com/partdetail/TAITECH-HCB1608KF221T20/C304314) | [HCB1608KF-221T20](https://www.lcsc.com/product-detail/ferrite-beads_tai-tech-hcb1608kf-221t20_C304314.html) | TAI-TECH | 220R@100MHz | extended | 5 | 761756 | 20 / 0.0115 / 0.23 | 35 / 0.0115 / 0.40 |
| [C25503345](https://jlcpcb.com/partdetail/XINGLIGHT-XL1005SURC/C25503345) | [XL-1005SURC](https://www.lcsc.com/product-detail/led-indication-discrete_xinglight-xl-1005surc_C25503345.html) | XINGLIGHT | ADCR red / ADCS red / TX red / ERR red | extended | 4 | 1501691 | 26 / 0.0084 / 0.22 | 38 / 0.0084 / 0.32 |
| [C107335](https://jlcpcb.com/partdetail/TDK-MPZ1608S601ATA00/C107335) | [MPZ1608S601ATA00](https://www.lcsc.com/product-detail/ferrite-beads_tdk-mpz1608s601ata00_C107335.html) | TDK | 600R@100MHz | extended | 5 | 756146 | 20 / 0.0104 / 0.21 | 35 / 0.0104 / 0.36 |
| [C88219](https://jlcpcb.com/partdetail/89397-0603B104K101NT/C88219) | [0603B104K101NT](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0603b104k101nt_C88219.html) | FH (Guangdong Fenghua Advanced Tech) | 100n 100V | extended | 1 | 669613 | 20 / 0.0093 / 0.19 | 20 / 0.0093 / 0.19 |
| [C9196](https://jlcpcb.com/partdetail/9721-1206B102K202NT/C9196) | [1206B102K202NT](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-1206b102k202nt_C9196.html) | FH (Guangdong Fenghua Advanced Tech) | 1n 2kV | basic | 1 | 1868056 | 12 / 0.0154 / 0.18 | 15 / 0.0154 / 0.23 |
| [C32713279](https://jlcpcb.com/partdetail/hanxia-HX_PZ2_54_2x6PZZ/C32713279) | [HX PZ2.54-2x6P ZZ](https://www.lcsc.com/product-detail/pin-headers_hanxia-hx-pz2-54-2x6p-zz_C32713279.html) | hanxia | Pmod | extended | 1 | 18333 | 2 / 0.0925 / 0.18 | 5 / 0.0925 / 0.46 |
| [C8545](https://jlcpcb.com/partdetail/9040-2N7002/C8545) | [2N7002](https://www.lcsc.com/product-detail/mosfets_jiangsu-changjing-electronics-technology-co-ltd-2n7002_C8545.html) | Jiangsu Changjing Electronics Technology Co., Ltd. | 2N7002 | basic | 2 | 4549272 | 12 / 0.0153 / 0.18 | 18 / 0.0153 / 0.28 |
| [C307331](https://jlcpcb.com/partdetail/291005-CL05B104KB54PNC/C307331) | [CL05B104KB54PNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b104kb54pnc_C307331.html) | Samsung Electro-Mechanics | 100n 1% | basic | 2 | 20933434 | 20 / 0.0085 / 0.17 | 22 / 0.0085 / 0.19 |
| [C21120](https://jlcpcb.com/partdetail/21832-CL10B224KA8NNNC/C21120) | [CL10B224KA8NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10b224ka8nnnc_C21120.html) | Samsung Electro-Mechanics | 220n 25V | basic | 2 | 823396 | 20 / 0.0078 / 0.16 | 20 / 0.0078 / 0.16 |
| [C15195](https://jlcpcb.com/partdetail/15869-CL05B103KB5NNNC/C15195) | [CL05B103KB5NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl05b103kb5nnnc_C15195.html) | Samsung Electro-Mechanics | 10n | basic | 15 | 4339105 | 45 / 0.0035 / 0.16 | 90 / 0.0035 / 0.32 |
| [C327229](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN1R3/C327229) | [CC0402BRNPO9BN1R3](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn1r3_C327229.html) | YAGEO | 1.3p | extended | 1 | 22217 | 20 / 0.0081 / 0.16 | 20 / 0.0081 / 0.16 |
| [C541342](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN6R2/C541342) | [CC0402BRNPO9BN6R2](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn6r2_C541342.html) | YAGEO | 6.2p | extended | 1 | 10888 | 20 / 0.0073 / 0.15 | 20 / 0.0073 / 0.15 |
| [C541440](https://jlcpcb.com/partdetail/YAGEO-CC0402FRNPO9BN910/C541440) | [CC0402FRNPO9BN910](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402frnpo9bn910_C541440.html) | YAGEO | 91p | extended | 2 | 720 | 20 / 0.0076 / 0.15 | 20 / 0.0076 / 0.15 |
| [C21122](https://jlcpcb.com/partdetail/21834-CL10B223KB8NNNC/C21122) | [CL10B223KB8NNNC](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_samsung-electro-mechanics-cl10b223kb8nnnc_C21122.html) | Samsung Electro-Mechanics | 22n | basic | 1 | 1209491 | 20 / 0.006 / 0.12 | 20 / 0.006 / 0.12 |
| [C576704](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN111/C576704) | [CC0402JRNPO9BN111](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn111_C576704.html) | YAGEO | 110p | extended | 1 | 40029 | 20 / 0.0061 / 0.12 | 20 / 0.0061 / 0.12 |
| [C916374](https://jlcpcb.com/partdetail/JSMSEMI-MMBT3904/C916374) | [MMBT3904](https://www.lcsc.com/product-detail/bipolar-bjt_jsmsemi-mmbt3904_C916374.html) | JSMSEMI | MMBT3904 | extended | 4 | 1209541 | 13 / 0.009 / 0.12 | 25 / 0.009 / 0.22 |
| [C106200](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN101/C106200) | [CC0402JRNPO9BN101](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn101_C106200.html) | YAGEO | 100p | extended | 31 | 1678961 | 82 / 0.0014 / 0.11 | 175 / 0.0014 / 0.24 |
| [C576706](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN161/C576706) | [CC0402JRNPO9BN161](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn161_C576706.html) | YAGEO | 160p | extended | 3 | 17737 | 20 / 0.0055 / 0.11 | 25 / 0.0055 / 0.14 |
| [C25499](https://jlcpcb.com/partdetail/26242-4D02WGJ0220TCE/C25499) | [4D02WGJ0220TCE](https://www.lcsc.com/product-detail/resistor-networks-arrays_uni-royal-uniroyal-elec-4d02wgj0220tce_C25499.html) | UNI-ROYAL(Uniroyal Elec) | 4x22 | extended | 7 | 437952 | 24 / 0.0046 / 0.11 | 45 / 0.0046 / 0.21 |
| [C327205](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN8R2/C327205) | [CC0402BRNPO9BN8R2](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn8r2_C327205.html) | YAGEO | 8.2p | extended | 5 | 328231 | 20 / 0.0048 / 0.10 | 35 / 0.0048 / 0.17 |
| [C106223](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN390/C106223) | [CC0402JRNPO9BN390](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn390_C106223.html) | YAGEO | 39p | extended | 1 | 108708 | 20 / 0.0048 / 0.10 | 20 / 0.0048 / 0.10 |
| [C505468](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN5R6/C505468) | [CC0402BRNPO9BN5R6](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn5r6_C505468.html) | YAGEO | 5.6p | extended | 2 | 110285 | 20 / 0.0048 / 0.10 | 20 / 0.0048 / 0.10 |
| [C131337](https://jlcpcb.com/partdetail/JST-B2B_PH_K_S_LF_SN/C131337) | [B2B-PH-K-S(LF)(SN)](https://www.lcsc.com/product-detail/wire-to-board-connector_jst-b2b-ph-k-s-lf-sn_C131337.html) | JST | FAN 5V | extended | 1 | 413362 | 3 / 0.0311 / 0.09 | 6 / 0.0311 / 0.19 |
| [C3025681](https://jlcpcb.com/partdetail/PANASONIC-ERJ2RKF3831X/C3025681) | [ERJ2RKF3831X](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_panasonic-erj2rkf3831x_C3025681.html) | PANASONIC | 3.83k | extended | 2 | 15145 | 20 / 0.0045 / 0.09 | 20 / 0.0045 / 0.09 |
| [C106998](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN151/C106998) | [CC0402JRNPO9BN151](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn151_C106998.html) | YAGEO | 150p | extended | 1 | 321707 | 20 / 0.0042 / 0.08 | 20 / 0.0042 / 0.08 |
| [C53987](https://jlcpcb.com/partdetail/55004-0603B472K500NT/C53987) | [0603B472K500NT](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0603b472k500nt_C53987.html) | FH (Guangdong Fenghua Advanced Tech) | 4.7n | basic | 1 | 1184880 | 20 / 0.0042 / 0.08 | 20 / 0.0042 / 0.08 |
| [C106999](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN181/C106999) | [CC0402JRNPO9BN181](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn181_C106999.html) | YAGEO | 180p | extended | 1 | 296412 | 20 / 0.0038 / 0.08 | 20 / 0.0038 / 0.08 |
| [C107006](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN331/C107006) | [CC0402JRNPO9BN331](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn331_C107006.html) | YAGEO | 330p | extended | 2 | 216732 | 20 / 0.0042 / 0.08 | 20 / 0.0042 / 0.08 |
| [C106202](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN180/C106202) | [CC0402JRNPO9BN180](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn180_C106202.html) | YAGEO | 18p | extended | 2 | 1398641 | 20 / 0.0038 / 0.08 | 20 / 0.0038 / 0.08 |
| [C25087](https://jlcpcb.com/partdetail/25830-0402WGF2000TCE/C25087) | [0402WGF2000TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2000tce_C25087.html) | UNI-ROYAL(Uniroyal Elec) | 200 | basic | 21 | 1400379 | 52 / 0.0016 / 0.08 | 115 / 0.0016 / 0.18 |
| [C1523](https://jlcpcb.com/partdetail/1875-0402B102K500NT/C1523) | [0402B102K500NT](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0402b102k500nt_C1523.html) | FH (Guangdong Fenghua Advanced Tech) | 1n | basic | 12 | 4217352 | 39 / 0.0017 / 0.07 | 75 / 0.0017 / 0.13 |
| [C327209](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN1R8/C327209) | [CC0402BRNPO9BN1R8](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn1r8_C327209.html) | YAGEO | 1.8p | extended | 1 | 407881 | 20 / 0.0034 / 0.07 | 20 / 0.0034 / 0.07 |
| [C25744](https://jlcpcb.com/partdetail/26487-0402WGF1002TCE/C25744) | [0402WGF1002TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1002tce_C25744.html) | UNI-ROYAL(Uniroyal Elec) | 10k / 10k 1% | basic | 34 | 37893398 | 83 / 0.0009 / 0.07 | 185 / 0.0009 / 0.17 |
| [C25076](https://jlcpcb.com/partdetail/25819-0402WGF1000TCE/C25076) | [0402WGF1000TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1000tce_C25076.html) | UNI-ROYAL(Uniroyal Elec) | 100 | basic | 23 | 8004259 | 61 / 0.0011 / 0.07 | 130 / 0.0011 / 0.14 |
| [C482069](https://jlcpcb.com/partdetail/VishayIntertech-CRCW04021K02FKED/C482069) | [CRCW04021K02FKED](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_vishay-intertech-crcw04021k02fked_C482069.html) | Vishay Intertech | 1.02k 1% | extended | 1 | 39826 | 20 / 0.0033 / 0.07 | 20 / 0.0033 / 0.07 |
| [C4410](https://jlcpcb.com/partdetail/4817-1206W4F1001T5E/C4410) | [1206W4F1001T5E](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-1206w4f1001t5e_C4410.html) | UNI-ROYAL(Uniroyal Elec) | 1k 1% | basic | 2 | 1518904 | 15 / 0.0047 / 0.07 | 15 / 0.0047 / 0.07 |
| [C326937](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN2R7/C326937) | [CC0402BRNPO9BN2R7](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn2r7_C326937.html) | YAGEO | 2.7p | extended | 1 | 258135 | 20 / 0.0032 / 0.06 | 20 / 0.0032 / 0.06 |
| [C130117](https://jlcpcb.com/partdetail/YAGEO-CC0402CRNPO9BN5R0/C130117) | [CC0402CRNPO9BN5R0](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402crnpo9bn5r0_C130117.html) | YAGEO | 5p | extended | 2 | 46307 | 20 / 0.0024 / 0.05 | 20 / 0.0024 / 0.05 |
| [C1532](https://jlcpcb.com/partdetail/1884-0402B223K500NT/C1532) | [0402B223K500NT](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_fh-guangdong-fenghua-advanced-tech-0402b223k500nt_C1532.html) | FH (Guangdong Fenghua Advanced Tech) | 22n | basic | 2 | 692822 | 20 / 0.0026 / 0.05 | 20 / 0.0026 / 0.05 |
| [C189470](https://jlcpcb.com/partdetail/YAGEO-CC0402CRNPO9BN6R8/C189470) | [CC0402CRNPO9BN6R8](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402crnpo9bn6r8_C189470.html) | YAGEO | 6.8p | extended | 3 | 136162 | 20 / 0.0023 / 0.05 | 25 / 0.0023 / 0.06 |
| [C527000](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN110/C527000) | [CC0402JRNPO9BN110](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn110_C527000.html) | YAGEO | 11p | extended | 2 | 14571 | 20 / 0.0026 / 0.05 | 20 / 0.0026 / 0.05 |
| [C505479](https://jlcpcb.com/partdetail/YAGEO-CC0402CRNPO9BN7R5/C505479) | [CC0402CRNPO9BN7R5](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402crnpo9bn7r5_C505479.html) | YAGEO | 7.5p | extended | 1 | 20220 | 20 / 0.0023 / 0.05 | 20 / 0.0023 / 0.05 |
| [C277490](https://jlcpcb.com/partdetail/YAGEO-CC0402CRNPO9BN1R2/C277490) | [CC0402CRNPO9BN1R2](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402crnpo9bn1r2_C277490.html) | YAGEO | 1.2p | extended | 1 | 60546 | 20 / 0.0024 / 0.05 | 20 / 0.0024 / 0.05 |
| [C114394](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN360/C114394) | [CC0402JRNPO9BN360](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn360_C114394.html) | YAGEO | 36p | extended | 2 | 153624 | 20 / 0.0027 / 0.05 | 20 / 0.0027 / 0.05 |
| [C25105](https://jlcpcb.com/partdetail/25848-0402WGF330JTCE/C25105) | [0402WGF330JTCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf330jtce_C25105.html) | UNI-ROYAL(Uniroyal Elec) | 33 | basic | 18 | 3870499 | 51 / 0.0009 / 0.05 | 105 / 0.0009 / 0.09 |
| [C106203](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN220/C106203) | [CC0402JRNPO9BN220](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn220_C106203.html) | YAGEO | 22p | extended | 9 | 1058225 | 28 / 0.0016 / 0.04 | 55 / 0.0016 / 0.09 |
| [C281763](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN620/C281763) | [CC0402JRNPO9BN620](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn620_C281763.html) | YAGEO | 62p | extended | 3 | 19971 | 20 / 0.0021 / 0.04 | 25 / 0.0021 / 0.05 |
| [C107005](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN330/C107005) | [CC0402JRNPO9BN330](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn330_C107005.html) | YAGEO | 33p | extended | 8 | 6168015 | 26 / 0.0015 / 0.04 | 50 / 0.0015 / 0.07 |
| [C281756](https://jlcpcb.com/partdetail/YAGEO-CC0402BRNPO9BN2R0/C281756) | [CC0402BRNPO9BN2R0](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402brnpo9bn2r0_C281756.html) | YAGEO | 2p | extended | 1 | 437093 | 20 / 0.0021 / 0.04 | 20 / 0.0021 / 0.04 |
| [C130119](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN130/C130119) | [CC0402JRNPO9BN130](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn130_C130119.html) | YAGEO | 13p | extended | 1 | 10266 | 20 / 0.0018 / 0.04 | 20 / 0.0018 / 0.04 |
| [C226372](https://jlcpcb.com/partdetail/YAGEO-AC0402FR0724R9L/C226372) | [AC0402FR-0724R9L](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-ac0402fr-0724r9l_C226372.html) | YAGEO | 24.9 | extended | 7 | 173450 | 24 / 0.0018 / 0.04 | 45 / 0.0018 / 0.08 |
| [C25803](https://jlcpcb.com/partdetail/26546-0603WAF1003T5E/C25803) | [0603WAF1003T5E](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0603waf1003t5e_C25803.html) | UNI-ROYAL(Uniroyal Elec) | 100k | basic | 1 | 16774598 | 20 / 0.002 / 0.04 | 20 / 0.002 / 0.04 |
| [C137761](https://jlcpcb.com/partdetail/YAGEO-RC0603FR0724K9L/C137761) | [RC0603FR-0724K9L](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0603fr-0724k9l_C137761.html) | YAGEO | 24.9k | extended | 1 | 1631229 | 20 / 0.0018 / 0.04 | 20 / 0.0018 / 0.04 |
| [C2930090](https://jlcpcb.com/partdetail/FOJAN-FRC0603F3092TS/C2930090) | [FRC0603F3092TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0603f3092ts_C2930090.html) | FOJAN | 30.9k | extended | 1 | 298760 | 20 / 0.0019 / 0.04 | 20 / 0.0019 / 0.04 |
| [C11702](https://jlcpcb.com/partdetail/12256-0402WGF1001TCE/C11702) | [0402WGF1001TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1001tce_C11702.html) | UNI-ROYAL(Uniroyal Elec) | 1k | basic | 16 | 20252666 | 42 / 0.001 / 0.04 | 90 / 0.001 / 0.09 |
| [C25867](https://jlcpcb.com/partdetail/26610-0402WGF1501TCE/C25867) | [0402WGF1501TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1501tce_C25867.html) | UNI-ROYAL(Uniroyal Elec) | 1.5k | basic | 3 | 1367269 | 21 / 0.0018 / 0.04 | 30 / 0.0018 / 0.05 |
| [C107000](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN200/C107000) | [CC0402JRNPO9BN200](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn200_C107000.html) | YAGEO | 20p | extended | 4 | 1867361 | 20 / 0.0014 / 0.03 | 30 / 0.0014 / 0.04 |
| [C107011](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN820/C107011) | [CC0402JRNPO9BN820](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn820_C107011.html) | YAGEO | 82p | extended | 1 | 343492 | 20 / 0.0017 / 0.03 | 20 / 0.0017 / 0.03 |
| [C60137](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN470/C60137) | [CC0402JRNPO9BN470](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn470_C60137.html) | YAGEO | 47p | extended | 1 | 1804447 | 20 / 0.0014 / 0.03 | 20 / 0.0014 / 0.03 |
| [C106199](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN100/C106199) | [CC0402JRNPO9BN100](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn100_C106199.html) | YAGEO | 10p | extended | 2 | 945503 | 20 / 0.0014 / 0.03 | 22 / 0.0014 / 0.03 |
| [C477610](https://jlcpcb.com/partdetail/YAGEO-RC0402FR07130RL/C477610) | [RC0402FR-07130RL](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0402fr-07130rl_C477610.html) | YAGEO | 130 | extended | 2 | 23181 | 20 / 0.0014 / 0.03 | 20 / 0.0014 / 0.03 |
| [C25120](https://jlcpcb.com/partdetail/25863-0402WGF499JTCE/C25120) | [0402WGF499JTCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf499jtce_C25120.html) | UNI-ROYAL(Uniroyal Elec) | 49.9 | basic | 8 | 1598179 | 26 / 0.0011 / 0.03 | 50 / 0.0011 / 0.06 |
| [C25900](https://jlcpcb.com/partdetail/26643-0402WGF4701TCE/C25900) | [0402WGF4701TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf4701tce_C25900.html) | UNI-ROYAL(Uniroyal Elec) | 4.7k | basic | 9 | 13856949 | 28 / 0.0012 / 0.03 | 55 / 0.0012 / 0.07 |
| [C423207](https://jlcpcb.com/partdetail/416157-0402WGF2550TCE/C423207) | [0402WGF2550TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2550tce_C423207.html) | UNI-ROYAL(Uniroyal Elec) | 255 | extended | 2 | 9511 | 20 / 0.0013 / 0.03 | 20 / 0.0013 / 0.03 |
| [C620468](https://jlcpcb.com/partdetail/650339-0402WGF115JTCE/C620468) | [0402WGF115JTCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf115jtce_C620468.html) | UNI-ROYAL(Uniroyal Elec) | 11.5 | extended | 8 | 9550 | 26 / 0.0011 / 0.03 | 50 / 0.0011 / 0.06 |
| [C25741](https://jlcpcb.com/partdetail/26484-0402WGF1003TCE/C25741) | [0402WGF1003TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1003tce_C25741.html) | UNI-ROYAL(Uniroyal Elec) | 100k | basic | 8 | 15050652 | 28 / 0.0009 / 0.03 | 52 / 0.0009 / 0.05 |
| [C2933256](https://jlcpcb.com/partdetail/FOJAN-FRC0603F7321TS/C2933256) | [FRC0603F7321TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0603f7321ts_C2933256.html) | FOJAN | 7.32k | extended | 1 | 420736 | 20 / 0.0017 / 0.03 | 20 / 0.0017 / 0.03 |
| [C25814](https://jlcpcb.com/partdetail/26557-0603WAF3163T5E/C25814) | [0603WAF3163T5E](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0603waf3163t5e_C25814.html) | UNI-ROYAL(Uniroyal Elec) | 316k | extended | 1 | 66227 | 20 / 0.0017 / 0.03 | 20 / 0.0017 / 0.03 |
| [C25792](https://jlcpcb.com/partdetail/26535-0402WGF4702TCE/C25792) | [0402WGF4702TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf4702tce_C25792.html) | UNI-ROYAL(Uniroyal Elec) | 47k | basic | 1 | 3799647 | 20 / 0.0017 / 0.03 | 20 / 0.0017 / 0.03 |
| [C22935](https://jlcpcb.com/partdetail/23662-0603WAF1004T5E/C22935) | [0603WAF1004T5E](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0603waf1004t5e_C22935.html) | UNI-ROYAL(Uniroyal Elec) | 1M | basic | 1 | 4849111 | 20 / 0.0015 / 0.03 | 20 / 0.0015 / 0.03 |
| [C163481](https://jlcpcb.com/partdetail/YAGEO-RC0402FR071K8L/C163481) | [RC0402FR-071K8L](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0402fr-071k8l_C163481.html) | YAGEO | 1.8k | extended | 1 | 89571 | 20 / 0.0013 / 0.03 | 20 / 0.0013 / 0.03 |
| [C281755](https://jlcpcb.com/partdetail/YAGEO-CC0402JRNPO9BN240/C281755) | [CC0402JRNPO9BN240](https://www.lcsc.com/product-detail/multilayer-ceramic-capacitors-mlcc-smd-smt_yageo-cc0402jrnpo9bn240_C281755.html) | YAGEO | 24p | extended | 3 | 128322 | 20 / 0.0012 / 0.02 | 25 / 0.0012 / 0.03 |
| [C17168](https://jlcpcb.com/partdetail/17853-0402WGF0000TCE/C17168) | [0402WGF0000TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf0000tce_C17168.html) | UNI-ROYAL(Uniroyal Elec) | 0R / 0 | basic | 2 | 12984652 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C3013184](https://jlcpcb.com/partdetail/FOJAN-FRC0402F64R9TS/C3013184) | [FRC0402F64R9TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f64r9ts_C3013184.html) | FOJAN | 64.9 | extended | 3 | 48650 | 20 / 0.0008 / 0.02 | 25 / 0.0008 / 0.02 |
| [C2930008](https://jlcpcb.com/partdetail/FOJAN-FRC0402F4301TS/C2930008) | [FRC0402F4301TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f4301ts_C2930008.html) | FOJAN | 4.3k | extended | 4 | 541527 | 20 / 0.001 / 0.02 | 30 / 0.001 / 0.03 |
| [C7467414](https://jlcpcb.com/partdetail/FOJAN-FRC0402F1150TS/C7467414) | [FRC0402F1150TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f1150ts_C7467414.html) | FOJAN | 115 | extended | 1 | 31806 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C270625](https://jlcpcb.com/partdetail/260005-0402WGF240JTCE/C270625) | [0402WGF240JTCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf240jtce_C270625.html) | UNI-ROYAL(Uniroyal Elec) | 24 | extended | 2 | 169574 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C25765](https://jlcpcb.com/partdetail/26508-0402WGF2002TCE/C25765) | [0402WGF2002TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2002tce_C25765.html) | UNI-ROYAL(Uniroyal Elec) | 20k | basic | 1 | 2829228 | 20 / 0.0009 / 0.02 | 20 / 0.0009 / 0.02 |
| [C25079](https://jlcpcb.com/partdetail/25822-0402WGF1200TCE/C25079) | [0402WGF1200TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1200tce_C25079.html) | UNI-ROYAL(Uniroyal Elec) | 120 | basic | 3 | 2588090 | 21 / 0.0011 / 0.02 | 30 / 0.0011 / 0.03 |
| [C2998115](https://jlcpcb.com/partdetail/FOJAN-FRC0402F1911TS/C2998115) | [FRC0402F1911TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f1911ts_C2998115.html) | FOJAN | 1.91k 1% | extended | 1 | 88111 | 20 / 0.0009 / 0.02 | 20 / 0.0009 / 0.02 |
| [C138027](https://jlcpcb.com/partdetail/YAGEO-RC0402FR0724K9L/C138027) | [RC0402FR-0724K9L](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0402fr-0724k9l_C138027.html) | YAGEO | 24.9k | extended | 1 | 913934 | 20 / 0.0012 / 0.02 | 20 / 0.0012 / 0.02 |
| [C122548](https://jlcpcb.com/partdetail/123817-0402WGF3322TCE/C122548) | [0402WGF3322TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf3322tce_C122548.html) | UNI-ROYAL(Uniroyal Elec) | 33.2k | extended | 1 | 528274 | 20 / 0.0011 / 0.02 | 20 / 0.0011 / 0.02 |
| [C11457](https://jlcpcb.com/partdetail/12011-0402WGF3241TCE/C11457) | [0402WGF3241TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf3241tce_C11457.html) | UNI-ROYAL(Uniroyal Elec) | 3.24k | extended | 1 | 64777 | 20 / 0.0012 / 0.02 | 20 / 0.0012 / 0.02 |
| [C141680](https://jlcpcb.com/partdetail/YAGEO-RC0603FR076K04L/C141680) | [RC0603FR-076K04L](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_yageo-rc0603fr-076k04l_C141680.html) | YAGEO | 6.04k | extended | 1 | 20416 | 20 / 0.0011 / 0.02 | 20 / 0.0011 / 0.02 |
| [C25860](https://jlcpcb.com/partdetail/26603-0402WGF1101TCE/C25860) | [0402WGF1101TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf1101tce_C25860.html) | UNI-ROYAL(Uniroyal Elec) | 1.10k 1% | extended | 1 | 806089 | 20 / 0.0012 / 0.02 | 20 / 0.0012 / 0.02 |
| [C25092](https://jlcpcb.com/partdetail/25835-0402WGF220JTCE/C25092) | [0402WGF220JTCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf220jtce_C25092.html) | UNI-ROYAL(Uniroyal Elec) | 22 | basic | 1 | 6664530 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C25882](https://jlcpcb.com/partdetail/26625-0402WGF2401TCE/C25882) | [0402WGF2401TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2401tce_C25882.html) | UNI-ROYAL(Uniroyal Elec) | 2.4k | preferred | 1 | 686623 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C25104](https://jlcpcb.com/partdetail/25847-0402WGF3300TCE/C25104) | [0402WGF3300TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf3300tce_C25104.html) | UNI-ROYAL(Uniroyal Elec) | 330 | basic | 3 | 2073577 | 20 / 0.001 / 0.02 | 25 / 0.001 / 0.03 |
| [C25872](https://jlcpcb.com/partdetail/26615-0402WGF2152TCE/C25872) | [0402WGF2152TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2152tce_C25872.html) | UNI-ROYAL(Uniroyal Elec) | 21.5k 1% | extended | 1 | 286834 | 20 / 0.0012 / 0.02 | 20 / 0.0012 / 0.02 |
| [C29402](https://jlcpcb.com/partdetail/30156-0402WGF3012TCE/C29402) | [0402WGF3012TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf3012tce_C29402.html) | UNI-ROYAL(Uniroyal Elec) | 30.1k 1% | extended | 1 | 150988 | 20 / 0.0012 / 0.02 | 20 / 0.0012 / 0.02 |
| [C25879](https://jlcpcb.com/partdetail/26622-0402WGF2201TCE/C25879) | [0402WGF2201TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2201tce_C25879.html) | UNI-ROYAL(Uniroyal Elec) | 2.2k | basic | 4 | 2824335 | 20 / 0.001 / 0.02 | 30 / 0.001 / 0.03 |
| [C25908](https://jlcpcb.com/partdetail/26651-0402WGF5601TCE/C25908) | [0402WGF5601TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5601tce_C25908.html) | UNI-ROYAL(Uniroyal Elec) | 5.6k | preferred | 1 | 298420 | 20 / 0.0009 / 0.02 | 20 / 0.0009 / 0.02 |
| [C25794](https://jlcpcb.com/partdetail/26537-0402WGF5102TCE/C25794) | [0402WGF5102TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5102tce_C25794.html) | UNI-ROYAL(Uniroyal Elec) | 51k | basic | 1 | 1136451 | 20 / 0.0011 / 0.02 | 20 / 0.0011 / 0.02 |
| [C25768](https://jlcpcb.com/partdetail/26511-0402WGF2202TCE/C25768) | [0402WGF2202TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2202tce_C25768.html) | UNI-ROYAL(Uniroyal Elec) | 22k | basic | 1 | 1695548 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C25117](https://jlcpcb.com/partdetail/25860-0402WGF4700TCE/C25117) | [0402WGF4700TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf4700tce_C25117.html) | UNI-ROYAL(Uniroyal Elec) | 470 | basic | 2 | 2256981 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C2998176](https://jlcpcb.com/partdetail/FOJAN-FRC0402F2103TS/C2998176) | [FRC0402F2103TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f2103ts_C2998176.html) | FOJAN | 210k | extended | 1 | 449779 | 20 / 0.0008 / 0.02 | 20 / 0.0008 / 0.02 |
| [C25890](https://jlcpcb.com/partdetail/26633-0402WGF3301TCE/C25890) | [0402WGF3301TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf3301tce_C25890.html) | UNI-ROYAL(Uniroyal Elec) | 3.3k | basic | 1 | 1719918 | 20 / 0.001 / 0.02 | 20 / 0.001 / 0.02 |
| [C25905](https://jlcpcb.com/partdetail/26648-0402WGF5101TCE/C25905) | [0402WGF5101TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf5101tce_C25905.html) | UNI-ROYAL(Uniroyal Elec) | 5.1k | basic | 2 | 8658113 | 20 / 0.0008 / 0.02 | 25 / 0.0008 / 0.02 |
| [C2909380](https://jlcpcb.com/partdetail/FOJAN-FRC0402F68R0TS/C2909380) | [FRC0402F68R0TS](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_fojan-frc0402f68r0ts_C2909380.html) | FOJAN | 68 | extended | 1 | 1003793 | 20 / 0.0007 / 0.01 | 20 / 0.0007 / 0.01 |
| [C26960](https://jlcpcb.com/partdetail/27709-0402WGF2262TCE/C26960) | [0402WGF2262TCE](https://www.lcsc.com/product-detail/chip-resistor-surface-mount_uni-royal-uniroyal-elec-0402wgf2262tce_C26960.html) | UNI-ROYAL(Uniroyal Elec) | 22.6k | extended | 1 | 37950 | 20 / 0.0007 / 0.01 | 20 / 0.0007 / 0.01 |
| none |  |  | HFM AMS24D-40MZ5-F |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | HFM AMS24D-40MZ5-C |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | HFM AMS24D-40MZ5-D |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | HFM AMS24A-40MZ5-E |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | H-MTD E6S24A-40MT5-Z |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | TC1-1-13M+ |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| none |  |  | Si549 LVPECL 3V3 pinout C |  | 1 |  | 2 / n/a / n/a | 5 / n/a / n/a |
| | **Total** | | | | | | **1673.31** | **3971.73** |
<!-- parts:end -->

Two lines changed against the BOM of 2 October, because their part ran out (`lcsc_select.py` re-run
on 10 Nov):
- **22.6 kΩ:** C26960 (16 in stock, sold by the reel) → **C100316**, LIZ CR0402FF2262G. Still
  ±1 %, but ±200 ppm/°C against ±100.
- **PROG switch:** TL3342F160QG (0 in stock) → **TL3342F450QG**, the same switch with a 4.5 N
  actuation force against 1.6 N.

---

## 5. Not from JLCPCB

| Item | Why | Price |
|---|---|---|
| **Si549** (Y401), LVPECL, 3.3 V, pinout C, 5 × 7 mm | Skyworks builds the ordering code per configuration; no LCSC code. Order from Skyworks or a distributor and consign it | Not quoted; ~$15–25 each `[E]` |
| **TC1-1-13M+** (T1301), the mixer's input balun | LCSC's only part of that name is HLT's H3-TC1-1-13M+, a clone in a 5-pad body with another pin-out that does not fit the footprint ([RX_VU_SPEC](RX_VU_SPEC.md)). Order Mini-Circuits' part from a distributor and consign it | Not quoted; ~$3 each `[E]` |
| Kria KV260 | The host | Already bought |
| 12 V supply, ribbon to AERIS-10 | | See [SHOPPING_LIST.md](SHOPPING_LIST.md) |
