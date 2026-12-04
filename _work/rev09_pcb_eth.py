#!/usr/bin/env python3
"""
Rev09 G3, board step 1: the 1000BASE-T1 port onto the board (text edit, as rev08_pcb.py; pcbnew is not used).

  1. The RTL8211FSI block's footprints go (U1201 QFN-48, the RJ45 J1201, the regulator inductor, straps, LEDs and
     decoupling), with the tracks and vias of every Ethernet net that no longer exists or whose PHY end moved, the
     management lines near the PHY, and the ground and +3V3_D stubs that ended on a removed pad.
  2. The DP83TG720S-Q1 goes where the old PHY was (199, 125.5), turned 90 degrees so that TRD_P/TRD_M face east,
     along the tab: choke L1201, DC blocking C1226/C1227, the common-mode network R1203/R1204/C1228/R1205 and the
     H-MTD jack J1201 at the tab's end (mating face on the board edge at x = 229). The SGMII capacitors, their
     bias network, the crystal and the shield's R1218/C1223 stay where they are.
  3. Decoupling and the other small parts are packed on the bottom under the pins they serve (rev08_pcb.pack).
Routing is the next step (mini_route.py, pairlib.py).

Usage:  py _work/rev09_pcb_eth.py <in.kicad_pcb> <out.kicad_pcb>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402

GONE = (["U1201", "J1201", "L1201", "FB1201", "R1213", "R1214"] + [f"R{n}" for n in range(1201, 1211)]
        + [f"C{n}" for n in range(1203, 1216)] + ["C1217"])
KEEP_NETS = {"/CONTROL/ETH_SGRX_FPGA_P", "/CONTROL/ETH_SGRX_FPGA_N", "/CONTROL/ETH_SGTX_FPGA_P",
             "/CONTROL/ETH_SGTX_FPGA_N", "/CONTROL/ETH_VCM"}
NEAR = (192.5, 117.0, 206.0, 133.5)                      # management lines: ripped inside this box only
PX, PY = 199.0, 125.5
FIXED = {   # ref: (lib_id, x, y, angle, side)
    "U1201": ("Package_DFN_QFN:QFN-36-1EP_6x6mm_P0.5mm_EP3.7x3.7mm_ThermalVias", PX, PY, 90, "F"),
    "L1201": ("kv260-ias2rf:L_CMC_Murata_DLW32MH_3225", 206.2, 126.25, 0, "F"),
    "C1227": ("Capacitor_SMD:C_0402_1005Metric", 210.2, 125.75, 0, "F"),
    "C1226": ("Capacitor_SMD:C_0402_1005Metric", 210.2, 126.75, 0, "F"),
    "R1204": ("Resistor_SMD:R_1206_3216Metric", 213.0, 123.0, 0, "F"),
    "R1203": ("Resistor_SMD:R_1206_3216Metric", 213.0, 129.5, 0, "F"),
    "C1228": ("Capacitor_SMD:C_0603_1608Metric", 215.6, 132.6, 90, "F"),
    "R1205": ("Resistor_SMD:R_0402_1005Metric", 217.0, 132.6, 90, "F"),
    "J1201": ("kv260-ias2rf:HMTD_Rosenberger_E6S24A_RA", 227.2, 126.25, 270, "F"),
}
# packed on the bottom near the pin each one serves (pin positions with the PHY at 90 degrees)
S, N, W, E = PY + 2.94, PY - 2.94, PX - 2.94, PX + 2.94
PACKED = [   # a ring 1 to 2.5 mm round the pins is left for their vias
    ("C1208", "Capacitor_SMD:C_0402_1005Metric", (PX + 2.2, S + 2.6)), ("C1209", "Capacitor_SMD:C_0402_1005Metric", (PX + 3.0, S + 2.6)),
    ("C1210", "Capacitor_SMD:C_0603_1608Metric", (PX + 4.2, S + 2.6)),
    ("C1211", "Capacitor_SMD:C_0402_1005Metric", (PX + 1.2, N - 2.6)), ("C1212", "Capacitor_SMD:C_0402_1005Metric", (PX + 2.0, N - 2.6)),
    ("C1213", "Capacitor_SMD:C_0603_1608Metric", (PX + 3.2, N - 2.8)),
    ("C1205", "Capacitor_SMD:C_0402_1005Metric", (PX - 0.2, N - 2.6)), ("C1206", "Capacitor_SMD:C_0402_1005Metric", (PX - 1.0, N - 2.6)),
    ("C1207", "Capacitor_SMD:C_0603_1608Metric", (PX - 2.2, N - 2.8)),
    ("C1203", "Capacitor_SMD:C_0402_1005Metric", (W - 2.6, PY + 0.4)), ("C1204", "Capacitor_SMD:C_0402_1005Metric", (W - 2.6, PY + 1.4)),
    ("C1214", "Capacitor_SMD:C_0402_1005Metric", (E + 2.4, PY + 1.6)), ("C1215", "Capacitor_SMD:C_0402_1005Metric", (E + 2.4, PY + 2.6)),
    ("C1217", "Capacitor_SMD:C_0603_1608Metric", (E + 3.4, PY + 3.4)),
    ("C1224", "Capacitor_SMD:C_0402_1005Metric", (PX + 0.4, S + 2.6)),
    ("R1201", "Resistor_SMD:R_0402_1005Metric", (E + 2.4, PY + 3.6)),
    ("R1202", "Resistor_SMD:R_0402_1005Metric", (W - 2.6, PY + 2.6)),
    ("R1213", "Resistor_SMD:R_0402_1005Metric", (W - 2.6, PY + 3.6)),
    ("R1214", "Resistor_SMD:R_0402_1005Metric", (PX - 1.4, S + 2.6)),
    ("FB1201", "Inductor_SMD:L_0603_1608Metric", (E + 3.6, PY + 4.8)),
    ("FB1202", "Inductor_SMD:L_0805_2012Metric", (PX + 4.6, N - 3.4)),
    ("FB1203", "Inductor_SMD:L_0603_1608Metric", (PX - 3.4, N - 3.4)),
]


# no vias near the QFN's pins while routing (the router put some on the pads' edges); the finishing step removes
# it by its name
TMP_KEEPOUT = """	(zone
		(net 0)
		(net_name "")
		(layers "F.Cu" "In1.Cu" "In2.Cu" "In3.Cu" "In4.Cu" "In5.Cu" "In6.Cu" "B.Cu")
		(uuid "0e7a0000-0000-4000-8000-000000000001")
		(name "TMP_PHY_NOVIA")
		(hatch edge 0.5)
		(connect_pads
			(clearance 0)
		)
		(min_thickness 0.25)
		(filled_areas_thickness no)
		(keepout
			(tracks allowed)
			(vias not_allowed)
			(pads allowed)
			(copperpour allowed)
			(footprints allowed)
		)
		(placement
			(enabled no)
			(sheetname "")
		)
		(fill
			(thermal_gap 0.5)
			(thermal_bridge_width 0.5)
		)
		(polygon
			(pts
				(xy 195.35 121.85) (xy 202.65 121.85) (xy 202.65 129.15) (xy 195.35 129.15)
			)
		)
	)
