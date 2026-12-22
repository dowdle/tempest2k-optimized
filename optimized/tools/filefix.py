#!/usr/bin/env python3
"""Linux replacement for Atari's filefix.exe: split a COFF .abs into
NAME.TX (text), NAME.DTA (data) and NAME.DB (symbols), no Wine needed."""
import struct, sys, os

def main(path):
    b = open(path, 'rb').read()
    magic, nsec, _ts, symptr, nsyms, opthdr, _fl = struct.unpack('>HHIIIHH', b[:20])
    if magic != 0x0150:
        sys.exit(f'{path}: not a Jaguar COFF file (magic {magic:#x})')
    base = os.path.splitext(path)[0].upper()
    off = 20 + opthdr
    for i in range(nsec):
        name, paddr, vaddr, size, scnptr = struct.unpack('>8sIIII', b[off:off+24])
        name = name.rstrip(b'\0').decode()
        off += 40
        print(f'{name:6} addr {vaddr:#08x} size {size:#x} at {scnptr:#x}')
        ext = {'.text': '.TX', '.data': '.DTA'}.get(name)
        if ext and scnptr:
            open(base + ext, 'wb').write(b[scnptr:scnptr+size])
    if symptr:
        open(base + '.DB', 'wb').write(b[symptr:])

if __name__ == '__main__':
    main(sys.argv[1])
