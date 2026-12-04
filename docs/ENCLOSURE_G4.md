# Rev09 sealed metal enclosure (G4)

*4 December 2026 · concept model `_work/mech/build_case_g4.py`, check `_work/mech/check_case_g4.py` · STLs
`mech/case_g4_tray.stl`, `mech/case_g4_lid.stl`*

The Rev09 board is built for the vehicle (G1), so it goes into a sealed aluminium housing in the way an ECU
does. The housing replaces the printed case of [ENCLOSURE.md](ENCLOSURE.md) for the vehicle build; the printed
case stays for the bench. The model and the check are concept level: every dimension marked `[E]` is an
estimate to confirm against the maker's drawing (or a part in hand) before machining, and `[V]` marks what
was checked against a drawing or data sheet.

## 1. Targets

| Item | Target | Status |
|---|---|---|
| Design ambient (outside the housing) | **+85 °C**, passenger compartment, not in direct sun | `[E]` (cabin maximum; ISO 16750-4 location class to confirm with the mounting place) |
| Internal air | from F5 (thermal run on this housing) | open: G2 flags every part rated 85 °C or below against it |
| The KV260 at that ambient | **does not hold**: the commercial K26 is rated to Tj 85 °C, and the Rev08 analysis limits it to 56 °C ambient even with a fan (70 °C with an industrial K26I, [ENCLOSURE_V2_THERMAL.md §8](ENCLOSURE_V2_THERMAL.md)) | open, owner: a lower design ambient for this mounting place, or the K26I with a conduction path from the lid, or both; F5 gives the number |
| Ingress | **IP5K4** (ISO 20653): dust protected, splashing water | `[E]` assumed for an interior mounting place |
| Impact | IK08 (4 mm aluminium walls) | `[E]` |
| Vibration | boards fixed rigidly to the housing; the housing on four elastomer isolators, so the KV260 and the adapter see the vehicle through the damping | `[E]` (F13/F14 runs) |

## 2. Construction

- **Tray and lid, aluminium** (machined from plate, or cast in AlSi10Mg for a series), bead blasted.
  - Walls are 4 mm thick and the floor is 3 mm.
  - Outside dimensions: 255.6 x 183.1 mm in plan (with the nose), 47.3 mm high, 57.3 mm over the fins.
  - About 1.4 kg of aluminium.
