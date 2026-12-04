#!/usr/bin/env python3
"""
Rev09 G3: the RF ports at the board edge become Rosenberger HFM (High-speed FAKRA Mini) right-angle plugs,
waterproof (owner's decision, 4 Dec 2026). The ten south-edge SMAs and the new reference input J403 go into
three quad headers (AMS24D-40MZ5), in their order along the edge; J961 on the west edge becomes a single HFM
(AMS24A-40MZ5). Port 3 of J903 is spare (centre open, shield to ground).

  J901  1 J932 AERIS_TX_A   2 J931 SDR_TX_A     4 J941 AERIS_TX    3 J942 SDR_TX_WB
  J902  1 J951 SDR_RX_C     2 J952 SDR_TX_C     4 J911 SDR_RX_A    3 J912 AERIS_IF_A
  J903  1 J922 SDR_RX_WB    2 J921 AERIS_IF     4 J403 reference   3 spare

Each unit of the HFM_Quad symbol is drawn like Conn_Coaxial with its pins where Conn_Coaxial has them, so
an instance changes symbol, unit and reference in place and keeps its wiring. Port k is pin k, its shield
pin Sk (pads of the quad footprint, all on GND). Housing coding per CODE below.

Usage:  py _work/rev09_rf.py        (then)  py _work/rev09_rf.py spare
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_work"))
LIB = os.path.join(ROOT, "symbols", "kv260-ias2rf.kicad_sym")
QUAD_FP = "kv260-ias2rf:HFM_Rosenberger_AMS24D_Quad_RA"
SINGLE_FP = "kv260-ias2rf:HFM_Rosenberger_AMS24A_Single_RA"
# port k = pin k of the footprint: 1 rear left, 4 rear right, 2 front left, 3 front right (seen from above, mating
# face south); each block's nearer output takes the rear pin on its side (L1), the farther one the front pin (L8)
MAP = {"J932": ("J901", 1), "J931": ("J901", 2), "J941": ("J901", 4), "J942": ("J901", 3),
       "J951": ("J902", 1), "J952": ("J902", 2), "J911": ("J902", 4), "J912": ("J902", 3),
       "J922": ("J903", 1), "J921": ("J903", 2), "J403": ("J903", 4)}
# housing coding (owner, 4 Dec 2026): one colour per housing, so a cable plug fits only its own quad; Z (universal)
# and B (white) are not used. Lettered codings are made on request.
CODE = {"J901": "F", "J902": "C", "J903": "D", "J961": "E"}
T = "\t"


def quad_symbol():
    from toolpaths import stock_footprints                       # KiCad's share/kicad, next to footprints/
    lib = os.path.join(os.path.dirname(os.path.dirname(stock_footprints())), "symbols", "Connector.kicad_sym")
    src = open(lib, encoding="utf-8").read()
    i = src.find('\n\t(symbol "Conn_Coaxial"\n'); j = src.find('\n\t(symbol "', i + 5)
    b = src[i + 1:j]
    g0 = b.find('\t\t(symbol "Conn_Coaxial_0_1"'); g1 = b.find('\t\t(symbol "Conn_Coaxial_1_1"')
    graphics = b[g0:g1].replace('"Conn_Coaxial_0_1"', '"HFM_Quad_0_1"')
    pins = b[g1:b.rfind("\t\t(embedded_fonts")]
    head = b[:g0].replace('(symbol "Conn_Coaxial"', '(symbol "HFM_Quad"', 1)
    head = head.replace('"Conn_Coaxial"', '"HFM_Quad"')
    head = re.sub(r'(\(property "Description" ")[^"]*(")',
                  r'\g<1>HFM (FAKRA Mini) quad right-angle plug, one unit per port: centre pin k, shield Sk\g<2>', head)
    head = head.replace("(in_pos_files yes)", "(in_pos_files yes)")
    units = []
    for k in range(1, 5):
        u = pins.replace('"Conn_Coaxial_1_1"', f'"HFM_Quad_{k}_1"')
        u = u.replace('(number "2"', '(number "@S"').replace('(number "1"', '(number "@P"')
        u = u.replace('(number "@P"', f'(number "{k}"').replace('(number "@S"', f'(number "S{k}"')
        u = u.replace('(name "In"', f'(name "P{k}"').replace('(name "Ext"', f'(name "S{k}"')
        units.append(u)
    out = head + graphics + "".join(units) + "\t\t(embedded_fonts no)\n\t)"
    out = out.replace('(property "Footprint" ""', f'(property "Footprint" "{QUAD_FP}"', 1)
    return out


def add_to_lib(name, block):
    t = open(LIB, encoding="utf-8").read()
    i = t.find(f'\n\t(symbol "{name}"\n')
    if i >= 0:
        j = t.find('\n\t(symbol "', i + 5); j = j if j > 0 else t.rfind("\n)")
        t = t[:i] + "\n" + block + t[j:]
    else:
        k = t.rfind("\n)"); t = t[:k] + "\n" + block + t[k:]
    open(LIB, "w", encoding="utf-8", newline="\n").write(t)


def sheet_lib(t, block):
    """Put the project symbol into the sheet's lib_symbols cache, as kv260-ias2rf:HFM_Quad."""
    name = '(symbol "kv260-ias2rf:HFM_Quad"'
    if name in t: return t
    b = block.replace('(symbol "HFM_Quad"', name, 1)
    b = "\n".join("\t" + l for l in b.split("\n"))
    i = t.find("(lib_symbols"); j = t.find("\n\t)", i)
    return t[:j] + "\n" + b + t[j:]


