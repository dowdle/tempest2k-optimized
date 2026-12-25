#!/bin/bash
# Build a Tempest 2000 cartridge image from src-t2k with rmac/rln.
# usage: build-rom.sh NAME [-dSYM=VAL ...]   -> roms/NAME.j64
# With no -d options the result must equal the retail ROM (checked).
# With any option the name is Tempest 2026; -dTITLE2026=0 keeps "2000".
set -e
S=$(cd "$(dirname "$(readlink -f "$0")")/../.." && pwd)   # this repository
T=${T2K_WORK:-$(dirname "$S")}                        # work folder: rmac, rln, jt-linux, the retail ROM, output
JT=${JAGTOOLS:-$T/jt-linux/jaguar-tools/bin}          # Budfolk's jaguar-tools
NAME=$1; shift; DEFS="$*"
# an optimized build is Tempest 2026 unless -dTITLE2026=0 asks for the original name;
# with no switches at all it stays the retail game
case "$DEFS" in ""|*TITLE2026=*) ;; *) DEFS="$DEFS -dTITLE2026=1";; esac
B=$T/build/$NAME
rm -rf $B; mkdir -p $B/src/bin $T/roms
cp -r $S/src/. $B/src/; rm -f $B/src/bin/*
cd $B
AS=${RMAC:-$T/rmac/rmac}; LN=${RLN:-$T/rln/rln}
for g in donky camel antelope goat llama horse ox stoat xcamel; do
  $AS -fr -mtom -isrc $DEFS src/gpu/$g.gas -o src/bin/$g.o
done
$AS -fb -isrc $DEFS src/yak.s -o src/bin/yak.cof
$AS -fb -isrc $DEFS src/yakgpu.s -o src/bin/yakgpu.cof
$AS -fb -isrc $DEFS src/vidinit.s -o src/bin/vidinit.cof
EXTRA=""
case "$DEFS" in *METER=1*|*SFXLIM=*|*POWERUP=1*|*OVLCACHE=1*|*EARLYACK=1*|*RAMCODE=1*|*TINKKEY=1*|*GPWAIT=1*|*NEWWEBS=1*)
  # extras.s is linked last, in place of the same number of bytes of the end fill
  $AS -fb -isrc $DEFS src/extras.s -o src/bin/extras.cof
  M=$(python3 -I -c "import struct,sys; print(struct.unpack('>I', open(sys.argv[1],'rb').read()[4:8])[0])" src/bin/extras.cof)
  P=src/incbin/paddingaftersamples.bin
  # NEWWEBS: the leftovers of old sound effects before the fill are wiped too, so extras.s may take all of it
  case "$DEFS" in *NEWWEBS=1*) python3 -I -c "import sys; n=len(open(sys.argv[1],'rb').read()); open(sys.argv[1],'wb').write(b'\xff'*n)" $P;; esac
  python3 -I -c "
import sys
p,m=sys.argv[1],int(sys.argv[2]); d=open(p,'rb').read(); cut=d[len(d)-m:]
assert (m<=4900 or d==b'\xff'*len(d)) and m<=len(d) and all(b in (0,255) for b in cut), 'end fill too small or not fill'
open(p,'wb').write(d[:len(d)-m])" $P $M
  echo "  extras.s: $M bytes, end fill shortened by the same"
  EXTRA=src/bin/extras.cof;;
esac
$AS -fb -Isrc $DEFS src/images_sounds.s -o src/bin/images_sounds.o
$LN -z -e -a 802000 4000 efa8 src/bin/yak.cof src/bin/vidinit.cof src/bin/yakgpu.cof src/bin/images_sounds.o $EXTRA -o t2000.abs >/dev/null
python3 -I $S/optimized/tools/filefix.py t2000.abs >/dev/null
ENTRY=802000
case "$DEFS" in *RAMCODE=1*)
  # link again with the text at RAM, rebase the code region's references, start at ramboot
  mkdir -p ram && $LN -z -e -a C0000 4000 efa8 src/bin/yak.cof src/bin/vidinit.cof src/bin/yakgpu.cof src/bin/images_sounds.o $EXTRA -o ram/t2000.abs >/dev/null
  (cd ram && python3 -I $S/optimized/tools/filefix.py t2000.abs >/dev/null)
  mv T2000.TX T2000-rom.TX
  python3 -I $S/optimized/tools/rebase.py T2000-rom.TX ram/T2000.TX T2000.TX 802000 820090 C0000
  ENTRY=$(printf '%X' $((0x802000 + $(stat -c%s T2000.TX) - M)))   # ramboot is first in extras
  echo "  start address \$$ENTRY (ramboot)";;
esac
# retail header copy, for byte comparison with the retail ROM
cat src/incbin/romheader.bin T2000.TX > $B/$NAME-retailhdr.j64
[ $(stat -c%s $B/$NAME-retailhdr.j64) -eq 2097152 ] || { echo "ROM is not 2 MB: code size changed"; exit 1; }
if [ -z "$DEFS" ]; then
  cmp $B/$NAME-retailhdr.j64 "$T/Tempest 2000 (World).j64" && echo "$NAME: identical to retail"
else
  echo "$NAME ($DEFS): $(cmp -l $B/$NAME-retailhdr.j64 "$T/Tempest 2000 (World).j64" | wc -l) bytes differ from retail"
fi
# the test ROM: jagcart's signed boot block (GameDrive, MiSTer, burned carts) + the game at $802000
# NEWMUSIC=1: a 6 MB cartridge, the songs, pictures and help from $A00000 on; CART=4 in the environment makes 4 MB
CART=${CART:-6}
case "$DEFS" in
*NEWMUSIC=1*) P=; case "$DEFS" in *BIGMENU=1*) P=--pictures;; esac
  case "$DEFS" in *HELP=1*) P="$P --help-pages";; esac
  python3 -I $S/optimized/tools/music2026.py --bin music.bin $P
  $JT/jagcart --size 0x${CART}00000 --boot --entry 0x$ENTRY --put 0x802000 T2000.TX --put 0xA00000 music.bin -o $T/roms/$NAME.j64 >/dev/null;;
*) $JT/jagcart --size 0x200000 --boot --entry 0x$ENTRY --put 0x802000 T2000.TX -o $T/roms/$NAME.j64 >/dev/null;;
esac
# ROM5=1: MEMCON1 header $1C1C1C1C (32 bit, 5 cycles): honored by the MiSTer core, ignored by the
# GameDrive (always 10 cycles); may be too fast for burned cartridges. Not part of the code.
case "$DEFS" in *ROM5=1*) printf '\x1c\x1c\x1c\x1c' | dd of=$T/roms/$NAME.j64 bs=1 seek=1024 conv=notrunc 2>/dev/null
  echo "  cartridge timing header \$1C1C1C1C (5 cycles)";; esac
echo "  -> roms/$NAME.j64 (signed boot block)"
