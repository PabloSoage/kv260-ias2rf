#!/usr/bin/env bash
# Reproducible asset build pipeline for site/ (no Python, zero changes outside site/).
set -euo pipefail

SITE_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$SITE_DIR/.." && pwd)"
PCB="$ROOT_DIR/KV260-IAS2RF.kicad_pcb"

find_kicad_cli() {
  if [ -n "${KICAD_CLI:-}" ] && [ -x "$KICAD_CLI" ]; then
    echo "$KICAD_CLI"
    return
  fi
  if command -v kicad-cli >/dev/null 2>&1; then
    command -v kicad-cli
    return
  fi
  for p in \
    "${LOCALAPPDATA:-}/Programs/KiCad/10.0/bin/kicad-cli.exe" \
    "/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"; do
    if [ -x "$p" ]; then
      echo "$p"
      return
    fi
  done
  echo "ERROR: kicad-cli not found (set KICAD_CLI or install KiCad 10)" >&2
  exit 1
}

KICAD="$(find_kicad_cli)"
TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/ias2rf_site.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT

# Convert MSYS/Git-Bash paths for Windows kicad-cli if cygpath exists
win_path() {
  if command -v cygpath >/dev/null 2>&1; then
    cygpath -m "$1"
  else
    echo "$1"
  fi
}

ROOT_W="$(win_path "$ROOT_DIR")"
PCB_W="$(win_path "$PCB")"
CLEAN_PCB="$TMP_DIR/board_clean.kicad_pcb"
CLEAN_PCB_W="$(win_path "$CLEAN_PCB")"
RAW_GLB="$TMP_DIR/raw_board.glb"
RAW_GLB_W="$(win_path "$RAW_GLB")"

# The fills stored in the board file can be older than its copper: export from a copy with its zones refilled. The
# copy sits beside the project for its design rules, and is removed at once.
FILLED_PCB="$TMP_DIR/board_filled.kicad_pcb"
for e in kicad_pcb kicad_pro kicad_dru; do cp "$ROOT_DIR/KV260-IAS2RF.$e" "$ROOT_DIR/_site_tmp.$e"; done
"$KICAD" pcb drc --refill-zones --save-board -o "$(win_path "$TMP_DIR/refill.rpt")" "$ROOT_W/_site_tmp.kicad_pcb" >/dev/null
mv "$ROOT_DIR/_site_tmp.kicad_pcb" "$FILLED_PCB"
rm -f "$ROOT_DIR"/_site_tmp.kicad_*
PCB_W="$(win_path "$FILLED_PCB")"

echo "[1/7] Substituting KiCad STEP models and stripping unmapped cached VRML blocks..."
node "$SITE_DIR/scripts/strip_pcb.mjs" "$FILLED_PCB" "$CLEAN_PCB"

KV_CONN_PCB="$TMP_DIR/kv260_conn.kicad_pcb"
KV_CONN_GLB="$TMP_DIR/kv260_conn.glb"
KV_CONN_PCB_W="$(win_path "$KV_CONN_PCB")"
KV_CONN_GLB_W="$(win_path "$KV_CONN_GLB")"
node "$SITE_DIR/scripts/gen_kv260_conn_pcb.mjs" "$KV_CONN_PCB"

echo "[2/7] Exporting clean KiCad board + KV260 connector GLBs..."
"$KICAD" pcb export glb \
  --subst-models \
  --include-pads \
  --user-origin 0x0mm \
  -D "KIPRJMOD=$ROOT_W" \
  -f -o "$RAW_GLB_W" "$CLEAN_PCB_W"
"$KICAD" pcb export glb \
  --subst-models \
  --user-origin 0x0mm \
  -f -o "$KV_CONN_GLB_W" "$KV_CONN_PCB_W"

