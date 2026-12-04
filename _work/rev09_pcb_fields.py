#!/usr/bin/env python3
"""
Rev09: the board footprints placed from libraries by the rev09 scripts get the schematic's Datasheet and
Description fields (KiCad's schematic parity check flags them when missing). Text edit; only the listed
references; a field the library brought takes the schematic's text, an absent one is added.

Usage:  py _work/rev09_pcb_fields.py <in.kicad_pcb> <out.kicad_pcb> REF [REF ...]
"""
import os, re, subprocess, sys, tempfile, uuid
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev08_pcb as P                                    # noqa: E402
from toolpaths import KICAD_CLI                          # noqa: E402

STR = r'"((?:[^"\\]|\\.)*)"'


def sch_fields():
    out = os.path.join(tempfile.mkdtemp(), "f.net")
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", out,
                    os.path.join(os.path.dirname(HERE), "KV260-IAS2RF.kicad_sch")], check=True, capture_output=True)
    t = open(out, encoding="utf-8").read()
    cs, ce = t.find("(components"), t.find("\n\t(libparts")
    f = {}
    for blk in re.split(r"\n\t\t\(comp\b", t[cs:ce])[1:]:
        ref = re.search(r'\(ref "([^"]+)"\)', blk).group(1)
        # the symbol's own fields (an empty field has no value; the libsource's description is not the field)
        ds = re.search(r'\(field\s*\(name "Datasheet"\)\s*' + STR + r'\)', blk)
        de = re.search(r'\(field\s*\(name "Description"\)\s*' + STR + r'\)', blk)
        f[ref] = {"Datasheet": ds.group(1) if ds else "", "Description": de.group(1) if de else ""}
        if f[ref]["Datasheet"] == "~":
            f[ref]["Datasheet"] = ""
    return f


def prop(name, val):
    return (f'\n\t\t(property "{name}" "{val}"\n\t\t\t(at 0 0 0)\n\t\t\t(layer "F.Fab")\n\t\t\t(hide yes)\n'
            f'\t\t\t(uuid "{uuid.uuid4()}")\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n'
            f'\t\t\t\t\t(thickness 0.15)\n\t\t\t\t)\n\t\t\t)\n\t\t)')


def main(src, dst, refs):
    t = open(src, encoding="utf-8").read()
    f = sch_fields()
    n = 0
    for s, e, ref in reversed(P.footprints(t)):
        if ref not in refs or ref not in f:
            continue
        b = t[s:e]
        # a field the library footprint brought with a different text takes the schematic's
        for k, v in f[ref].items():
            b, c = re.subn(r'(\(property "' + k + r'" )' + STR, lambda m: m.group(1) + f'"{v}"', b, count=1)
        t = t[:s] + b + t[e:]
        add = "".join(prop(k, v) for k, v in f[ref].items() if f'(property "{k}"' not in b)
        if not add:
            continue
        i = b.find('(property "Value"')
        j = P.block_end(b, i)
        b = b[:j] + add + b[j:]
        t = t[:s] + b + t[e:]
        n += 1
    open(dst, "w", encoding="utf-8", newline="\n").write(t)
    print(f"fields added to {n} footprints")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], set(sys.argv[3:]))
