#!/bin/bash
# tools/build.sh TARGET NAME...: build patches/<NAME>/<NAME>.pd with pdlang and pdlang-else through OwlProgram
#   TARGET: native, OWL1, OWL2 or OWL3. Output in $OUT/<TARGET>/<NAME> (patch.bin, or Test/patch for native).
# Environment:
#   OWLPROGRAM  an OwlProgram checkout with pdlang externals support (branch feature/pdlang)
#   PDLANG_SRC  a pdlang checkout, built (its release pdlang binary: PDLANG_BIN, by default $PDLANG_SRC/target/release/pdlang)
#   ELSE_DIR    a pdlang-else checkout
#   OUT         the build directory, default ./build
set -u
T=$1; shift
R=$(cd "$(dirname "$0")/.." && pwd)/patches
OUT=$(mkdir -p "${OUT:-build}" && cd "${OUT:-build}" && pwd)
PDLANG_BIN=${PDLANG_BIN:-$PDLANG_SRC/target/release/pdlang}
for n in "$@"; do
  args=(-s -C "$OWLPROGRAM" PATCHSOURCE="$R/$n" PDLANG="$n" PDLANGMODE=pdlang PDLANG_BIN="$PDLANG_BIN"
        PDLANG_INCLUDE="$PDLANG_SRC/include" LIBS="owl-dsp daisysp else" else_DIR="$ELSE_DIR" BUILD="$OUT/$T/$n")
  if [ "$T" = native ]; then
    make "${args[@]}" PDLANG_EXTDIR="$OUT/extlib-native" native > "$OUT/$T-$n.log" 2>&1
  else
    make "${args[@]}" PDLANG_EXTDIR="$OUT/extlib-arm" PLATFORM="$T" patch > "$OUT/$T-$n.log" 2>&1
  fi
  rc=$?
  printf "%s\t%s\t%s\t%s\n" "$T" "$n" "$([ $rc = 0 ] && echo ok || echo FAILED)" \
    "$(grep -iE 'error|overflow' "$OUT/$T-$n.log" | head -1 | cut -c1-160)"
done