echo "[3/6] Exporting per-layer SVGs..."
LAYERS_DIR="$SITE_DIR/assets/layers"
mkdir -p "$LAYERS_DIR"
LAYERS="F.Cu In1.Cu In2.Cu In3.Cu In4.Cu In5.Cu In6.Cu B.Cu F.SilkS B.SilkS F.Mask B.Mask Edge.Cuts"
for L in $LAYERS; do
  OUT_SVG="$LAYERS_DIR/${L//./_}.svg"
  "$KICAD" pcb export svg \
    --layers "$L" \
    --page-size-mode 2 \
    --exclude-drawing-sheet \
    --mode-single \
    -o "$(win_path "$OUT_SVG")" \
    "$PCB_W" >/dev/null
done

echo "[4/7] Building components.json catalogue..."
node "$SITE_DIR/scripts/build_components.mjs"

echo "[4b/7] Building simulations.json & copying simulation plots..."
node "$SITE_DIR/scripts/build_simulations.mjs"

echo "[5/7] Optimizing board.glb and building kv260.glb + enclosure.glb..."
node "$SITE_DIR/scripts/build_assets.mjs" "$RAW_GLB" "$KV_CONN_GLB"

echo "[6/7] Building Rust core (site/core) and Slint WebAssembly HMI..."
# Panic and debug strings carry source paths: map the machine's own folders (cargo registry, this checkout, the
# temporary target dir) to neutral prefixes, in both spellings rustc may use on Windows.
remap() {
  local dir="$1" to="$2" out
  out="--remap-path-prefix=$dir=$to"
  if command -v cygpath >/dev/null 2>&1; then
    out="$out --remap-path-prefix=$(cygpath -w "$dir")=$to --remap-path-prefix=$(cygpath -m "$dir")=$to"
  fi
  echo "$out"
}
RUSTFLAGS="${RUSTFLAGS:-} $(remap "${CARGO_HOME:-$HOME/.cargo}" /cargo) $(remap "$ROOT_DIR" /src) $(remap "$TMP_DIR" /build)"
export RUSTFLAGS
mkdir -p "$SITE_DIR/core/pkg"
CARGO_TARGET_DIR="$TMP_DIR/core_target" cargo build \
  --manifest-path "$SITE_DIR/core/Cargo.toml" \
  --release --lib --target wasm32-unknown-unknown
wasm-bindgen --target web --no-typescript \
  --out-dir "$SITE_DIR/core/pkg" \
  "$TMP_DIR/core_target/wasm32-unknown-unknown/release/ias2rf_site_core.wasm"

mkdir -p "$SITE_DIR/hmi/pkg"
CARGO_TARGET_DIR="$TMP_DIR/hmi_target" cargo build \
  --manifest-path "$ROOT_DIR/sw/hmi/app/Cargo.toml" \
  --release --lib --target wasm32-unknown-unknown
wasm-bindgen --target web --no-typescript \
  --out-dir "$SITE_DIR/hmi/pkg" \
  "$TMP_DIR/hmi_target/wasm32-unknown-unknown/release/kria_hmi.wasm"

echo "[7/7] Copying doc figures..."
mkdir -p "$SITE_DIR/assets/img/sim" "$SITE_DIR/assets/img/integrations"
cp -f "$ROOT_DIR"/docs/img/sim/*.png "$SITE_DIR/assets/img/sim/"
cp -f "$ROOT_DIR"/docs/img/integrations/*.png "$SITE_DIR/assets/img/integrations/"
cp -f "$ROOT_DIR"/docs/img/board_{top,bottom,iso,connectors}.png "$ROOT_DIR"/docs/img/case_g4_{closed,open,back,seal}.jpg "$SITE_DIR/assets/img/"
cp -f "$ROOT_DIR"/docs/img/case_v2_closed.jpg "$ROOT_DIR"/docs/img/case_v2_open.jpg "$SITE_DIR/assets/img/"

echo "Build complete. Asset sizes:"
ls -lh "$SITE_DIR/assets/"*.glb "$SITE_DIR/assets/"*.json "$SITE_DIR/core/pkg/" "$SITE_DIR/hmi/pkg/"
