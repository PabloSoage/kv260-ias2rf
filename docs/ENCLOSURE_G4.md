# Rev09 sealed metal enclosure (G4)

*4 December 2026, corrected on 24 December · concept model `_work/mech/build_case_g4.py`, check `_work/mech/check_case_g4.py` · STLs
`mech/case_g4_tray.stl`, `mech/case_g4_lid.stl`, `mech/case_panel_west.stl`, `mech/case_panel_j961.stl`,
`mech/case_panel_nose.stl`*

The Rev09 board is built for the vehicle (G1), so it goes into a sealed aluminium housing in the way an ECU
does. The housing replaces the printed case of [ENCLOSURE.md](ENCLOSURE.md) for the vehicle build; the printed
case stays for the bench. The model and the check are concept level: every dimension marked `[E]` is an
estimate to confirm against the maker's drawing (or a part in hand) before machining, and `[V]` marks what
was checked against a drawing or data sheet.

**Corrected on 24 December.** The west panel, over the three HFM quads, was redesigned so that its seal closes (section 3). The connector models were redrawn from the makers' drawings and checked against Rosenberger's
own 3-D files, and the housing followed: three seal faces moved by 0.5 to 2.2 mm, and the windows now follow the heads' real outline.
Two screw bosses that stood in front of the USB and the CAN/GPS feed-throughs moved, and one USB feed-through went
to the east wall. The earlier STL files also had some tilted faces on the lid and the
tray; the script now stops if there is one. The renders leave out the gland and the feed-throughs.

![The housing, closed](img/case_g4_closed.jpg)

![The west panel, lifted off its sill](img/case_g4_seal.jpg)

*The lid off and the west panel lifted: it comes down over the three quads, whose flanges go into its slots (section 3).*

## 1. Targets and operating limit

| Item | Target | Status |
|---|---|---|
| Mounting place | In the cabin, sheltered: not in direct sun, not near heater outlets | owner, 4 Dec |
| Ingress | **IP5K4** (ISO 20653): dust protected, splashing water | stands for that place; every connector's seal closes on the model `[E]` (section 5), to prove with a spray test on the first housing |
| Impact | IK08 (4 mm aluminium walls) | `[E]` |
| **Operating limit (outside ambient)** | **54 °C**, published until the bench measures it. At 56 °C outside, F5 puts the K26 at 84.5 °C worst case with its fan-sink base tied to the lid (section 2, K26 block), 0.5 K under its 85 °C: too thin to publish. The 2 K step and the 6 W/(m K) pad give it margin | F5 on this housing `[E]`; re-run with the 6 W/(m K) pad pending; bench |
| Why there is a limit | Cabin air reaches **85 °C** in a parked car (ISO 16750-4). The KV260 stays as it is, commercial K26 on its own carrier: the owner's justified exception (G2), since the whole board is built on that carrier. So the unit is specified to 54 °C ambient (section 1 above), and above that it must stay off or throttle | owner, 4 Dec |
| Ways to raise the limit | the industrial K26I (Tj 100 °C, about 70 °C ambient per §8), and the cooling upgrades in section 4 | options, not the plan; F5 ranks them |
| Vibration | The housing hangs on four elastomer isolators (M6), sized for the vehicle profile `[E]`. The boards are fixed rigidly inside it, so the KV260 and the adapter see the vehicle only through that damping | F13/F14 check the stack's modes clear of the vehicle band, and that the BM20 board-to-board joint and the SOM connector are not overstressed |

Nothing rigid bypasses the isolation:

- **Cables** leave through parts fixed to the housing.
- **The harness outside** gets slack and strain relief at the vehicle side.
- **The lid** touches the boards only through compliant gap pads. Its pedestals rest on the adapter's hot parts. On the KV260 it touches only the base of the fan-sink, through the K26 block's gap pad (section 2).

## 2. Construction