def setprop(b, key, val):
    return re.sub(r'(\(property "' + key + r'" ")[^"]*(")', lambda m: m.group(1) + val + m.group(2), b, count=1)


def main():
    blk = quad_symbol()
    add_to_lib("HFM_Quad", blk)
    done = []
    for f in ("ROUTING", "CLOCK", "RX_VU"):
        p = os.path.join(ROOT, "sheets", f + ".kicad_sch")
        t = open(p, encoding="utf-8").read()
        changed = False
        for old, (new, unit) in MAP.items():
            i = t.find(f'(property "Reference" "{old}"')
            if i < 0: continue
            s = t.rfind("\n\t(symbol", 0, i); e = t.find("\n\t)\n", i)
            b = t[s:e]
            assert '(lib_id "Connector:Conn_Coaxial")' in b, old
            port = setprop(setprop(b, "Value", "HFM AMS24D-40MZ5-" + CODE[new]), "Footprint", QUAD_FP)
            port = port.replace('(lib_id "Connector:Conn_Coaxial")', '(lib_id "kv260-ias2rf:HFM_Quad")')
            port = re.sub(r"\n\t\t\(unit \d+\)", f"\n\t\t(unit {unit})", port, count=1)
            port = re.sub(r'\(reference "' + old + r'"\)\s*\(unit \d+\)', f'(reference "{new}")\n\t\t\t\t\t(unit {unit})', port)
            port = port.replace(f'(property "Reference" "{old}"', f'(property "Reference" "{new}"')
            # pin uuids: the instance lists pins by number; rename 1/2 to k/Sk
            port = port.replace('(pin "2"\n', '(pin "@S"\n', 1).replace('(pin "1"\n', '(pin "@P"\n', 1)
            port = port.replace('(pin "@P"', f'(pin "{unit}"').replace('(pin "@S"', f'(pin "S{unit}"')
            desc = re.search(r'\(property "Description" "([^"]*)"', port).group(1)
            port = setprop(port, "Description", f"was {old}; " + desc if desc else f"was {old}")
            t = t[:s] + port + t[e:]
            changed = True; done.append(f"{old}->{new}.{unit}")
        if f == "RX_VU":
            i = t.find('(property "Reference" "J961"'); s = t.rfind("\n\t(symbol", 0, i); e = t.find("\n\t)\n", i)
            b = setprop(setprop(t[s:e], "Value", "HFM AMS24A-40MZ5-" + CODE["J961"]), "Footprint", SINGLE_FP)
            t = t[:s] + b + t[e:]; changed = True; done.append("J961 single HFM")
        if changed:
            t = sheet_lib(t, blk)
            open(p, "w", encoding="utf-8", newline="\n").write(t)
    print(", ".join(done))


if __name__ == "__main__" and sys.argv[1:] != ["spare"]:
    main()


def spare():
    """J903 port 3: placed on the ROUTING sheet below J922, centre open, shield to ground."""
    sys.path.insert(0, os.path.join(ROOT, "_work"))
    import add_ethernet as AE
    AE.SHEET = os.path.join(ROOT, "sheets", "ROUTING.kicad_sch")
    from add_esd import noconn
    from rev06_eth import highest
    s = AE.Sheet()
    if '(reference "J903")\n\t\t\t\t\t(unit 3)' in s.t: return
    AE.PWR[0] = highest("#PWR")
    i = s.t.find('(property "Reference" "J903"'); st = s.t.rfind("\n\t(symbol", 0, i); en = s.t.find("\n\t)\n", i)
    b = s.t[st:en + 3]
    x, y = 260.35, 124.46
    b = re.sub(r"\n\t\t\(at [-\d.]+ [-\d.]+ 0\)", f"\n\t\t(at {x} {y} 0)", b, count=1)
    b = re.sub(r"\n\t\t\(unit \d+\)", "\n\t\t(unit 3)", b, count=1)
    b = re.sub(r'\(reference "J903"\)\s*\(unit \d+\)', '(reference "J903")\n\t\t\t\t\t(unit 3)', b)
    b = re.sub(r'\(pin "1"\n', '(pin "3"\n', b).replace('(pin "S1"\n', '(pin "S3"\n')
    b = re.sub(r'\(uuid "[^"]+"\)', lambda m: f'(uuid "{AE.U()}")', b)
    b = re.sub(r'(\(property "Description" ")[^"]*(")', r"\g<1>spare port, centre open\g<2>", b, count=1)
    s.new.append(b.strip("\n"))
    s.new.append(noconn(x - 5.08, y))
    s.inst("power:GND", f"#PWR{AE.PWR[0] + 1}", "GND", "", x, y + 5.08, in_bom=False)
    s.save()
    print("J903 port 3 placed as spare")


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "spare":
    spare()
