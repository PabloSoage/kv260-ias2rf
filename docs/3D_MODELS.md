# 3D Model Audit & Mapping (`KV260-IAS2RF.kicad_pcb`)

## 1. Audit Summary

> **Rev09 (22 December 2026).** 854 footprints. The new connectors use the project's own models, drawn from the
> makers' drawings with their openings, contacts and coding colours (`_work/mech/rev09_models.py`), and so do `J1004` (Micro-Fit 43650-0200) and the PSU board's `R1` (1225), which KiCad's
> library lacks; `U1314` uses KiCad's SOT-23-6. Without a model: 6 fiducials, 5 mounting holes, 15 test points, 2
> solder jumpers and the walls of `SH1` and `SH2`. `_work/render_board.py` draws the board from a copy with its
> zones refilled.

> **Rev08 (17 November 2026).** The board now has **771** footprints. The Rev08 parts' land patterns came from LCSC
> through easyeda2kicad (`_work/rev08_footprints.py`), with EasyEDA models that the library copy had dropped.
> `_work/rev08_models.py` writes them back into the board as text: **22 parts** now have their model (`J103`, the
> front end's `U1301`–`U1311`, `U1313`, `U1314`, `FL1301`–`FL1303`, `T1301`, `T1302`, `Y1301`, and `U1501`, `U1502`),
> from `_work/mech/cache/models3d` (outside git, like the other EasyEDA models). EasyEDA paints ceramic bodies pure
> white and the filters a light grey that the top view burns out, so the script gives both an off-white ceramic tone
> (0.62, 0.60, 0.55). Still without a model, counted on the final file: the 28 intentionally unmodelled items
> (6 fiducials, 5 mounting holes, 15 test points, 2 solder jumpers) and the shield frames' copper walls `SH1`, `SH2`.
> `J1501`, now the HRO TYPE-C-31-E-17 (18 Nov, LAYOUT 6.8), has no EasyEDA or KiCad model either; its model is drawn
> from the maker's drawing by `_work/mech/usbc_hro_model.py` (housing, steel shell, seal ring, tongue, contacts) and,
> being ours, is in the repository: `mech/models3d/USB_C_HRO_TYPE-C-31-E-17.wrl`. `J1502`, the 15-way FPC receptacle,
> uses its EasyEDA model from the cache, and so does `J1503` (LCSC C160392, toned by `_work/rev08_final_models.py`: KiCad's has a pure white housing); `U1505`, `D1530`, `F1501` and the passives use KiCad's. In the single-power-entry update, `L1004` (`mech/models3d/CMC_9070_SMD-4P_9.0x7.0mm.step`, `_work/mech/cmc_9070_model.py`) and `J1004` (`mech/models3d/JST_VH_B2PS-VH_1x02_P3.96mm_Horizontal.step`, `_work/mech/jst_vh_model.py`) use project parametric CAD models in `mech/models3d/`, while `U1010` uses KiCad 10's base `HTSSOP-20-1EP_4.4x6.5mm_P0.65mm_EP3.4x6.5mm.step`. The audit below is the Rev06 one (570 footprints).

An automated audit of [KV260-IAS2RF.kicad_pcb](../KV260-IAS2RF.kicad_pcb) under **KiCad 10.0.6** (KiCad's stock `share/kicad/3dmodels` library) identified:

- **Total footprints:** 570
- **Broken `${KICAD10_3DMODEL_DIR}` model references:** **19** footprint instances whose `.step` path does not exist in the KiCad 10 standard installation (`Xilinx_FTG256`, `Mini-Circuits_CD542_H2.84mm`, `Oscillator_SMD_SI570_SI571_Standard`, `L_Bourns_SRP7028A_7.3x6.6mm`, `BarrelJack_CUI_PJ-102AH_Horizontal`, `Fuse_1812_4532Metric`, `HTSOP-8-1EP_...`, `QFN-20-1EP_...`, `QFN-48-1EP_...`, `LFCSP-32-1EP_...`, `LFCSP-56-1EP_...`).
- **Missing functional 3D models:** **7** functional component instances without any `(model ...)` tag (`U901`–`U904` `M3SWA2-34DR+`, `J101`–`J102` `BM20B(0.8)-34DP`, `J1201` `HR911130C`).
- **Non-functional omitted items (27):** Test points (`TP*`), fiducials (`FID*`), mounting holes (`MH*`), and solder jumper (`JP1101`) remain intentionally unmodeled.

All **26** missing or broken functional component instances (across **14** unique package geometries) have been resolved with real 3D CAD models: **no synthetic boxes or block placeholders are used**.

---

## 2. Storage & Licensing Split

| Bucket | Path | Contents / Licensing |
| :--- | :--- | :--- |
| **Redistributable (Git)** | [mech/models3d/](../mech/models3d/) | 8 KiCad 10 official STEP models (CC-BY-SA 4.0 / CERN-OHL compatible) + machine-readable [mapping.json](../mech/models3d/mapping.json) |
| **Third-Party Vendor Cache (outside Git)** | `../kv260-ias2rf/_work/mech/cache/models3d/` | 7 EasyEDA / LCSC fetched `.wrl` + `.step` pairs (`easyeda2kicad` v1.0.1) whose upstream license terms prevent direct repo redistribution |

> [!NOTE]
> For EasyEDA-sourced parts (`T701`/`T801`/`T802`, `Y401`, `L1001`–`L1030`, `J1001`, `J101`–`J102`, `J1201`), [mapping.json](../mech/models3d/mapping.json) points to the `.wrl` file because `easyeda2kicad`'s raw `.step` exports retain an internal `AXIS2_PLACEMENT_3D` construction Z-offset, whereas the `.wrl` geometry is pre-normalized to `Z = 0.00 mm` at the board surface. Both `.wrl` and `.step` remain cached side-by-side in `_work/mech/cache/models3d/`.

---

## 3. Component Mapping Table (26 Instances)

| Refs | Part / Value | Footprint | Source / LCSC ID | Bucket | Offset (mm) | Rotate (deg) | Verification Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U1001` | `LMR33630ADDA` | `Texas_HSOP-8-1EP_3.9x4.9mm_P1.27mm` | `HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | Gull-wing leads & Pin-1 dot aligned |
| `U1101` | `XC7A50T-2FTG256I` | `Xilinx_FTG256` | `BGA-256_17.0x17.0mm_Layout16x16_P1.0mm_Ball0.5mm_Pad0.4mm_NSMD.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | 17×17 mm body, A1 corner dot aligned |
| `U1005`–`U1007` | `TPS7A8300RGR` | `QFN-20-1EP_3.5x3.5mm_P0.5mm_EP2x2mm` | `Texas_VQFN-RGR-20-1EP_3.5x3.5mm_Pitch0.5mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | Pin-1 dot & all 20 pads aligned |
| `U401` | `ADCLK948BCPZ` | `LFCSP-32-1EP_5x5mm_P0.5mm_EP2.7x2.7mm` | `LFCSP-32-1EP_5x5mm_P0.5mm_EP3.6x3.6mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | Pin-1 dot & 32 pads aligned |
| `U501` | `AD9484BCPZ-500` | `LFCSP-56-1EP_8x8mm_P0.5mm_EP5.1x5.1mm` | `QFN-56-1EP_8x8mm_P0.5mm_EP4.5x5.2mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | 8×8 mm QFN-56 seated on pads |
| `U601` | `AD9253BCPZ-125` | `QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm` | `TQFN-48-1EP_7x7mm_P0.5mm_EP5.1x5.1mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | 7×7 mm TQFN-48 aligned |
| `U1201` | `RTL8211FSI-CG` | `QFN-48-1EP_6x6mm_P0.4mm_EP4.4x4.4mm` | `UQFN-48-1EP_6x6mm_P0.4mm_EP4.45x4.45mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | Pin-1 dot matches silkscreen triangle |
| `U901`–`U904` | `M3SWA2-34DR+` | `MiniCircuits_DQ3005` | `WQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm.step` (KiCad 10) | `repo` | `0, 0, 0` | `0, 0, 0` | Pin-1 dot matches silkscreen circle; all 16 RF switch pads aligned |
| `T701`, `T801`, `T802` | `ADT2-1T+` | `Mini-Circuits_CD542_H2.84mm` | `SMD-6_L7.9-W5.6-P2.54-LS7.0-BL.wrl` (LCSC `C3304975`, `ADT1.5-17+` CD542) | `cache` | `0, 0, 0` | `0, 0, 0` | Exact CD542 height (`2.84 mm`) & 6-lead span (`7.87 mm`) seated flush on pads |
| `Y401` | `Si549` XO | `Oscillator_SMD_SI570_SI571_Standard` | `OSC-SMD_8P-L7.0-W5.0-BL.wrl` (LCSC `C2027087`, `Si570` 7050-8P) | `cache` | `0, 0, 0` | `0, 0, 0` | 7.0×5.0 mm 8-pad crystal/XO envelope (`H = 1.65 mm`) |
| `L1001`, `L1010`, `L1020`, `L1030` | `SRP7028A-*` | `L_Bourns_SRP7028A_7.3x6.6mm` | `IND-SMD_SRP7028A-8R2M.wrl` (LCSC `C2041815`) | `cache` | `0, 0, 0` | `0, 0, 0` | Centered inside silkscreen & gold pads (`H = 2.80 mm`) |
| `J1001` | `12V IN` (`PJ-102AH`) | `BarrelJack_CUI_PJ-102AH_Horizontal` | `DC-IN-TH_PJ-102AH.wrl` (LCSC `C3096093`) | `cache` | `2.25, -3.0, 0` | `0, 0, 180` | Barrel opening faces `-X` board edge; all 3 TH pins pass cleanly through plated slots |
| `J101`, `J102` | `BM20B(0.8)-34DP` | `J-BM20B(0.8)-34DP` | `CONN-SMD_34P-P0.40_BM20B-0.8-34DP-0.4V-51.wrl` (LCSC `C424540`) | `cache` | `0, 0, 0` | `0, 0, 0` | Bottom-side IAS1/MIPI B2B plugs centered in silkscreen & 34 pads |
| `J1201` | `HR911130C` | `RJ45_Hanrun_HR911130C` | `RJ45-TH_HR911130C.wrl` (LCSC `C50933`) | `cache` | `0, 0, 0` | `0, 0, 180` | RJ45 port opening faces `+X` board edge; mounting bosses & 16 TH pins centered in plated holes |

---

## 4. Verification Procedure
All placements, orientations (`rotate_deg`), offsets (`offset_mm`), pin-1 polarity indicators, and board-edge connector protrusions were visually inspected by patching a temporary copy of `KV260-IAS2RF.kicad_pcb` outside the repository and running `kicad-cli pcb render` (top-down, bottom-side, isometric, and zoomed close-ups on `U1101`/`T701`/`Y401`/`U501`, `U1001`/`U1007`/`F1001`/`L1010–L1030`/`J1001`, `U1201`/`J1201`, `U901`–`U904`, and `J101`/`J102`). Real repository `*.kicad_pcb` files were left untouched.

The models in `mech/models3d/` are copies of KiCad 10's official 3D library (KiCad libraries licence: CC-BY-SA 4.0 with the KiCad libraries exception), kept here because the installed KiCad on the build machine has no 3D-model package; attribution: the KiCad Library Team.

**Applied (14 Nov 2026, Rev06):** all 26 mappings are written into `KV260-IAS2RF.kicad_pcb`. Models in the repo are referenced as `${KIPRJMOD}/mech/models3d/...`; the EasyEDA ones as `${KIPRJMOD}/_work/mech/cache/models3d/...` (git-ignored: a fresh clone renders those parts without a body until `easyeda2kicad` fetches them again).

## Blender renders: STEP placement and colours (14 November)

KiCad's own 3-D view and `kicad-cli pcb render` load the `.wrl` files above; `kicad-cli pcb export glb
--subst-models` (the source of `board.glb` for the mount and enclosure renders) swaps in the `.step` of the same name.
EasyEDA centres its `.step` on the part's bounding box but not its `.wrl`. As a result the Blender renders showed:

- `J1001` 2.1 mm and 3.5 mm off its footprint;
- `J1201` 2.2 mm off;
- the SRP7028A inductors 0.5 mm deep in the board.

[`_work/mech/step_align.py`](../_work/mech/step_align.py) re-places those `.step` files in their `.wrl`'s frame,
keeping their colours (OCP/XDE, originals kept as `*.easyeda.step`). The `.wrl` and `.step` bounds now agree to
0.02 mm.

The stand-in box the mount used to draw for the RJ45 (`build_mount.py`, from when `J1201` had no model) is gone:
the renders now show HR911130C's own model, with its opening.

**White parts.** Some EasyEDA `.wrl` files use pure white (1, 1, 1), which KiCad's raytracer burns out:

- in the five cached `.wrl` files, pure white is toned to grey;
- the CD542 transformer cases (`T701`/`T801`/`T802`) are set to a warm grey (originals kept as `*.wrl.easyeda`).
- metal parts that the raytracer still rendered near-white are set to a nickel grey (0.40–0.50) in both the `.wrl`
  and the `.step`: the Si549's lid (`Y401`, `OSC-SMD_8P-L7.0-W5.0-BL`) and the RJ45's shell (`J1201`). Its amber
  LED, pale yellow in the model, is amber.
- the PHY's crystal `Y1201` uses a copy of KiCad's `Crystal_SMD_3225-4Pin_3.2x2.5mm.step` in `mech/models3d/` with
  its lid at the same nickel grey (KiCad's own is 0.82, near-white in the renders).

**RJ45 orientation.** `J1201`'s latch faces the board (tab down). That is the HR911130C itself, not the model: it
is a tab-down part, unlike the KV260's tab-up jack. The plug's latch end sits about 4 mm outside the enclosure wall,
so it can be pressed from below.

**Blender materials.** In the renders, [`_work/mech/matfix.py`](../_work/mech/matfix.py) replaces the STEP
importer's every-material-is-metal defaults:

- **Adapter:** the mask is the KV260 carrier's own green, translucent over an ENIG-toned copper, so tracks and pours
  read through it.
- **KV260:**
  - its connector shells, which the STEP leaves without any material, are nickel;
  - its laminate is satin.
- **White plastics:** a dark ivory, so that they never read white.
- **Reflections:** a soft-box world, so that metals reflect a horizon instead of a flat grey.