- **Tray, lid and three connector panels, aluminium** (machined from plate, or cast in AlSi10Mg for a series), bead blasted.
  - Walls are 4 mm thick and the floor is 3 mm.
  - Outside dimensions: 253.8 x 181.2 mm in plan (with the nose), 47.3 mm high, 57.3 mm over the fins.
  - About 1.6 kg of aluminium.
- **Joint** at Z 25.0 mm (on the frame of `build_mount.py`, Z = 0 on the KV260 carrier's top face). This is above every board-edge housing and the west panel's slots.
- **Lid gasket.** A cure-in-place gasket (CIPG) of silicone (VMQ), dispensed on the lid's 4 mm rim and cured before assembly, so it can be reopened and reused (bench, JTAG, `J1501` console).
  - Bead about 2.0 mm wide and 1.2 mm high, compressed by 25 to 40 % (target 30 %, about 0.8 mm installed height) `[E]`.
  - The screw bosses are the compression limiters: lid and tray meet metal to metal there.
  - The gasket also runs across the tops of the connector panels, which lie in the joint plane.
  - A die-cut gasket is the fallback.
- **Screws.**
  - 18 M4 stainless in bosses outside the wall, at 60 mm or less, none in front of a feed-through. The boss over the ADAR receptacle is 7 mm deep instead of 14.
  - Four M3 on the west wall, 31 to 38 mm apart, go through the lid and the connector panel into the tray. They stand outside the seal and short of the mating faces, clear of the cable plugs. A 14 mm stiffening rib on the lid runs along the wall.
- **Boards.**
  - The KV260's four corners and the adapter's `H3`, `H4` and `H5` are screwed to posts on the tray floor (M3). `H1` and `H2` are screwed through to the KV260's corners as before.
  - Assembly: the two boards drop in mated; then the west panel from above and the other two from outside (section 3); then the lid.
- **Lid pedestals.** Eleven pedestals onto the adapter's hottest parts (A9 heat list), each through a 1.0 mm gap pad:
  - `U1101` (XC7A50T);
  - `U501`, `U601` (ADCs);
  - `U401`, `Y401` (clock);
  - `U1001`, `U1002`, `U1003`, `U1005`, `U1006` (supplies);
  - `U1201` (Ethernet PHY).

  `U1003` and `U1201` were added after the thermal run: without a pedestal they reached 99.9 and 98.7 °C, with one 77.5 and 75.8 °C (typical power) `[E]`.

  The outside fins (2 mm, 8 mm pitch, 10 mm high) are placeholders; F5 sizes them.
- **K26 block (required).** An aluminium block on the lid presses on the base of the KV260's fan-sink through a gap
  pad of **at least 6 W/(m K)**, 1.0 mm. The pad is compliant, so the KV260 still sees the lid only through it.
  Without the block the K26 reaches 125.9 °C at 56 °C outside; with it, 84.5 °C (F5 with a 3 W/(m K) pad `[E]`).
- **Vehicle mounting.** Four ears at the floor, two on each long side, M6 through the isolators.

## 3. Wall by wall

### The connector panels (board-edge connectors)

The HFM quads, the HFM single and the H-MTD are soldered to the board's edges, and each seals by its own
flange. The boards are lowered in, so the tray has an opening open to the joint at each place, closed by a panel.

**West panel, the three quads.** The quads' flange is a trapezoid, wider at its base. From the front it cannot be sealed: it stands
0.3 mm proud of the head over the latch ramp and not at all at the foot. From behind it has about 2 mm all round. So this panel comes down from
above, and the flanges sit in sealant:

- The tray has a sill under the flanges, with a ledge behind them. The boards go in from above and the flanges stand in front of the ledge.
- The panel, 8.8 mm deep, has a tapered slot for each flange: 0.7 mm of sealant at the front, behind, at the base and round the edge `[E]`. A lip behind the
  flange follows it all the way round.
- The slots, the sill and the panel's two ends make one closed groove. The ends are wedges of 5°, so the panel does not scrape the sealant on its way down.
  At the top the groove widens under the lid's gasket.
- The sealant is a neutral-cure silicone (RTV) `[E]`, dispensed on the sill before the boards go in and on the flanges and the panel's ends before the panel comes down.
- `J901` and `J902` stand 0.6 mm apart at the base of their flanges: the sealant joins them there, with no metal between.
- Opening the lid does not disturb this seal. Taking the boards out does: the silicone has to be cut and dispensed again.
- The lip in front of the flanges is only 1.4 mm thick, to leave room for the cable plug's latch `[E]`.

**`J961` and `J1201`.** Their panels slide on from outside over the heads until the inside face meets the flange:

- Each panel fills its opening, wall-thick.
- On the nose, a 2 mm lip outside lies on a die-cut gasket against the tray's outer face `[E]`.
- One M3 from the lid holds each panel, in a short boss outside the wall and the gasket, over the cable plug.
- The panel's top is in the joint plane, under the lid gasket.
- The windows follow the head's outline with 0.3 mm of play `[E]`; the outline comes from the makers' drawings.
- Each opening takes the whole flange, so a flange's seal never crosses the joint between panel and tray.
- The two corners where the panel gasket meets the lid gasket get a silicone fillet at assembly, or a one-piece moulded gasket `[E]`.

**Seal faces:**

- The single's flange presses on the inside face of its panel.
- The H-MTD's panel flange presses on the nose panel.
- That face must be flat and continuous round each window, with nothing crossing it.
- Rosenberger states IPX7 and IPX9K for the HFM PCB part `[V]` (data sheet page 2). Its public documents give no cut-out or seal dimensions: `MB_885` and `MB_827` are only the board's hole patterns `[V]`. Ask Rosenberger for the housing recommendation before machining.

| Panel | Connectors | Opening | Notes |
|---|---|---|---|
| West (flange face X −114.8) | `J901`, `J902`, `J903`: HFM quads AMS24D-40MZ5 | Y −8.0 to 102.2 at the sill | Flange 28.84 x 20.75, 11.5 to 13.1 mm behind the mating face, its base 3.0 mm below the board's top `[V]` (drawing, page 1). Heads 17.7 wide, 19.6 over the side ribs |
| `J961` (notch in the back wall, inside face Y 116.5) | `J961`: HFM single AMS24A | 27 mm wide | Flange 26 x 17.55, 9.0 to 10.2 mm behind the mating face `[V]`. The notch outside is 21 mm wide, too narrow for a lip, so this panel seals on its edges: a cord in a groove round them, pressed into the opening's sides `[E]`. The notch's walls keep 1 mm (east, next to the `J12` plug) and 3 mm (west) beside the opening. Screwed from the lid |
| Nose (inside face Y −33.15) | `J1201`: H-MTD E6S24A | 21 mm wide | Axis 6.3 mm above the board `[V]`. Flange dia 20 inside, head dia 17 through a round window of 17.6, which leaves 1.2 mm of flange to seal |

### Sealed wall parts

| Wall | What passes | How |
|---|---|---|
| Back | 12 V supply | A metal cable gland M16 x 1.5 `[E]` on `J1001`'s axis. Inside: the MX150 receptacle and a 20 mm lead (16 AWG). Outside: a jacketed 2 x 1.5 mm² pigtail to a sealed 2-way plug. The gland is the strain relief too. (A DT flange receptacle's body and wire bend do not fit the 20 mm behind the MX150 receptacle) |
| Back and east | Two USB (KrakenSDR, HackRF Pro), one in each wall | Two sealed USB 3.0 type A feed-throughs (Bulgin PX0842 class: IP68 mated `[V]`, capped unmated `[E]`). 22 mm cut-outs `[E]`. Inside, short USB 3.0 A to A leads with right-angle plugs from the KV260's upper ports |
| Back | DisplayPort to the HMI screen (owner, 4 Dec) | An IP67 DisplayPort feed-through of the same class `[E]`, behind the KV260's `J6`, with a short DP cable and a right-angle plug inside |
| Back | `J1103` to the ADAR boards (owner, 4 Dec) | The ADAR boards go in their own radome housing: they cannot radiate from inside a metal box. The link uses an M12 17-pin A-coded panel receptacle (M16 x 1.5) and a shielded cable `[E]`; details below |
| Back | GPS and vehicle CAN (`J1503`) | A sealed 6-way flange receptacle (DT04-6P-L012 class) `[E]`. Inside, the Gecko lead is tied down at the KV260 / adapter corner screw (−5, −5), 8.3 mm from the header (the rule is within 20 mm) |
| East | Vent | Membrane vent M12 x 1.5, sideways so water does not pool on it (Gore PolyVent class, e.g. PMF100320 black `[V]`) |

