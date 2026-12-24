#!/usr/bin/env python3
"""
Renders of the adapter board (KiCad 10 raytracer): iso, connector side, top and bottom, from a copy with its zones refilled (the
fills stored in the board file can be older than its copper). The copy sits in the project folder under a temporary
name, so the ${KIPRJMOD} model paths resolve, and is removed at the end. The white housings of KiCad's own models
(the fan header, the U.FLs) burn out under the raytracer's light, so the copy uses toned ones.

Writes docs/img/board_{iso,connectors,top,bottom}.png and, without --fast, the 4k masters in docs/img/highres/renders/.

Usage:  python _work/render_board.py [--fast] [--out DIR]     (--out: a trial, everything into DIR)
"""
import concurrent.futures as cf
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from toolpaths import KICAD_CLI                            # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "KV260-IAS2RF"
TMP = os.path.join(ROOT, "_tmp_render")
IMG = os.path.join(ROOT, "docs", "img")
MODELS = os.path.join(os.path.dirname(os.path.dirname(KICAD_CLI)), "share", "kicad", "3dmodels")
TONE = 0.62                                                # a housing at 0.75 or more is brought down to this

VIEWS = {
    "iso": (["--side", "top", "--rotate", "-40,0,30", "--perspective", "--zoom", "0.76", "--pan", "0,1.8,0"], 1488, 984),
    "top": (["--side", "top", "--zoom", "0.80"], 1512, 1008),
    "connectors": (["--side", "top", "--rotate", "-55,0,-25", "--perspective", "--zoom", "0.8", "--pan", "0,1,0"], 1488, 984),
    "bottom": (["--side", "bottom", "--zoom", "0.80"], 1512, 1008),
}


def toned(board_text):
    """Point every KiCad model with a near-white colour to a toned copy in the temporary folder."""
    for m in sorted(set(re.findall(r'\(model "\$\{KICAD10_3DMODEL_DIR\}/(Connector_[^"]+\.step)"', board_text))):
        src = os.path.join(MODELS, m)
        if not os.path.exists(src):
            sys.exit(f"3-D model missing: {m}")
        text = open(src, encoding="utf-8", errors="replace").read()

        def dim(c):
            v = [float(x) for x in c.group(1).split(",")]
            return f"COLOUR_RGB('',{TONE:.3f},{TONE * 0.98:.3f},{TONE * 0.92:.3f})" if min(v) >= 0.75 else c.group(0)
        new = re.sub(r"COLOUR_RGB\(''\s*,([^)]*)\)", dim, text)
        if new != text:
            dst = os.path.join(TMP, os.path.basename(m))
            with open(dst, "w", encoding="utf-8") as fh:
                fh.write(new)
            board_text = board_text.replace("${KICAD10_3DMODEL_DIR}/" + m, "${KIPRJMOD}/_tmp_render/" + os.path.basename(m))
    return board_text


def main():
    trial = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None
    tmp_pcb = os.path.join(ROOT, "_tmp_render.kicad_pcb")
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    try:
        text = open(os.path.join(ROOT, NAME + ".kicad_pcb"), encoding="utf-8").read()
        with open(tmp_pcb, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(toned(text))
        for ext in (".kicad_pro", ".kicad_dru"):               # the zones are filled by the project's own rules
            shutil.copy2(os.path.join(ROOT, NAME + ext), os.path.join(ROOT, "_tmp_render" + ext))
        subprocess.run([KICAD_CLI, "pcb", "drc", "--refill-zones", "--save-board", "-o", os.path.join(TMP, "drc.rpt"),
                        tmp_pcb], check=True, capture_output=True)
        jobs = []
        for name, (args, w, h) in VIEWS.items():
            jobs.append((args, w, h, os.path.join(trial or IMG, f"board_{name}.png")))
            if "--fast" not in sys.argv:
                jobs.append((args, 3808, 2518 if h == 984 else 2128,
                             os.path.join(trial or os.path.join(IMG, "highres", "renders"), f"board_{name}_4k.png")))

        def render(job):
            args, w, h, out = job
            subprocess.run([KICAD_CLI, "pcb", "render", *args, "--quality", "high", "--use-board-stackup-colors", "-w",
                            str(w), "--height", str(h), "--background", "opaque", "-o", out, tmp_pcb],
                           check=True, capture_output=True)
            return out
        with cf.ThreadPoolExecutor(2) as ex:               # each one already uses every core
            for out in ex.map(render, jobs):
                print("rendered", os.path.relpath(out, ROOT) if not trial else out)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru", ".kicad_prl"):
            if os.path.exists(os.path.join(ROOT, "_tmp_render" + ext)):
                os.remove(os.path.join(ROOT, "_tmp_render" + ext))


if __name__ == "__main__":
    main()