- **Joint** at Z 21.5 mm (on the frame of `build_mount.py`, Z = 0 on the KV260 carrier's top face).
  - This is above every board-edge housing, so the tray's walls are one piece up to the joint.
  - A dispensed and cured silicone bead (FIPG) sits on the 4 mm wall top `[E]`.
  - 18 M4 stainless screws in bosses outside the bead close it.
  - On the west wall the screws sit between the HFM quads. The span over `J901` and `J902` is 88 mm, longer than the 60 mm elsewhere. The lid's fins stiffen it, but check that span in the mock-up.
- **Board mounting.** The KV260's four corners and the adapter's `H3`, `H4` and `H5` are screwed to posts on the tray floor (M3).
  - `H1` and `H2` are screwed through to the KV260's corners as before.
  - Nothing rests on foam or printed honeycomb.
- **Vehicle mounting.** Four ears at the floor, two on each long side, take M6 screws through elastomer isolators `[E]`.
- **Thermal paths.** The lid carries nine pedestals onto the adapter's hottest parts, from the A9 heat list. Each one presses through a 1.0 mm gap pad:
  - `U1101` (XC7A50T);
  - `U501`, `U601` (ADCs);
  - `U401`, `Y401` (clock);
  - `U1001`, `U1002`, `U1005`, `U1006` (supplies).

  The outside fins (2 mm, 8 mm pitch, 10 mm high) are placeholders. F5 sizes them.
- **The KV260.** It keeps its fan heatsink, with 4 mm of air under the lid. In a sealed box that fan only stirs the inside air.
  - A lid pedestal onto the K26 instead (the heatsink removed) is the alternative to evaluate in F5.
  - F5 also decides whether the adapter's fan header `J1002` is fitted.

## 3. Wall by wall

| Wall | What passes | How |
|---|---|---|
| West (X −116.6 inside) | `J901`, `J902`, `J903`: HFM quads AMS24D-40MZ5 (IPX7 and IPX9K, "PCB waterproof with housing" `[V]`) | The housing passes the wall itself. Its sealing flange sits on the wall's inside face, 9.33 mm behind the mating face `[V]` (drawing, page 1). The wall has a U-slot from the joint down to the housing (24.6 mm wide); a tongue of the lid closes it above the housing. Each cable plug has 4 to 6 mm of clearance to the walls and bosses outside |
| Back, notch (Y 115 inside) | `J961`: HFM single AMS24A | The back wall steps in to the board edge round `J961`, in a notch 22 mm wide and open to the outside. The flange (Y 113 to 115) seals on the notch's front wall `[E]`. The 18 mm U leaves room for the cable plug's latch arm `[E]`. The cable plug clears the notch walls by 1.65 mm |
| Front, nose (Y −35.1 inside) | `J1201`: H-MTD E6S24A | The panel flange (dia 20) is on the inside face. The barrel goes through a U (dia 14.6) from the joint, closed above by a shaped lid tongue |
| Back (Y 140 inside) | 12 V supply | A metal cable gland, M16 x 1.5 `[E]`, on `J1001`'s axis. Inside: the MX150 receptacle and a 20 mm lead (16 AWG). Outside: a jacketed 2 x 1.5 mm² pigtail to a sealed 2-way plug. A flange receptacle (DT04-2P-L012 class) was the first idea, but its body and the wire bend do not fit the 20 mm between the MX150 receptacle and the wall; the gland is the strain relief too |
| Back | Two USB for the KrakenSDR and the HackRF Pro | Two sealed USB 3.0 type A feed-throughs (Bulgin PX0842 class: sealed socket outside, standard socket inside, IP68 when mated `[V]`, capped when not `[E]`). 22 mm cut-outs `[E]`. Inside, short USB 3.0 A to A leads with right-angle plugs from the KV260's upper ports |
| Back | GPS and vehicle CAN (`J1503`) | A sealed 6-way flange receptacle (DT04-6P-L012 class) `[E]`. Inside: the Gecko lead, tied down at the KV260 / adapter corner screw (−5, −5), 8.3 mm from the header (the rule is within 20 mm) |
| East | Vent | Membrane vent M12 x 1.5, sideways so water does not pool on it (Gore PolyVent class, e.g. PMF100320 black `[V]`) |

The rear harness space is 28.5 mm deep, from the KV260's rear I/O face at Y 111.5 to the wall at Y 140 `[E]`. It holds:

- right-angle plugs on the KV260's USB and on `J12` (the barrel lead from `J1004`);
- the feed-throughs' inner plugs;
- the MX150 receptacle and its lead.

The KV260's HDMI, DisplayPort and RJ45 stay inside, unused (see the open items).

## 4. Check (`check_case_g4.py`, Rev09 board as committed)

The tray and the lid are checked against all 6,288 board meshes (KV260 and adapter). Nothing intersects
that is not meant to:

| Contact | Count | Meaning |
|---|---|---|
| Unexpected | **0** | |
| Seal faces | 3 | the H-MTD and HFM single flanges on their walls' inside faces, and the HFM single's flange against the lid tongue |
| Posts | 4 meshes | the post under `H3` (the adapter's layers) |
| Model | 2 | the HFM quad envelope model's latch ears, placed 4 to 10 mm past the board edge, reach into the west wall. The drawing puts the flange 9.33 mm behind the mating face, on the wall's inside face, which is where the wall is. The envelope model is the approximation `[E]` |

The pedestals clear every neighbour of the parts they cool (no contact other than through the gap pads).

Envelopes of what the boards do not model (clearance to the tray and the lid; overlap with the boards):

| Envelope | Tray | Lid | Boards |
|---|---|---|---|
| `J1004` header (Micro-Fit 43650-0200; KiCad 10's 3-D set has no model) | 10.4 | 23.0 | clear |
| **`J1004` receptacle, mated** (43645-0200: 8.28 wide, 17.56 mated `[V]`) | 12.1 | 23.4 | **overlaps `J1103`** |
| `J1001` MX150 receptacle `[E]` and lead to the gland | 3.2 | 2.4 | clear |
| `J1503` Gecko female, mated (8.05 high `[V]`), lead, tie mount | 3.5 | 12.8 | clear |
| KV260 `J12` right-angle barrel plug `[E]` | 2.0 | 9.7 | clear |
| KV260 `U44`, `U46` right-angle USB plugs `[E]` | 14.0 | 16.3 | clear |
| USB feed-throughs' and 6-way receptacle's inner bodies `[E]` | on the wall | 8.0 | clear |
| Vent nut `[E]` | on the wall | 0.7 | clear |
| HFM quad cable plugs outside `[E]` | 4.0 | 4.0 | clear |
| `J961` cable plug in the notch `[E]` | 1.65 | 4.3 | clear |
| `J1201` H-MTD cable plug outside `[E]` | 5.6 | 5.6 | clear |

(mm.) **`J1004` on the board as committed:**

- The header mates towards the board, not off its edge, so its mated receptacle runs over `J1103`'s shroud.
- The overlap is about 1.1 x 4.7 mm, 4 to 9 mm over the board.
- The lead would then leave over the ribbon plug.

This is a board item, not an enclosure one. The proposed fix:

- turn `J1004` round so it mates off the back edge, as the VH did;
- the receptacle and the lead to `J12` then sit in the rear harness space;
- the fan header `J1002` moves out of the receptacle's way.

## 5. Open items

- **`J1004` orientation** (above), on the board.
- **`J1103` ribbon to AERIS-10's ADAR1000 boards.** A 40-way ribbon cannot pass a sealed wall. Options:
  - a sealed multi-pin bulkhead with the ribbon inside;
  - or the ADAR boards in their own sealed radome, with a sealed cable between the two housings.
  
  This is the owner's call.
- **Display.** The KV260's DisplayPort and HDMI are not taken out. If the in-car HMI screen is driven from the KV260, it needs a sealed video pass-through (or a display link of automotive class). This is the owner's call.
- **Design ambient against the KV260** (section 1): +85 °C cabin air is above what the commercial K26 survives
  in this housing. Either the mounting place guarantees a lower ambient, or the K26I goes in with a lid pedestal
  onto it (its fan heatsink removed). The owner decides; F5 sizes it.
- **Mounting place.** If the housing goes somewhere exposed (under a seat in a footwell, in the boot, outside the cabin), IP6K9K and a higher ambient apply. The design ambient above assumes the cabin.
- **Bulkhead budget.** The sealed parts are about 60 to 120 € a set `[E]`, before the HFM, H-MTD and DT mating halves outside (shopping list).
- **F5:**
  - the internal air temperature;
  - the fin area;
  - the KV260's fan, or a pedestal on the K26;
  - `J1002`.
- **Drawings to read before machining:**
  - HFM quad and single flanges and cut-outs (Rosenberger's panel drawings);
  - the H-MTD panel cut-out;
  - the MX150 sealed receptacle's length;
  - the feed-through and DT flange cut-outs;
  - the gland's inner nut;
  - the vent's counter nut.

## 6. Rebuilding

```
kicad-cli pcb export glb --subst-models --include-tracks --include-pads --include-zones --include-silkscreen \
    --include-soldermask --user-origin 0x0mm -o _work/mech/cache/board.glb KV260-IAS2RF.kicad_pcb
blender -b --factory-startup --python _work/mech/build_mount.py
blender -b _work/mech/cache/assembly.blend --python _work/mech/build_case_g4.py -- --stl mech
blender -b _work/mech/cache/case_g4.blend --python _work/mech/check_case_g4.py
```

`build_case_g4.py` uses Blender's Manifold boolean solver (Blender 4.5 or later).