The USB and DP feed-throughs carry no ESD parts of their own: the KV260 carrier's protection is behind them. A
discharge to their shells (F10: 12.8 A peak, 8.6 A/ns at 8 kV contact `[E]`) must go to the housing, so each
feed-through's metal body bonds to the aluminium wall all the way round (360°): bare metal under its nut or flange
(masked from the bead blast and any coating), a toothed washer, and no gasket between body and wall. The gasket seals
on the outside face. Check it on the first unit: under 10 mΩ from each shell to the tray.

**Signals for the ADAR link.** `J1103` has 40 pins: 35 signals and 5 grounds. Each ADAR1000 has its own
`CS`, `TR`, `TX_LOAD` and `RX_LOAD` on the board (32 per-chip lines), plus `SCLK`, `SDIO` and `SDO`. The
gateware (`fpga/artix/adar_ctrl.v`) drives `TR`, `TX_LOAD` and `RX_LOAD` to all eight together (the usual
ADAR1000 broadcast load); only the chip selects differ. So 14 signals cross the wall:

- 8 `CS`;
- `SCLK`, `SDIO`, `SDO`;
- `TX_LOAD`, `RX_LOAD`, `TR`.

With 3 grounds that makes 17 pins, an M12 17-pin.

**This is a hardware limit:** the harness ties the load and T/R lines together outside the board. Per-chip
`TR` or `LOAD` needs the 35-way link (37-way circular, D38999 shell 15-35 class) and a new harness. The
gateware notes say the same.