"""


def remove_footprints(t, refs):
    pads = []
    for s, e, ref in reversed(P.footprints(t)):
        if ref in refs:
            b = P.fp_boxes(t[s:e])
            pads += b["F"] + b["B"]
            s0 = t.rfind("\n", 0, s)
            t = t[:s0] + t[e:]
    return t, pads


def strip(t, keep):
    """Drop every segment/via/arc for which keep(kind, net, points, layer) is False."""
    out, pos, n = [], 0, 0
    for m in re.finditer(r'\n\t\((segment|via|arc)\n(.*?)\n\t\)', t, re.S):
        b = m.group(2)
        net = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [tuple(map(float, q)) for q in re.findall(r'\((?:start|end|at|mid) ([-\d.]+) ([-\d.]+)\)', b)]
        lay = re.search(r'\(layers? "([^"]+)"', b).group(1)
        if not keep(m.group(1), net, pts, lay):
            out.append(t[pos:m.start()]); pos = m.end(); n += 1
    out.append(t[pos:])
    return "".join(out), n


def main(src, dst):
    t = open(src, encoding="utf-8").read()
    assert "QFN-36-1EP_6x6mm" not in t, "already applied"
    comps, pins = P.netlist()
    newnets = {n for p in pins.values() for n in p.values()}
    t, pads = remove_footprints(t, set(GONE))
    inbox = lambda x, y, b: b[0] <= x <= b[2] and b[1] <= y <= b[3]

    def keep(kind, net, pts, lay):
        if net.startswith("/CONTROL/ETH_") and net not in KEEP_NETS:
            if net in ("/CONTROL/ETH_MDC", "/CONTROL/ETH_MDIO", "/CONTROL/ETH_RSTN"):
                return not any(inbox(x, y, NEAR) for x, y in pts)
            return False
        if net == "GND" and kind == "via" and all(inbox(x, y, (206.5, 117.6, 208.3, 135.9)) for x, y in pts):
            return False                                 # the old edge's stitching, now inside the tab
        if net in ("GND", "+3V3_D") and kind != "via":
            return not any(inbox(x, y, (b[0] + 0.1, b[1] + 0.1, b[2] - 0.1, b[3] - 0.1)) for x, y in pts for b in pads)
        return True
    t, n = strip(t, keep)
    print(f"removed {len(GONE)} footprints and {n} tracks/vias")
    blocks = []
    for ref, (lib, x, y, a, side) in FIXED.items():
        blocks.append(P.place(P.lib_text(lib), lib, ref, comps[ref], pins.get(ref, {}), x, y, a, side == "B"))
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(blocks) + ")\n"
    fixed_blocks = blocks
    allowed = lambda b: True
    blocks = P.pack(t, comps, pins, [(r, lib, xy, "B", allowed) for r, lib, xy in PACKED])
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + "".join(blocks) + ")\n"
    # old ground and supply vias that the new pads (grown by the clearance) land on
    boxes = []
    for b in fixed_blocks + blocks:
        fb = P.fp_boxes(b.strip("\n"))
        boxes += [q for q in fb["F"] + fb["B"] if q[2] - q[0] < 6 and q[3] - q[1] < 6]

    def clear_vias(kind, net, pts, lay):
        if kind != "via" or net not in ("GND", "+3V3_D"):
            return True
        x, y = pts[0]
        if 195.35 <= x <= 202.65 and 121.85 <= y <= 129.15:
            return False
        return not any(q[0] - 0.3 < x < q[2] + 0.3 and q[1] - 0.3 < y < q[3] + 0.3 for q in boxes)
    t, n = strip(t, clear_vias)
    print(f"removed {n} old vias under the new pads")
    k = t.rstrip().rfind(")")
    t = t[:k].rstrip("\n") + "\n" + TMP_KEEPOUT + ")\n"
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print("placed", len(FIXED) + len(blocks), "footprints ->", dst)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
