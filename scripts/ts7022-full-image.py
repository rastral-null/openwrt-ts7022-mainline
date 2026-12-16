#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build one TS-7022 flash image starting at flash offset 0x30000.

    kernel (cvimg KM70) | 0xFF padding to 0x240000 | rootfs (squashfs + checksum)
    flash 0x030000 ...                               flash 0x270000 ...

The kernel partition is 0x30000..0x270000 (0x240000) and the rootfs partition
is 0x270000..0x600000 (0x390000). The bootloader looks for the kernel at
0x30000 and the root filesystem at 0x270000, so the rootfs cannot be placed
directly after the kernel.

The rootfs checksum trailer is prepared with the same algorithm as
scripts/rtl819x-rootfs-chksum.py.
"""
import os
import struct
import subprocess
import sys

KERNEL_MAX = 0x240000
ROOTFS_MAX = 0x390000
SIGNATURE = b"KM70"
LOAD_ADDR = 0x80A00000
BURN_ADDR = 0x30000


def checksum(data):
    total = 0
    for i in range(0, len(data) - 1, 2):
        total = (total + ((data[i] << 8) | data[i + 1])) & 0xFFFF
    return total


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: ts7022-full-image.py <kernel.bin> <rootfs.squashfs> <output>")
    kern_path, root_path, out_path = sys.argv[1:]

    kern = open(kern_path, "rb").read()
    if kern[:4] != SIGNATURE:
        sys.exit("kernel has no KM70 signature: %r" % kern[:4])
    if len(kern) < 16:
        sys.exit("kernel is shorter than the cvimg header")
    sig, load, burn, klen = struct.unpack(">4sIII", kern[:16])
    if sig != SIGNATURE or load != LOAD_ADDR or burn != BURN_ADDR:
        sys.exit("bad cvimg header: %r load=%#x burn=%#x" %
                 (sig, load, burn))
    if 16 + klen > len(kern):
        sys.exit("header length %#x exceeds file size %#x" % (klen, len(kern)))
    if len(kern) > KERNEL_MAX:
        sys.exit("kernel %d bytes exceeds partition %d" % (len(kern), KERNEL_MAX))

    tmp = out_path + ".rootfs"
    with open(root_path, "rb") as src, open(tmp, "wb") as dst:
        dst.write(src.read())
    chk = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "rtl819x-rootfs-chksum.py")
    subprocess.run([sys.executable, chk, tmp], check=True)
    root = open(tmp, "rb").read()
    os.unlink(tmp)
    if root[:4] not in (b"hsqs", b"sqsh"):
        sys.exit("rootfs is not squashfs")
    if len(root) > ROOTFS_MAX:
        sys.exit("rootfs %d bytes exceeds partition %d" % (len(root), ROOTFS_MAX))
    if checksum(root) != 0:
        sys.exit("rootfs checksum is not zero")

    image = kern + b"\xff" * (KERNEL_MAX - len(kern)) + root
    open(out_path, "wb").write(image)
    print("ts7022-full: kernel %d (spare %d), rootfs %d (spare %d), total %d bytes"
          % (len(kern), KERNEL_MAX - len(kern), len(root),
             ROOTFS_MAX - len(root), len(image)))


if __name__ == "__main__":
    main()