**The internal ribbon** (40-way from `J1103` to the M12 receptacle):

| `J1103` pins | Signal | Goes to |
|---|---|---|
| 1, 5, 9, 13, 17, 21, 25, 29 | `ADAR1_CS` to `ADAR8_CS` | the M12, one pin each |
| 33, 35, 37 | `SCLK`, `SDIO`, `SDO` | the M12 |
| 2, 3, 4 | `ADAR1_TX_LOAD`, `ADAR1_RX_LOAD`, `ADAR1_TR` | the M12, as the shared lines |
| 34, 36, 38 | GND | the M12's three grounds |
| 39, 40 | GND | the cable shield, at the receptacle's housing |
| 6 to 8, 10 to 12, 14 to 16, 18 to 20, 22 to 24, 26 to 28, 30 to 32 | `ADAR2` to `ADAR8` `TX_LOAD`, `RX_LOAD`, `TR` | not connected (FPGA outputs, left open) |

In the radome, a small distribution board fans the shared lines out to the eight ADAR boards.

**SPI over the cable.** Notes for the radome design:

- **Pairing:** `SCLK`, `SDIO` and `SDO` each run twisted with one of the three grounds. The slow lines (`CS`, the loads, `TR`) run under the overall shield, which is bonded to the housing at the M12.
- **Clock and cable length:** the SPI runs at 15.625 MHz today (`CLK_DIV` 4). A read of `SDO` sees the cable's round trip.
  - Up to 1 m, keep it.
  - Beyond 1 m, `CLK_DIV` 8 (7.8 MHz) `[E]`; set the limit from a bench measurement.
