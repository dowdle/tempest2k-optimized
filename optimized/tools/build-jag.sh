#!/bin/bash
# Build Tempest 2000 with Budfolk's jagasm/jaglink in a separate copy (build-jag/),
# same steps as the rmac Makefile, then compare with the rmac build.
set -e
S=$(cd "$(dirname "$(readlink -f "$0")")/../.." && pwd)   # this repository
T=${T2K_WORK:-$(dirname "$S")}                        # work folder: rmac, rln, jt-linux, the retail ROM, output
JT=${JAGTOOLS:-$T/jt-linux/jaguar-tools/bin}          # Budfolk's jaguar-tools
AS=$JT/jagasm
LN=$JT/jaglink
rm -rf $T/build-jag; mkdir -p $T/build-jag
cp -r $S/src $T/build-jag/src
cd $T/build-jag
rm -f src/bin/*; mkdir -p src/bin
# jagasm workaround: rmac accepts indented "name REGEQU rN" / "name EQU x"; jagasm wants column 1
sed -i -E 's/^[[:space:]]+([A-Za-z_.][A-Za-z0-9_.]*[[:space:]]+(regequ|equr|equ|ccdef|set)[[:space:]])/\1/I' src/*.s src/gpu/*.gas src/*.inc
for g in donky camel antelope goat llama horse ox stoat xcamel; do
  printf '\t.gpu\n\t.include "gpu/%s.gas"\n' $g > src/gpu-$g.s
  $AS -fr -isrc src/gpu-$g.s -o src/bin/$g.o
done
$AS -fb +o0 +o1 +o2 -isrc src/yak.s -o src/bin/yak.cof
$AS -fb +o0 +o1 +o2 -isrc src/yakgpu.s -o src/bin/yakgpu.cof
$AS -fb +o0 +o1 +o2 -isrc src/vidinit.s -o src/bin/vidinit.cof
$AS -fb +o0 +o1 +o2 -isrc src/images_sounds.s -o src/bin/images_sounds.o
$LN -z -e -a 802000 4000 efa8 src/bin/yak.cof src/bin/vidinit.cof src/bin/yakgpu.cof src/bin/images_sounds.o -o t2000.abs
for f in src/bin/*; do cmp -s $f $S/$f && echo "same   $f" || echo "DIFFER $f"; done
md5sum t2000.abs $S/t2000.abs
