#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Convert full.bin to tftp-factory.bin for the TS-7022 stock TFTP recovery.

The stock bootloader accepts a TFTP file made of records with a 16-byte header
(signature, load address, flash address, length) followed by payload. The sum
of payload 16-bit words must be zero.

    [KM70 hdr | kernel] [RM70 hdr | rootfs]

The kernel record is the kernel.bin as stored in full.bin. The RM70 header is
not read by Linux; its length field at +8 is only used by the bootloader.
"""
import struct
import sys

KERNEL_PART = 0x280000
ROOTFS_FLASH = 0x320000


def sum16(data):
    return sum(struct.unpack(">%dH" % (len(data) // 2), data[:len(data) // 2 * 2])) & 0xFFFF


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: ts7022-tftp-image.py <full.bin> <output>")
    full = open(sys.argv[1], "rb").read()
    sig, load, burn, klen = struct.unpack(">4sIII", full[:16])
    if sig != b"KM70" or burn != 0xA0000 or load != 0x80A00000:
        sys.exit("not a TS-7022 full.bin: %r load=%#x burn=%#x" %
                 (sig, load, burn))
    if 16 + klen > KERNEL_PART or sum16(full[16:16 + klen]) != 0:
        sys.exit("kernel size or checksum is invalid")
    if full[16 + klen:KERNEL_PART].strip(b"\xff"):
        sys.exit("gap between kernel and rootfs is not 0xFF")
    root = full[KERNEL_PART:]
    if root[:4] != b"hsqs" or len(root) % 2 or sum16(root) != 0:
        sys.exit("rootfs is not squashfs or checksum is not zero")
    out = full[:16 + klen]
    out += struct.pack(">4sIII", b"RM70", 0xf0000, ROOTFS_FLASH, len(root)) + root
    open(sys.argv[2], "wb").write(out)
    print("ts7022-tftp: kernel %d, rootfs %d, total %d bytes" %
          (klen, len(root), len(out)))


if __name__ == "__main__":
    main()