- **ESD and edges:** each of the 14 lines that leave the housing has a clamp and a series resistor right at `J1103`, on B.Cu: pin, PESD3V3L1UL to ground (AEC-Q101, 3.3 V stand-off, `D1111` to `D1124`), then 33 Ω (`R1141` to `R1154`), then the route to `U1101` (G6-01, [CONTROL_SPEC](CONTROL_SPEC.md) §2). The 33 Ω also slows the edges into the cable. If they still ring, set `SLEW SLOW` and a lower `DRIVE` for these outputs in `xc7a50t.xdc`.
- **The other 21 lines** (`ADAR2` to `ADAR8` `TX_LOAD`, `RX_LOAD`, `TR`) have no clamp: they end at `J1103` and stay inside the housing. Handle the board and the ribbon at an ESD-safe bench (wrist strap, mat), and plug the ribbon before the lid goes on. Leave pins 6 to 8, 10 to 12, 14 to 16, 18 to 20, 22 to 24, 26 to 28 and 30 to 32 unwired in the ribbon's M12 end, so nothing outside can reach them.

**Radome supply.** `J1103` carries no supply. Feed the ADAR boards from the PSU board with their own sealed lead
to the radome, not through this housing: the 12 V entry here (`J1001`, `L1004`) is sized for the adapter and the
KV260, and a pass-through would gain nothing. If the vehicle installation ever needs it through G4, a second
gland (M16) and a 2-way sealed plug take it, on the back wall west of the M12 `[E]`.

**Rear harness space.** It runs from the KV260's rear I/O face at Y 111.5 to the wall at Y 140 `[E]`. It holds:

- the right-angle plugs on the KV260's USB, DP and `J12`;
- the feed-throughs' inner plugs;
- the MX150 and Micro-Fit receptacles;
- the leads.

The KV260's HDMI and RJ45 stay inside, unused.

## 4. The KV260's cooling: room to change it

Today the KV260 keeps its fan-sink, with 4 mm of air under the lid. In a sealed box that fan stirs the inside
air, and the heat leaves through the lid and the walls. Options, for F5 to rank:

1. **As built:** the stock fan-sink, with the adapter's pedestals and the outside fins.
2. **A bigger heatsink or a second fan over the K26.** The lid carries four M3 bosses on its inside over the corners of the K26's heatsink (X 55 and 117, Y 21 and 73) for a bracket. If more height is needed, the lid gets taller (one parameter in the model).
3. **A lid pedestal onto the K26** in place of the fan-sink, through a compliant gap pad, never hard contact.
4. **The adapter's fan header `J1002`** stays reachable with the lid off, for a fan stirring the inside air or blowing over the adapter's strip.
5. **The K26I** (industrial), which raises the limit by about 14 °C (section 1).

## 5. Check (`check_case_g4.py`, 24 December, Rev09 board with the redrawn connectors)

The tray, the lid and the three panels are checked against all 6,343 board meshes (KV260 and adapter):

| Contact | Count | Meaning |
|---|---|---|
| Unexpected | **0** | |
| Seal faces | 1 | the HFM single's flange on its panel, not more than 0.1 mm into it. The H-MTD flange sits on the nose panel's face without overlap, and the quads' flanges touch nothing: they stand in sealant |
| Posts | 4 meshes | the post under `H3` (the adapter's layers) |

The pedestals clear every neighbour of the parts they cool.

**The seals.** The check follows each flange's outline, 0.8 mm inside its edge (0.6 mm for `J1201`), and looks for the housing in front of every point:

| Connector | Housing facing the flange | Sealant |
|---|---|---|
| `J901`, `J902`, `J903` | behind it, at all 167 points of each | 0.7 mm behind, 0.7 to 1.1 mm round the edge |
| `J961` | in front, at all 146 points | gasket |
| `J1201` | in front, at all 108 points | gasket |

**Assembly.** The connectors go down into the tray and the west panel comes down over them, 40 mm in steps of 1 mm, without touching.

Envelopes of what the boards do not model, with clearance to the tray, the lid and the panels (mm); none
overlaps a board:

| Envelope | Closest part of the housing |
|---|---|
| `J1004` header and mated receptacle (Micro-Fit 43650-0200 / 43645-0200, 17.56 mated `[V]`), now mating off the back edge | 9.5 |
| `J1004` lead to the KV260's `J12`, over `J961` under the lid `[E]` (about 130 mm of the 150 mm lead) | 0.5: tie it down clear of the panel |
| `J1001` MX150 receptacle `[E]` and lead to the gland | 2.35 |
| `J1503` Gecko female, mated (8.05 high `[V]`), lead, tie mount | 3.5 |
| KV260 `J12`, `U44`, `U46`, `J6` right-angle plugs `[E]` | 2.0 |
| Inner bodies of the USB and DP feed-throughs, the M12 and the 6-way receptacle `[E]` | on the wall |
| `J1103` ribbon plug and ribbon to the M12 `[E]` | 7.6 |
| Vent nut `[E]` | on the wall |
| HFM quad cable plugs outside `[E]`, to the west panel's screw bosses | 2.2 |
| `J961` cable plug in the notch `[E]` | 3.45 |
| `J1201` H-MTD cable plug outside `[E]`, to the boss of the panel's screw | 1.6 |

## 6. Open items

- **Simulations to repeat on this housing.** These used the housing as it was before 24 December, and the changes since then are not in them:
  - **shielding** (SIGNAL_INTEGRITY §9.16): the published figures are those of a simplified box that did not match the earlier housing either (joint 11 mm too low, no west panel, rectangular plan). The simulation with the real geometry is **pending**;
  - **current injection on the CAN port** (SIGNAL_INTEGRITY §9.14): the housing is its ground return;
  - **temperatures** (F5, section 1): the west wall, the `J1201` and `J961` faces, and the K26 block with the 6 W/(m K) pad.

  The faces moved by 0.5 to 3.5 mm and the aluminium still weighs about 1.6 kg, so no large change is expected in the current injection and the temperatures `[E]`. Until they are repeated, those
  figures stand for the earlier housing. The shielding figures stand for neither housing.
- **Spray test (IP5K4) of the first housing,** before it goes into the vehicle: the seals are closed on the model, not proved.
- **`J961`'s coding E is made on request** (its data sheet lists only Z as standard `[V]`): allow lead time.
- **Rosenberger's housing recommendation** for its waterproof HFM and H-MTD parts: the cut-out, the seal and the panel thickness. Not public.
- **F5:**
  - the internal air temperature and the operating limit (section 1);
  - the fins;
  - the KV260 cooling options (section 4).
- **Seam bonding:** the shielding depends on metal-to-metal contact at 57 mm or less along the seams (SIGNAL_INTEGRITY §9.16).
  The west wall's screws are now 31 to 38 mm apart. Keep the sealant off the panel's front land, which is the contact. Check it with the first box.
- **F13/F14:** the isolators against the vehicle profile (the simulation assumes 25 Hz and 10 % damping, and the PSU board
  needs them, SIGNAL_INTEGRITY §9.16); the stack's modes, the BM20 joint and the SOM connector.
- **Drawings to read before machining:**
  - the MX150 sealed receptacle's length;
  - the feed-throughs' (USB, DP), the M12's and the DT's cut-outs and inner bodies;
  - the gland's and the vent's counter nuts.
- **The radome housing for the ADAR boards:** its distribution board for the shared lines, its supply lead from the PSU board, and the SPI clock for the cable length. With the AERIS-10 hardware.

## 7. Rebuilding

```
kicad-cli pcb export glb --subst-models --include-tracks --include-pads --include-zones --include-silkscreen \
    --include-soldermask --user-origin 0x0mm -o _work/mech/cache/board.glb KV260-IAS2RF.kicad_pcb
blender -b --factory-startup --python _work/mech/build_mount.py
blender -b _work/mech/cache/assembly.blend --python _work/mech/build_case_g4.py -- --stl mech
blender -b _work/mech/cache/case_g4.blend --python _work/mech/check_case_g4.py
```

`build_case_g4.py` uses Blender's Manifold boolean solver (Blender 4.5 or later). The connector models come
from `_work/mech/rev09_models.py` (CadQuery), and `_work/mech/render_case_g4.py` renders the housing.
